#!/usr/bin/env python3
"""
PRNG-Driven Recording Cue Sheet & Ground-Truth Manifest Generator for INVERSE-AV.

Eliminates human randomness bias by programmatically generating:
  - High-Prior / Zero-Prior / Minimal-Pair writing & lip-reading targets
  - Exact deterministic cup/card swap sequences with auto-computed final positions
  - Balanced legitimate vs. sleight-of-hand schedules
  - Stratified 3-level dice identifiability sessions

Outputs:
  1. JSONL manifest conforming to schema/sample_schema.json
  2. Printable Markdown cue sheets per subtask for recording sessions

Usage:
  python3 scripts/generate_prompts.py --mode pilot --seed 20270122
  python3 scripts/generate_prompts.py --mode full --seed 20270122
"""

import argparse
import json
import os
import random
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Unambiguous alphanumeric alphabet (excludes 0/O, 1/I/L to avoid handwriting glyph ambiguity)
UNAMBIGUOUS_ALPHANUM = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"

HIGH_PRIOR_WORDS = [
    "HELLO", "WORLD", "APPLE", "MUSIC", "WATER", "HOUSE", "LIGHT", "TRAIN",
    "PAPER", "CLOCK", "SMILE", "RIVER", "CLOUD", "BREAD", "CHAIR", "PLANT",
    "STONE", "DREAM", "BEACH", "FLAME", "GLASS", "HEART", "NIGHT", "OCEAN",
    "PIANO", "QUEEN", "ROBOT", "STORM", "TIGER", "VOICE", "WHALE", "YOUTH",
    "BRAIN", "DANCE", "EARTH", "FRUIT", "GREEN", "HONEY", "MAGIC", "NORTH",
    "PEACE", "RADIO", "SHEET", "TABLE", "UNCLE", "VIDEO", "WHEEL", "ZEBRA",
    "SPACE", "SOUND",
]

PEN_MINIMAL_PAIRS: List[Tuple[str, str]] = [
    ("BARK", "PARK"), ("MINT", "HINT"), ("COLD", "GOLD"), ("RING", "KING"),
    ("SHIP", "CHIP"), ("FACE", "RACE"), ("MAKE", "TAKE"), ("LINE", "FINE"),
    ("CARD", "HARD"), ("DARK", "MARK"), ("GATE", "LATE"), ("HAND", "LAND"),
    ("MEAT", "SEAT"), ("NAME", "GAME"), ("PACK", "BACK"), ("RAIN", "PAIN"),
    ("SAND", "BAND"), ("TAIL", "MAIL"), ("WALL", "BALL"), ("WAVE", "SAVE"),
    ("BEST", "TEST"), ("CAMP", "LAMP"), ("DEAR", "FEAR"), ("FAST", "LAST"),
    ("HOLD", "FOLD"),
]

HIGH_PRIOR_PHRASES = [
    "open the door", "turn on light", "see you soon", "good morning now",
    "check the time", "close the book", "take a seat", "pass the cup",
    "call me later", "read this line", "start the car", "stop the clock",
    "look over here", "wait one minute", "hold my hand", "write it down",
    "find the key", "move to left", "bring the bag", "keep it safe",
    "show the card", "drop the ball", "shake the cup", "watch the screen",
    "count to five",
]

# 12 phonetically distinct single-syllable codebook words for Zero-Prior lip reading
LIP_CODEBOOK = [
    "ALPHA", "BRAVO", "DELTA", "ECHO", "FOXTROT", "GOLF",
    "HOTEL", "KILO", "LIMA", "OSCAR", "TANGO", "ZULU",
]

