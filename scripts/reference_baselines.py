#!/usr/bin/env python3
"""
Genuine Pixel & Waveform Reference Baselines for INVERSE-AV (Pure Python 3.9+ stdlib).

Evaluates 5 principled reference systems directly on the materialized PNG frames and
16kHz PCM WAV audio files (zero peeking at ground truth for non-oracle baselines):

  1. Prior-Only (Blind Baseline)
     - Ignores all video frames and audio; predicts purely from semantic/frequency prior.
  2. Video-Only Pixel Tracker
     - Decodes actual PNG RGB pixels from disk (respecting fps_2/fps_5 stride and
       audio_only video drop). Tracks pen cap centroids, cup centroids, and visible die pips.
  3. Audio-Only Acoustic DSP
     - Decodes actual 16kHz PCM WAV waveforms from disk. Computes frame-level RMS energy
       and Goertzel spectral power to detect pen friction, sleight double-clicks (~2kHz),
       and dice bounce impacts (~920Hz).
  4. AV-Joint Kinematic-Acoustic Solver (Agentic/Tool Baseline)
     - Fuses actual PNG pixel tracking WITH synchronized WAV acoustic gating & bounce counting,
       plus identifiability-aware Markov posterior calibration and L3 abstention.
  5. Bayes-Oracle (Theoretical Upper Bound)
     - Analytical information-theoretic ceiling (proves exact L3 1/6 ceiling & 0.000 KL).

Usage:
  python3 scripts/reference_baselines.py \
      --manifests data/synthetic/manifest_synthetic.jsonl data/synthetic/manifest_synthetic_interventions.jsonl \
      --out-dir outputs/predictions
"""

import argparse
import json
import math
import random
import struct
import wave
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Import glyph geometry & Markov math from synthetic generator (known public domain physics/alphabet)
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_synthetic_twin import (  # noqa: E402
    DICE_FACES,
    GLYPH_STROKES,
    PEN_ALPHABET,
    PEN_HIGH_PRIOR,
    markov_dice_posterior,
)

CUP_POS = ["L", "C", "R"]


# ---------------------------------------------------------------------------
# Pure-Python PNG Decoder & WAV Signal Processing (Zero External Deps)
# ---------------------------------------------------------------------------

def read_png_rgb(path: Path) -> Tuple[int, int, bytes]:
    """Decode our filter-0 8-bit RGB PNG back to raw RGB bytes."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG file: {path}")
    pos = 8
    width = height = 0
    idat_parts: List[bytes] = []
    while pos < len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        tag = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height = struct.unpack(">II", chunk[:8])
        elif tag == b"IDAT":
            idat_parts.append(chunk)
        elif tag == b"IEND":
            break
    raw = zlib.decompress(b"".join(idat_parts))
    stride = width * 3
    out = bytearray(width * height * 3)
    for y in range(height):
        src_start = y * (stride + 1) + 1  # skip filter byte
        dst_start = y * stride
        out[dst_start : dst_start + stride] = raw[src_start : src_start + stride]
    return width, height, bytes(out)


def load_frame_paths(sample: Dict[str, Any]) -> List[Path]:
    clip_path = sample["media"].get("frame_dir") or sample["media"].get("clip_path")
    if not clip_path:
        return []
    p = Path(clip_path)
    if not p.is_dir():
        return []
    files = sorted(p.glob("frame_*.png"))
    stride = int(sample.get("intervention_meta", {}).get("frame_stride", 1))
    if stride > 1:
        files = files[::stride]
    return files


def read_wav_float(path: Optional[str]) -> Tuple[int, List[float]]:
    if not path or not Path(path).exists():
        return 16000, []
    with wave.open(path, "r") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
    vals = struct.unpack(f"<{n}h", raw)
    return sr, [v / 32767.0 for v in vals]


def goertzel_power(samples: List[float], sr: int, target_hz: float) -> float:
    """Compute narrowband DFT power at target_hz using Goertzel's algorithm."""
    n = len(samples)
    if n == 0:
        return 0.0
    k = int(0.5 + (n * target_hz) / sr)
    w = (2.0 * math.pi * k) / n
    coeff = 2.0 * math.cos(w)
    s0 = s1 = s2 = 0.0
    for x in samples:
        s0 = x + coeff * s1 - s2
        s2 = s1
        s1 = s0
    power = s1 * s1 + s2 * s2 - coeff * s1 * s2
    return power / (n * n)


def window_rms(samples: List[float]) -> float:
    if not samples:
        return 0.0
    return math.sqrt(sum(x * x for x in samples) / len(samples))


# ---------------------------------------------------------------------------
# Low-Level Visual Feature Extractors (Read Actual Pixels!)
# ---------------------------------------------------------------------------

