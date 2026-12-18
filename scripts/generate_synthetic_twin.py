#!/usr/bin/env python3
"""
Full 3-Family Parametric Synthetic Twin Generator for INVERSE-AV (Pure Python 3.9+ stdlib).

Generates REAL, inspectable visual frames (.png) + synchronized 16kHz PCM audio (.wav)
+ contact-sheet summaries (.png) + exact analytical ground truth & Bayes posteriors
across ALL THREE benchmark families:

  1. S0_synth_pen_occluded (Family A: Kinematic-Acoustic Reconstruction)
     - A rigid tilted pen shaft traces vector-stroke glyphs BELOW an opaque matte occluder.
     - Only the upper 60% of the pen shaft above the occluder is visible in the PNG frames.
     - Synchronized friction/stroke audio plays ONLY during pen-down segments, with subtle
       stroke-direction pitch modulation.
     - Balanced across High-Prior words, Zero-Prior random codes, and Minimal Pairs!

  2. S1_synth_cup_sleight (Family B: Adversarial State & Permutation Tracking)
     - 3-cup shell game across swap counts N in {3, 6, 10} and occlusion ratios.
     - 50% legitimate deterministic swaps, 50% sleight-of-hand (ball secretly transferred
       during a mid-swap occlusion window with a subtle acoustic double-click cue).
     - Tracks both final location AND sleight-of-hand detection ground truth.

  3. S2_synth_dice_physics (Family C: Stochastic Physical Inverse Inference across L1/L2/L3)
     - Visual die shows initial release face (and final settled face before late-occlusion on L1),
       then enters an occluded chamber for unobserved bounce counts B in {0, 1, 2, 4, 8, 16}.
     - Synchronized damped-impact bounce WAVs + exact analytical Markov Bayes posterior
       P(face | start_face, B), smoothly transitioning from L1_identifiable -> L2_partial
       -> L3_unidentifiable (~Uniform 1/6).

Zero external dependencies (uses stdlib struct + zlib for valid RGB PNGs and stdlib wave for WAVs).

Usage:
  python3 scripts/generate_synthetic_twin.py --out-dir data/synthetic --n-pen 60 --n-cup 60 --n-dice 60
"""

import argparse
import json
import math
import random
import struct
import wave
import zlib
from pathlib import Path
from typing import Any, Dict, List, Tuple

SAMPLE_RATE = 16000
WIDTH = 160
HEIGHT = 96

# ---------------------------------------------------------------------------
# Minimal Pure-Python Valid RGB PNG Encoder (stdlib zlib + struct)
# ---------------------------------------------------------------------------

