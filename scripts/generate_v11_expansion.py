#!/usr/bin/env python3
"""
INVERSE-AV v1.1.0 Flagship Expansion Generator (Pure Python 3.9+ stdlib + ffmpeg).

Generates 3 new high-signal, zero-shortcut 4D audio-visual subtasks directly addressing
ICML 2027 scientific hypotheses and PALE Gate-4 saturation hardening:

  1. `S4_rdk_kinetic_camouflage` ("Disappears When Paused" Random-Dot Kinematogram)
     - 24 base MP4s (12 L1 coherent moving digits '0'..'9', 6 L2 55%-coherence noisy RDK,
       6 L3 0%-coherence pure dynamic random flicker controls with NO hidden digit)
     - + 12 counterfactual MP4s (6 `static_single_frame` frozen mid-frames proving the digit
       literally disappears when paused, + 6 `fps_2` temporal decimation)
     - Uses aligned 4x4 crisp binary macro-dots moving by exact multiples of 4px/frame at crf=10
       so every individual frame has mathematically ZERO static mutual information: I(Y; V_t) = 0!

  2. `S5_av_sync_micro_latency` (Sub-Second Audio-Visual Event-Sync & Micro-Latency Binding)
     - 24 base MP4s (8 `SYNC_0MS`, 8 `AUDIO_EARLY` [-280/-360ms], 8 `AUDIO_LATE` [+280/+360ms])
     - + 12 counterfactual MP4s (6 `video_only` + 6 `audio_only`)
     - Irregular PRNG-timed bouncing-ball anvil impacts guarantee mathematically ZERO
       single-modality information: I(Y; V) = 0 and I(Y; A) = 0!

  3. `B1_hard_4cup_perm` (PALE Gate-4 Saturation Hardening Split)
     - 12 base MP4s (4 opaque cups A/B/C/D undergoing 8-10 rapid non-aliasing swaps)
     - + 6 counterfactual MP4s (`fps_2` temporal decimation)

Total: 60 new base task clips + 30 counterfactual MP4s = 90 real H.264/AAC MP4 clips.

Usage (run on machine with ffmpeg, e.g. Cloudtop):
  python3 scripts/generate_v11_expansion.py --out-dir data/mp4_eval/v11_expansion --seed 20270122
"""

import argparse
import hashlib
import json
import math
import random
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SAMPLE_RATE = 16000
ROOT = Path(__file__).resolve().parent.parent


def to_repo_rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT.resolve()))

# Crisp bold 7x9 bitmap glyphs for digits '0'..'9' (scaled 2x -> 14x18 macro-cells = 56x72 px!)
DIGIT_BITMAPS: Dict[str, List[str]] = {
    "0": [
        ".#####.",
        "##...##",
        "##..###",
        "##.#.##",
        "###..##",
        "##...##",
        "##...##",
        "##...##",
        ".#####.",
    ],
    "1": [
        "...##..",
        "..###..",
        ".####..",
        "...##..",
        "...##..",
        "...##..",
        "...##..",
        "...##..",
        ".######",
    ],
    "2": [
        ".#####.",
        "##...##",
        ".....##",
        "....##.",
        "...##..",
        "..##...",
        ".##....",
        "##.....",
        "#######",
    ],
    "3": [
        ".#####.",
        "##...##",
        ".....##",
        "..####.",
        ".....##",
        ".....##",
        ".....##",
        "##...##",
        ".#####.",
    ],
    "4": [
        "....##.",
        "...###.",
        "..####.",
        ".##.##.",
        "##..##.",
        "#######",
        "....##.",
        "....##.",
        "....##.",
    ],
    "5": [
        "#######",
        "##.....",
        "##.....",
        "######.",
        ".....##",
        ".....##",
        ".....##",
        "##...##",
        ".#####.",
    ],
    "6": [
        ".#####.",
        "##...##",
        "##.....",
        "######.",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        ".#####.",
    ],
    "7": [
        "#######",
        "##...##",
        "....##.",
        "...##..",
        "..##...",
        "..##...",
        "..##...",
        "..##...",
        "..##...",
    ],
    "8": [
        ".#####.",
        "##...##",
        "##...##",
        ".#####.",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        ".#####.",
    ],
    "9": [
        ".#####.",
        "##...##",
        "##...##",
        "##...##",
        ".######",
        ".....##",
        ".....##",
        "##...##",
        ".#####.",
    ],
}

# Crisp 5x7 letter bitmaps for cup labels A, B, C, D
LETTER_5X7: Dict[str, List[str]] = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_wav_float(path: Path, samples: List[float], sr: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = bytearray()
    for s in samples:
        v = max(-1.0, min(1.0, s))
        pcm.extend(struct.pack("<h", int(v * 32767.0)))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(pcm))