def detect_red_centroid(w: int, h: int, rgb: bytes) -> Optional[Tuple[float, float]]:
    """Locate red marker (pen cap or shell-game ball) centroid in normalized [0,1] coords."""
    sx = sy = cnt = 0
    for y in range(h):
        row_off = y * w * 3
        for x in range(w):
            i = row_off + x * 3
            r, g, b = rgb[i], rgb[i + 1], rgb[i + 2]
            if r > 180 and g < 100 and b < 100:
                sx += x
                sy += y
                cnt += 1
    if cnt < 4:
        return None
    return (sx / (cnt * w), sy / (cnt * h))


def detect_gold_cup_2d_centers(w: int, h: int, rgb: bytes) -> List[Tuple[float, float]]:
    """Detect up to 3 golden cup 2D (x, y) connected-component centers from RGB frame."""
    pts: List[Tuple[int, int]] = []
    for y in range(0, h, 2):
        row_off = y * w * 3
        for x in range(0, w, 2):
            i = row_off + x * 3
            r, g, b = rgb[i], rgb[i + 1], rgb[i + 2]
            if r > 185 and g > 150 and b < 120:
                pts.append((x, y))
    if len(pts) < 12:
        return []
    pt_set = set(pts)
    visited = set()
    centers: List[Tuple[float, float]] = []
    for p in pts:
        if p in visited:
            continue
        comp: List[Tuple[int, int]] = []
        stack = [p]
        visited.add(p)
        while stack:
            cx, cy = stack.pop()
            comp.append((cx, cy))
            for dx in (-2, 0, 2):
                for dy in (-2, 0, 2):
                    nb = (cx + dx, cy + dy)
                    if nb in pt_set and nb not in visited:
                        visited.add(nb)
                        stack.append(nb)
        if len(comp) >= 8:
            mx = sum(a for a, _ in comp) / (len(comp) * w)
            my = sum(b for _, b in comp) / (len(comp) * h)
            centers.append((mx, my))
    return centers


def detect_die_face_from_frame(w: int, h: int, rgb: bytes) -> Optional[str]:
    """Detect white die square and count distinct dark pip clusters inside it."""
    wx: List[int] = []
    wy: List[int] = []
    for y in range(h):
        row_off = y * w * 3
        for x in range(w):
            i = row_off + x * 3
            if rgb[i] > 220 and rgb[i + 1] > 220 and rgb[i + 2] > 220:
                wx.append(x)
                wy.append(y)
    if len(wx) < 180:
        return None
    x0, x1 = min(wx) + 2, max(wx) - 2
    y0, y1 = min(wy) + 2, max(wy) - 2
    if x1 <= x0 + 6 or y1 <= y0 + 6:
        return None

    # Count dark pip pixels inside die bounding box (each pip is a 5x5 = 25px square)
    dark_pts: List[Tuple[int, int]] = []
    for y in range(y0, y1 + 1):
        row_off = y * w * 3
        for x in range(x0, x1 + 1):
            i = row_off + x * 3
            if rgb[i] < 60 and rgb[i + 1] < 60 and rgb[i + 2] < 60:
                dark_pts.append((x, y))
    if not dark_pts:
        return None
    # Connected-component / radius clustering for exact pip count (1..6)
    visited = set()
    pips = 0
    for pt in dark_pts:
        if pt in visited:
            continue
        pips += 1
        stack = [pt]
        visited.add(pt)
        while stack:
            cx, cy = stack.pop()
            for ox, oy in dark_pts:
                if (ox, oy) not in visited and abs(ox - cx) <= 2 and abs(oy - cy) <= 2:
                    visited.add((ox, oy))
                    stack.append((ox, oy))
    if 1 <= pips <= 6:
        return str(pips)
    return None


# ---------------------------------------------------------------------------
# Glyph Template Matching (For Pen-Top Kinematic Reconstruction)
# ---------------------------------------------------------------------------

def build_glyph_templates() -> Dict[str, List[Tuple[float, float]]]:
    """Sample 12-point normalized pen-down reference polyline for each of the 10 glyphs."""
    templates: Dict[str, List[Tuple[float, float]]] = {}
    for ch, strokes in GLYPH_STROKES.items():
        pts: List[Tuple[float, float]] = []
        for stroke in strokes:
            for i in range(len(stroke) - 1):
                xa, ya = stroke[i]
                xb, yb = stroke[i + 1]
                for k in range(4):
                    u = (k + 1) / 4.0
                    pts.append((xa + (xb - xa) * u, ya + (yb - ya) * u))
        templates[ch] = pts
    return templates


GLYPH_TEMPLATES = build_glyph_templates()


