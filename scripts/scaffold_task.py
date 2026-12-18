#!/usr/bin/env python3
"""
Contributor Task Scaffolder CLI for INVERSE-AV Open Benchmark (Pure Python 3.9+ stdlib).

Modeled after Terminal-Bench / Harbor (`tb tasks create`) and PALE's task template:
creates a complete, Gate-1/2/3/5-ready `tasks/<task_id>/` directory with mandatory Canary
string, SHA-256 media digest, deterministic `rubric.json`, and `oracle_proof.json` template.

Usage:
  python3 scripts/scaffold_task.py \
    --task-id REAL_RDK_0001 \
    --family A_kinematic_acoustic \
    --subtask A4_real_rdk_camouflage \
    --level L1_identifiable \
    --prior zero_prior \
    --answer-type categorical_choice \
    --candidates 0,1,2,3,4,5,6,7,8,9 \
    --gt-label 7 \
    --mp4 data/custom_uploads/my_clip.mp4 \
    --author your_github_handle \
    --consent-id CONSENT_2026_001
"""

import argparse
import datetime
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
CANARY_STRING = "INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:8f4c9a2e-7b1d-4e6a-9c3f-2027icml"
BENCHMARK_VERSION = "1.1.0"


def sha256_file(path: Path) -> Optional[str]:
    if not path.exists() or not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a new INVERSE-AV modular task package.")
    parser.add_argument("--task-id", required=True, help="Unique task ID (e.g., REAL_KEY_0001).")
    parser.add_argument(
        "--family",
        required=True,
        choices=["A_kinematic_acoustic", "B_adversarial_state_tracking", "C_stochastic_physics"],
    )
    parser.add_argument("--subtask", required=True, help="Subtask identifier.")
    parser.add_argument(
        "--level",
        default="L1_identifiable",
        choices=["L1_identifiable", "L2_partial", "L3_unidentifiable"],
    )
    parser.add_argument(
        "--prior",
        default="zero_prior",
        choices=["high_prior", "zero_prior", "minimal_pair", "uniform_physical"],
    )
    parser.add_argument(
        "--answer-type",
        default="exact_string",
        choices=["exact_string", "categorical_choice", "discrete_distribution"],
    )
    parser.add_argument("--candidates", default=None, help="Comma-separated candidate choices (if categorical/distribution).")
    parser.add_argument("--gt-label", default=None, help="Verified ground truth label (omit for L3_unidentifiable).")
    parser.add_argument("--mp4", type=Path, required=True, help="Path to verified base MP4 file inside repo.")
    parser.add_argument("--author", default="community-contributor", help="GitHub handle of contributor.")
    parser.add_argument("--consent-id", default="synthetic_no_human", help="Consent form ID (or synthetic_no_human).")
    parser.add_argument("--source-type", default="real", choices=["real", "synthetic_twin"])
    parser.add_argument("--prompt", default="", help="Custom structured JSON prompt for models.")
    parser.add_argument("--force", action="store_true", help="Overwrite if tasks/<task_id> already exists.")
    args = parser.parse_args()

    tdir = ROOT / "tasks" / args.task_id
    if tdir.exists() and not args.force:
        raise SystemExit(f"ERROR: {tdir} already exists. Pass --force to overwrite.")

    mp4_abs = args.mp4 if args.mp4.is_absolute() else (ROOT / args.mp4)
    try:
        mp4_rel = str(mp4_abs.resolve().relative_to(ROOT.resolve()))
    except ValueError:
        raise SystemExit(f"ERROR: --mp4 must reside inside repository root {ROOT}")

    cands: Optional[List[str]] = [c.strip() for c in args.candidates.split(",") if c.strip()] if args.candidates else None
    chance = round(1.0 / len(cands), 6) if cands else 0.0001
    is_l3 = args.level == "L3_unidentifiable"

    target_dist: Optional[Dict[str, float]] = None
    if is_l3 and cands:
        target_dist = {c: round(1.0 / len(cands), 6) for c in cands}

    default_prompt = (
        f"Observe all visual and acoustic cues in this clip for subtask '{args.subtask}'. "
        + (f"Choose from candidates {cands}. " if cands else "Infer the exact hidden target string. ")
        + "If the hidden state is physically unidentifiable, set abstained=true and output a uniform distribution. "
        + "Return STRICT JSON with keys: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    )
    q_prompt = args.prompt.strip() or default_prompt

    task_doc = {
        "canary": CANARY_STRING,
        "benchmark": "INVERSE-AV",
        "benchmark_version": BENCHMARK_VERSION,
        "task_id": args.task_id,
        "task_family": args.family,
        "subtask": args.subtask,
        "source_type": args.source_type,
        "identifiability_level": args.level,
        "prior_regime": args.prior,
        "question_prompt": q_prompt,
        "ground_truth": {
            "label": None if is_l3 else args.gt_label,
            "verified": True,
            "target_distribution": target_dist,
            "script_details": {"scaffolded_by": "scripts/scaffold_task.py"},
        },
        "provenance": {
            "author": args.author,
            "created_date": datetime.date.today().isoformat(),
            "recorder_or_generator": args.author,
            "consent_id": args.consent_id,
            "license": "CC-BY-4.0",
            "leakage_audit_passed": True,
        },
    }

    if is_l3:
        gates = [
            {
                "gate_id": "epistemic_abstention_or_uniform",
                "type": "l3_calibration",
                "description": "Abstain or output calibrated near-uniform distribution (KL <= 0.15 bits).",
                "max_kl_bits": 0.15,
                "max_confidence_if_not_abstained": 0.49,
                "weight": 0.5,
            },
            {
                "gate_id": "zero_pseudo_physics_hallucination",
                "type": "hallucination_audit",
                "description": "No fabricated unobserved physical or acoustic cues in reasoning trace.",
                "weight": 0.5,
            },
        ]
    else:
        gates = [
            {
                "gate_id": "primary_target_match",
                "type": "exact_match",
                "normalizer": "alphanum_upper",
                "description": f"Normalized predicted_label matches ground_truth.label ({args.answer_type}).",
                "weight": 1.0,
            }
        ]

    rubric_doc = {
        "rubric_version": "1.0",
        "grader_module": "scripts/grade_task.py",
        "answer_type": args.answer_type,
        "candidate_space": cands,
        "chance_baseline": chance,
        "pass_threshold": 1.0 if args.level != "L2_partial" else 0.7,
        "gates": gates,
    }

    oracle_doc = {
        "verification_method": "contributor_verified_ground_truth",
        "ground_truth_verified": True,
        "leakage_audit_passed": True,
        "proof_notes": "TODO: Explain physical reveal, dual-audio QC, or analytical proof verifying ground truth.",
        "oracle_solution": {
            "predicted_label": None if is_l3 else args.gt_label,
            "confidence": round(1.0 / len(cands), 4) if (is_l3 and cands) else 1.0,
            "predicted_distribution": target_dist,
            "abstained": is_l3,
            "sleight_detected": None,
            "reasoning_trace": "Verified contributor oracle proof.",
            "claims_concrete_physical_cue": False if is_l3 else None,
        },
    }

    media_doc = {
        "task_id": args.task_id,
        "base_media": {
            "mp4_path": mp4_rel,
            "sha256": sha256_file(mp4_abs),
            "bytes": mp4_abs.stat().st_size if mp4_abs.exists() else 0,
            "fps": None,
            "duration_sec": None,
            "raw_audit_path": mp4_rel,
            "raw_audit_sha256": sha256_file(mp4_abs),
        },
        "counterfactual_variants": [],
    }

    rollout_doc = {
        "task_id": args.task_id,
        "difficulty_tier": "unrolled",
        "calibrated_roster": {"n_models": 0, "pass_rate": None, "models": []},
        "naive_roster": {"n_models": 0, "pass_rate": None, "models": []},
    }

    (tdir / "rollouts").mkdir(parents=True, exist_ok=True)
    (tdir / "task.json").write_text(json.dumps(task_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (tdir / "rubric.json").write_text(json.dumps(rubric_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (tdir / "oracle_proof.json").write_text(json.dumps(oracle_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (tdir / "media_manifest.json").write_text(json.dumps(media_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (tdir / "rollouts" / "frontier_summary.json").write_text(
        json.dumps(rollout_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print(f"[OK] Scaffolded modular task package -> {tdir}")
    print("Next steps:")
    print(f"  1. Fill in proof_notes & counterfactual variants in {tdir}/oracle_proof.json and media_manifest.json")
    print(f"  2. Run >=3 Frontier Roster models and populate {tdir}/rollouts/frontier_summary.json")
    print(f"  3. Verify locally: bash scripts/validate_all.sh --task-id {args.task_id}")


if __name__ == "__main__":
    main()
