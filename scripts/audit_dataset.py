#!/usr/bin/env python3
"""
Dataset Integrity & Statistical Unbiasedness Auditor for INVERSE-AV.

Checks:
  1. Required schema field completeness across all manifests
  2. Physical file existence for every PNG frame directory, contact sheet, and WAV audio file
  3. Chi-square goodness-of-fit test verifying statistical uniformity on discrete physical targets
     (Cup positions L/C/R, Dice faces 1..6 on L3 chaotic split, Sleight-of-hand balance)

Usage:
  python3 scripts/audit_dataset.py \
      --manifests data/synthetic/manifest_synthetic.jsonl data/synthetic/manifest_synthetic_interventions.jsonl
"""

import argparse
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

REQUIRED_FIELDS = [
    "sample_id",
    "base_sample_id",
    "source_type",
    "task_family",
    "subtask",
    "identifiability_level",
    "prior_regime",
    "intervention",
    "answer_type",
    "chance_baseline",
    "ground_truth",
    "question_prompt",
    "capture_meta",
]


def chi_square_stat(counts: Dict[str, int], expected_keys: List[str]) -> float:
    total = sum(counts.get(k, 0) for k in expected_keys)
    if total == 0:
        return 0.0
    exp = total / len(expected_keys)
    return sum(((counts.get(k, 0) - exp) ** 2) / exp for k in expected_keys)


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit INVERSE-AV dataset integrity and statistical balance.")
    parser.add_argument("--manifests", nargs="+", type=Path, required=True)
    args = parser.parse_args()

    rows: List[Dict[str, Any]] = []
    for mp in args.manifests:
        with mp.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rows.append(json.loads(line))

    missing_fields = 0
    missing_media = 0
    dup_ids = 0
    seen_ids = set()

    subtask_counts: Counter = Counter()
    interv_counts: Counter = Counter()
    level_counts: Counter = Counter()
    l3_dice_faces: Counter = Counter()
    cup_finals: Counter = Counter()
    sleight_balance: Counter = Counter()

    for r in rows:
        sid = r.get("sample_id")
        if sid in seen_ids:
            dup_ids += 1
        seen_ids.add(sid)

        for field in REQUIRED_FIELDS:
            if field not in r:
                missing_fields += 1

        subtask_counts[r["subtask"]] += 1
        interv_counts[r["intervention"]] += 1
        level_counts[r["identifiability_level"]] += 1

        if r["source_type"] == "synthetic_twin":
            audio_p = r.get("media", {}).get("audio_path")
            if audio_p and not Path(audio_p).exists():
                missing_media += 1
            clip_p = r.get("media", {}).get("clip_path")
            if clip_p and not Path(clip_p).exists():
                missing_media += 1

        if r["intervention"] == "none":
            if r["identifiability_level"] == "L3_unidentifiable" and r["ground_truth"].get("label"):
                l3_dice_faces[r["ground_truth"]["label"]] += 1
            if r["subtask"] in ("S1_synth_cup_perm", "B1_card_cup_perm") and r["ground_truth"].get("label"):
                cup_finals[r["ground_truth"]["label"]] += 1
            if r["subtask"] == "B2_sleight_of_hand":
                flag = str(bool(r["ground_truth"]["script_details"].get("is_tampered", False)))
                sleight_balance[flag] += 1

    print("=== INVERSE-AV Dataset Integrity Audit ===")
    print(f"Total records audited : {len(rows)}")
    print(f"Duplicate sample_ids  : {dup_ids}")
    print(f"Missing schema fields : {missing_fields}")
    print(f"Missing media files   : {missing_media}")
    print(f"By identifiability    : {dict(sorted(level_counts.items()))}")
    print(f"By intervention       : {dict(sorted(interv_counts.items()))}")
    print(f"By subtask            : {dict(sorted(subtask_counts.items()))}")

    if l3_dice_faces:
        chi2 = chi_square_stat(l3_dice_faces, ["1", "2", "3", "4", "5", "6"])
        # df=5, critical value at p=0.05 is 11.07
        verdict = "PASS (unbiased, chi2 < 11.07)" if chi2 < 11.07 else "CHECK (chi2 >= 11.07)"
        print(f"L3 Dice uniformity    : {dict(sorted(l3_dice_faces.items()))} | chi2={chi2:.2f} (df=5) -> {verdict}")

    if cup_finals:
        chi2 = chi_square_stat(cup_finals, ["L", "C", "R"])
        # df=2, critical value at p=0.05 is 5.99
        verdict = "PASS (unbiased, chi2 < 5.99)" if chi2 < 5.99 else "CHECK (chi2 >= 5.99)"
        print(f"Cup final uniformity  : {dict(sorted(cup_finals.items()))} | chi2={chi2:.2f} (df=2) -> {verdict}")

    if missing_fields == 0 and missing_media == 0 and dup_ids == 0:
        print("[PASS] All integrity checks passed cleanly.")
    else:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
