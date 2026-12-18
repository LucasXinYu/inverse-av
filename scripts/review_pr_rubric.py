#!/usr/bin/env python3
"""
Gate 5 — Structured 6-Pillar PR Rubric Reviewer for INVERSE-AV Task Contributions.

Evaluates one or more `tasks/<task_id>/` directories against all 6 pillars defined in
`docs/prompts/task_review_rubric.md`, producing a deterministic GitHub PR Review comment
(APPROVE / REQUEST_CHANGES) with actionable diagnostics.

Usage:
  python3 scripts/review_pr_rubric.py --task-ids V1_0007 S3_0001 V3_0001
  python3 scripts/review_pr_rubric.py --all --summary-only
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from grade_task import grade_prediction  # noqa: E402


def review_task(tdir: Path, subtasks_with_iv: set) -> Dict[str, Any]:
    task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
    rubric = json.loads((tdir / "rubric.json").read_text(encoding="utf-8"))
    oracle = json.loads((tdir / "oracle_proof.json").read_text(encoding="utf-8"))
    media = json.loads((tdir / "media_manifest.json").read_text(encoding="utf-8"))
    rollout = json.loads((tdir / "rollouts/frontier_summary.json").read_text(encoding="utf-8"))

    oracle_grade = grade_prediction(task, rubric, oracle["oracle_solution"])
    pillars: List[Dict[str, Any]] = []

    # Pillar 1: Verifiability
    p1_ok = oracle_grade["passed"] and bool(oracle.get("ground_truth_verified"))
    pillars.append({
        "pillar": "1. Objective Verifiability",
        "passed": p1_ok,
        "note": f"oracle_score={oracle_grade['score']}, method={oracle.get('verification_method')}",
    })

    # Pillar 2: Well-Specified Instructions
    qp = task.get("question_prompt", "")
    p2_ok = ("JSON" in qp.upper()) and (len(qp) >= 60)
    pillars.append({
        "pillar": "2. Well-Specified Instructions",
        "passed": p2_ok,
        "note": f"prompt_chars={len(qp)}, structured_json_spec={'JSON' in qp.upper()}",
    })

    # Pillar 3: Physical & Causal Grounding
    n_iv = len(media.get("counterfactual_variants", []))
    lv = task["identifiability_level"]
    st = task["subtask"]
    subtask_covered = (st in subtasks_with_iv) or (lv == "L3_unidentifiable") or (st == "V1_veo_lip_silent")
    p3_ok = bool(task["provenance"].get("leakage_audit_passed")) and (n_iv > 0 or subtask_covered)
    pillars.append({
        "pillar": "3. Physical/Causal Grounding",
        "passed": p3_ok,
        "note": f"level={lv}, clip_interventions={n_iv}, subtask_causal_coverage={subtask_covered}, leakage_audit={task['provenance'].get('leakage_audit_passed')}",
    })

    # Pillar 4: Anti-Shortcut & Prior-Resistance
    gt_lbl = str(task["ground_truth"].get("label") or "")
    leak_in_prompt = rubric.get("answer_type") == "exact_string" and len(gt_lbl) >= 4 and (gt_lbl.upper() in qp.upper())
    p4_ok = not leak_in_prompt
    pillars.append({
        "pillar": "4. Anti-Shortcut & Prior Control",
        "passed": p4_ok,
        "note": f"prior_regime={task['prior_regime']}, prompt_leak={leak_in_prompt}",
    })

    # Pillar 5: Frontier Difficulty (PALE Teeth Gate)
    cal = rollout.get("calibrated_roster", {})
    n_models = cal.get("n_models", 0)
    tier = rollout.get("difficulty_tier", "unrolled")
    p5_ok = n_models >= 3
    pillars.append({
        "pillar": "5. Frontier Difficulty (PALE Roster)",
        "passed": p5_ok,
        "note": f"roster_models={n_models}, cal_pass={cal.get('pass_rate')}, tier={tier}",
    })

    # Pillar 6: Provenance, Privacy, Canary & SHA-256
    has_canary = str(task.get("canary", "")).startswith("INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:")
    has_sha = bool(media.get("base_media", {}).get("sha256"))
    has_consent = bool(task["provenance"].get("consent_id"))
    p6_ok = has_canary and has_sha and has_consent
    pillars.append({
        "pillar": "6. Governance, Canary & SHA-256",
        "passed": p6_ok,
        "note": f"canary={has_canary}, sha256={has_sha}, consent={task['provenance'].get('consent_id')}",
    })

    all_pass = all(p["passed"] for p in pillars)
    return {
        "task_id": task["task_id"],
        "subtask": task["subtask"],
        "tier": tier,
        "verdict": "APPROVE" if all_pass else "REQUEST_CHANGES",
        "pillars": pillars,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Gate 5 6-pillar PR rubric review.")
    parser.add_argument("--tasks-dir", type=Path, default=ROOT / "tasks")
    parser.add_argument("--task-ids", nargs="*", default=None)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--summary-only", action="store_true")
    args = parser.parse_args()

    if args.all:
        dirs = sorted(p for p in args.tasks_dir.iterdir() if p.is_dir())
    elif args.task_ids:
        dirs = [args.tasks_dir / tid for tid in args.task_ids]
    else:
        dirs = sorted(p for p in args.tasks_dir.iterdir() if p.is_dir())[:5]

    reg_path = ROOT / "REGISTRY.json"
    subtasks_with_iv = set()
    if reg_path.exists():
        reg = json.loads(reg_path.read_text(encoding="utf-8"))
        for entry in reg.get("tasks", []):
            if entry.get("n_counterfactuals", 0) > 0:
                subtasks_with_iv.add(entry["subtask"])

    results = [review_task(d, subtasks_with_iv) for d in dirs]
    approved = sum(1 for r in results if r["verdict"] == "APPROVE")

    if args.summary_only:
        print(f"[GATE 5 RUBRIC] Reviewed {len(results)} task packages: {approved}/{len(results)} APPROVE, {len(results) - approved} REQUEST_CHANGES")
    else:
        for r in results:
            print(f"### Task `{r['task_id']}` (`{r['subtask']}` · `{r['tier']}`) — **{r['verdict']}**")
            for p in r["pillars"]:
                mark = "✅" if p["passed"] else "❌"
                print(f"- {mark} **{p['pillar']}**: {p['note']}")
            print()

    if approved < len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