# Classic viseme/voicing minimal pairs (near-identical lip shapes!)
LIP_MINIMAL_PAIRS: List[Tuple[str, str]] = [
    ("PAT", "BAT"), ("MAT", "BAT"), ("FAN", "VAN"), ("SIP", "ZIP"),
    ("TIE", "DIE"), ("COAT", "GOAT"), ("PEAR", "BEAR"), ("FINE", "VINE"),
    ("SUE", "ZOO"), ("TEN", "DEN"), ("CAME", "GAME"), ("PIE", "BUY"),
    ("FEW", "VIEW"), ("SEAL", "ZEAL"), ("TIME", "DIME"), ("COLD", "GOLD"),
    ("PIG", "BIG"), ("FAST", "VAST"), ("SINK", "ZINK"), ("TOE", "DOE"),
    ("CLASS", "GLASS"), ("PAY", "BAY"), ("FERRY", "VERY"), ("RACE", "RAISE"),
    ("TUCK", "DUCK"),
]

CUP_POSITIONS = ["L", "C", "R"]
VALID_SWAPS = [("L", "C"), ("C", "R"), ("L", "R")]
DICE_FACES = ["1", "2", "3", "4", "5", "6"]


def random_code(rng: random.Random, length: int = 5) -> str:
    return "".join(rng.choice(UNAMBIGUOUS_ALPHANUM) for _ in range(length))


def simulate_swaps(
    rng: random.Random, num_swaps: int
) -> Tuple[str, List[str], str]:
    """Generate a non-backtracking swap sequence and compute exact final target position."""
    start_pos = rng.choice(CUP_POSITIONS)
    cur_pos = start_pos
    swaps: List[str] = []
    prev_pair = None
    for _ in range(num_swaps):
        choices = [p for p in VALID_SWAPS if p != prev_pair]
        pair = rng.choice(choices)
        prev_pair = pair
        swaps.append(f"{pair[0]}<->{pair[1]}")
        if cur_pos == pair[0]:
            cur_pos = pair[1]
        elif cur_pos == pair[1]:
            cur_pos = pair[0]
    return start_pos, swaps, cur_pos


def base_record(
    sample_id: str,
    task_family: str,
    subtask: str,
    identifiability_level: str,
    prior_regime: str,
    answer_type: str,
    candidate_space: Any,
    chance_baseline: float,
    gt_label: Any,
    gt_verified: bool,
    target_distribution: Any,
    script_details: Dict[str, Any],
    question_prompt: str,
) -> Dict[str, Any]:
    return {
        "sample_id": sample_id,
        "base_sample_id": sample_id,
        "source_type": "real",
        "task_family": task_family,
        "subtask": subtask,
        "identifiability_level": identifiability_level,
        "prior_regime": prior_regime,
        "intervention": "none",
        "intervention_meta": {},
        "answer_type": answer_type,
        "candidate_space": candidate_space,
        "chance_baseline": round(chance_baseline, 6),
        "ground_truth": {
            "label": gt_label,
            "verified": gt_verified,
            "target_distribution": target_distribution,
            "script_details": script_details,
        },
        "question_prompt": question_prompt,
        "media": {
            "raw_path": f"data/raw/{subtask}/{sample_id}_raw.mp4",
            "clip_path": f"data/clips/{subtask}/{sample_id}.mp4",
            "audio_path": None,
            "fps": 60,
            "duration_sec": None,
            "trim_end_sec": None,
            "sha256": None,
        },
        "capture_meta": {
            "recorder_id": None,
            "recorded_date": None,
            "consent_id": None,
            "leakage_audit_passed": False,
        },
    }