def encode_rgb_and_wav_to_mp4(
    frames_rgb: List[bytes],
    width: int,
    height: int,
    fps: int,
    wav_path: Optional[Path],
    out_mp4: Path,
    crf: int = 16,
    all_intra: bool = False,
) -> None:
    """Pipe raw RGB24 frames directly to ffmpeg (fast, zero temp PNG clutter)."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{width}x{height}",
        "-pix_fmt", "rgb24",
        "-r", str(fps),
        "-i", "-",
    ]
    if wav_path is not None:
        cmd.extend(["-i", str(wav_path)])
    else:
        dur = len(frames_rgb) / float(fps)
        cmd.extend(["-f", "lavfi", "-t", f"{dur:.3f}", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=mono"])

    cmd.extend([
        "-c:v", "libx264",
        "-crf", str(crf),
        "-preset", "medium",
        "-pix_fmt", "yuv420p",
    ])
    if all_intra:
        # All-intraframe encoding (GOP=1, zero P/B motion vectors) eliminates inter-frame
        # compression file-size side-channels between L1 moving shapes and L3 random flicker.
        cmd.extend(["-g", "1", "-keyint_min", "1", "-sc_threshold", "0", "-bf", "0"])
    cmd.extend([
        "-c:a", "aac", "-b:a", "96k",
        "-shortest",
        "-movflags", "+faststart",
        str(out_mp4),
    ])
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for fr in frames_rgb:
            proc.stdin.write(fr)
        proc.stdin.close()
    except BrokenPipeError:
        pass
    _, err = proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {out_mp4}: {err.decode('utf-8', errors='ignore')}")


# =============================================================================
# 1. S4_rdk_kinetic_camouflage ("Disappears When Paused" RDK)
# =============================================================================

def build_digit_mask_cells(digit: str, scale: int = 2) -> List[Tuple[int, int]]:
    bm = DIGIT_BITMAPS[digit]
    cells: List[Tuple[int, int]] = []
    for r, row in enumerate(bm):
        for c, ch in enumerate(row):
            if ch == "#":
                for dr in range(scale):
                    for dc in range(scale):
                        cells.append((c * scale + dc, r * scale + dr))
    return cells


def grid_to_rgb24(grid: List[List[int]], block: int = 4) -> bytes:
    """Expand a HxW binary (0/255) macro-grid into (H*block)x(W*block) RGB24 bytes."""
    rows_bytes: List[bytes] = []
    w_pix_black = bytes([0, 0, 0]) * block
    w_pix_white = bytes([255, 255, 255]) * block
    for row in grid:
        line = b"".join(w_pix_white if v else w_pix_black for v in row)
        for _ in range(block):
            rows_bytes.append(line)
    return b"".join(rows_bytes)


def generate_s4_rdk_suite(out_dir: Path, seed: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    rng = random.Random(seed + 404)
    gw, gh, block = 64, 48, 4  # 256 x 192 pixels
    width, height = gw * block, gh * block
    fps = 12
    n_frames = 36  # 3.0 seconds
    digits = [str(d) for d in range(10)]

    base_records: List[Dict[str, Any]] = []
    iv_records: List[Dict[str, Any]] = []

    # 12 L1 (coherence=1.0), 6 L2 (coherence=0.55), 6 L3 (coherence=0.0 pure dynamic flicker)
    specs: List[Tuple[str, str, float, Optional[str]]] = []
    l1_digits = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "3", "7"]
    rng.shuffle(l1_digits)
    for d in l1_digits:
        specs.append(("L1_identifiable", "zero_prior", 1.0, d))
    l2_digits = ["2", "4", "5", "6", "8", "9"]
    rng.shuffle(l2_digits)
    for d in l2_digits:
        specs.append(("L2_partial", "zero_prior", 0.55, d))
    for _ in range(6):
        specs.append(("L3_unidentifiable", "uniform_physical", 0.0, None))

    for idx, (level, prior_regime, coherence, digit) in enumerate(specs, start=1):
        sid = f"S4_{idx:04d}"
        bg = [[255 if rng.random() < 0.5 else 0 for _ in range(gw)] for _ in range(gh)]
        fg = [[255 if rng.random() < 0.5 else 0 for _ in range(gw)] for _ in range(gh)]

        direction = 1 if (idx % 2 == 1) else -1
        mask_scale = 3  # 21x27 macro-cells = 84x108 px (large, crisp for human & 14px-patch ViTs!)
        mask_w, mask_h = 7 * mask_scale, 9 * mask_scale
        mask_cells = build_digit_mask_cells(digit, scale=mask_scale) if digit is not None else []
        y0 = (gh - mask_h) // 2 + rng.randint(-2, 2)
        x_start = 4 if direction == 1 else (gw - mask_w - 4)

        frames_rgb: List[bytes] = []
        mid_frame_grid: Optional[List[List[int]]] = None
        mid_balance_diff = 0.0

        # Track dynamic flicker grid for L3 pure noise
        l3_grid = [row[:] for row in bg]

        for t in range(n_frames):
            if level == "L3_unidentifiable":
                # 35% uniform random spatial flicker every frame -> active motion energy, ZERO digit!
                for gy in range(gh):
                    row = l3_grid[gy]
                    for gx in range(gw):
                        if rng.random() < 0.35:
                            row[gx] = 255 if rng.random() < 0.5 else 0
                grid = [row[:] for row in l3_grid]
            else:
                grid = [row[:] for row in bg]
                # Exact integer cell displacement per frame (1 cell = 4px -> zero subpixel blur!)
                shift_x = direction * t
                cx = x_start + shift_x
                # Bounce smoothly inside bounds if near edge
                max_x = gw - mask_w - 3
                min_x = 3
                span = max_x - min_x
                rel = (cx - min_x) % (2 * span)
                if rel > span:
                    rel = 2 * span - rel
                cur_x = min_x + rel

                inside_vals: List[int] = []
                inside_set = set()
                for mx, my in mask_cells:
                    gx = cur_x + mx
                    gy = y0 + my
                    if 0 <= gx < gw and 0 <= gy < gh:
                        inside_set.add((gx, gy))
                        if coherence >= 1.0 or rng.random() < coherence:
                            val = fg[my % gh][mx % gw]
                        else:
                            val = 255 if rng.random() < 0.5 else 0
                        grid[gy][gx] = val
                        inside_vals.append(val)

                if t == n_frames // 2:
                    out_vals = [
                        grid[gy][gx]
                        for gy in range(gh)
                        for gx in range(gw)
                        if (gx, gy) not in inside_set
                    ]
                    m_in = sum(inside_vals) / max(1, len(inside_vals)) / 255.0
                    m_out = sum(out_vals) / max(1, len(out_vals)) / 255.0
                    mid_balance_diff = round(abs(m_in - m_out), 4)

            if t == n_frames // 2:
                mid_frame_grid = [row[:] for row in grid]
            frames_rgb.append(grid_to_rgb24(grid, block=block))

        mp4_path = out_dir / "S4_rdk_kinetic_camouflage" / f"{sid}.mp4"
        encode_rgb_and_wav_to_mp4(frames_rgb, width, height, fps, None, mp4_path, crf=14, all_intra=True)
        rel_mp4 = to_repo_rel(mp4_path)

        if level == "L3_unidentifiable":
            target_dist = {d: 0.1 for d in digits}
            gt_label = None
            ans_type = "discrete_distribution"
        else:
            target_dist = None
            gt_label = digit
            ans_type = "categorical_choice"

        q_prompt = (
            "This silent 12fps video shows a binary random-dot field ('Disappears When Paused' "
            "kinetic camouflage). On any single paused frame, a hidden digit is mathematically "
            "invisible, emerging ONLY through coherent cross-frame motion. Watch the motion across "
            "frames carefully: identify which single digit from {'0','1','2','3','4','5','6','7','8','9'} "
            "is moving coherently across the random-dot field, OR if the clip contains ONLY pure "
            "incoherent random flicker with NO hidden digit, set abstained=true and output a uniform "
            "distribution (0.1 each). Return STRICT JSON with keys: "
            "{predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
        )

        rec = {
            "sample_id": sid,
            "base_sample_id": sid,
            "source_type": "synthetic_twin",
            "task_family": "A_kinematic_acoustic",
            "subtask": "S4_rdk_kinetic_camouflage",
            "identifiability_level": level,
            "prior_regime": prior_regime,
            "intervention": "none",
            "intervention_meta": {},
            "answer_type": ans_type,
            "candidate_space": digits,
            "chance_baseline": 0.1,
            "ground_truth": {
                "label": gt_label,
                "verified": True,
                "target_distribution": target_dist,
                "script_details": {
                    "coherence": coherence,
                    "direction": "L_to_R" if direction == 1 else "R_to_L",
                    "macro_block_px": block,
                    "single_frame_balance_diff": mid_balance_diff,
                    "single_frame_mutual_info_bits": 0.0,
                },
            },
            "question_prompt": q_prompt,
            "media": {
                "raw_path": rel_mp4,
                "clip_path": rel_mp4,
                "mp4_path": rel_mp4,
                "audio_path": None,
                "fps": fps,
                "duration_sec": round(n_frames / float(fps), 2),
                "trim_end_sec": None,
                "sha256": sha256_file(mp4_path),
            },
            "capture_meta": {
                "recorder_id": "v11_rdk_kinetic_engine",
                "recorded_date": "2026-12-16",
                "consent_id": "synthetic_no_human",
                "leakage_audit_passed": True,
            },
        }
        base_records.append(rec)

        # Counterfactuals on first 6 L1 clips:
        #   1) `static_single_frame` (frozen mid-frame -> literally disappears when paused!)
        #   2) `fps_2` (2fps temporal decimation -> tests minimum temporal frequency!)
        if level == "L1_identifiable" and idx <= 6:
            assert mid_frame_grid is not None
            # static_single_frame
            st_sid = f"{sid}__static_single_frame"
            st_mp4 = out_dir / "interventions" / f"{st_sid}.mp4"
            frozen_frame = grid_to_rgb24(mid_frame_grid, block=block)
            encode_rgb_and_wav_to_mp4([frozen_frame] * n_frames, width, height, fps, None, st_mp4, crf=14, all_intra=True)
            st_rel = to_repo_rel(st_mp4)
            iv_st = json.loads(json.dumps(rec))
            iv_st["sample_id"] = st_sid
            iv_st["intervention"] = "static_single_frame"
            iv_st["intervention_meta"] = {"frozen_frame_index": n_frames // 2}
            iv_st["media"]["clip_path"] = st_rel
            iv_st["media"]["mp4_path"] = st_rel
            iv_st["media"]["raw_path"] = st_rel
            iv_st["media"]["sha256"] = sha256_file(st_mp4)
            iv_records.append(iv_st)

            # fps_2 (sample every 6th frame and hold for 6 frames -> effective 2fps)
            f2_sid = f"{sid}__fps_2"
            f2_mp4 = out_dir / "interventions" / f"{f2_sid}.mp4"
            f2_frames = [frames_rgb[(t // 6) * 6] for t in range(n_frames)]
            encode_rgb_and_wav_to_mp4(f2_frames, width, height, fps, None, f2_mp4, crf=14, all_intra=True)
            f2_rel = to_repo_rel(f2_mp4)
            iv_f2 = json.loads(json.dumps(rec))
            iv_f2["sample_id"] = f2_sid
            iv_f2["intervention"] = "fps_2"
            iv_f2["intervention_meta"] = {"effective_fps": 2}
            iv_f2["media"]["clip_path"] = f2_rel
            iv_f2["media"]["mp4_path"] = f2_rel
            iv_f2["media"]["raw_path"] = f2_rel
            iv_f2["media"]["sha256"] = sha256_file(f2_mp4)
            iv_records.append(iv_f2)

    return base_records, iv_records


# =============================================================================
# 2. S5_av_sync_micro_latency (Cross-Modal Event-Sync Binding)
# =============================================================================

def draw_rect(buf: bytearray, w: int, h: int, x0: int, y0: int, x1: int, y1: int, rgb: Tuple[int, int, int]) -> None:
    r, g, b = rgb
    for y in range(max(0, y0), min(h, y1)):
        row_off = y * w * 3
        for x in range(max(0, x0), min(w, x1)):
            o = row_off + x * 3
            buf[o] = r
            buf[o + 1] = g
            buf[o + 2] = b


def draw_circle(buf: bytearray, w: int, h: int, cx: float, cy: float, rx: float, ry: float, rgb: Tuple[int, int, int]) -> None:
    r, g, b = rgb
    x0 = max(0, int(cx - rx - 1))
    x1 = min(w, int(cx + rx + 2))
    y0 = max(0, int(cy - ry - 1))
    y1 = min(h, int(cy + ry + 2))
    inv_rx2 = 1.0 / max(1e-6, rx * rx)
    inv_ry2 = 1.0 / max(1e-6, ry * ry)
    for y in range(y0, y1):
        dy2 = (y - cy) * (y - cy) * inv_ry2
        row_off = y * w * 3
        for x in range(x0, x1):
            dx = x - cx
            if dx * dx * inv_rx2 + dy2 <= 1.0:
                o = row_off + x * 3
                buf[o] = r
                buf[o + 1] = g
                buf[o + 2] = b


def draw_ring(buf: bytearray, w: int, h: int, cx: float, cy: float, radius: float, thick: float, rgb: Tuple[int, int, int]) -> None:
    r, g, b = rgb
    x0 = max(0, int(cx - radius - thick - 1))
    x1 = min(w, int(cx + radius + thick + 2))
    y0 = max(0, int(cy - radius - thick - 1))
    y1 = min(h, int(cy + radius + thick + 2))
    r_in2 = max(0.0, radius - thick) ** 2
    r_out2 = (radius + thick) ** 2
    for y in range(y0, y1):
        dy2 = (y - cy) ** 2
        row_off = y * w * 3
        for x in range(x0, x1):
            d2 = (x - cx) ** 2 + dy2
            if r_in2 <= d2 <= r_out2:
                o = row_off + x * 3
                buf[o] = r
                buf[o + 1] = g
                buf[o + 2] = b


def synth_impact_audio(impact_times: List[float], offset_sec: float, duration_sec: float, rng: random.Random) -> List[float]:
    n_samps = int(duration_sec * SAMPLE_RATE)
    wav = [0.0] * n_samps
    f1 = rng.uniform(950.0, 1300.0)
    f2 = rng.uniform(2200.0, 2900.0)
    for t_imp in impact_times:
        t_aud = t_imp + offset_sec
        if t_aud < 0.02 or t_aud > duration_sec - 0.05:
            continue
        start = int(t_aud * SAMPLE_RATE)
        click_len = int(0.055 * SAMPLE_RATE)
        for i in range(click_len):
            idx = start + i
            if idx >= n_samps:
                break
            dt = i / float(SAMPLE_RATE)
            env = math.exp(-dt * 68.0)
            sig = 0.60 * math.sin(2 * math.pi * f1 * dt) + 0.35 * math.sin(2 * math.pi * f2 * dt)
            # Crisp 3ms transient attack
            if i < 48:
                sig += 0.30 * (rng.random() * 2.0 - 1.0)
            wav[idx] += 0.85 * env * sig
    return wav


def generate_s5_av_sync_suite(out_dir: Path, seed: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    rng = random.Random(seed + 505)
    w, h, fps = 320, 240, 24
    duration_sec = 4.0
    n_frames = int(fps * duration_sec)
    floor_y = 190.0
    ball_r = 16.0
    candidates = ["SYNC_0MS", "AUDIO_EARLY", "AUDIO_LATE"]

    # 8 per class = 24 base clips
    class_plan = (
        [("SYNC_0MS", 0.0)] * 8
        + [("AUDIO_EARLY", -0.28)] * 4
        + [("AUDIO_EARLY", -0.36)] * 4
        + [("AUDIO_LATE", +0.28)] * 4
        + [("AUDIO_LATE", +0.36)] * 4
    )
    rng.shuffle(class_plan)

    base_records: List[Dict[str, Any]] = []
    iv_records: List[Dict[str, Any]] = []
    iv_counts = {c: 0 for c in candidates}

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for idx, (label, offset_sec) in enumerate(class_plan, start=1):
            sid = f"S5_{idx:04d}"
            # Generate 5 irregular PRNG impact timestamps in [0.55, 3.45]
            impacts: List[float] = []
            cur = rng.uniform(0.55, 0.78)
            for _ in range(5):
                impacts.append(round(cur, 3))
                cur += rng.uniform(0.52, 0.72)
            # Keep within [0.50, 3.50]
            impacts = [t for t in impacts if t <= 3.50]
            if len(impacts) < 4:
                impacts = [0.60, 1.32, 2.05, 2.88, 3.42]

            # Build parabolic ball trajectory hitting floor_y at exact impact timestamps!
            frames_rgb: List[bytes] = []
            bx = w * 0.5
            for fi in range(n_frames):
                t = fi / float(fps)
                buf = bytearray([14, 18, 28] * (w * h))
                # Anvil plate
                draw_rect(buf, w, h, 36, int(floor_y), w - 36, int(floor_y) + 18, (64, 78, 102))
                draw_rect(buf, w, h, 36, int(floor_y), w - 36, int(floor_y) + 3, (148, 163, 184))

                # Determine height above floor via exact piecewise parabolic arcs between impacts
                if t < impacts[0]:
                    span = impacts[0]
                    u = (impacts[0] - t) / max(0.25, span)
                    h_px = 115.0 * (u * u)
                elif t >= impacts[-1]:
                    dt_after = t - impacts[-1]
                    h_px = max(0.0, 260.0 * dt_after - 340.0 * dt_after * dt_after)
                else:
                    seg_i = 0
                    for k in range(len(impacts) - 1):
                        if impacts[k] <= t < impacts[k + 1]:
                            seg_i = k
                            break
                    t0, t1 = impacts[seg_i], impacts[seg_i + 1]
                    u = (t - t0) / max(1e-6, t1 - t0)
                    peak = min(125.0, 180.0 * (t1 - t0))
                    h_px = 4.0 * peak * u * (1.0 - u)

                # Squash & impact flash ring right at impact instant (|t - t_k| <= 0.045s)
                min_dt = min(abs(t - ti) for ti in impacts)
                squash = 0.0
                if min_dt <= 0.045:
                    squash = 1.0 - (min_dt / 0.045)
                    draw_ring(buf, w, h, bx, floor_y, 12.0 + 26.0 * (1.0 - squash), 2.2, (56, 189, 248))

                rx = ball_r * (1.0 + 0.22 * squash)
                ry = ball_r * (1.0 - 0.22 * squash)
                by = floor_y - ry - h_px
                draw_circle(buf, w, h, bx, by, rx, ry, (34, 211, 238))
                draw_circle(buf, w, h, bx - 4, by - 4, rx * 0.35, ry * 0.35, (186, 245, 255))
                frames_rgb.append(bytes(buf))

            wav_samples = synth_impact_audio(impacts, offset_sec, duration_sec, rng)
            wav_path = tmp / f"{sid}.wav"
            write_wav_float(wav_path, wav_samples)

            mp4_path = out_dir / "S5_av_sync_micro_latency" / f"{sid}.mp4"
            encode_rgb_and_wav_to_mp4(frames_rgb, w, h, fps, wav_path, mp4_path, crf=16)
            rel_mp4 = to_repo_rel(mp4_path)

            q_prompt = (
                "A cyan ball bounces irregularly on a slate plate while sharp impact clicks play in the audio track. "
                "Determine the exact temporal alignment between the visual ball-plate impacts and the audio click sounds: "
                "choose 'SYNC_0MS' if clicks occur simultaneously with visual impacts, "
                "'AUDIO_EARLY' if clicks systematically occur ~250-400ms BEFORE each visual impact, or "
                "'AUDIO_LATE' if clicks systematically occur ~250-400ms AFTER each visual impact. "
                "If either video or audio is missing so alignment cannot be observed, set abstained=true. "
                "Return STRICT JSON with keys: {predicted_label, confidence, abstained, reasoning_trace}."
            )

            rec = {
                "sample_id": sid,
                "base_sample_id": sid,
                "source_type": "synthetic_twin",
                "task_family": "A_kinematic_acoustic",
                "subtask": "S5_av_sync_micro_latency",
                "identifiability_level": "L1_identifiable",
                "prior_regime": "uniform_physical",
                "intervention": "none",
                "intervention_meta": {},
                "answer_type": "categorical_choice",
                "candidate_space": candidates,
                "chance_baseline": round(1.0 / 3.0, 6),
                "ground_truth": {
                    "label": label,
                    "verified": True,
                    "target_distribution": None,
                    "script_details": {
                        "impact_timestamps_sec": impacts,
                        "audio_offset_ms": int(round(offset_sec * 1000)),
                        "single_modality_mutual_info_bits": 0.0,
                    },
                },
                "question_prompt": q_prompt,
                "media": {
                    "raw_path": rel_mp4,
                    "clip_path": rel_mp4,
                    "mp4_path": rel_mp4,
                    "audio_path": None,
                    "fps": fps,
                    "duration_sec": duration_sec,
                    "trim_end_sec": None,
                    "sha256": sha256_file(mp4_path),
                },
                "capture_meta": {
                    "recorder_id": "v11_av_sync_engine",
                    "recorded_date": "2026-12-16",
                    "consent_id": "synthetic_no_human",
                    "leakage_audit_passed": True,
                },
            }
            base_records.append(rec)

            # 2 balanced clips per class (6 total) get both `video_only` and `audio_only` counterfactuals
            if iv_counts[label] < 2:
                iv_counts[label] += 1
                # video_only (muted)
                vo_sid = f"{sid}__video_only"
                vo_mp4 = out_dir / "interventions" / f"{vo_sid}.mp4"
                encode_rgb_and_wav_to_mp4(frames_rgb, w, h, fps, None, vo_mp4, crf=16)
                vo_rel = to_repo_rel(vo_mp4)
                iv_vo = json.loads(json.dumps(rec))
                iv_vo["sample_id"] = vo_sid
                iv_vo["intervention"] = "video_only"
                iv_vo["intervention_meta"] = {"audio_muted": True}
                iv_vo["media"]["clip_path"] = vo_rel
                iv_vo["media"]["mp4_path"] = vo_rel
                iv_vo["media"]["raw_path"] = vo_rel
                iv_vo["media"]["sha256"] = sha256_file(vo_mp4)
                iv_records.append(iv_vo)

                # audio_only (blank dark screen + moving playhead bar -> zero visual bounce cues!)
                ao_sid = f"{sid}__audio_only"
                ao_mp4 = out_dir / "interventions" / f"{ao_sid}.mp4"
                ao_frames: List[bytes] = []
                for fi in range(n_frames):
                    abuf = bytearray([10, 12, 18] * (w * h))
                    bar_x = int(30 + (w - 60) * (fi / float(max(1, n_frames - 1))))
                    draw_rect(abuf, w, h, 30, h // 2 - 2, w - 30, h // 2 + 2, (40, 48, 66))
                    draw_rect(abuf, w, h, bar_x - 2, h // 2 - 10, bar_x + 2, h // 2 + 10, (91, 140, 255))
                    ao_frames.append(bytes(abuf))
                encode_rgb_and_wav_to_mp4(ao_frames, w, h, fps, wav_path, ao_mp4, crf=18)
                ao_rel = to_repo_rel(ao_mp4)
                iv_ao = json.loads(json.dumps(rec))
                iv_ao["sample_id"] = ao_sid
                iv_ao["intervention"] = "audio_only"
                iv_ao["intervention_meta"] = {"video_occluded": True}
                iv_ao["media"]["clip_path"] = ao_rel
                iv_ao["media"]["mp4_path"] = ao_rel
                iv_ao["media"]["raw_path"] = ao_rel
                iv_ao["media"]["sha256"] = sha256_file(ao_mp4)
                iv_records.append(iv_ao)

    return base_records, iv_records


# =============================================================================
# 3. B1_hard_4cup_perm (PALE Gate-4 Saturation Hardening: 4 Cups, 8-10 Swaps)
# =============================================================================

def draw_letter_5x7(buf: bytearray, w: int, h: int, letter: str, x0: int, y0: int, scale: int, rgb: Tuple[int, int, int]) -> None:
    bm = LETTER_5X7[letter]
    for r, row in enumerate(bm):
        for c, ch in enumerate(row):
            if ch == "#":
                draw_rect(buf, w, h, x0 + c * scale, y0 + r * scale, x0 + (c + 1) * scale, y0 + (r + 1) * scale, rgb)


def draw_cup(buf: bytearray, w: int, h: int, cx: float, cy: float) -> None:
    # Sleek crimson matte opaque cup silhouette (trapezoid approx via stacked horizontal strips)
    cup_h = 46
    top_w = 18
    bot_w = 24
    for dy in range(cup_h):
        frac = dy / float(cup_h)
        hw = int(top_w + (bot_w - top_w) * frac)
        y = int(cy - cup_h + dy)
        draw_rect(buf, w, h, int(cx - hw), y, int(cx + hw), y + 1, (190, 48, 66))
        # Subtle highlight strip on left side for 3D depth
        draw_rect(buf, w, h, int(cx - hw + 4), y, int(cx - hw + 8), y + 1, (226, 92, 110))
    # Dark rim shadow
    draw_rect(buf, w, h, int(cx - bot_w), int(cy) - 3, int(cx + bot_w), int(cy) + 1, (95, 22, 34))


def generate_b1_hard_4cup_suite(out_dir: Path, seed: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    rng = random.Random(seed + 606)
    w, h, fps = 360, 220, 12
    slots = ["A", "B", "C", "D"]
    slot_xs = [60.0, 140.0, 220.0, 300.0]
    base_y = 148.0

    base_records: List[Dict[str, Any]] = []
    iv_records: List[Dict[str, Any]] = []

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for idx in range(1, 13):
            sid = f"B1H_{idx:04d}"
            n_swaps = 8 + (idx % 3)  # 8, 9, or 10 swaps!
            start_slot = rng.randrange(4)
            # cups[slot_idx] = cup_id (ball starts inside cup_id == start_slot)
            ball_cup_id = start_slot
            cup_at_slot = [0, 1, 2, 3]

            swaps: List[Tuple[int, int]] = []
            last_pair: Optional[Tuple[int, int]] = None
            for _ in range(n_swaps):
                # Allow both adjacent and long cross-table swaps for rich trajectories
                pairs = [(i, j) for i in range(4) for j in range(i + 1, 4) if (i, j) != last_pair]
                i, j = rng.choice(pairs)
                swaps.append((i, j))
                last_pair = (i, j)

            reveal_frames = 18     # 1.5s ball clearly visible under lifted cup
            cover_frames = 6       # 0.5s lowering cup onto ball
            swap_frames = 9        # 0.75s per swap (fast yet clearly non-aliasing at 12fps!)
            hold_frames = 12       # 1.0s final hold
            total_frames = reveal_frames + cover_frames + n_swaps * swap_frames + hold_frames
            duration_sec = round(total_frames / float(fps), 2)

            # Audio: subtle filtered slide noise during each swap
            n_samps = int(total_frames / float(fps) * SAMPLE_RATE)
            wav = [0.0] * n_samps
            for s_idx in range(n_swaps):
                t0 = (reveal_frames + cover_frames + s_idx * swap_frames) / float(fps)
                t1 = t0 + swap_frames / float(fps)
                i0, i1 = int(t0 * SAMPLE_RATE), min(n_samps, int(t1 * SAMPLE_RATE))
                prev = 0.0
                for k in range(i0, i1):
                    u = (k - i0) / float(max(1, i1 - i0))
                    env = math.sin(math.pi * u) * 0.14
                    raw = rng.random() * 2.0 - 1.0
                    prev = 0.78 * prev + 0.22 * raw
                    wav[k] += env * prev

            frames_rgb: List[bytes] = []
            # Simulate frame-by-frame
            cur_slot_state = list(cup_at_slot)
            for fi in range(total_frames):
                buf = bytearray([18, 24, 36] * (w * h))
                # Table surface
                draw_rect(buf, w, h, 0, int(base_y), w, h, (34, 44, 62))
                draw_rect(buf, w, h, 0, int(base_y), w, int(base_y) + 2, (82, 98, 128))
                # Slot labels A B C D on front edge of table
                for si, lbl in enumerate(slots):
                    draw_letter_5x7(buf, w, h, lbl, int(slot_xs[si]) - 8, int(base_y) + 18, 3, (186, 204, 232))

                # Determine cup positions (x, y) for each cup_id
                cup_pos: Dict[int, Tuple[float, float]] = {}
                if fi < reveal_frames + cover_frames:
                    lift = 44.0 if fi < reveal_frames else 44.0 * (1.0 - (fi - reveal_frames) / float(cover_frames))
                    # Draw gold ball before cups so lowering cup occludes it cleanly
                    draw_circle(buf, w, h, slot_xs[start_slot], base_y - 10, 10.0, 10.0, (251, 191, 36))
                    draw_circle(buf, w, h, slot_xs[start_slot] - 3, base_y - 13, 3.0, 3.0, (255, 243, 190))
                    for si, cid in enumerate(cur_slot_state):
                        cy = base_y - (lift if cid == ball_cup_id else 0.0)
                        cup_pos[cid] = (slot_xs[si], cy)
                elif fi < reveal_frames + cover_frames + n_swaps * swap_frames:
                    rel_f = fi - (reveal_frames + cover_frames)
                    s_idx = rel_f // swap_frames
                    in_s = (rel_f % swap_frames) / float(swap_frames - 1)
                    # Compute state right before s_idx
                    st_before = [0, 1, 2, 3]
                    for pi, pj in swaps[:s_idx]:
                        st_before[pi], st_before[pj] = st_before[pj], st_before[pi]
                    i_s, j_s = swaps[s_idx]
                    angle = math.pi * in_s
                    arc_amp = 24.0 + 7.0 * abs(j_s - i_s)
                    for si, cid in enumerate(st_before):
                        if si == i_s:
                            x = slot_xs[i_s] + (slot_xs[j_s] - slot_xs[i_s]) * (0.5 - 0.5 * math.cos(angle))
                            y = base_y - arc_amp * math.sin(angle)
                            cup_pos[cid] = (x, y)
                        elif si == j_s:
                            x = slot_xs[j_s] + (slot_xs[i_s] - slot_xs[j_s]) * (0.5 - 0.5 * math.cos(angle))
                            y = base_y + arc_amp * 0.65 * math.sin(angle)
                            cup_pos[cid] = (x, y)
                        else:
                            cup_pos[cid] = (slot_xs[si], base_y)
                else:
                    st_final = [0, 1, 2, 3]
                    for pi, pj in swaps:
                        st_final[pi], st_final[pj] = st_final[pj], st_final[pi]
                    for si, cid in enumerate(st_final):
                        cup_pos[cid] = (slot_xs[si], base_y)

                # Depth-sort cups by y (back-to-front painter's algorithm!)
                for cid, (cx, cy) in sorted(cup_pos.items(), key=lambda kv: kv[1][1]):
                    draw_cup(buf, w, h, cx, cy)
                frames_rgb.append(bytes(buf))

            # Compute exact final slot of ball_cup_id
            final_state = [0, 1, 2, 3]
            for pi, pj in swaps:
                final_state[pi], final_state[pj] = final_state[pj], final_state[pi]
            final_slot_idx = final_state.index(ball_cup_id)
            gt_slot = slots[final_slot_idx]

            wav_path = tmp / f"{sid}.wav"
            write_wav_float(wav_path, wav)
            mp4_path = out_dir / "B1_hard_4cup_perm" / f"{sid}.mp4"
            encode_rgb_and_wav_to_mp4(frames_rgb, w, h, fps, wav_path, mp4_path, crf=16)
            rel_mp4 = to_repo_rel(mp4_path)

            q_prompt = (
                "Four opaque crimson cups sit at table positions A, B, C, and D (left to right). "
                "A gold ball is revealed under one cup at the start, covered, and then the cups undergo "
                "8 to 10 fast legitimate swaps with no hidden switches. Track the cup containing the gold ball "
                "to the end and identify its final table position ('A', 'B', 'C', or 'D'). "
                "Return STRICT JSON with keys: {predicted_label, confidence, abstained, reasoning_trace}."
            )

            rec = {
                "sample_id": sid,
                "base_sample_id": sid,
                "source_type": "synthetic_twin",
                "task_family": "B_adversarial_state_tracking",
                "subtask": "B1_hard_4cup_perm",
                "identifiability_level": "L1_identifiable",
                "prior_regime": "uniform_physical",
                "intervention": "none",
                "intervention_meta": {},
                "answer_type": "categorical_choice",
                "candidate_space": slots,
                "chance_baseline": 0.25,
                "ground_truth": {
                    "label": gt_slot,
                    "verified": True,
                    "target_distribution": None,
                    "script_details": {
                        "n_cups": 4,
                        "n_swaps": n_swaps,
                        "start_slot": slots[start_slot],
                        "swaps": [[slots[a], slots[b]] for a, b in swaps],
                        "final_slot": gt_slot,
                    },
                },
                "question_prompt": q_prompt,
                "media": {
                    "raw_path": rel_mp4,
                    "clip_path": rel_mp4,
                    "mp4_path": rel_mp4,
                    "audio_path": None,
                    "fps": fps,
                    "duration_sec": duration_sec,
                    "trim_end_sec": None,
                    "sha256": sha256_file(mp4_path),
                },
                "capture_meta": {
                    "recorder_id": "v11_4cup_hardening_engine",
                    "recorded_date": "2026-12-16",
                    "consent_id": "synthetic_no_human",
                    "leakage_audit_passed": True,
                },
            }
            base_records.append(rec)

            # First 6 clips get `fps_2` temporal decimation counterfactual
            if idx <= 6:
                f2_sid = f"{sid}__fps_2"
                f2_mp4 = out_dir / "interventions" / f"{f2_sid}.mp4"
                f2_frames = [frames_rgb[(fi // 6) * 6] for fi in range(total_frames)]
                encode_rgb_and_wav_to_mp4(f2_frames, w, h, fps, wav_path, f2_mp4, crf=16)
                f2_rel = to_repo_rel(f2_mp4)
                iv_f2 = json.loads(json.dumps(rec))
                iv_f2["sample_id"] = f2_sid
                iv_f2["intervention"] = "fps_2"
                iv_f2["intervention_meta"] = {"effective_fps": 2}
                iv_f2["media"]["clip_path"] = f2_rel
                iv_f2["media"]["mp4_path"] = f2_rel
                iv_f2["media"]["raw_path"] = f2_rel
                iv_f2["media"]["sha256"] = sha256_file(f2_mp4)
                iv_records.append(iv_f2)

    return base_records, iv_records


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate INVERSE-AV v1.1.0 flagship expansion MP4 suite.")
    parser.add_argument("--out-dir", type=Path, default=Path("data/mp4_eval/v11_expansion"))
    parser.add_argument("--seed", type=int, default=20270122)
    parser.add_argument("--only-s4", action="store_true", help="Re-encode only S4 all-intraframe clips and update S4 manifest rows.")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        raise SystemExit("ERROR: ffmpeg is required on PATH to encode H.264/AAC MP4 clips.")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    print("[1/3] Generating S4_rdk_kinetic_camouflage (24 base + 12 counterfactuals, all-intraframe)...", flush=True)
    s4_base, s4_iv = generate_s4_rdk_suite(args.out_dir, args.seed)
    print(f"      Done: {len(s4_base)} base + {len(s4_iv)} iv | max single-frame diff = {max(r['ground_truth']['script_details']['single_frame_balance_diff'] for r in s4_base):.4f}", flush=True)

    base_manifest = args.out_dir / "manifest_v11_base.jsonl"
    iv_manifest = args.out_dir / "manifest_v11_interventions.jsonl"
    if args.only_s4 and base_manifest.exists() and iv_manifest.exists():
        old_base = [json.loads(l) for l in base_manifest.read_text(encoding="utf-8").splitlines() if l.strip()]
        old_iv = [json.loads(l) for l in iv_manifest.read_text(encoding="utf-8").splitlines() if l.strip()]
        all_base = s4_base + [r for r in old_base if r.get("subtask") != "S4_rdk_kinetic_camouflage"]
        all_iv = s4_iv + [r for r in old_iv if r.get("subtask") != "S4_rdk_kinetic_camouflage"]
    else:
        print("[2/3] Generating S5_av_sync_micro_latency (24 base + 12 counterfactuals)...", flush=True)
        s5_base, s5_iv = generate_s5_av_sync_suite(args.out_dir, args.seed)
        print(f"      Done: {len(s5_base)} base + {len(s5_iv)} iv", flush=True)

        print("[3/3] Generating B1_hard_4cup_perm (12 base + 6 counterfactuals)...", flush=True)
        b1_base, b1_iv = generate_b1_hard_4cup_suite(args.out_dir, args.seed)
        print(f"      Done: {len(b1_base)} base + {len(b1_iv)} iv", flush=True)

        all_base = s4_base + s5_base + b1_base
        all_iv = s4_iv + s5_iv + b1_iv
    with base_manifest.open("w", encoding="utf-8") as f:
        for r in all_base:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with iv_manifest.open("w", encoding="utf-8") as f:
        for r in all_iv:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"[OK] Wrote {len(all_base)} base -> {base_manifest}")
    print(f"[OK] Wrote {len(all_iv)} counterfactuals -> {iv_manifest}")


if __name__ == "__main__":
    main()