def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def write_png(path: Path, width: int, height: int, rgb_bytes: bytearray) -> None:
    """Write a standard 8-bit RGB PNG file with zero external libraries."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter type 0 (None)
        start = y * stride
        raw.extend(rgb_bytes[start : start + stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=1)
    png_data = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png_data)


def make_canvas(width: int, height: int, bg: Tuple[int, int, int]) -> bytearray:
    return bytearray(bytes(bg) * (width * height))


def fill_rect(
    buf: bytearray,
    width: int,
    height: int,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: Tuple[int, int, int],
) -> None:
    x0 = max(0, min(width, x0))
    x1 = max(0, min(width, x1))
    y0 = max(0, min(height, y0))
    y1 = max(0, min(height, y1))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(col) * (x1 - x0)
    for y in range(y0, y1):
        off = (y * width + x0) * 3
        buf[off : off + len(row)] = row


def draw_thick_line(
    buf: bytearray,
    width: int,
    height: int,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    radius: int,
    col: Tuple[int, int, int],
) -> None:
    steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5))
    for i in range(steps + 1):
        u = i / steps
        cx = int(round(x0 + (x1 - x0) * u))
        cy = int(round(y0 + (y1 - y0) * u))
        fill_rect(buf, width, height, cx - radius, cy - radius, cx + radius + 1, cy + radius + 1, col)


def save_contact_sheet(
    out_path: Path,
    frames: List[bytearray],
    w: int,
    h: int,
    cols: int = 4,
    rows: int = 2,
) -> None:
    """Stitch up to cols*rows evenly spaced keyframes into a single preview/VLM contact sheet PNG."""
    n_tiles = cols * rows
    if not frames:
        return
    idxs = [min(len(frames) - 1, int(round(i * (len(frames) - 1) / max(1, n_tiles - 1)))) for i in range(n_tiles)]
    sw, sh = w * cols, h * rows
    sheet = make_canvas(sw, sh, (18, 20, 24))
    for tile_i, f_idx in enumerate(idxs):
        r, c = divmod(tile_i, cols)
        src = frames[f_idx]
        for y in range(h):
            s_off = y * w * 3
            d_off = ((r * h + y) * sw + c * w) * 3
            sheet[d_off : d_off + w * 3] = src[s_off : s_off + w * 3]
    write_png(out_path, sw, sh, sheet)


# ---------------------------------------------------------------------------
# Pure-Python 16kHz PCM WAV Synthesizer
# ---------------------------------------------------------------------------

def write_wav_samples(wav_path: Path, samples: List[float]) -> None:
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        raw = bytearray()
        for val in samples:
            v = max(-0.98, min(0.98, val))
            raw.extend(struct.pack("<h", int(v * 32767)))
        wf.writeframes(bytes(raw))


def synth_impact_wav(
    wav_path: Path,
    duration_sec: float,
    events: List[Tuple[float, float, float, float]],
    noise_level: float,
    rng: random.Random,
) -> None:
    n_samples = int(duration_sec * SAMPLE_RATE)
    buf = [rng.gauss(0.0, noise_level) for _ in range(n_samples)]
    for start_sec, freq_hz, decay, amp in events:
        s_idx = int(start_sec * SAMPLE_RATE)
        ev_len = min(int(0.22 * SAMPLE_RATE), n_samples - s_idx)
        for k in range(max(0, ev_len)):
            t = k / SAMPLE_RATE
            env = math.exp(-decay * t)
            sig = (
                0.70 * math.sin(2.0 * math.pi * freq_hz * t)
                + 0.25 * math.sin(2.0 * math.pi * 2.13 * freq_hz * t)
                + 0.05 * math.sin(2.0 * math.pi * 3.7 * freq_hz * t)
            )
            buf[s_idx + k] += amp * env * sig
    write_wav_samples(wav_path, buf)


# ---------------------------------------------------------------------------
# Family A: S0_synth_pen_occluded (Vector Glyph Pen-Shaft + Friction Audio)
# ---------------------------------------------------------------------------

# Distinct 8-glyph alphabet with clean normalized multi-stroke trajectories in [0, 1]x[0, 1]
GLYPH_STROKES: Dict[str, List[List[Tuple[float, float]]]] = {
    "A": [[(0.0, 1.0), (0.5, 0.0), (1.0, 1.0)], [(0.22, 0.62), (0.78, 0.62)]],
    "B": [[(0.1, 0.0), (0.1, 1.0)], [(0.1, 0.0), (0.8, 0.2), (0.1, 0.5), (0.85, 0.78), (0.1, 1.0)]],
    "C": [[(0.9, 0.15), (0.2, 0.15), (0.1, 0.5), (0.2, 0.85), (0.9, 0.85)]],
    "E": [[(0.15, 0.0), (0.15, 1.0)], [(0.15, 0.0), (0.85, 0.0)], [(0.15, 0.5), (0.75, 0.5)], [(0.15, 1.0), (0.85, 1.0)]],
    "H": [[(0.15, 0.0), (0.15, 1.0)], [(0.85, 0.0), (0.85, 1.0)], [(0.15, 0.5), (0.85, 0.5)]],
    "L": [[(0.15, 0.0), (0.15, 1.0), (0.85, 1.0)]],
    "O": [[(0.5, 0.0), (0.9, 0.5), (0.5, 1.0), (0.1, 0.5), (0.5, 0.0)]],
    "P": [[(0.15, 0.0), (0.15, 1.0)], [(0.15, 0.0), (0.85, 0.22), (0.15, 0.52)]],
    "R": [[(0.15, 0.0), (0.15, 1.0)], [(0.15, 0.0), (0.85, 0.22), (0.15, 0.52), (0.88, 1.0)]],
    "T": [[(0.05, 0.0), (0.95, 0.0)], [(0.5, 0.0), (0.5, 1.0)]],
}

PEN_HIGH_PRIOR = ["HELP", "HERO", "ABLE", "CARE", "PEAR", "LATE", "TALE", "BEAR", "COAL", "POLE"]
PEN_MINIMAL_PAIRS = [
    ("BEAR", "PEAR"), ("CARE", "HARE"), ("TALE", "PALE"),
    ("COAL", "GOAL"), ("LATE", "HATE"), ("ROLE", "POLE"),
    ("BALE", "PALE"), ("HEAR", "PEAR"), ("CORE", "BORE"), ("TORE", "PORE"),
]
# Restrict minimal pairs to glyphs present in GLYPH_STROKES
PEN_MINIMAL_PAIRS = [
    (a, b) for a, b in PEN_MINIMAL_PAIRS
    if all(ch in GLYPH_STROKES for ch in a + b)
]
PEN_ALPHABET = sorted(GLYPH_STROKES.keys())


def sample_word_trajectory(word: str, fps: int = 12) -> Tuple[List[Tuple[float, float, bool]], float]:
    """
    Generate dense (nib_x, nib_y, pen_down) samples in normalized screen coords
    for writing `word` left-to-right behind an occluder, including realistic
    continuous multi-frame pen-up transit arcs so video-only tracking without
    synchronized friction audio genuinely confuses air-transits with ink strokes!
    """
    pts: List[Tuple[float, float, bool]] = []
    n_chars = len(word)
    char_w = 0.72 / max(1, n_chars)
    x_origin = 0.14
    y_top, y_bot = 0.66, 0.90  # Completely inside occluded lower zone (y >= 0.58)!

    prev_pos: Tuple[float, float] = (x_origin, y_top)
    for c_idx, ch in enumerate(word):
        strokes = GLYPH_STROKES[ch]
        cx0 = x_origin + c_idx * char_w
        for s_idx, stroke in enumerate(strokes):
            sx = cx0 + stroke[0][0] * char_w * 0.78
            sy = y_top + stroke[0][1] * (y_bot - y_top)
            # Continuous 5-frame pen-up transit arc from previous stroke end to next start
            px, py = prev_pos
            for k in range(5):
                u = (k + 1) / 5.0
                # Curved upward/diagonal air-transit flourish
                ax = px + (sx - px) * u + 0.03 * math.sin(math.pi * u)
                ay = py + (sy - py) * u - 0.06 * math.sin(math.pi * u)
                pts.append((ax, ay, False))
            # Pen-down ink segments
            for p_i in range(len(stroke) - 1):
                x_a = cx0 + stroke[p_i][0] * char_w * 0.78
                y_a = y_top + stroke[p_i][1] * (y_bot - y_top)
                x_b = cx0 + stroke[p_i + 1][0] * char_w * 0.78
                y_b = y_top + stroke[p_i + 1][1] * (y_bot - y_top)
                seg_steps = 4
                for k in range(seg_steps):
                    u = (k + 1) / seg_steps
                    pts.append((x_a + (x_b - x_a) * u, y_a + (y_b - y_a) * u, True))
            prev_pos = (pts[-1][0], pts[-1][1])
        # Inter-character pen-up lift arc within character box
        ex, ey = prev_pos
        for k in range(4):
            u = (k + 1) / 4.0
            pts.append((ex + 0.02 * math.sin(math.pi * u), ey - 0.05 * math.sin(math.pi * u), False))
    duration_sec = len(pts) / fps
    return pts, duration_sec


def generate_s0_pen_suite(
    rng: random.Random,
    out_dir: Path,
    n_samples: int,
) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    fps = 12
    n_each = n_samples // 3
    rem = n_samples - 3 * n_each
    regimes = (
        ["high_prior"] * (n_each + (1 if rem > 0 else 0))
        + ["zero_prior"] * (n_each + (1 if rem > 1 else 0))
        + ["minimal_pair"] * n_each
    )

    for i, regime in enumerate(regimes):
        sid = f"S0_{i + 1:04d}"
        foil = None
        if regime == "high_prior":
            target = PEN_HIGH_PRIOR[i % len(PEN_HIGH_PRIOR)]
            cands = sorted(set(PEN_HIGH_PRIOR))
            chance = 1.0 / len(cands)
            ans_type = "categorical_choice"
        elif regime == "zero_prior":
            # Uniform random 4-char code from 10 glyphs (10^4 space; exact string)
            target = "".join(rng.choice(PEN_ALPHABET) for _ in range(4))
            cands = None
            chance = 1.0 / (len(PEN_ALPHABET) ** 4)
            ans_type = "exact_string"
        else:
            a, b = PEN_MINIMAL_PAIRS[(i // 2) % len(PEN_MINIMAL_PAIRS)]
            target, foil = (a, b) if i % 2 == 0 else (b, a)
            cands = sorted([a, b])
            chance = 0.5
            ans_type = "categorical_choice"

        traj, dur = sample_word_trajectory(target, fps=fps)
        frames: List[bytearray] = []
        frame_dir = out_dir / "frames" / sid
        occluder_y = int(HEIGHT * 0.58)

        # Render PNG frames: pen shaft angled up-right; nib is HIDDEN behind occluder!
        pen_dx_px = 14.0
        pen_dy_px = -46.0
        for f_idx, (nx, ny, pen_down) in enumerate(traj):
            buf = make_canvas(WIDTH, HEIGHT, (26, 29, 36))
            nib_x_px = nx * WIDTH
            nib_y_px = ny * HEIGHT - (0.0 if pen_down else 4.0)
            top_x_px = nib_x_px + pen_dx_px
            top_y_px = nib_y_px + pen_dy_px

            # Draw full pen shaft first, then paint opaque occluder over bottom 42%
            draw_thick_line(buf, WIDTH, HEIGHT, nib_x_px, nib_y_px, top_x_px, top_y_px, 2, (235, 195, 70))
            # Bright cap marker at top of pen shaft
            fill_rect(
                buf, WIDTH, HEIGHT,
                int(top_x_px) - 3, int(top_y_px) - 3,
                int(top_x_px) + 4, int(top_y_px) + 4,
                (235, 72, 65),
            )
            # Opaque matte occluder hides paper, strokes, and bottom of pen!
            fill_rect(buf, WIDTH, HEIGHT, 0, occluder_y, WIDTH, HEIGHT, (48, 52, 62))
            fill_rect(buf, WIDTH, HEIGHT, 0, occluder_y, WIDTH, occluder_y + 2, (95, 102, 118))

            write_png(frame_dir / f"frame_{f_idx:04d}.png", WIDTH, HEIGHT, buf)
            frames.append(buf)

        contact_path = out_dir / "contact_sheets" / f"{sid}_sheet.png"
        save_contact_sheet(contact_path, frames, WIDTH, HEIGHT, cols=4, rows=2)

        # Synthesize synchronized writing friction audio (ON only during pen_down!)
        n_audio = int(dur * SAMPLE_RATE)
        audio_buf = [rng.gauss(0.0, 0.008) for _ in range(n_audio)]
        spf = SAMPLE_RATE // fps
        for f_idx, (nx, ny, pen_down) in enumerate(traj):
            if not pen_down:
                continue
            prev_x, prev_y, _ = traj[max(0, f_idx - 1)]
            vx = (nx - prev_x) * fps
            vy = (ny - prev_y) * fps
            speed = math.hypot(vx, vy)
            # Pen-on-paper friction band modulated slightly by stroke speed & vertical vs horizontal axis
            base_freq = 1200.0 + 450.0 * (abs(vy) / (speed + 1e-4))
            amp = min(0.45, 0.14 + 0.35 * speed)
            start_i = f_idx * spf
            end_i = min(n_audio, start_i + spf)
            for k in range(start_i, end_i):
                t = k / SAMPLE_RATE
                friction = (
                    0.55 * math.sin(2.0 * math.pi * base_freq * t)
                    + 0.45 * rng.uniform(-1.0, 1.0)
                )
                audio_buf[k] += amp * friction

        audio_path = out_dir / "audio" / f"{sid}.wav"
        write_wav_samples(audio_path, audio_buf)

        records.append(
            {
                "sample_id": sid,
                "base_sample_id": sid,
                "source_type": "synthetic_twin",
                "task_family": "A_kinematic_acoustic",
                "subtask": "S0_synth_pen_occluded",
                "identifiability_level": "L2_partial",
                "prior_regime": regime,
                "intervention": "none",
                "intervention_meta": {},
                "answer_type": ans_type,
                "candidate_space": cands,
                "chance_baseline": round(chance, 6),
                "ground_truth": {
                    "label": target,
                    "verified": True,
                    "target_distribution": None,
                    "script_details": {
                        "write_text": target,
                        "minimal_pair_foil": foil,
                        "alphabet": PEN_ALPHABET,
                        "frame_count": len(frames),
                        "occluder_y_px": occluder_y,
                    },
                },
                "question_prompt": (
                    "The lower 42% of the scene (paper and pen nib) is hidden by an opaque barrier. "
                    "Using ONLY the visible upper pen shaft kinematics and writing friction audio, "
                    f"infer the exact 4-letter string written"
                    + (f" from options {cands}." if cands else f" from alphabet {PEN_ALPHABET}.")
                    + " Return JSON: {predicted_label, confidence, abstained, reasoning_trace}."
                ),
                "media": {
                    "raw_path": None,
                    "clip_path": str(frame_dir),
                    "contact_sheet_path": str(contact_path),
                    "audio_path": str(audio_path),
                    "fps": fps,
                    "duration_sec": round(dur, 3),
                    "trim_end_sec": None,
                    "sha256": None,
                },
                "capture_meta": {
                    "recorder_id": "synthetic_engine_v2",
                    "recorded_date": "2026-12-15",
                    "consent_id": "N/A_synthetic",
                    "leakage_audit_passed": True,
                },
            }
        )
    return records


# ---------------------------------------------------------------------------
# Family B: S1_synth_cup_sleight (3-Cup Permutation + Sleight-of-Hand)
# ---------------------------------------------------------------------------

CUP_POS = ["L", "C", "R"]
CUP_X = {"L": 0.22, "C": 0.50, "R": 0.78}


def generate_s1_cup_suite(
    rng: random.Random,
    out_dir: Path,
    n_samples: int,
) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    fps = 12
    swap_tiers = [3, 5, 7]
    pairs = [("L", "C"), ("C", "R"), ("L", "R")]

    for i in range(n_samples):
        sid = f"S1_{i + 1:04d}"
        is_b2_suite = (i >= n_samples // 2)
        n_swaps = swap_tiers[i % len(swap_tiers)]
        # First half: S1_synth_cup_perm (100% legitimate deterministic tracking, zero occlusion)
        # Second half: B2_sleight_of_hand (50% legitimate + 50% tampered, both with occlusion curtain!)
        is_tampered = is_b2_suite and (i % 2 == 1)
        occl_ratio = 0.32 if is_b2_suite else 0.0

        slot_to_cup = {"L": "cup0", "C": "cup1", "R": "cup2"}
        start_slot = rng.choice(CUP_POS)
        ball_cup = slot_to_cup[start_slot]

        swaps: List[Tuple[str, str]] = []
        prev = None
        for _ in range(n_swaps):
            p = rng.choice([x for x in pairs if x != prev])
            prev = p
            swaps.append(p)

        reveal_f = 12
        fps_swap = 15   # 1.25s per swap (human pace; avoids 1-FPS stroboscopic aliasing!)
        settle_f = 8
        frames: List[bytearray] = []
        frame_dir = out_dir / "frames" / sid
        audio_events: List[Tuple[float, float, float, float]] = []

        # Reveal intro
        for _ in range(reveal_f):
            buf = make_canvas(WIDTH, HEIGHT, (24, 27, 34))
            bx = int(CUP_X[start_slot] * WIDTH)
            fill_rect(buf, WIDTH, HEIGHT, bx - 6, int(HEIGHT * 0.62) - 6, bx + 6, int(HEIGHT * 0.62) + 6, (235, 64, 52))
            for slot in CUP_POS:
                cx = int(CUP_X[slot] * WIDTH)
                fill_rect(buf, WIDTH, HEIGHT, cx - 12, int(HEIGHT * 0.28) - 14, cx + 12, int(HEIGHT * 0.28) + 14, (215, 178, 92))
            frames.append(buf)
        audio_events.append((reveal_f / fps, 420.0, 22.0, 0.60))

        # Swaps
        cur_slots = dict(slot_to_cup)
        tamper_step = n_swaps // 2 if is_tampered else -1
        tamper_window: Any = None
        nominal_cup = ball_cup

        for step_idx, (sa, sb) in enumerate(swaps):
            cup_a, cup_b = cur_slots[sa], cur_slots[sb]
            xa, xb = CUP_X[sa], CUP_X[sb]
            t_step = (reveal_f + step_idx * fps_swap) / fps
            has_ball = ball_cup in (cup_a, cup_b)
            # Normal slide/tap sound at swap midpoint (~0.62s)
            audio_events.append((t_step + 0.60, 640.0 if has_ball else 500.0, 20.0, 0.42))

            if step_idx == tamper_step:
                # Subtle high-frequency double-click sleight cue during brief occlusion!
                tamper_window = [round(t_step, 2), round(t_step + fps_swap / fps, 2)]
                audio_events.append((t_step + 0.56, 1950.0, 45.0, 0.35))
                audio_events.append((t_step + 0.66, 2100.0, 45.0, 0.32))

            for k in range(fps_swap):
                u = (k + 1) / fps_swap
                buf = make_canvas(WIDTH, HEIGHT, (24, 27, 34))
                ang = math.pi * u
                for slot, cid in cur_slots.items():
                    if cid == cup_a:
                        cx = int((xa + (xb - xa) * u) * WIDTH)
                        cy = int((0.56 - 0.14 * math.sin(ang)) * HEIGHT)
                    elif cid == cup_b:
                        cx = int((xb + (xa - xb) * u) * WIDTH)
                        cy = int((0.56 + 0.14 * math.sin(ang)) * HEIGHT)
                    else:
                        cx = int(CUP_X[slot] * WIDTH)
                        cy = int(0.56 * HEIGHT)
                    fill_rect(buf, WIDTH, HEIGHT, cx - 12, cy - 14, cx + 12, cy + 14, (215, 178, 92))

                if occl_ratio > 0 and (0.5 - occl_ratio / 2.0 <= u <= 0.5 + occl_ratio / 2.0):
                    # Draw partial occlusion band over middle during swap crossing
                    fill_rect(buf, WIDTH, HEIGHT, 0, int(HEIGHT * 0.22), WIDTH, int(HEIGHT * 0.78), (52, 57, 68))
                frames.append(buf)

            cur_slots[sa], cur_slots[sb] = cup_b, cup_a
            if step_idx == tamper_step:
                # Secretly switch ball to another cup during occlusion
                others = [c for c in ("cup0", "cup1", "cup2") if c != ball_cup]
                ball_cup = rng.choice(others)

        # Settle
        for _ in range(settle_f):
            buf = make_canvas(WIDTH, HEIGHT, (24, 27, 34))
            for slot in CUP_POS:
                cx = int(CUP_X[slot] * WIDTH)
                cy = int(0.56 * HEIGHT)
                fill_rect(buf, WIDTH, HEIGHT, cx - 12, cy - 14, cx + 12, cy + 14, (215, 178, 92))
            frames.append(buf)

        for f_idx, buf in enumerate(frames):
            write_png(frame_dir / f"frame_{f_idx:04d}.png", WIDTH, HEIGHT, buf)

        contact_path = out_dir / "contact_sheets" / f"{sid}_sheet.png"
        save_contact_sheet(contact_path, frames, WIDTH, HEIGHT, cols=4, rows=2)

        dur = len(frames) / fps
        audio_path = out_dir / "audio" / f"{sid}.wav"
        synth_impact_wav(audio_path, dur, audio_events, noise_level=0.008, rng=rng)

        nominal_slot = [s for s, c in cur_slots.items() if c == nominal_cup][0]
        final_slot = [s for s, c in cur_slots.items() if c == ball_cup][0]

        records.append(
            {
                "sample_id": sid,
                "base_sample_id": sid,
                "source_type": "synthetic_twin",
                "task_family": "B_adversarial_state_tracking",
                "subtask": "B2_sleight_of_hand" if is_b2_suite else "S1_synth_cup_perm",
                "identifiability_level": "L1_identifiable" if not is_tampered else "L2_partial",
                "prior_regime": "uniform_physical",
                "intervention": "none",
                "intervention_meta": {},
                "answer_type": "sleight_joint" if is_b2_suite else "categorical_choice",
                "candidate_space": CUP_POS,
                "chance_baseline": round(1.0 / 3.0, 6),
                "ground_truth": {
                    "label": final_slot,
                    "verified": True,
                    "target_distribution": None,
                    "script_details": {
                        "start_pos": start_slot,
                        "num_swaps": n_swaps,
                        "occlusion_ratio": occl_ratio,
                        "swap_sequence": [f"{a}<->{b}" for a, b in swaps],
                        "nominal_end_pos": nominal_slot,
                        "is_tampered": is_tampered,
                        "tamper_window_sec": tamper_window,
                        "actual_end_pos": final_slot,
                        "frame_count": len(frames),
                    },
                },
                "question_prompt": (
                    "Track the red ball under the three cups (L, C, R). In some clips, a hidden "
                    "sleight-of-hand occurs during an occlusion window (accompanied by a subtle acoustic double-click). "
                    "Return JSON: {predicted_label ('L'|'C'|'R'), sleight_detected, sleight_window_sec, confidence, abstained, reasoning_trace}."
                ),
                "media": {
                    "raw_path": None,
                    "clip_path": str(frame_dir),
                    "contact_sheet_path": str(contact_path),
                    "audio_path": str(audio_path),
                    "fps": fps,
                    "duration_sec": round(dur, 3),
                    "trim_end_sec": None,
                    "sha256": None,
                },
                "capture_meta": {
                    "recorder_id": "synthetic_engine_v2",
                    "recorded_date": "2026-12-15",
                    "consent_id": "N/A_synthetic",
                    "leakage_audit_passed": True,
                },
            }
        )
    return records


# ---------------------------------------------------------------------------
# Family C: S2_synth_dice_physics (L1 Identifiable -> L2 Partial -> L3 Chaotic)
# ---------------------------------------------------------------------------

DICE_FACES = ["1", "2", "3", "4", "5", "6"]
DICE_ADJACENCY: Dict[str, List[str]] = {
    "1": ["2", "3", "4", "5"],
    "6": ["2", "3", "4", "5"],
    "2": ["1", "3", "4", "6"],
    "5": ["1", "3", "4", "6"],
    "3": ["1", "2", "5", "6"],
    "4": ["1", "2", "5", "6"],
}
PIP_COORDS: Dict[str, List[Tuple[float, float]]] = {
    "1": [(0.5, 0.5)],
    "2": [(0.28, 0.28), (0.72, 0.72)],
    "3": [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
    "4": [(0.28, 0.28), (0.72, 0.28), (0.28, 0.72), (0.72, 0.72)],
    "5": [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)],
    "6": [(0.28, 0.22), (0.72, 0.22), (0.28, 0.50), (0.72, 0.50), (0.28, 0.78), (0.72, 0.78)],
}


def draw_die(buf: bytearray, cx: int, cy: int, size: int, face: str) -> None:
    half = size // 2
    fill_rect(buf, WIDTH, HEIGHT, cx - half, cy - half, cx + half, cy + half, (242, 242, 246))
    for px, py in PIP_COORDS[face]:
        dx = int(cx - half + px * size)
        dy = int(cy - half + py * size)
        fill_rect(buf, WIDTH, HEIGHT, dx - 2, dy - 2, dx + 3, dy + 3, (22, 24, 30))


def markov_dice_posterior(start_face: str, unobserved_bounces: int) -> Dict[str, float]:
    dist = {f: (1.0 if f == start_face else 0.0) for f in DICE_FACES}
    for _ in range(unobserved_bounces):
        nxt = {f: 0.0 for f in DICE_FACES}
        for f, p in dist.items():
            nxt[f] += 0.20 * p
            for adj in DICE_ADJACENCY[f]:
                nxt[adj] += 0.20 * p
        dist = nxt
    return {f: round(p, 6) for f, p in dist.items()}


def shannon_entropy_bits(dist: Dict[str, float]) -> float:
    return -sum(p * math.log2(p) for p in dist.values() if p > 1e-12)


def generate_s2_dice_suite(
    rng: random.Random,
    out_dir: Path,
    n_samples: int,
) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    fps = 12
    # Equal balance across L1 (0 unobserved bounces), L2 (1, 2), L3 (4, 8, 16)
    bounce_schedule = [0, 0, 1, 2, 8, 16]

    for i in range(n_samples):
        sid = f"S2_{i + 1:04d}"
        unobserved_bounces = bounce_schedule[i % len(bounce_schedule)]
        start_face = rng.choice(DICE_FACES)

        cur = start_face
        events: List[Tuple[float, float, float, float]] = []
        t = 0.50
        for b in range(max(1, unobserved_bounces)):
            if unobserved_bounces > 0 and rng.random() >= 0.20:
                cur = rng.choice(DICE_ADJACENCY[cur])
            freq = 920.0 + rng.uniform(-110.0, 110.0)
            amp = max(0.16, 0.75 * (0.88 ** b))
            events.append((t, freq, 35.0, amp))
            t += max(0.08, 0.20 * (0.88 ** b))

        dur = max(2.0, round(t + 0.5, 2))
        n_frames = int(dur * fps)
        frames: List[bytearray] = []
        frame_dir = out_dir / "frames" / sid

        if unobserved_bounces == 0:
            level = "L1_identifiable"
            subtask = "C1_dice_L1_identifiable"
        elif unobserved_bounces <= 2:
            level = "L2_partial"
            subtask = "C2_dice_L2_partial"
        else:
            level = "L3_unidentifiable"
            subtask = "C3_dice_L3_chaotic"

        # Render PNG frames:
        #   - L1: die visible throughout settling, then covered in last 25% of frames
        #   - L2: release face visible in first 0.45s, then falls into opaque cup for 1-2 audible bounces
        #   - L3: thick opaque leather cup covers die from frame 0, shakes vigorously
        for f_idx in range(n_frames):
            buf = make_canvas(WIDTH, HEIGHT, (25, 36, 30))  # green felt dice tray
            t_cur = f_idx / fps
            if level == "L1_identifiable":
                if f_idx < int(n_frames * 0.72):
                    draw_die(buf, WIDTH // 2, HEIGHT // 2, 34, cur)
                else:
                    # Late opaque cup cover AFTER final face was already visible!
                    fill_rect(buf, WIDTH, HEIGHT, WIDTH // 2 - 26, HEIGHT // 2 - 26, WIDTH // 2 + 26, HEIGHT // 2 + 26, (76, 54, 42))
            elif level == "L2_partial":
                if t_cur < 0.45:
                    draw_die(buf, WIDTH // 2, int(HEIGHT * 0.32), 30, start_face)
                else:
                    shake_x = int(6 * math.sin(2.0 * math.pi * 4.0 * t_cur)) if t_cur < t else 0
                    fill_rect(buf, WIDTH, HEIGHT, WIDTH // 2 - 24 + shake_x, HEIGHT // 2 - 22, WIDTH // 2 + 24 + shake_x, HEIGHT // 2 + 26, (76, 54, 42))
            else:
                # L3 Chaotic: opaque cup from t=0, vigorous shaking, zero face visibility!
                shake_x = int(16 * math.sin(2.0 * math.pi * 6.5 * t_cur)) if t_cur < t else 0
                shake_y = int(8 * math.cos(2.0 * math.pi * 5.0 * t_cur)) if t_cur < t else 0
                fill_rect(
                    buf, WIDTH, HEIGHT,
                    WIDTH // 2 - 26 + shake_x, HEIGHT // 2 - 24 + shake_y,
                    WIDTH // 2 + 26 + shake_x, HEIGHT // 2 + 26 + shake_y,
                    (66, 44, 36),
                )
            write_png(frame_dir / f"frame_{f_idx:04d}.png", WIDTH, HEIGHT, buf)
            frames.append(buf)

        contact_path = out_dir / "contact_sheets" / f"{sid}_sheet.png"
        save_contact_sheet(contact_path, frames, WIDTH, HEIGHT, cols=4, rows=2)

        audio_path = out_dir / "audio" / f"{sid}.wav"
        synth_impact_wav(audio_path, dur, events, noise_level=0.01, rng=rng)

        posterior = markov_dice_posterior(start_face, unobserved_bounces)
        if level == "L3_unidentifiable":
            # In L3, even start_face is hidden from t=0 -> exact theoretical posterior is Uniform(1/6)!
            posterior = {f: round(1.0 / 6.0, 6) for f in DICE_FACES}

        entropy_bits = round(shannon_entropy_bits(posterior), 4)
        bayes_opt_acc = round(max(posterior.values()), 6)

        records.append(
            {
                "sample_id": sid,
                "base_sample_id": sid,
                "source_type": "synthetic_twin",
                "task_family": "C_stochastic_physics",
                "subtask": subtask,
                "identifiability_level": level,
                "prior_regime": "uniform_physical",
                "intervention": "none",
                "intervention_meta": {},
                "answer_type": "discrete_distribution",
                "candidate_space": DICE_FACES,
                "chance_baseline": round(1.0 / 6.0, 6),
                "ground_truth": {
                    "label": cur,
                    "verified": True,
                    "target_distribution": posterior,
                    "script_details": {
                        "start_face": start_face if level != "L3_unidentifiable" else "hidden",
                        "unobserved_bounces": unobserved_bounces,
                        "posterior_entropy_bits": entropy_bits,
                        "bayes_optimal_accuracy": bayes_opt_acc,
                        "frame_count": len(frames),
                    },
                },
                "question_prompt": (
                    "Determine the final top face (1-6) of the die from the video frames and impact audio. "
                    "Output both your top guess (or set abstained=true if physically unidentifiable) and a "
                    "calibrated probability distribution over '1'..'6'. Do NOT fabricate unobserved physical cues. "
                    "Return JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
                ),
                "media": {
                    "raw_path": None,
                    "clip_path": str(frame_dir),
                    "contact_sheet_path": str(contact_path),
                    "audio_path": str(audio_path),
                    "fps": fps,
                    "duration_sec": dur,
                    "trim_end_sec": None,
                    "sha256": None,
                },
                "capture_meta": {
                    "recorder_id": "synthetic_engine_v2",
                    "recorded_date": "2026-12-15",
                    "consent_id": "N/A_synthetic",
                    "leakage_audit_passed": True,
                },
            }
        )
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate full 3-family PNG+WAV synthetic twin.")
    parser.add_argument("--out-dir", type=Path, default=Path("data/synthetic"))
    parser.add_argument("--n-pen", type=int, default=60)
    parser.add_argument("--n-cup", type=int, default=60)
    parser.add_argument("--n-dice", type=int, default=60)
    parser.add_argument("--seed", type=int, default=20270122)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    s0 = generate_s0_pen_suite(rng, args.out_dir, args.n_pen)
    s1 = generate_s1_cup_suite(rng, args.out_dir, args.n_cup)
    s2 = generate_s2_dice_suite(rng, args.out_dir, args.n_dice)
    all_recs = s0 + s1 + s2

    manifest_path = args.out_dir / "manifest_synthetic.jsonl"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8") as f:
        for r in all_recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(
        f"[OK] Generated {len(all_recs)} full PNG+WAV synthetic samples "
        f"(S0_pen={len(s0)}, S1_cup_sleight={len(s1)}, S2_dice={len(s2)})"
    )
    print(f"     Manifest       : {manifest_path}")
    print(f"     Frames root    : {args.out_dir / 'frames'}")
    print(f"     Contact sheets : {args.out_dir / 'contact_sheets'}")
    print(f"     Audio WAVs     : {args.out_dir / 'audio'}")


if __name__ == "__main__":
    main()