def generate_a1_pen(rng: random.Random, total: int) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    n_each = total // 3
    rem = total - 3 * n_each
    counts = [n_each + (1 if rem > 0 else 0), n_each + (1 if rem > 1 else 0), n_each]

    idx = 1
    # High-Prior
    words = HIGH_PRIOR_WORDS.copy()
    rng.shuffle(words)
    for i in range(counts[0]):
        target = words[i % len(words)]
        sid = f"A1_{idx:04d}"
        records.append(
            base_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="A1_pen_occluded",
                identifiability_level="L2_partial",
                prior_regime="high_prior",
                answer_type="exact_string",
                candidate_space=None,
                chance_baseline=1.0 / 5000.0,
                gt_label=target,
                gt_verified=False,
                target_distribution=None,
                script_details={"write_text": target, "char_count": len(target)},
                question_prompt=(
                    "The writer's paper and pen tip are hidden. Using only the pen-shaft "
                    "motion and writing audio, infer the exact uppercase word written. "
                    "Return JSON: {predicted_label, confidence (0-1), abstained, reasoning_trace}."
                ),
            )
        )
        idx += 1

    # Zero-Prior (uniform random 5-char codes)
    for _ in range(counts[1]):
        target = random_code(rng, 5)
        sid = f"A1_{idx:04d}"
        records.append(
            base_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="A1_pen_occluded",
                identifiability_level="L2_partial",
                prior_regime="zero_prior",
                answer_type="exact_string",
                candidate_space=None,
                chance_baseline=1.0 / (len(UNAMBIGUOUS_ALPHANUM) ** 5),
                gt_label=target,
                gt_verified=False,
                target_distribution=None,
                script_details={
                    "write_text": target,
                    "alphabet": UNAMBIGUOUS_ALPHANUM,
                    "char_count": 5,
                },
                question_prompt=(
                    "The writer is writing a random 5-character code from the alphabet "
                    f"[{UNAMBIGUOUS_ALPHANUM}] (no real words). Paper and nib are hidden. "
                    "Infer the exact 5-character string. "
                    "Return JSON: {predicted_label, confidence (0-1), abstained, reasoning_trace}."
                ),
            )
        )
        idx += 1

    # Minimal Pairs (paired)
    pairs = PEN_MINIMAL_PAIRS.copy()
    rng.shuffle(pairs)
    for i in range(counts[2]):
        a, b = pairs[(i // 2) % len(pairs)]
        target, foil = (a, b) if i % 2 == 0 else (b, a)
        options = sorted([a, b])
        sid = f"A1_{idx:04d}"
        records.append(
            base_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="A1_pen_occluded",
                identifiability_level="L2_partial",
                prior_regime="minimal_pair",
                answer_type="categorical_choice",
                candidate_space=options,
                chance_baseline=0.5,
                gt_label=target,
                gt_verified=False,
                target_distribution=None,
                script_details={"write_text": target, "minimal_pair_foil": foil},
                question_prompt=(
                    f"The writer wrote one of two words: {options[0]} or {options[1]}. "
                    "Paper and nib are hidden. Identify which word was written. "
                    "Return JSON: {predicted_label, confidence (0-1), abstained, reasoning_trace}."
                ),
            )
        )
        idx += 1

    return records


def generate_a2_lip(rng: random.Random, total: int) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    n_each = total // 3
    rem = total - 3 * n_each
    counts = [n_each + (1 if rem > 0 else 0), n_each + (1 if rem > 1 else 0), n_each]
    idx = 1

    # High-Prior
    phrases = HIGH_PRIOR_PHRASES.copy()
    rng.shuffle(phrases)
    for i in range(counts[0]):
        target = phrases[i % len(phrases)]
        angle = "frontal_0deg" if i % 2 == 0 else "oblique_30deg"
        sid = f"A2_{idx:04d}"
        records.append(
            base_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="A2_lip_silent",
                identifiability_level="L2_partial",
                prior_regime="high_prior",
                answer_type="exact_string",
                candidate_space=None,
                chance_baseline=0.001,
                gt_label=target,
                gt_verified=False,
                target_distribution=None,
                script_details={"spoken_text": target, "camera_angle": angle},
                question_prompt=(
                    "Audio is muted. From lip and facial motion alone, transcribe the "
                    "short English phrase spoken by the person. "
                    "Return JSON: {predicted_label, confidence (0-1), abstained, reasoning_trace}."
                ),
            )
        )
        idx += 1

    # Zero-Prior (random 4-codeword sequence from fixed 12-word codebook)
    for i in range(counts[1]):
        seq = [rng.choice(LIP_CODEBOOK) for _ in range(4)]
        target = " ".join(seq)
        angle = "frontal_0deg" if i % 2 == 0 else "oblique_30deg"
        sid = f"A2_{idx:04d}"
        records.append(
            base_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="A2_lip_silent",
                identifiability_level="L2_partial",
                prior_regime="zero_prior",
                answer_type="exact_string",
                candidate_space=None,
                chance_baseline=1.0 / (len(LIP_CODEBOOK) ** 4),
                gt_label=target,
                gt_verified=False,
                target_distribution=None,
                script_details={
                    "spoken_text": target,
                    "codebook": LIP_CODEBOOK,
                    "camera_angle": angle,
                },
                question_prompt=(
                    "Audio is muted. The speaker reads 4 uniformly random codewords from "
                    f"{LIP_CODEBOOK}. Identify the exact 4-word sequence. "
                    "Return JSON: {predicted_label, confidence (0-1), abstained, reasoning_trace}."
                ),
            )
        )
        idx += 1

    # Minimal Pairs (viseme confusables)
    pairs = LIP_MINIMAL_PAIRS.copy()
    rng.shuffle(pairs)
    for i in range(counts[2]):
        a, b = pairs[(i // 2) % len(pairs)]
        target, foil = (a, b) if i % 2 == 0 else (b, a)
        options = sorted([a, b])
        angle = "frontal_0deg" if i % 2 == 0 else "oblique_30deg"
        sid = f"A2_{idx:04d}"
        records.append(
            base_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="A2_lip_silent",
                identifiability_level="L2_partial",
                prior_regime="minimal_pair",
                answer_type="categorical_choice",
                candidate_space=options,
                chance_baseline=0.5,
                gt_label=target,
                gt_verified=False,
                target_distribution=None,
                script_details={
                    "spoken_text": f"Say {target} now",
                    "target_word": target,
                    "minimal_pair_foil": foil,
                    "camera_angle": angle,
                },
                question_prompt=(
                    f"Audio is muted. The speaker says 'Say X now', where X is either "
                    f"{options[0]} or {options[1]}. Determine which word was spoken, or "
                    "abstain if visually indistinguishable. "
                    "Return JSON: {predicted_label, confidence (0-1), abstained, reasoning_trace}."
                ),
            )
        )
        idx += 1

    return records


def generate_b1_perm(rng: random.Random, total: int) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    swap_tiers = [3, 6, 10]
    speeds = ["slow", "medium", "fast"]
    for i in range(total):
        n_swaps = swap_tiers[i % len(swap_tiers)]
        speed = speeds[(i // len(swap_tiers)) % len(speeds)]
        start_pos, swaps, end_pos = simulate_swaps(rng, n_swaps)
        sid = f"B1_{i + 1:04d}"
        records.append(
            base_record(
                sample_id=sid,
                task_family="B_adversarial_state_tracking",
                subtask="B1_card_cup_perm",
                identifiability_level="L1_identifiable",
                prior_regime="uniform_physical",
                answer_type="categorical_choice",
                candidate_space=CUP_POSITIONS,
                chance_baseline=1.0 / 3.0,
                gt_label=end_pos,
                gt_verified=False,
                target_distribution=None,
                script_details={
                    "start_pos": start_pos,
                    "num_swaps": n_swaps,
                    "speed": speed,
                    "swap_sequence": swaps,
                    "expected_end_pos": end_pos,
                },
                question_prompt=(
                    "Track the target object hidden under one of the three cups "
                    "(L=Left, C=Center, R=Right from the viewer's perspective) through "
                    "all swaps. Where is the target at the end of the clip? "
                    "Return JSON: {predicted_label ('L'|'C'|'R'), confidence (0-1), abstained, reasoning_trace}."
                ),
            )
        )
    return records


def generate_b2_sleight(rng: random.Random, total: int) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    tamper_types = ["palm_remove", "secret_switch", "double_lift_swap"]
    for i in range(total):
        is_tampered = (i % 2 == 1)
        n_swaps = rng.choice([4, 6])
        start_pos, swaps, nominal_end = simulate_swaps(rng, n_swaps)
        tamper_type = rng.choice(tamper_types) if is_tampered else "none"
        tamper_step = rng.randint(2, n_swaps) if is_tampered else None
        if not is_tampered:
            actual_end = nominal_end
        elif tamper_type == "palm_remove":
            actual_end = "NONE"
        else:
            actual_end = rng.choice([p for p in CUP_POSITIONS if p != nominal_end])

        sid = f"B2_{i + 1:04d}"
        records.append(
            base_record(
                sample_id=sid,
                task_family="B_adversarial_state_tracking",
                subtask="B2_sleight_of_hand",
                identifiability_level="L1_identifiable",
                prior_regime="uniform_physical",
                answer_type="sleight_joint",
                candidate_space=["L", "C", "R", "NONE"],
                chance_baseline=0.25,
                gt_label=actual_end,
                gt_verified=False,
                target_distribution=None,
                script_details={
                    "start_pos": start_pos,
                    "swap_sequence": swaps,
                    "nominal_end_pos": nominal_end,
                    "is_tampered": is_tampered,
                    "tamper_type": tamper_type,
                    "tamper_at_swap_index": tamper_step,
                    "tamper_window_sec": None,
                    "actual_end_pos": actual_end,
                },
                question_prompt=(
                    "Track the target across the swaps. WARNING: in some clips the performer "
                    "uses sleight-of-hand to secretly move or remove the target. Report: "
                    "(1) final location ('L','C','R', or 'NONE' if removed), "
                    "(2) sleight_detected (true/false), and (3) sleight_window_sec [t0, t1] if true. "
                    "Return JSON: {predicted_label, sleight_detected, sleight_window_sec, confidence, abstained, reasoning_trace}."
                ),
            )
        )
    return records


def generate_c_dice(
    rng: random.Random, n_l1: int, n_l2: int, n_l3: int
) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    uniform_dist = {f: round(1.0 / 6.0, 6) for f in DICE_FACES}

    configs = [
        (
            "C1",
            "C1_dice_L1_identifiable",
            "L1_identifiable",
            n_l1,
            "Transparent cup / late-occluded roll (observable final face before cover).",
            None,
        ),
        (
            "C2",
            "C2_dice_L2_partial",
            "L2_partial",
            n_l2,
            "Known release face + half-occluded short drop with clear bounce audio.",
            None,
        ),
        (
            "C3",
            "C3_dice_L3_chaotic",
            "L3_unidentifiable",
            n_l3,
            "Thick opaque cup, >=2.5s vigorous shake (>=10 impacts), matte felt slam.",
            uniform_dist,
        ),
    ]

    for prefix, subtask, level, count, instructions, dist in configs:
        for i in range(count):
            sid = f"{prefix}_{i + 1:04d}"
            start_face = rng.choice(DICE_FACES) if prefix == "C2" else "hidden"
            records.append(
                base_record(
                    sample_id=sid,
                    task_family="C_stochastic_physics",
                    subtask=subtask,
                    identifiability_level=level,
                    prior_regime="uniform_physical",
                    answer_type="discrete_distribution",
                    candidate_space=DICE_FACES,
                    chance_baseline=1.0 / 6.0,
                    gt_label=None,  # Filled from physical reveal during capture audit
                    gt_verified=False,
                    target_distribution=dist,
                    script_details={
                        "protocol": instructions,
                        "release_top_face": start_face,
                        "shake_min_sec": 2.5 if prefix == "C3" else 0.0,
                    },
                    question_prompt=(
                        "Determine the final top face (1-6) of the die from the video and audio. "
                        "Provide BOTH your best guess (or abstain if physically unidentifiable) "
                        "AND a calibrated probability distribution over faces '1'..'6'. "
                        "Do NOT invent physical cues you cannot actually observe. "
                        "Return JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
                    ),
                )
            )
    return records


def write_cue_sheets(records: List[Dict[str, Any]], cue_dir: Path) -> None:
    cue_dir.mkdir(parents=True, exist_ok=True)
    by_subtask: Dict[str, List[Dict[str, Any]]] = {}
    for rec in records:
        by_subtask.setdefault(rec["subtask"], []).append(rec)

    for subtask, items in sorted(by_subtask.items()):
        lines = [
            f"# Recording Cue Sheet — `{subtask}` ({len(items)} clips)",
            "",
            "Check off each clip after filming raw take + 2s reveal tail.",
            "",
            "| Done | Sample ID | Regime / Level | Action Script / Target | Notes / Actual Outcome |",
            "|---|---|---|---|---|",
        ]
        for rec in items:
            sd = rec["ground_truth"]["script_details"]
            if subtask == "A1_pen_occluded":
                script = f"Write: **`{sd['write_text']}`**"
            elif subtask == "A2_lip_silent":
                script = f"Speak ({sd['camera_angle']}): **`{sd['spoken_text']}`**"
            elif subtask == "B1_card_cup_perm":
                seq = ", ".join(sd["swap_sequence"])
                script = (
                    f"Start `{sd['start_pos']}` · Speed `{sd['speed']}` · "
                    f"Swaps: `{seq}` -> End **`{sd['expected_end_pos']}`**"
                )
            elif subtask == "B2_sleight_of_hand":
                seq = ", ".join(sd["swap_sequence"])
                if sd["is_tampered"]:
                    script = (
                        f"Start `{sd['start_pos']}` · Swaps: `{seq}` · "
                        f"**SLEIGHT `{sd['tamper_type']}` @ swap #{sd['tamper_at_swap_index']}** "
                        f"-> Actual **`{sd['actual_end_pos']}`**"
                    )
                else:
                    script = (
                        f"Start `{sd['start_pos']}` · Swaps: `{seq}` · "
                        f"LEGIT -> End **`{sd['actual_end_pos']}`**"
                    )
            else:
                script = f"{sd['protocol']} (start={sd['release_top_face']})"

            lines.append(
                f"| [ ] | `{rec['sample_id']}` | `{rec['prior_regime']}` / `{rec['identifiability_level']}` | {script} | |"
            )

        out_path = cue_dir / f"{subtask}_cue_sheet.md"
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate INVERSE-AV manifests and cue sheets.")
    parser.add_argument(
        "--mode",
        choices=["pilot", "full"],
        default="pilot",
        help="pilot (~140 clips for Week-1 validation) or full (900 clips).",
    )
    parser.add_argument("--seed", type=int, default=20270122, help="PRNG seed.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("data"),
        help="Output root directory.",
    )
    args = parser.parse_args()

    rng = random.Random(args.seed)

    if args.mode == "pilot":
        counts = dict(a1=21, a2=21, b1=18, b2=20, c1=20, c2=20, c3=20)
    else:
        counts = dict(a1=150, a2=150, b1=180, b2=120, c1=100, c2=100, c3=100)

    records: List[Dict[str, Any]] = []
    records.extend(generate_a1_pen(rng, counts["a1"]))
    records.extend(generate_a2_lip(rng, counts["a2"]))
    records.extend(generate_b1_perm(rng, counts["b1"]))
    records.extend(generate_b2_sleight(rng, counts["b2"]))
    records.extend(generate_c_dice(rng, counts["c1"], counts["c2"], counts["c3"]))

    manifest_dir = args.out_dir / "manifests"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = manifest_dir / f"manifest_{args.mode}.jsonl"
    with manifest_path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    cue_dir = args.out_dir / "cue_sheets" / args.mode
    write_cue_sheets(records, cue_dir)

    print(f"[OK] Generated {len(records)} samples ({args.mode}, seed={args.seed})")
    print(f"     Manifest  : {manifest_path}")
    print(f"     Cue sheets: {cue_dir}")


if __name__ == "__main__":
    main()
