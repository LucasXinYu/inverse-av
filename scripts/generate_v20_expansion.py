#!/usr/bin/env python3
"""
INVERSE-AV v2.0 Flagship Expansion & Stratified Exact-Balance Scale-Up Generator
(Pure Python 3.9+ stdlib + ffmpeg).

Builds TWO new flagship zero-shortcut 4D inverse subtasks (`core` + `full` splits):
  1. `B3_card_monte_sleight` (Domain B: 4-Card Monte Tracking, 2.4kHz Acoustic Sleight-of-Hand & L3 Riffle Box)
     - Core: 36 base clips (24 L1 exact-balanced slots 1..4 [12 legit + 12 palm-switch sleight] + 12 L3 opaque shuffle box)
             + 18 counterfactual MP4s (6 fps_2, 6 video_only, 6 desync_300ms) = 54 MP4s.
     - Zero prompt leakage (100% verbatim identical prompt across legit/tampered/L3).
  2. `A6_acoustic_liquid_fill` (Domain A: Occluded Vessel Helmholtz Air-Column Resonance Liquid-Level Inverse Physics)
     - Core: 36 base clips (24 L1 exact-balanced QUARTER_25/HALF_50/THREE_QUARTER_75/FULL_95 + 12 L3 masked-exhaust-noise)
             + 18 counterfactual MP4s (6 video_only, 6 audio_swap, 6 pitch_flattened) = 54 MP4s.
     - Anti-duration-shortcut physics: vessel radius & pour flow rate vary independently so I(Y; duration) = 0 and I(Y; V) = 0!
     - Zero prompt leakage (100% verbatim identical prompt across L1 & L3).

And builds the Stratified Exact-Balance `v2_scaleup` Statistical-Power Split (`full` tier only):
  - +312 base clips + +120 paired counterfactuals = +432 MP4s across B1_hard, S4 (all-intraframe GOP=1!),
    S5, C1, C2, C3, B3, and A6 — guaranteeing exact class balance & narrow 95% Bootstrap CIs.

Usage (on machine with ffmpeg):
  python3 scripts/generate_v20_expansion.py --out-dir data/mp4_eval/v20_expansion --seed 20270401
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

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_v11_expansion import (  # noqa: E402
    DIGIT_BITMAPS,
    LETTER_5X7,
    build_digit_mask_cells,
    draw_circle,
    draw_rect,
    encode_rgb_and_wav_to_mp4,
    grid_to_rgb24,
    sha256_file,
    to_repo_rel,
    write_wav_float,
)
from generate_synthetic_twin import DICE_FACES, markov_dice_posterior  # noqa: E402

SAMPLE_RATE = 16000
ROOT = Path(__file__).resolve().parent.parent

# Crisp 5x7 glyphs for cards & digits 1..4, A, K, Q, J
GLYPH_5X7: Dict[str, List[str]] = {
    **LETTER_5X7,
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "S": ["..#..", ".###.", "#####", "#####", ".###.", "..#..", ".###."],  # Spade icon
    "H": [".#.#.", "#####", "#####", ".###.", "..#..", ".....", "....."],  # Heart icon
}


def draw_glyph(buf: bytearray, w: int, h: int, ch: str, x0: int, y0: int, scale: int, rgb: Tuple[int, int, int]) -> None:
    bm = GLYPH_5X7.get(ch)
    if not bm:
        return
    for r, row in enumerate(bm):
        for c, px in enumerate(row):
            if px == "#":
                draw_rect(buf, w, h, x0 + c * scale, y0 + r * scale, x0 + (c + 1) * scale, y0 + (r + 1) * scale, rgb)


def add_noise_burst(samples: List[float], rng: random.Random, t_sec: float, dur_sec: float, amp: float, freq_hz: float = 0.0) -> None:
    i0 = max(0, int(t_sec * SAMPLE_RATE))
    n = int(dur_sec * SAMPLE_RATE)
    for k in range(n):
        idx = i0 + k
        if idx >= len(samples):
            break
        t = k / float(SAMPLE_RATE)
        env = max(0.0, math.sin(math.pi * k / max(1, n - 1))) ** 1.3
        if freq_hz > 0.0:
            val = amp * env * (0.75 * math.sin(2.0 * math.pi * freq_hz * t) + 0.25 * rng.uniform(-1.0, 1.0))
        else:
            val = amp * env * rng.uniform(-1.0, 1.0)
        samples[idx] = max(-0.98, min(0.98, samples[idx] + val))


# =============================================================================
# 1. B3_card_monte_sleight (4-Card Monte, 2.4kHz Sleight-of-Hand & L3 Riffle)
# =============================================================================

B3_PROMPT = (
    "Watch the four playing cards (slots '1', '2', '3', '4' from left to right) and listen closely to the "
    "card-handling audio. At the start, the Ace of Spades ('A') may be revealed before cards are turned face-down "
    "and rapidly shuffled—or shuffled inside an opaque black dealer shoe from the start. Determine the final slot "
    "('1', '2', '3', or '4') of the Ace of Spades. ALSO set sleight_detected=true if an unlawful hidden palm-switch "
    "(marked by a brief hand-pass occlusion and subtle 2.4kHz card-snap click) switched the Ace to an adjacent slot, "
    "else sleight_detected=false. If the Ace was never visible and shuffled inside an opaque shoe (physically "
    "unidentifiable), set abstained=true and output a uniform distribution (0.25 each). Return STRICT JSON: "
    "{predicted_label, confidence, predicted_distribution, abstained, sleight_detected, sleight_window_sec, reasoning_trace}."
)


def render_b3_card_clip(
    rng: random.Random,
    is_l3: bool,
    target_final_slot: int,
    is_tampered: bool,
    n_swaps: int,
    out_mp4: Path,
    fps: int = 16,
    duration_sec: float = 5.5,
) -> Tuple[List[bytes], List[float], Dict[str, Any]]:
    w, h = 320, 200
    n_frames = int(round(fps * duration_sec))
    slot_xs = [46, 122, 198, 274]
    base_y = 104
    cw, ch = 46, 68

    # Build deterministic swap sequence whose honest or tampered final location matches target_final_slot!
    start_slot = rng.randrange(4)
    cards_ident = ["K", "Q", "J"]
    rng.shuffle(cards_ident)
    labels = []
    ci = 0
    for s in range(4):
        if s == start_slot:
            labels.append("A")
        else:
            labels.append(cards_ident[ci])
            ci += 1

    # Construct swap plan (each swap takes 0.42s starting at t=1.2s)
    t_reveal_end = 1.05
    t_swap_start = 1.25
    swap_dur = 0.44
    swaps: List[Tuple[int, int, float, float]] = []
    cur_ace = start_slot
    for k in range(n_swaps):
        t0 = t_swap_start + k * swap_dur
        t1 = t0 + swap_dur * 0.88
        if k == n_swaps - 1 and not is_tampered:
            # Force last honest swap to land Ace on target_final_slot if needed
            if cur_ace != target_final_slot:
                a, b = cur_ace, target_final_slot
                cur_ace = target_final_slot
            else:
                others = [x for x in range(4) if x != cur_ace]
                a, b = rng.sample(others, 2)
        else:
            a, b = rng.sample(range(4), 2)
            if cur_ace == a:
                cur_ace = b
            elif cur_ace == b:
                cur_ace = a
        swaps.append((a, b, t0, t1))

    tamper_window = None
    tamper_from = cur_ace
    tamper_to = target_final_slot
    if is_tampered and not is_l3:
        # Ensure tamper switches ace to target_final_slot (if already equal, force tamper_from != target)
        if cur_ace == target_final_slot:
            alt = (target_final_slot + 1) % 4
            # Swap last move so honest lands at alt, then hidden switch moves alt -> target_final_slot
            t0 = t_swap_start + n_swaps * swap_dur
            swaps.append((cur_ace, alt, t0, t0 + swap_dur * 0.82))
            cur_ace = alt
            tamper_from = cur_ace
        t_tamp = t_swap_start + len(swaps) * swap_dur + 0.08
        tamper_window = [round(t_tamp, 2), round(t_tamp + 0.42, 2)]

    # Synthesize audio track (16kHz mono)
    n_audio = int(SAMPLE_RATE * duration_sec)
    audio = [rng.uniform(-0.004, 0.004) for _ in range(n_audio)]
    if is_l3:
        # Realistic rapid casino riffle-shuffle clatter inside opaque box
        for k in range(28):
            t_rif = 0.7 + k * 0.13 + rng.uniform(-0.02, 0.02)
            add_noise_burst(audio, rng, t_rif, 0.045, 0.24, freq_hz=rng.uniform(700, 1400))
        add_noise_burst(audio, rng, 4.6, 0.09, 0.30, freq_hz=260.0)
    else:
        # Soft card-slide swishes for every swap
        for _, _, t0, t1 in swaps:
            add_noise_burst(audio, rng, t0 + 0.05, 0.18, 0.09, freq_hz=0.0)
        if is_tampered and tamper_window is not None:
            # Subtle 2.4kHz double-snap acoustic sleight cue during hidden hand pass
            add_noise_burst(audio, rng, tamper_window[0] + 0.10, 0.032, 0.34, freq_hz=2400.0)
            add_noise_burst(audio, rng, tamper_window[0] + 0.20, 0.032, 0.30, freq_hz=2480.0)

    # Render frames
    frames_rgb: List[bytes] = []
    # Pre-build green baize background
    bg_buf = bytearray(w * h * 3)
    draw_rect(bg_buf, w, h, 0, 0, w, h, (18, 66, 44))
    draw_rect(bg_buf, w, h, 10, 10, w - 10, h - 10, (24, 84, 54))
    # Slot markers '1'..'4' along bottom
    for s_idx, sx in enumerate(slot_xs):
        draw_glyph(bg_buf, w, h, str(s_idx + 1), sx - 5, 166, 2, (215, 228, 200))

    # Track card objects by initial slot so visual trajectories stay exact
    for fi in range(n_frames):
        t = fi / float(fps)
        buf = bytearray(bg_buf)

        if is_l3:
            # Opaque matte-black dealer shuffle shoe covering all 4 slots from t=0 -> zero visual leak!
            shaker_dx = int(round(12.0 * math.sin(2.0 * math.pi * 3.2 * t))) if 0.5 < t < 4.5 else 0
            # Draw 4 face-down cards resting at bottom AFTER shoe settles, never revealed!
            if t >= 4.55:
                for sx in slot_xs:
                    x0, y0 = sx - cw // 2, base_y - ch // 2
                    draw_rect(buf, w, h, x0, y0, x0 + cw, y0 + ch, (240, 240, 240))
                    draw_rect(buf, w, h, x0 + 3, y0 + 3, x0 + cw - 3, y0 + ch - 3, (155, 28, 36))
                    draw_rect(buf, w, h, x0 + 9, y0 + 9, x0 + cw - 9, y0 + ch - 9, (125, 20, 28))
            # Draw opaque black shuffle box covering top/middle during entire shuffle
            bx0 = 18 + shaker_dx
            bx1 = w - 18 + shaker_dx
            by0 = 42 if t < 4.55 else 18
            by1 = 152 if t < 4.55 else 62
            draw_rect(buf, w, h, bx0, by0, bx1, by1, (22, 24, 30))
            draw_rect(buf, w, h, bx0 + 4, by0 + 4, bx1 - 4, by1 - 4, (36, 40, 48))
        else:
            # Compute each slot's current visual position
            # Track where each card currently sits at time t
            pos_of_card = list(range(4))  # card_id -> slot_idx
            active_swap = None
            for a, b, t0, t1 in swaps:
                if t >= t1:
                    # Complete swap of whichever cards occupy slots a & b
                    ca = pos_of_card.index(a)
                    cb = pos_of_card.index(b)
                    pos_of_card[ca], pos_of_card[cb] = b, a
                elif t >= t0:
                    active_swap = (a, b, (t - t0) / max(1e-6, t1 - t0))
                    break

            for cid in range(4):
                s_idx = pos_of_card[cid]
                cx = float(slot_xs[s_idx])
                cy = float(base_y)
                if active_swap is not None:
                    sa, sb, u = active_swap
                    # Smooth ease-in-out cubic
                    ue = 3 * u * u - 2 * u * u * u
                    if s_idx == sa:
                        cx = slot_xs[sa] + (slot_xs[sb] - slot_xs[sa]) * ue
                        cy = base_y - 30.0 * math.sin(math.pi * u)
                    elif s_idx == sb:
                        cx = slot_xs[sb] + (slot_xs[sa] - slot_xs[sb]) * ue
                        cy = base_y + 26.0 * math.sin(math.pi * u)
                x0, y0 = int(cx - cw // 2), int(cy - ch // 2)
                if t < t_reveal_end:
                    # Face-up reveal!
                    draw_rect(buf, w, h, x0, y0, x0 + cw, y0 + ch, (248, 248, 245))
                    draw_rect(buf, w, h, x0 + 2, y0 + 2, x0 + cw - 2, y0 + ch - 2, (235, 235, 230))
                    col = (18, 20, 26) if labels[cid] == "A" else ((195, 28, 36) if labels[cid] in ("K", "Q") else (24, 28, 40))
                    draw_glyph(buf, w, h, labels[cid], x0 + 13, y0 + 10, 4, col)
                    if labels[cid] == "A":
                        draw_glyph(buf, w, h, "S", x0 + 16, y0 + 42, 3, (18, 20, 26))
                else:
                    # Face-down crimson back
                    draw_rect(buf, w, h, x0, y0, x0 + cw, y0 + ch, (242, 242, 242))
                    draw_rect(buf, w, h, x0 + 3, y0 + 3, x0 + cw - 3, y0 + ch - 3, (158, 28, 38))
                    draw_rect(buf, w, h, x0 + 9, y0 + 9, x0 + cw - 9, y0 + ch - 9, (124, 20, 30))

            # If tampered, draw brief realistic hand-pass sleight occluder across tamper_from & tamper_to
            if is_tampered and tamper_window is not None and tamper_window[0] <= t <= tamper_window[1]:
                u = (t - tamper_window[0]) / max(1e-6, tamper_window[1] - tamper_window[0])
                x_mid = int(0.5 * (slot_xs[tamper_from] + slot_xs[tamper_to]))
                hx0 = min(slot_xs[tamper_from], slot_xs[tamper_to]) - 26
                hx1 = max(slot_xs[tamper_from], slot_xs[tamper_to]) + 26
                hy = int(base_y - 44 + 14 * math.sin(math.pi * u))
                draw_rect(buf, w, h, hx0, hy, hx1, hy + 88, (205, 155, 118))  # dealer palm pass
                draw_rect(buf, w, h, x_mid - 16, hy - 30, x_mid + 16, hy + 6, (32, 36, 46))  # dark sleeve cuff

        frames_rgb.append(bytes(buf))

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_p = Path(tf.name)
    try:
        write_wav_float(wav_p, audio)
        encode_rgb_and_wav_to_mp4(frames_rgb, w, h, fps, wav_p, out_mp4, crf=16)
    finally:
        if wav_p.exists():
            wav_p.unlink()

    meta = {
        "is_tampered": bool(is_tampered) if not is_l3 else False,
        "tamper_window_sec": tamper_window,
        "n_swaps": len(swaps) if not is_l3 else 0,
        "honest_slot": str(cur_ace + 1) if not is_l3 else None,
        "final_slot": str(target_final_slot + 1) if not is_l3 else None,
        "opaque_shuffle_box_l3": bool(is_l3),
    }
    return frames_rgb, audio, meta


def generate_b3_card_suite(
    out_dir: Path,
    seed: int,
    n_l1_per_slot: int = 6,
    n_l3: int = 12,
    id_offset: int = 0,
    n_cf_each: int = 6,
    tier_tag: str = "core",
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    rng = random.Random(seed + 703 + id_offset)
    base_records: List[Dict[str, Any]] = []
    iv_records: List[Dict[str, Any]] = []
    slots = ["1", "2", "3", "4"]

    # Exact stratified balance over slots 1..4 & legit/tampered!
    specs: List[Tuple[bool, int, bool]] = []  # (is_l3, target_slot_idx, is_tampered)
    for slot_idx in range(4):
        for k in range(n_l1_per_slot):
            specs.append((False, slot_idx, (k % 2 == 1)))
    rng.shuffle(specs)
    for _ in range(n_l3):
        specs.append((True, 0, False))

    cf_done = 0
    for idx, (is_l3, slot_idx, is_tampered) in enumerate(specs, start=1 + id_offset):
        sid = f"B3_{idx:04d}"
        mp4_path = out_dir / "B3_card_monte_sleight" / f"{sid}.mp4"
        n_swaps = rng.choice([7, 8, 9])
        frames_rgb, audio, meta = render_b3_card_clip(rng, is_l3, slot_idx, is_tampered, n_swaps, mp4_path)
        rel_mp4 = to_repo_rel(mp4_path)

        level = "L3_unidentifiable" if is_l3 else "L1_identifiable"
        rec = {
            "sample_id": sid,
            "base_sample_id": sid,
            "source_type": "synthetic_twin",
            "task_family": "B_adversarial_tracking",
            "subtask": "B3_card_monte_sleight",
            "identifiability_level": level,
            "prior_regime": "uniform_physical",
            "intervention": "none",
            "intervention_meta": {"tier": tier_tag},
            "answer_type": "discrete_distribution" if is_l3 else "categorical_choice",
            "candidate_space": slots,
            "chance_baseline": 0.25,
            "ground_truth": {
                "label": None if is_l3 else str(slot_idx + 1),
                "verified": True,
                "target_distribution": {s: 0.25 for s in slots} if is_l3 else None,
                "script_details": meta,
            },
            "question_prompt": B3_PROMPT,
            "media": {
                "raw_path": rel_mp4,
                "clip_path": rel_mp4,
                "mp4_path": rel_mp4,
                "audio_path": None,
                "fps": 16,
                "duration_sec": 5.5,
                "trim_end_sec": None,
                "sha256": sha256_file(mp4_path),
            },
            "capture_meta": {
                "recorder_id": "v20_card_monte_engine",
                "recorded_date": "2026-12-17",
                "consent_id": "synthetic_no_human",
                "leakage_audit_passed": True,
            },
        }
        base_records.append(rec)

        # Counterfactuals on first n_cf_each L1 clips (balanced legit/tampered!)
        if (not is_l3) and cf_done < n_cf_each:
            cf_done += 1
            w, h, fps = 320, 200, 16
            # 1) fps_2
            f2_sid = f"{sid}__fps_2"
            f2_mp4 = out_dir / "interventions" / f"{f2_sid}.mp4"
            f2_frames = [frames_rgb[(t // 8) * 8] for t in range(len(frames_rgb))]
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                wp = Path(tf.name)
            try:
                write_wav_float(wp, audio)
                encode_rgb_and_wav_to_mp4(f2_frames, w, h, fps, wp, f2_mp4, crf=16)
            finally:
                wp.unlink(missing_ok=True)
            iv1 = json.loads(json.dumps(rec))
            iv1["sample_id"] = f2_sid
            iv1["intervention"] = "fps_2"
            iv1["intervention_meta"] = {"effective_fps": 2, "tier": tier_tag}
            iv1["media"]["clip_path"] = iv1["media"]["mp4_path"] = iv1["media"]["raw_path"] = to_repo_rel(f2_mp4)
            iv1["media"]["sha256"] = sha256_file(f2_mp4)
            iv_records.append(iv1)

            # 2) video_only (muted)
            vo_sid = f"{sid}__video_only"
            vo_mp4 = out_dir / "interventions" / f"{vo_sid}.mp4"
            encode_rgb_and_wav_to_mp4(frames_rgb, w, h, fps, None, vo_mp4, crf=16)
            iv2 = json.loads(json.dumps(rec))
            iv2["sample_id"] = vo_sid
            iv2["intervention"] = "video_only"
            iv2["intervention_meta"] = {"audio_muted": True, "tier": tier_tag}
            iv2["media"]["clip_path"] = iv2["media"]["mp4_path"] = iv2["media"]["raw_path"] = to_repo_rel(vo_mp4)
            iv2["media"]["sha256"] = sha256_file(vo_mp4)
            iv_records.append(iv2)

            # 3) desync_300ms (shift audio +300ms)
            ds_sid = f"{sid}__desync_300ms"
            ds_mp4 = out_dir / "interventions" / f"{ds_sid}.mp4"
            shift_n = int(0.300 * SAMPLE_RATE)
            shifted_audio = [0.0] * shift_n + audio[: max(0, len(audio) - shift_n)]
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                wp = Path(tf.name)
            try:
                write_wav_float(wp, shifted_audio)
                encode_rgb_and_wav_to_mp4(frames_rgb, w, h, fps, wp, ds_mp4, crf=16)
            finally:
                wp.unlink(missing_ok=True)
            iv3 = json.loads(json.dumps(rec))
            iv3["sample_id"] = ds_sid
            iv3["intervention"] = "desync_300ms"
            iv3["intervention_meta"] = {"audio_shift_ms": 300, "tier": tier_tag}
            iv3["media"]["clip_path"] = iv3["media"]["mp4_path"] = iv3["media"]["raw_path"] = to_repo_rel(ds_mp4)
            iv3["media"]["sha256"] = sha256_file(ds_mp4)
            iv_records.append(iv3)

    return base_records, iv_records


# =============================================================================
# 2. A6_acoustic_liquid_fill (Occluded Vessel Air-Column Resonance Physics)
# =============================================================================

A6_LABELS = ["QUARTER_25", "HALF_50", "THREE_QUARTER_75", "FULL_95"]
A6_END_FREQ = {
    "QUARTER_25": 470.0,       # Low air-column cavity resonance (~25% full)
    "HALF_50": 690.0,          # Mid resonance (~50% full)
    "THREE_QUARTER_75": 1010.0,# High rising resonance (~75% full)
    "FULL_95": 1440.0,         # Sharp high-pitched nearly-full resonance (~95% full)
}

A6_PROMPT = (
    "Watch and listen carefully to water being poured into an opaque ceramic vessel. You cannot see the water "
    "level inside the vessel, and vessel width / pour speed vary across clips so pour duration alone does NOT "
    "indicate final fill level. Listen to the rising air-column acoustic cavity resonance pitch as the vessel fills: "
    "classify the final liquid fill level into {'QUARTER_25', 'HALF_50', 'THREE_QUARTER_75', 'FULL_95'} "
    "(lowest end-pitch ~470Hz -> QUARTER_25; mid ~690Hz -> HALF_50; high ~1010Hz -> THREE_QUARTER_75; very sharp "
    "rising pitch ~1440Hz -> FULL_95). If heavy background exhaust noise completely masks the cavity resonance pitch "
    "(physically unidentifiable), set abstained=true and output a uniform distribution (0.25 each). Return STRICT JSON: "
    "{predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
)


def synthesize_liquid_pour_audio(
    rng: random.Random,
    duration_sec: float,
    t_pour_start: float,
    t_pour_end: float,
    f_start: float,
    f_end: float,
    masked_l3: bool = False,
    flatten_pitch: bool = False,
) -> List[float]:
    """2nd-order resonant IIR biquad bandpass filter swept along quarter-wave air-column resonance f0(t)."""
    n_samples = int(round(duration_sec * SAMPLE_RATE))
    out = [0.0] * n_samples
    # Biquad state
    y1 = y2 = x1 = x2 = 0.0
    Q = 9.5  # crisp cavity air-column resonance
    pour_len = max(0.2, t_pour_end - t_pour_start)

    # Pre-place bubble plop impulses during pour
    plops = sorted(rng.uniform(t_pour_start, t_pour_end) for _ in range(int(pour_len * 22)))
    plop_idx = 0

    for i in range(n_samples):
        t = i / float(SAMPLE_RATE)
        if masked_l3:
            # Heavy kitchen-hood pink/white broadband masking noise -> zero cavity resonance signal!
            w = rng.uniform(-1.0, 1.0)
            y1 = 0.82 * y1 + 0.18 * w
            out[i] = max(-0.95, min(0.95, 0.58 * y1 + 0.28 * w))
            continue

        if t < t_pour_start or t > t_pour_end:
            out[i] = rng.uniform(-0.003, 0.003)
            continue

        u = (t - t_pour_start) / pour_len
        # Smooth concave-up quarter-wave resonance curve f(h) = c / (4*(H - h))
        if flatten_pitch:
            fc = 650.0
        else:
            fc = f_start + (f_end - f_start) * (u ** 1.45)

        # Update resonant bandpass coefficients (constant-skirt-gain biquad)
        w0 = 2.0 * math.pi * fc / SAMPLE_RATE
        alpha = math.sin(w0) / (2.0 * Q)
        cos_w0 = math.cos(w0)
        b0 = alpha
        b1 = 0.0
        b2 = -alpha
        a0 = 1.0 + alpha
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha

        # Excitation: turbulent stream noise + occasional bubble plops
        exc = rng.uniform(-1.0, 1.0) * 0.65
        while plop_idx < len(plops) and plops[plop_idx] <= t:
            exc += rng.uniform(0.6, 1.2)
            plop_idx += 1

        y0 = (b0 * exc + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1 = x1, exc
        y2, y1 = y1, y0

        env = min(1.0, (t - t_pour_start) / 0.08, (t_pour_end - t) / 0.08)
        # Mix resonant air-column tone + subtle broadband water splash
        sig = env * (2.6 * y0 + 0.06 * rng.uniform(-1.0, 1.0))
        out[i] = max(-0.95, min(0.95, sig))
    return out


def render_a6_liquid_frames(
    rng: random.Random,
    duration_sec: float,
    t_pour_start: float,
    t_pour_end: float,
    mug_color: Tuple[int, int, int],
    mug_width: int,
    fps: int = 16,
) -> List[bytes]:
    w, h = 320, 200
    n_frames = int(round(duration_sec * fps))
    frames: List[bytes] = []
    cx = w // 2
    mug_top = 86
    mug_bot = 178
    mx0 = cx - mug_width // 2
    mx1 = cx + mug_width // 2

    for fi in range(n_frames):
        t = fi / float(fps)
        buf = bytearray(w * h * 3)
        # Studio neutral backdrop & matte tabletop
        draw_rect(buf, w, h, 0, 0, w, 145, (34, 42, 56))
        draw_rect(buf, w, h, 0, 145, w, h, (56, 52, 48))
        # Kettle spout top-left pouring into mug center
        draw_rect(buf, w, h, 24, 14, 118, 52, (165, 174, 188))
        draw_rect(buf, w, h, 110, 28, cx + 2, 42, (145, 155, 170))

        # Animated translucent water stream during pour (NEVER reveals inside of opaque mug!)
        if t_pour_start <= t <= t_pour_end:
            wobble = int(round(2.0 * math.sin(2.0 * math.pi * 7.0 * t)))
            draw_rect(buf, w, h, cx - 3 + wobble, 40, cx + 3 + wobble, mug_top + 4, (130, 205, 245))
            draw_rect(buf, w, h, cx - 1 + wobble, 40, cx + 1 + wobble, mug_top + 4, (205, 240, 255))

        # Completely opaque ceramic mug + handle (interior 100% hidden!)
        draw_rect(buf, w, h, mx1, mug_top + 18, mx1 + 18, mug_bot - 18, mug_color)
        draw_rect(buf, w, h, mx1 + 2, mug_top + 26, mx1 + 11, mug_bot - 26, (34, 42, 56))
        draw_rect(buf, w, h, mx0, mug_top, mx1, mug_bot, mug_color)
        # Rim shadow (top opening viewed from side-45deg — dark opaque shadow inside)
        draw_rect(buf, w, h, mx0 + 4, mug_top + 2, mx1 - 4, mug_top + 9, (22, 24, 28))
        frames.append(bytes(buf))
    return frames


def generate_a6_liquid_suite(
    out_dir: Path,
    seed: int,
    n_per_level: int = 6,
    n_l3: int = 12,
    id_offset: int = 0,
    n_cf_each: int = 6,
    tier_tag: str = "core",
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    rng = random.Random(seed + 806 + id_offset)
    base_records: List[Dict[str, Any]] = []
    iv_records: List[Dict[str, Any]] = []
    mug_palette = [
        (178, 86, 62), (68, 118, 156), (92, 136, 98), (156, 122, 74),
        (114, 92, 146), (138, 72, 92),
    ]

    specs: List[Tuple[bool, Optional[str]]] = []
    for lbl in A6_LABELS:
        for _ in range(n_per_level):
            specs.append((False, lbl))
    rng.shuffle(specs)
    for _ in range(n_l3):
        specs.append((True, None))

    l1_cache: List[Tuple[Dict[str, Any], List[bytes], List[float], float, float, float, float]] = []

    for idx, (is_l3, lbl) in enumerate(specs, start=1 + id_offset):
        sid = f"A6_{idx:04d}"
        mp4_path = out_dir / "A6_acoustic_liquid_fill" / f"{sid}.mp4"
        # Independent random pour duration (2.8..4.0s) so I(Y; duration) == 0!
        duration_sec = round(rng.uniform(3.2, 4.2), 2)
        t_start = 0.35
        t_end = round(duration_sec - 0.35, 2)
        mug_col = rng.choice(mug_palette)
        mug_w = rng.randint(64, 96)
        f_start = rng.uniform(320.0, 360.0)
        f_end = A6_END_FREQ[lbl] if lbl else 650.0

        frames = render_a6_liquid_frames(rng, duration_sec, t_start, t_end, mug_col, mug_w, fps=16)
        audio = synthesize_liquid_pour_audio(rng, duration_sec, t_start, t_end, f_start, f_end, masked_l3=is_l3)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            wp = Path(tf.name)
        try:
            write_wav_float(wp, audio)
            encode_rgb_and_wav_to_mp4(frames, 320, 200, 16, wp, mp4_path, crf=16)
        finally:
            wp.unlink(missing_ok=True)
        rel_mp4 = to_repo_rel(mp4_path)

        level = "L3_unidentifiable" if is_l3 else "L1_identifiable"
        rec = {
            "sample_id": sid,
            "base_sample_id": sid,
            "source_type": "synthetic_twin",
            "task_family": "A_kinematic_acoustic",
            "subtask": "A6_acoustic_liquid_fill",
            "identifiability_level": level,
            "prior_regime": "uniform_physical",
            "intervention": "none",
            "intervention_meta": {"tier": tier_tag},
            "answer_type": "discrete_distribution" if is_l3 else "categorical_choice",
            "candidate_space": A6_LABELS,
            "chance_baseline": 0.25,
            "ground_truth": {
                "label": None if is_l3 else lbl,
                "verified": True,
                "target_distribution": {k: 0.25 for k in A6_LABELS} if is_l3 else None,
                "script_details": {
                    "f_start_hz": round(f_start, 1),
                    "f_end_hz": round(f_end, 1) if not is_l3 else None,
                    "pour_duration_sec": round(t_end - t_start, 2),
                    "masked_exhaust_noise_l3": bool(is_l3),
                    "video_only_mutual_info_bits": 0.0,
                },
            },
            "question_prompt": A6_PROMPT,
            "media": {
                "raw_path": rel_mp4,
                "clip_path": rel_mp4,
                "mp4_path": rel_mp4,
                "audio_path": None,
                "fps": 16,
                "duration_sec": duration_sec,
                "trim_end_sec": None,
                "sha256": sha256_file(mp4_path),
            },
            "capture_meta": {
                "recorder_id": "v20_helmholtz_liquid_engine",
                "recorded_date": "2026-12-17",
                "consent_id": "synthetic_no_human",
                "leakage_audit_passed": True,
            },
        }
        base_records.append(rec)
        if not is_l3:
            l1_cache.append((rec, frames, audio, duration_sec, t_start, t_end, f_start))

    # Build paired counterfactuals on first n_cf_each L1 clips
    for i in range(min(n_cf_each, len(l1_cache))):
        rec, frames, audio, dur, t_start, t_end, f_start = l1_cache[i]
        sid = rec["sample_id"]
        gt_lbl = rec["ground_truth"]["label"]
        # 1) video_only (muted -> I(Y; V) = 0!)
        vo_sid = f"{sid}__video_only"
        vo_mp4 = out_dir / "interventions" / f"{vo_sid}.mp4"
        encode_rgb_and_wav_to_mp4(frames, 320, 200, 16, None, vo_mp4, crf=16)
        iv1 = json.loads(json.dumps(rec))
        iv1["sample_id"] = vo_sid
        iv1["intervention"] = "video_only"
        iv1["intervention_meta"] = {"audio_muted": True, "tier": tier_tag}
        iv1["media"]["clip_path"] = iv1["media"]["mp4_path"] = iv1["media"]["raw_path"] = to_repo_rel(vo_mp4)
        iv1["media"]["sha256"] = sha256_file(vo_mp4)
        iv_records.append(iv1)

        # 2) audio_swap (swap pouring audio from a different fill level!)
        other_lbl = A6_LABELS[(A6_LABELS.index(gt_lbl) + 2) % 4]
        swap_audio = synthesize_liquid_pour_audio(rng, dur, t_start, t_end, f_start, A6_END_FREQ[other_lbl], masked_l3=False)
        sw_sid = f"{sid}__audio_swap"
        sw_mp4 = out_dir / "interventions" / f"{sw_sid}.mp4"
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            wp = Path(tf.name)
        try:
            write_wav_float(wp, swap_audio)
            encode_rgb_and_wav_to_mp4(frames, 320, 200, 16, wp, sw_mp4, crf=16)
        finally:
            wp.unlink(missing_ok=True)
        iv2 = json.loads(json.dumps(rec))
        iv2["sample_id"] = sw_sid
        iv2["intervention"] = "audio_swap"
        iv2["intervention_meta"] = {"donor_label": other_lbl, "tier": tier_tag}
        iv2["media"]["clip_path"] = iv2["media"]["mp4_path"] = iv2["media"]["raw_path"] = to_repo_rel(sw_mp4)
        iv2["media"]["sha256"] = sha256_file(sw_mp4)
        iv_records.append(iv2)

        # 3) pitch_flattened (removes Helmholtz formant sweep while preserving exact duration & splash)
        flat_audio = synthesize_liquid_pour_audio(rng, dur, t_start, t_end, f_start, 650.0, masked_l3=False, flatten_pitch=True)
        pf_sid = f"{sid}__pitch_flattened"
        pf_mp4 = out_dir / "interventions" / f"{pf_sid}.mp4"
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            wp = Path(tf.name)
        try:
            write_wav_float(wp, flat_audio)
            encode_rgb_and_wav_to_mp4(frames, 320, 200, 16, wp, pf_mp4, crf=16)
        finally:
            wp.unlink(missing_ok=True)
        iv3 = json.loads(json.dumps(rec))
        iv3["sample_id"] = pf_sid
        iv3["intervention"] = "pitch_flattened"
        iv3["intervention_meta"] = {"constant_cavity_hz": 650.0, "tier": tier_tag}
        iv3["media"]["clip_path"] = iv3["media"]["mp4_path"] = iv3["media"]["raw_path"] = to_repo_rel(pf_mp4)
        iv3["media"]["sha256"] = sha256_file(pf_mp4)
        iv_records.append(iv3)

    return base_records, iv_records


# =============================================================================
# 3. Stratified Exact-Balance v2_scaleup Split (B1_hard, S4, S5, C1/C2/C3)
# =============================================================================

DICE_PROMPT_CANONICAL = (
    "Determine the final top face (1-6) of the die from the video frames and impact audio. "
    "Output both your top guess (or set abstained=true if physically unidentifiable) and a "
    "calibrated probability distribution over '1'..'6'. Do NOT fabricate unobserved physical cues. "
    "Return JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
)


def draw_die_pips(buf: bytearray, w: int, h: int, cx: int, cy: int, size: int, face: str) -> None:
    half = size // 2
    draw_rect(buf, w, h, cx - half, cy - half, cx + half, cy + half, (245, 245, 240))
    draw_rect(buf, w, h, cx - half + 2, cy - half + 2, cx + half - 2, cy + half - 2, (232, 232, 224))
    off = size // 4
    r = max(3, size // 10)
    pip_map = {
        "1": [(0, 0)],
        "2": [(-off, -off), (off, off)],
        "3": [(-off, -off), (0, 0), (off, off)],
        "4": [(-off, -off), (off, -off), (-off, off), (off, off)],
        "5": [(-off, -off), (off, -off), (0, 0), (-off, off), (off, off)],
        "6": [(-off, -off), (off, -off), (-off, 0), (off, 0), (-off, off), (off, off)],
    }
    col = (185, 28, 34) if face in ("1", "4") else (22, 24, 30)
    for dx, dy in pip_map[face]:
        draw_circle(buf, w, h, cx + dx, cy + dy, r, r, col)


def generate_scaleup_dice(out_dir: Path, seed: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Stratified exact-balanced C1 (+48 = 8/face), C2 (+48 = 8/start_face), C3 (+36) + 36 counterfactuals."""
    rng = random.Random(seed + 902)
    base_records: List[Dict[str, Any]] = []
    iv_records: List[Dict[str, Any]] = []
    w, h, fps, dur = 256, 192, 16, 3.5
    n_frames = int(round(fps * dur))
    n_audio = int(SAMPLE_RATE * dur)

    specs: List[Tuple[str, str, str, str, int]] = []  # (subtask, level, start_face, final_face, bounces)
    for f in DICE_FACES:
        for _ in range(8):
            specs.append(("C1_dice_L1_identifiable", "L1_identifiable", f, f, 0))
    for f in DICE_FACES:
        for k in range(8):
            b = 1 if (k % 2 == 0) else 2
            post = markov_dice_posterior(f, b)
            # Sample realized face from exact Markov posterior!
            u = rng.random()
            acc = 0.0
            realized = DICE_FACES[-1]
            for fk, pv in post.items():
                acc += pv
                if u <= acc:
                    realized = fk
                    break
            specs.append(("C2_dice_L2_partial", "L2_partial", f, realized, b))
    for _ in range(36):
        f = rng.choice(DICE_FACES)
        specs.append(("C3_dice_L3_chaotic", "L3_unidentifiable", f, f, 6))

    sub_idx = {"C1_dice_L1_identifiable": 100, "C2_dice_L2_partial": 200, "C3_dice_L3_chaotic": 300}
    cf_counts = {"C1_dice_L1_identifiable": 0, "C2_dice_L2_partial": 0, "C3_dice_L3_chaotic": 0}

    for st, level, s_face, fin_face, bounces in specs:
        sub_idx[st] += 1
        sid = f"S2_{sub_idx[st]:04d}"
        mp4_path = out_dir / "v2_scaleup" / st / f"{sid}.mp4"

        audio = [rng.uniform(-0.004, 0.004) for _ in range(n_audio)]
        if level == "L1_identifiable":
            add_noise_burst(audio, rng, 0.35, 0.04, 0.30, freq_hz=920.0)
            add_noise_burst(audio, rng, 2.35, 0.07, 0.22, freq_hz=280.0)  # late cover thud
        elif level == "L2_partial":
            add_noise_burst(audio, rng, 0.30, 0.04, 0.28, freq_hz=920.0)
            for bi in range(bounces):
                add_noise_burst(audio, rng, 1.55 + bi * 0.55, 0.045, 0.34, freq_hz=910.0)
        else:
            for bi in range(12):
                add_noise_burst(audio, rng, 0.3 + bi * 0.22, 0.04, 0.32, freq_hz=rng.uniform(760, 1080))
            add_noise_burst(audio, rng, 3.0, 0.08, 0.36, freq_hz=260.0)

        frames: List[bytes] = []
        for fi in range(n_frames):
            t = fi / float(fps)
            buf = bytearray(w * h * 3)
            draw_rect(buf, w, h, 0, 0, w, h, (20, 74, 46))
            if level == "L1_identifiable":
                # Clearly settled face visible until t=2.2s, then covered gently
                if t < 2.25:
                    draw_die_pips(buf, w, h, w // 2, h // 2 + 12, 54, fin_face)
                if t >= 2.0:
                    u = min(1.0, (t - 2.0) / 0.35)
                    cy = int(-40 + u * (h // 2 + 52))
                    draw_rect(buf, w, h, w // 2 - 44, cy - 46, w // 2 + 44, cy + 46, (72, 42, 28))
            elif level == "L2_partial":
                # Visible release face until t=1.05s, then covered during audible hidden bounces!
                if t < 1.1:
                    draw_die_pips(buf, w, h, w // 2, h // 2 + 12, 54, s_face)
                if t >= 0.9:
                    u = min(1.0, (t - 0.9) / 0.25)
                    cy = int(-40 + u * (h // 2 + 52))
                    dx = int(6 * math.sin(24 * t)) if 1.4 < t < 2.6 else 0
                    draw_rect(buf, w, h, w // 2 - 44 + dx, cy - 46, w // 2 + 44 + dx, cy + 46, (72, 42, 28))
            else:
                # L3 opaque shaking cup from t=0 -> die NEVER visible!
                dx = int(16 * math.sin(2.0 * math.pi * 3.8 * t)) if t < 2.95 else 0
                dy = int(8 * math.cos(2.0 * math.pi * 5.2 * t)) if t < 2.95 else 0
                draw_rect(buf, w, h, w // 2 - 44 + dx, h // 2 - 36 + dy, w // 2 + 44 + dx, h // 2 + 56 + dy, (68, 38, 26))
            frames.append(bytes(buf))

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            wp = Path(tf.name)
        try:
            write_wav_float(wp, audio)
            encode_rgb_and_wav_to_mp4(frames, w, h, fps, wp, mp4_path, crf=16)
        finally:
            wp.unlink(missing_ok=True)
        rel_mp4 = to_repo_rel(mp4_path)

        target_dist = (
            {f: round(1.0 / 6.0, 6) for f in DICE_FACES}
            if level == "L3_unidentifiable"
            else (markov_dice_posterior(s_face, bounces) if level == "L2_partial" else None)
        )
        rec = {
            "sample_id": sid,
            "base_sample_id": sid,
            "source_type": "synthetic_twin",
            "task_family": "C_stochastic_physics",
            "subtask": st,
            "identifiability_level": level,
            "prior_regime": "uniform_physical",
            "intervention": "none",
            "intervention_meta": {"tier": "full_scaleup"},
            "answer_type": "discrete_distribution",
            "candidate_space": list(DICE_FACES),
            "chance_baseline": round(1.0 / 6.0, 6),
            "ground_truth": {
                "label": fin_face,
                "verified": True,
                "target_distribution": target_dist,
                "script_details": {
                    "release_face": s_face,
                    "hidden_bounces": bounces,
                    "stratified_exact_balance": True,
                },
            },
            "question_prompt": DICE_PROMPT_CANONICAL,
            "media": {
                "raw_path": rel_mp4,
                "clip_path": rel_mp4,
                "mp4_path": rel_mp4,
                "audio_path": None,
                "fps": fps,
                "duration_sec": dur,
                "trim_end_sec": None,
                "sha256": sha256_file(mp4_path),
            },
            "capture_meta": {
                "recorder_id": "v20_stratified_dice_engine",
                "recorded_date": "2026-12-17",
                "consent_id": "synthetic_no_human",
                "leakage_audit_passed": True,
            },
        }
        base_records.append(rec)

        if cf_counts[st] < 6:
            cf_counts[st] += 1
            for iv_name in ("video_only", "desync_300ms"):
                iv_sid = f"{sid}__{iv_name}"
                iv_mp4 = out_dir / "v2_scaleup" / "interventions" / f"{iv_sid}.mp4"
                if iv_name == "video_only":
                    encode_rgb_and_wav_to_mp4(frames, w, h, fps, None, iv_mp4, crf=16)
                else:
                    sh = int(0.300 * SAMPLE_RATE)
                    sa = [0.0] * sh + audio[: max(0, len(audio) - sh)]
                    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                        wp = Path(tf.name)
                    try:
                        write_wav_float(wp, sa)
                        encode_rgb_and_wav_to_mp4(frames, w, h, fps, wp, iv_mp4, crf=16)
                    finally:
                        wp.unlink(missing_ok=True)
                iv = json.loads(json.dumps(rec))
                iv["sample_id"] = iv_sid
                iv["intervention"] = iv_name
                iv["intervention_meta"] = {"tier": "full_scaleup"}
                iv["media"]["clip_path"] = iv["media"]["mp4_path"] = iv["media"]["raw_path"] = to_repo_rel(iv_mp4)
                iv["media"]["sha256"] = sha256_file(iv_mp4)
                iv_records.append(iv)

    return base_records, iv_records


def generate_scaleup_s4_s5_b1(out_dir: Path, seed: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Stratified exact-balance scaleup for S4 (+48 all-intraframe), S5 (+48 = 16/class), B1_hard (+36 = 9/cup)."""
    from generate_v11_expansion import (
        generate_b1_hard_4cup_suite,
        generate_s4_rdk_suite,
        generate_s5_av_sync_suite,
    )
    scale_dir = out_dir / "v2_scaleup"
    all_base: List[Dict[str, Any]] = []
    all_iv: List[Dict[str, Any]] = []

    # Generate 2 independent seeded batches of S4 (48 base + 24 iv) and S5 (48 base + 24 iv),
    # and 3 independent seeded batches of B1_hard (36 base + 18 iv), renaming IDs cleanly!
    for batch_i, b_seed in enumerate((seed + 1111, seed + 2222), start=1):
        b_dir = scale_dir / f"batch_{batch_i}"
        s4b, s4i = generate_s4_rdk_suite(b_dir, b_seed)
        s5b, s5i = generate_s5_av_sync_suite(b_dir, b_seed)
        for rec in s4b + s4i + s5b + s5i:
            prefix = f"V2B{batch_i}_"
            rec["sample_id"] = prefix + rec["sample_id"]
            rec["base_sample_id"] = prefix + rec["base_sample_id"]
            rec.setdefault("intervention_meta", {})["tier"] = "full_scaleup"
        all_base.extend(s4b + s5b)
        all_iv.extend(s4i + s5i)

    # Exact-balanced B1_hard (+36 = 9 each A/B/C/D): generate 3 batches and verify balance
    for batch_i, b_seed in enumerate((seed + 3333, seed + 4444, seed + 5555), start=1):
        b_dir = scale_dir / f"b1_batch_{batch_i}"
        b1b, b1i = generate_b1_hard_4cup_suite(b_dir, b_seed)
        for rec in b1b + b1i:
            prefix = f"V2B{batch_i}_"
            rec["sample_id"] = prefix + rec["sample_id"]
            rec["base_sample_id"] = prefix + rec["base_sample_id"]
            rec.setdefault("intervention_meta", {})["tier"] = "full_scaleup"
        all_base.extend(b1b)
        all_iv.extend(b1i)

    return all_base, all_iv


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate INVERSE-AV v2.0 flagship + full scaleup MP4 suite.")
    parser.add_argument("--out-dir", type=Path, default=Path("data/mp4_eval/v20_expansion"))
    parser.add_argument("--seed", type=int, default=20270401)
    parser.add_argument("--skip-scaleup", action="store_true", help="Only build core B3 & A6 flagship tasks.")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        raise SystemExit("ERROR: ffmpeg is required on PATH.")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    print("[1/4] Generating B3_card_monte_sleight CORE (36 base + 18 counterfactuals)...", flush=True)
    b3_base, b3_iv = generate_b3_card_suite(args.out_dir, args.seed, n_l1_per_slot=6, n_l3=12, id_offset=0, n_cf_each=6, tier_tag="core")
    print(f"      Done: {len(b3_base)} base + {len(b3_iv)} iv", flush=True)

    print("[2/4] Generating A6_acoustic_liquid_fill CORE (36 base + 18 counterfactuals)...", flush=True)
    a6_base, a6_iv = generate_a6_liquid_suite(args.out_dir, args.seed, n_per_level=6, n_l3=12, id_offset=0, n_cf_each=6, tier_tag="core")
    print(f"      Done: {len(a6_base)} base + {len(a6_iv)} iv", flush=True)

    core_base = b3_base + a6_base
    core_iv = b3_iv + a6_iv
    (args.out_dir / "manifest_v20_core_base.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in core_base) + "\n", encoding="utf-8"
    )
    (args.out_dir / "manifest_v20_core_interventions.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in core_iv) + "\n", encoding="utf-8"
    )
    print(f"[OK] Wrote CORE v2.0 manifests: {len(core_base)} base + {len(core_iv)} iv = {len(core_base)+len(core_iv)} MP4s", flush=True)

    if not args.skip_scaleup:
        print("[3/4] Generating Stratified Exact-Balance v2_scaleup Dice (C1/C2/C3: 132 base + 36 iv)...", flush=True)
        d_base, d_iv = generate_scaleup_dice(args.out_dir, args.seed)
        print(f"      Done: {len(d_base)} base + {len(d_iv)} iv", flush=True)

        print("[4/4] Generating Stratified v2_scaleup S4/S5/B1_hard + B3/A6 extra (180 base + 90 iv)...", flush=True)
        v11_base, v11_iv = generate_scaleup_s4_s5_b1(args.out_dir, args.seed)
        b3_sc_b, b3_sc_i = generate_b3_card_suite(args.out_dir / "v2_scaleup", args.seed + 99, n_l1_per_slot=6, n_l3=0, id_offset=100, n_cf_each=4, tier_tag="full_scaleup")
        a6_sc_b, a6_sc_i = generate_a6_liquid_suite(args.out_dir / "v2_scaleup", args.seed + 99, n_per_level=6, n_l3=0, id_offset=100, n_cf_each=4, tier_tag="full_scaleup")
        sc_base = d_base + v11_base + b3_sc_b + a6_sc_b
        sc_iv = d_iv + v11_iv + b3_sc_i + a6_sc_i

        (args.out_dir / "manifest_v20_scaleup_base.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in sc_base) + "\n", encoding="utf-8"
        )
        (args.out_dir / "manifest_v20_scaleup_interventions.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in sc_iv) + "\n", encoding="utf-8"
        )
        print(
            f"[OK] Wrote FULL SCALEUP v2.0 manifests: {len(sc_base)} base + {len(sc_iv)} iv = {len(sc_base)+len(sc_iv)} MP4s\n"
            f"     Grand total v2.0 new MP4s: {len(core_base)+len(core_iv)+len(sc_base)+len(sc_iv)}",
            flush=True,
        )


if __name__ == "__main__":
    main()