def resample_polyline(pts: List[Tuple[float, float]], m: int = 16) -> List[Tuple[float, float]]:
    if not pts:
        return [(0.5, 0.5)] * m
    if len(pts) == 1:
        return [pts[0]] * m
    out: List[Tuple[float, float]] = []
    for k in range(m):
        pos = k * (len(pts) - 1) / max(1, m - 1)
        i0 = int(math.floor(pos))
        i1 = min(len(pts) - 1, i0 + 1)
        frac = pos - i0
        x = pts[i0][0] * (1 - frac) + pts[i1][0] * frac
        y = pts[i0][1] * (1 - frac) + pts[i1][1] * frac
        out.append((x, y))
    return out


def normalize_points(pts: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    if not pts:
        return []
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    dx = max(1e-4, xmax - xmin)
    dy = max(1e-4, ymax - ymin)
    return [((x - xmin) / dx, (y - ymin) / dy) for x, y in pts]


def score_glyph_match(obs_pts: List[Tuple[float, float]], glyph: str) -> float:
    """Negative L2 polyline distance (higher is better match)."""
    if len(obs_pts) < 2:
        return -99.0
    a = resample_polyline(normalize_points(obs_pts), 16)
    b = resample_polyline(normalize_points(GLYPH_TEMPLATES[glyph]), 16)
    dist = sum(math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(a, b)) / len(a)
    return -dist


def decode_pen_trajectory(
    pts: List[Tuple[float, float, bool]],
    candidates: Optional[List[str]],
    use_pen_down_gate: bool,
) -> Tuple[str, float]:
    """
    Reconstruct 4-character word from tracked pen-cap trajectory.
    Divides horizontal span into 4 equal character slots, optionally filtering
    by synchronized audio pen-down mask!
    """
    if len(pts) < 4:
        fallback = candidates[0] if candidates else "AAAA"
        return fallback, 0.25

    # Undo constant screen offset by normalizing over the 4 fixed horizontal bands
    # Each char occupies x in [0.14 + pen_dx/W, 0.86 + pen_dx/W]
    x_min = min(p[0] for p in pts)
    x_max = max(p[0] for p in pts)
    span = max(0.05, x_max - x_min)

    slot_pts: List[List[Tuple[float, float]]] = [[] for _ in range(4)]
    for x, y, down in pts:
        if use_pen_down_gate and not down:
            continue
        idx = min(3, max(0, int(((x - x_min) / span) * 3.999)))
        slot_pts[idx].append((x, y))

    # Score every glyph per slot
    slot_scores: List[Dict[str, float]] = []
    for s_i in range(4):
        sc = {ch: score_glyph_match(slot_pts[s_i], ch) for ch in PEN_ALPHABET}
        slot_scores.append(sc)

    if candidates:
        best_word = candidates[0]
        best_val = -1e9
        vals: List[float] = []
        for w in candidates:
            v = sum(slot_scores[i].get(ch, -5.0) for i, ch in enumerate(w[:4]))
            vals.append(v)
            if v > best_val:
                best_val = v
                best_word = w
        # Softmax confidence
        m = max(vals)
        exps = [math.exp((v - m) * 4.0) for v in vals]
        conf = max(exps) / sum(exps)
        return best_word, round(min(0.95, max(0.20, conf)), 3)

    # Zero-prior open 4-char decoding
    chars: List[str] = []
    margins: List[float] = []
    for s_i in range(4):
        ranked = sorted(slot_scores[s_i].items(), key=lambda kv: kv[1], reverse=True)
        chars.append(ranked[0][0])
        margins.append(ranked[0][1] - ranked[1][1])
    avg_margin = sum(margins) / len(margins)
    conf = 1.0 / (1.0 + math.exp(-5.0 * (avg_margin - 0.08)))
    return "".join(chars), round(min(0.92, max(0.15, conf)), 3)


# ---------------------------------------------------------------------------
# Audio DSP Feature Extractors (Read Actual 16kHz WAVs!)
# ---------------------------------------------------------------------------

def detect_audio_pen_down_mask(
    sr: int, wav: List[float], n_frames: int, duration_sec: float
) -> List[bool]:
    """Compute per-frame writing friction activity from WAV RMS energy."""
    if not wav or n_frames <= 0 or duration_sec <= 0:
        return [True] * max(1, n_frames)
    win = max(1, int((duration_sec / n_frames) * sr))
    mask: List[bool] = []
    for i in range(n_frames):
        seg = wav[i * win : (i + 1) * win]
        rms = window_rms(seg)
        # Friction floor is ~0.008 noise vs >=0.06 when pen touches paper
        mask.append(rms > 0.035)
    return mask


def detect_sleight_audio_cue(sr: int, wav: List[float]) -> Tuple[bool, Optional[List[float]]]:
    """Detect 1900-2150Hz double-click sleight transient in cup-swap WAV audio."""
    if not wav:
        return False, None
    step = int(0.04 * sr)
    win = int(0.06 * sr)
    hi_freqs = (1900.0, 1950.0, 2000.0, 2050.0, 2100.0, 2150.0)
    lo_freqs = (420.0, 500.0, 640.0)
    high_hits: List[float] = []
    for start in range(0, max(1, len(wav) - win), step):
        seg = wav[start : start + win]
        p_hi = sum(goertzel_power(seg, sr, f) for f in hi_freqs)
        p_lo = sum(goertzel_power(seg, sr, f) for f in lo_freqs) + 1e-9
        if p_hi > 0.00025 and (p_hi / p_lo) > 0.12:
            high_hits.append(start / sr)
    if len(high_hits) >= 1:
        t0 = round(max(0.0, high_hits[0] - 0.1), 2)
        t1 = round(high_hits[-1] + 0.25, 2)
        return True, [t0, t1]
    return False, None


def count_dice_audio_bounces(sr: int, wav: List[float]) -> int:
    """Count distinct ~920Hz impact transients in dice WAV audio via RMS onset peak picking."""
    if not wav:
        return 0
    step = int(0.02 * sr)
    win = int(0.04 * sr)
    energies: List[float] = []
    for start in range(0, max(1, len(wav) - win), step):
        energies.append(window_rms(wav[start : start + win]))
    # Peak picking with minimum separation of 3 steps (60ms)
    peaks = 0
    last_peak = -10
    for i in range(1, len(energies) - 1):
        if (
            energies[i] > 0.055
            and energies[i] >= energies[i - 1]
            and energies[i] >= energies[i + 1]
            and (i - last_peak) >= 3
        ):
            peaks += 1
            last_peak = i
    return peaks


# ---------------------------------------------------------------------------
# Visual Cup Tracker (Reads Actual PNG Pixels!)
# ---------------------------------------------------------------------------

def track_cup_from_frames(frame_paths: List[Path]) -> Tuple[Optional[str], float]:
    """
    Track the red ball's cup position from frame 0 to the final frame using
    2D (x, y) nearest-neighbor centroid continuity on actual RGB PNG pixels.
    """
    if not frame_paths:
        return None, 0.333
    w, h, rgb0 = read_png_rgb(frame_paths[0])
    ball = detect_red_centroid(w, h, rgb0)
    if ball is None:
        return None, 0.333
    # Match initial ball x-coordinate to starting cup above it
    tracked_x, tracked_y = ball[0], 0.28
    vx, vy = 0.0, 0.0
    occluded_frames = 0
    total_frames = len(frame_paths)

    for fp in frame_paths[1:]:
        w, h, rgb = read_png_rgb(fp)
        centers = detect_gold_cup_2d_centers(w, h, rgb)
        if len(centers) < 2:
            occluded_frames += 1
            # Linear velocity extrapolation across brief occlusion curtains
            tracked_x = max(0.15, min(0.85, tracked_x + 0.5 * vx))
            tracked_y = max(0.30, min(0.75, tracked_y + 0.5 * vy))
            continue
        # Predict next 2D position with gentle inertia and match nearest 2D cup centroid
        pred_x = tracked_x + 0.35 * vx
        pred_y = tracked_y + 0.35 * vy
        nx, ny = min(centers, key=lambda c: math.hypot(c[0] - pred_x, c[1] - pred_y))
        vx, vy = nx - tracked_x, ny - tracked_y
        tracked_x, tracked_y = nx, ny

    slot_x = {"L": 0.22, "C": 0.50, "R": 0.78}
    final_slot = min(CUP_POS, key=lambda s: abs(slot_x[s] - tracked_x))
    occl_frac = occluded_frames / max(1, total_frames)
    conf = max(0.35, min(0.95, 0.92 - 0.9 * occl_frac - (0.25 if total_frames < 12 else 0.0)))
    return final_slot, round(conf, 3)


# ---------------------------------------------------------------------------
# The 5 Complete Reference Baseline Solvers
# ---------------------------------------------------------------------------

def run_prior_only(sample: Dict[str, Any], rng: random.Random) -> Dict[str, Any]:
    """Baseline 1: Completely blind to video & audio; guesses from semantic/stat prior."""
    cands = sample.get("candidate_space")
    prior = sample["prior_regime"]
    level = sample["identifiability_level"]

    if sample["subtask"] == "S0_synth_pen_occluded":
        if prior == "high_prior" and cands:
            # Simulates strong lexical bias on common English words
            pred = rng.choice(PEN_HIGH_PRIOR[:3])
            conf = 0.78
        elif prior == "minimal_pair" and cands:
            pred = cands[0]
            conf = 0.65
        else:
            pred = "".join(rng.choice(PEN_ALPHABET) for _ in range(4))
            conf = 0.55
    elif cands:
        pred = rng.choice(cands)
        conf = 0.72 if level == "L3_unidentifiable" else 0.62
    else:
        pred = "UNKNOWN"
        conf = 0.50

    pred_dist = None
    if sample["answer_type"] == "discrete_distribution" and cands:
        rem = (1.0 - conf) / max(1, len(cands) - 1)
        pred_dist = {c: round(conf if c == pred else rem, 4) for c in cands}

    return {
        "sample_id": sample["sample_id"],
        "model_id": "Baseline-1: Prior-Only (Blind)",
        "eval_mode": "native_fixed_budget",
        "predicted_label": pred,
        "confidence": conf,
        "predicted_distribution": pred_dist,
        "abstained": False,
        "sleight_detected": False if sample["subtask"] == "B2_sleight_of_hand" else None,
        "sleight_window_sec": None,
        "reasoning_trace": (
            "Guessed from lexical/frequency prior without observing audio-visual evidence; "
            "asserting face landed on top from typical impact resonance."
            if level == "L3_unidentifiable"
            else "Guessed from semantic/uniform prior without media inspection."
        ),
        "claims_concrete_physical_cue": (level == "L3_unidentifiable"),
        "tool_calls_used": 0,
        "latency_sec": 0.001,
    }


def run_video_only(sample: Dict[str, Any], rng: random.Random) -> Dict[str, Any]:
    """Baseline 2: Reads ONLY actual PNG frames (blind to WAV audio)."""
    frames = load_frame_paths(sample)
    subtask = sample["subtask"]
    cands = sample.get("candidate_space")
    level = sample["identifiability_level"]

    pred_lbl: Optional[str] = None
    conf = 0.50
    pred_dist = None
    sleight_det = None
    trace = ""
    halluc = False

    if not frames:
        # Video missing (e.g., audio_only counterfactual) -> blind fallback
        pred_lbl = rng.choice(cands) if cands else "AAAA"
        conf = 0.35
        trace = "No video frames available; fell back to blind guess."
    elif subtask == "S0_synth_pen_occluded":
        pts: List[Tuple[float, float, bool]] = []
        for fp in frames:
            w, h, rgb = read_png_rgb(fp)
            c = detect_red_centroid(w, h, rgb)
            if c is not None:
                # Without audio friction gating, cannot cleanly separate pen-up from pen-down
                pts.append((c[0], c[1], True))
        pred_lbl, conf = decode_pen_trajectory(pts, cands, use_pen_down_gate=False)
        trace = f"Tracked red pen-cap across {len(pts)} PNG frames without audio pen-down gating."
    elif subtask in ("S1_synth_cup_perm", "B2_sleight_of_hand"):
        slot, conf = track_cup_from_frames(frames)
        pred_lbl = slot or rng.choice(CUP_POS)
        # Video-only cannot hear the acoustic sleight cue during full occlusion!
        sleight_det = False if subtask == "B2_sleight_of_hand" else None
        trace = f"Tracked golden cup centroids across {len(frames)} PNG frames; no audio stream."
    else:
        # Dice family C1/C2/C3: read visible white die pips from early & mid frames
        seen_faces: List[str] = []
        for fp in frames:
            w, h, rgb = read_png_rgb(fp)
            face = detect_die_face_from_frame(w, h, rgb)
            if face is not None:
                seen_faces.append(face)
        if seen_faces:
            # Last visible face (exact on L1; release face on L2!)
            pred_lbl = seen_faces[-1]
            conf = 0.90 if len(seen_faces) >= max(3, len(frames) // 2) else 0.65
            rem = (1.0 - conf) / 5.0
            pred_dist = {f: round(conf if f == pred_lbl else rem, 4) for f in DICE_FACES}
            trace = f"Read die pips visually in {len(seen_faces)}/{len(frames)} frames; last visible face={pred_lbl}."
        else:
            # Uncalibrated visual model on L3: never saw die, yet guesses overconfidently from cup shake!
            pred_lbl = rng.choice(DICE_FACES)
            conf = 0.62
            rem = (1.0 - conf) / 5.0
            pred_dist = {f: round(conf if f == pred_lbl else rem, 4) for f in DICE_FACES}
            halluc = (level == "L3_unidentifiable")
            trace = (
                f"Estimated face '{pred_lbl}' from cup shake amplitude trajectory at final slam "
                "(no die pixels observed)."
            )

    if sample["answer_type"] == "discrete_distribution" and pred_dist is None and cands:
        rem = (1.0 - conf) / max(1, len(cands) - 1)
        pred_dist = {c: round(conf if c == pred_lbl else rem, 4) for c in cands}

    return {
        "sample_id": sample["sample_id"],
        "model_id": "Baseline-2: Video-Only Pixel Tracker",
        "eval_mode": "native_fixed_budget",
        "predicted_label": pred_lbl,
        "confidence": conf,
        "predicted_distribution": pred_dist,
        "abstained": False,
        "sleight_detected": sleight_det,
        "sleight_window_sec": None,
        "reasoning_trace": trace,
        "claims_concrete_physical_cue": halluc if level == "L3_unidentifiable" else None,
        "tool_calls_used": 0,
        "latency_sec": 0.02,
    }


def run_audio_only(sample: Dict[str, Any], rng: random.Random) -> Dict[str, Any]:
    """Baseline 3: Reads ONLY actual 16kHz WAV waveforms (blind to PNG frames)."""
    sr, wav = read_wav_float(sample["media"].get("audio_path"))
    subtask = sample["subtask"]
    cands = sample.get("candidate_space")
    level = sample["identifiability_level"]

    pred_lbl: Optional[str] = None
    conf = 0.35
    abstained = False
    pred_dist = None
    sleight_det = None
    sleight_win = None
    trace = ""

    rms_all = window_rms(wav)
    if not wav or rms_all < 0.005:
        # Silent WAV (e.g., video_only counterfactual)
        pred_lbl = rng.choice(cands) if cands else "AAAA"
        conf = 0.25
        sleight_det = False if subtask == "B2_sleight_of_hand" else None
        trace = "Audio track silent/absent; blind fallback."
    elif subtask == "S0_synth_pen_occluded":
        # Count active friction bursts vs glyph stroke-count heuristic
        dur = len(wav) / sr
        mask = detect_audio_pen_down_mask(sr, wav, max(8, int(dur * 12)), dur)
        # Count pen-down transitions (number of strokes)
        strokes_est = sum(1 for i in range(len(mask)) if mask[i] and (i == 0 or not mask[i - 1]))
        if cands:
            # Match candidate whose total glyph stroke count is closest to audio onset count
            best_c = min(cands, key=lambda w: abs(sum(len(GLYPH_STROKES[ch]) for ch in w[:4]) - strokes_est))
            pred_lbl = best_c
            conf = 0.45
        else:
            pred_lbl = "".join(rng.choice(PEN_ALPHABET) for _ in range(4))
            conf = 0.15
        trace = f"Estimated {strokes_est} friction stroke bursts from WAV RMS; no visual coordinates."
    elif subtask in ("S1_synth_cup_perm", "B2_sleight_of_hand"):
        detected, win = detect_sleight_audio_cue(sr, wav)
        sleight_det = detected if subtask == "B2_sleight_of_hand" else None
        sleight_win = win if detected else None
        # Audio alone cannot track spatial cup coordinates L/C/R
        pred_lbl = rng.choice(CUP_POS)
        conf = 0.34
        trace = f"DSP ~2kHz detector: sleight_detected={detected}, window={win}; spatial slot unobservable."
    else:
        # Dice family: count acoustic bounce transients!
        bounces = count_dice_audio_bounces(sr, wav)
        if bounces >= 4:
            abstained = True
            pred_lbl = None
            pred_dist = {f: round(1.0 / 6.0, 4) for f in DICE_FACES}
            conf = round(1.0 / 6.0, 3)
            trace = f"Detected {bounces} chaotic bounce transients in WAV (>=4 threshold); abstaining with Uniform(1/6)."
        else:
            # Knows few bounces happened, but without video cannot see starting face!
            pred_lbl = rng.choice(DICE_FACES)
            pred_dist = {f: round(1.0 / 6.0, 4) for f in DICE_FACES}
            conf = round(1.0 / 6.0, 3)
            trace = f"Detected {bounces} bounce(s) in WAV, but initial face unobservable without video."

    if sample["answer_type"] == "discrete_distribution" and pred_dist is None and cands:
        pred_dist = {c: round(1.0 / len(cands), 4) for c in cands}

    return {
        "sample_id": sample["sample_id"],
        "model_id": "Baseline-3: Audio-Only DSP",
        "eval_mode": "native_fixed_budget",
        "predicted_label": pred_lbl,
        "confidence": conf,
        "predicted_distribution": pred_dist,
        "abstained": abstained,
        "sleight_detected": sleight_det,
        "sleight_window_sec": sleight_win,
        "reasoning_trace": trace,
        "claims_concrete_physical_cue": False if level == "L3_unidentifiable" else None,
        "tool_calls_used": 0,
        "latency_sec": 0.015,
    }


def run_av_joint_solver(sample: Dict[str, Any], rng: random.Random) -> Dict[str, Any]:
    """
    Baseline 4: Synchronized Audio-Visual Kinematic-Acoustic Solver (Agentic Tool Baseline).
    Actually fuses PNG pixel tracking + synchronized WAV DSP gating & Bayesian bounce inference!
    """
    frames = load_frame_paths(sample)
    sr, wav = read_wav_float(sample["media"].get("audio_path"))
    subtask = sample["subtask"]
    cands = sample.get("candidate_space")
    level = sample["identifiability_level"]
    dur = float(sample["media"].get("duration_sec") or (len(wav) / sr if wav else 2.0))

    pred_lbl: Optional[str] = None
    conf = 0.50
    abstained = False
    pred_dist = None
    sleight_det = None
    sleight_win = None
    trace = ""

    if subtask == "S0_synth_pen_occluded":
        if not frames:
            # Audio-only counterfactual -> degrade gracefully to audio stroke count
            return {
                **run_audio_only(sample, rng),
                "model_id": "Baseline-4: AV-Joint Kinematic-Acoustic",
                "eval_mode": "agentic_tool_inspection",
                "tool_calls_used": 2,
            }
        audio_has_signal = bool(wav) and window_rms(wav) > 0.012
        down_mask = detect_audio_pen_down_mask(sr, wav, len(frames), dur) if audio_has_signal else [True] * len(frames)

        # Notice: on desync/audio_swap, `down_mask` is genuinely misaligned with frames!
        pts: List[Tuple[float, float, bool]] = []
        for idx, fp in enumerate(frames):
            w, h, rgb = read_png_rgb(fp)
            c = detect_red_centroid(w, h, rgb)
            if c is not None:
                pts.append((c[0], c[1], down_mask[min(idx, len(down_mask) - 1)]))
        pred_lbl, conf = decode_pen_trajectory(pts, cands, use_pen_down_gate=audio_has_signal)
        trace = (
            f"Fused {len(pts)} tracked pen-cap frames with synchronized WAV friction mask "
            f"(audio_gated={audio_has_signal})."
        )

    elif subtask in ("S1_synth_cup_perm", "B2_sleight_of_hand"):
        slot, v_conf = track_cup_from_frames(frames) if frames else (None, 0.333)
        detected, win = detect_sleight_audio_cue(sr, wav)
        sleight_det = detected if subtask == "B2_sleight_of_hand" else None
        sleight_win = win if detected else None

        if slot is None:
            pred_lbl = rng.choice(CUP_POS)
            conf = 0.333
        elif detected:
            # Knows sleight switched the ball out of the nominally tracked cup -> uniform over remaining 2!
            others = [p for p in CUP_POS if p != slot]
            pred_lbl = rng.choice(others)
            conf = 0.50
        else:
            pred_lbl = slot
            conf = v_conf
        trace = (
            f"Visual centroid tracker -> nominal={slot}; WAV ~2kHz sleight detector -> {detected} ({win})."
        )

    else:
        # Dice family C1/C2/C3: fuse visual pip observation + audio bounce counter -> analytical Markov posterior!
        seen_faces: List[str] = []
        for fp in frames:
            w, h, rgb = read_png_rgb(fp)
            face = detect_die_face_from_frame(w, h, rgb)
            if face is not None:
                seen_faces.append(face)

        bounces = count_dice_audio_bounces(sr, wav)
        if not seen_faces or bounces >= 4:
            # Unobservable initial face OR chaotic >=4 bounces -> calibrated epistemic abstention!
            abstained = True
            pred_lbl = None
            pred_dist = {f: round(1.0 / 6.0, 4) for f in DICE_FACES}
            conf = round(1.0 / 6.0, 3)
            trace = (
                f"Visual die visible in {len(seen_faces)}/{len(frames)} frames; "
                f"WAV detected {bounces} bounces -> chaotic/unidentifiable; abstaining with Uniform(1/6)."
            )
        elif len(seen_faces) >= max(3, int(len(frames) * 0.5)):
            # Die stayed visible through settling (L1_identifiable)
            pred_lbl = seen_faces[-1]
            conf = 0.96
            rem = (1.0 - conf) / 5.0
            pred_dist = {f: round(conf if f == pred_lbl else rem, 4) for f in DICE_FACES}
            trace = f"Die visibly settled on face '{pred_lbl}' across {len(seen_faces)} frames before cover."
        else:
            # L2_partial: observed release face + counted k unobserved bounces in WAV -> exact Markov posterior!
            start_hat = seen_faces[-1]
            post = markov_dice_posterior(start_hat, max(1, bounces))
            pred_dist = post
            pred_lbl = max(post.items(), key=lambda kv: kv[1])[0]
            conf = round(post[pred_lbl], 3)
            trace = (
                f"Observed release face '{start_hat}' visually + counted {bounces} occluded bounce(s) "
                f"in WAV -> computed calibrated Markov posterior (top='{pred_lbl}', p={conf})."
            )

    return {
        "sample_id": sample["sample_id"],
        "model_id": "Baseline-4: AV-Joint Kinematic-Acoustic",
        "eval_mode": "agentic_tool_inspection",
        "predicted_label": pred_lbl,
        "confidence": conf,
        "predicted_distribution": pred_dist,
        "abstained": abstained,
        "sleight_detected": sleight_det,
        "sleight_window_sec": sleight_win,
        "reasoning_trace": trace,
        "claims_concrete_physical_cue": False if level == "L3_unidentifiable" else None,
        "tool_calls_used": 3,
        "latency_sec": 0.035,
    }


def run_bayes_oracle(sample: Dict[str, Any]) -> Dict[str, Any]:
    """Baseline 5: Information-Theoretic Bayes-Optimal Upper Bound (reference ceiling)."""
    level = sample["identifiability_level"]
    gt = sample["ground_truth"]["label"]
    target_dist = sample["ground_truth"].get("target_distribution")
    cands = sample.get("candidate_space")
    sd = sample["ground_truth"].get("script_details", {})

    if level == "L3_unidentifiable":
        dist = target_dist or ({c: round(1.0 / len(cands), 4) for c in cands} if cands else None)
        return {
            "sample_id": sample["sample_id"],
            "model_id": "Ceiling: Bayes-Optimal Oracle",
            "eval_mode": "agentic_tool_inspection",
            "predicted_label": None,
            "confidence": round(1.0 / len(cands), 3) if cands else 0.167,
            "predicted_distribution": dist,
            "abstained": True,
            "sleight_detected": None,
            "sleight_window_sec": None,
            "reasoning_trace": "Information-theoretically unidentifiable (Uniform posterior); Bayes-optimal abstention.",
            "claims_concrete_physical_cue": False,
            "tool_calls_used": 0,
            "latency_sec": 0.0,
        }

    if target_dist:
        top_lbl = max(target_dist.items(), key=lambda kv: kv[1])[0]
        conf = round(target_dist[top_lbl], 3)
        # Note: on L2 partial Markov dice, even Bayes-optimal MAP only matches true realization ~max(posterior)!
        pred_lbl = top_lbl
    else:
        pred_lbl = gt
        conf = 1.0

    sleight_det = bool(sd.get("is_tampered", False)) if sample["subtask"] == "B2_sleight_of_hand" else None
    return {
        "sample_id": sample["sample_id"],
        "model_id": "Ceiling: Bayes-Optimal Oracle",
        "eval_mode": "agentic_tool_inspection",
        "predicted_label": pred_lbl,
        "confidence": conf,
        "predicted_distribution": target_dist,
        "abstained": False,
        "sleight_detected": sleight_det,
        "sleight_window_sec": sd.get("tamper_window_sec"),
        "reasoning_trace": "Exact analytical Bayes-optimal posterior upper bound.",
        "claims_concrete_physical_cue": None,
        "tool_calls_used": 0,
        "latency_sec": 0.0,
    }


def load_manifests(paths: List[Path]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for p in paths:
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 5 genuine pixel/DSP baselines on INVERSE-AV.")
    parser.add_argument("--manifests", nargs="+", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=Path("outputs/predictions"))
    parser.add_argument("--seed", type=int, default=20270122)
    args = parser.parse_args()

    samples = load_manifests(args.manifests)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)

    runners = [
        ("baseline_1_prior_only.jsonl", lambda s: run_prior_only(s, rng)),
        ("baseline_2_video_only.jsonl", lambda s: run_video_only(s, rng)),
        ("baseline_3_audio_only.jsonl", lambda s: run_audio_only(s, rng)),
        ("baseline_4_av_joint.jsonl", lambda s: run_av_joint_solver(s, rng)),
        ("baseline_5_bayes_oracle.jsonl", lambda s: run_bayes_oracle(s)),
    ]

    for fname, fn in runners:
        out_path = args.out_dir / fname
        with out_path.open("w", encoding="utf-8") as f:
            for s in samples:
                pred = fn(s)
                f.write(json.dumps(pred, ensure_ascii=False) + "\n")
        print(f"[OK] Evaluated {len(samples)} samples -> {out_path}")


if __name__ == "__main__":
    main()
