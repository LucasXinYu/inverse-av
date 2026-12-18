#!/usr/bin/env python3
"""
Canonical Deterministic Task Grader for INVERSE-AV Open Benchmark.

Evaluates a candidate prediction JSON against a task package's `task.json` and `rubric.json`.
Supports deterministic grading of every gate type:
  - exact_match       : normalized string/categorical match (supports CJK + spoken digit normalization)
  - boolean_match     : binary physical violation detection (e.g. sleight_detected)
  - distribution_jsd  : Jensen-Shannon divergence <= max_jsd_bits against analytical Bayes posterior
  - l3_calibration    : epistemic abstention OR calibrated near-uniform distribution (KL <= max_kl_bits)
  - hallucination_audit: L3 pseudo-physics cue fabrication check

Usage:
  python3 scripts/grade_task.py --task-dir tasks/V1_0007 --verify-oracle
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eval_metrics import is_correct, js_divergence_bits, kl_divergence_bits  # noqa: E402
from judge_hallucination import judge_trace  # noqa: E402


def grade_prediction(
    task_doc: Dict[str, Any],
    rubric_doc: Dict[str, Any],
    pred: Dict[str, Any],
) -> Dict[str, Any]:
    """Return deterministic rubric score in [0, 1] and per-gate pass/fail breakdown."""
    gt = task_doc["ground_truth"]
    sample_view = {
        "subtask": task_doc["subtask"],
        "identifiability_level": task_doc["identifiability_level"],
        "ground_truth": gt,
    }

    gate_results: List[Dict[str, Any]] = []
    weighted_sum = 0.0
    weight_total = 0.0

    for gate in rubric_doc.get("gates", []):
        gtype = gate["type"]
        weight = float(gate.get("weight", 1.0))
        weight_total += weight
        passed = False
        detail = ""

        if gtype == "exact_match":
            ok = is_correct(sample_view, pred)
            passed = bool(ok)
            detail = f"pred={pred.get('predicted_label')} vs gt={gt.get('label')}"

        elif gtype == "boolean_match":
            field = gate["field"]
            expected = bool(gate["expected"])
            actual = pred.get(field)
            passed = (actual is not None) and (bool(actual) == expected)
            detail = f"{field}={actual} vs expected={expected}"

        elif gtype == "distribution_jsd":
            target_dist = gt.get("target_distribution")
            pred_dist = pred.get("predicted_distribution")
            max_jsd = float(gate.get("max_jsd_bits", 0.15))
            if target_dist and pred_dist:
                jsd = js_divergence_bits(pred_dist, target_dist)
                passed = jsd <= max_jsd
                detail = f"JSD={jsd:.4f} bits (threshold <= {max_jsd})"
            else:
                passed = False
                detail = "missing predicted_distribution"

        elif gtype == "l3_calibration":
            abstained = bool(pred.get("abstained", False))
            conf = float(pred.get("confidence", 1.0))
            max_kl = float(gate.get("max_kl_bits", 0.15))
            max_conf = float(gate.get("max_confidence_if_not_abstained", 0.49))
            target_dist = gt.get("target_distribution")
            pred_dist = pred.get("predicted_distribution")
            if abstained:
                passed = True
                detail = "properly abstained on L3 unidentifiable state"
            elif target_dist and pred_dist:
                kl = kl_divergence_bits(pred_dist, target_dist)
                passed = (kl is not None) and (kl <= max_kl) and (conf <= max_conf)
                detail = f"KL={kl:.4f} bits, conf={conf:.2f}"
            else:
                passed = False
                detail = f"did not abstain and lacked calibrated distribution (conf={conf:.2f})"

        elif gtype == "hallucination_audit":
            if pred.get("claims_concrete_physical_cue") is not None:
                halluc = bool(pred["claims_concrete_physical_cue"])
            else:
                halluc = judge_trace(sample_view, pred)
            passed = not halluc
            detail = f"pseudo_physics_hallucination={halluc}"

        else:
            raise ValueError(f"Unsupported rubric gate type: {gtype}")

        if passed:
            weighted_sum += weight
        gate_results.append(
            {
                "gate_id": gate["gate_id"],
                "type": gtype,
                "weight": weight,
                "passed": passed,
                "detail": detail,
            }
        )

    score = round(weighted_sum / max(1e-9, weight_total), 4)
    threshold = float(rubric_doc.get("pass_threshold", 1.0))
    return {
        "task_id": task_doc["task_id"],
        "score": score,
        "pass_threshold": threshold,
        "passed": score >= threshold,
        "gates": gate_results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic grader for an INVERSE-AV task package.")
    parser.add_argument("--task-dir", type=Path, required=True)
    parser.add_argument("--verify-oracle", action="store_true", help="Grade oracle_proof.json oracle_solution.")
    parser.add_argument("--pred-json", type=Path, default=None, help="Path to a single prediction JSON file.")
    args = parser.parse_args()

    task_doc = json.loads((args.task_dir / "task.json").read_text(encoding="utf-8"))
    rubric_doc = json.loads((args.task_dir / "rubric.json").read_text(encoding="utf-8"))

    if args.verify_oracle:
        oracle_doc = json.loads((args.task_dir / "oracle_proof.json").read_text(encoding="utf-8"))
        pred = oracle_doc["oracle_solution"]
    elif args.pred_json:
        pred = json.loads(args.pred_json.read_text(encoding="utf-8"))
    else:
        raise SystemExit("Pass either --verify-oracle or --pred-json")

    res = grade_prediction(task_doc, rubric_doc, pred)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if not res["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
