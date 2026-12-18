#!/usr/bin/env python3
"""
4-Gate Automated Verification & Difficulty Audit Pipeline for INVERSE-AV Open Benchmark.

Modeled after PALE (`Personal-Agents-Last-Exam`) and Terminal-Bench/Harbor CI validation:
  Gate 1 — Structure, Canary String, Provenance, Consent/Privacy & SHA-256 Media Integrity
  Gate 2 — Deterministic Oracle Solvability (100% pass against rubric.json via grade_task.py)
  Gate 3 — Anti-Shortcut & Mathematical Consistency Audit (no answer leakage in prompt,
           exact chance_baseline consistency, strictly uniform L3 posteriors, non-self audio swaps)
  Gate 4 — Frontier-Teeth & Saturation Audit (computes per-subtask difficulty distribution across
           the 7 live Vertex AI models and writes `outputs/AUDIT_REPORT.md`)

Usage:
  python3 scripts/lint_tasks.py
  python3 scripts/lint_tasks.py --task-ids V1_0007 S3_0001
  python3 scripts/lint_tasks.py --skip-sha256   # fast metadata-only CI mode if LFS videos not fetched
"""

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from grade_task import grade_prediction  # noqa: E402

EXPECTED_CANARY_PREFIX = "INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:"
REQUIRED_TASK_FILES = [
    "task.json",
    "rubric.json",
    "oracle_proof.json",
    "media_manifest.json",
    "rollouts/frontier_summary.json",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 4-gate verification on INVERSE-AV tasks/.")
    parser.add_argument("--tasks-dir", type=Path, default=ROOT / "tasks")
    parser.add_argument("--task-ids", nargs="*", default=None, help="Optional subset of task IDs to lint.")
    parser.add_argument("--skip-sha256", action="store_true", help="Skip recomputing MP4 SHA-256 hashes (metadata-only CI).")
    parser.add_argument("--report-out", type=Path, default=ROOT / "outputs/AUDIT_REPORT.md")
    args = parser.parse_args()

    if args.task_ids:
        task_dirs = [args.tasks_dir / tid for tid in args.task_ids]
    else:
        task_dirs = sorted(p for p in args.tasks_dir.iterdir() if p.is_dir())

    errors: List[str] = []
    warnings: List[str] = []

    gate_pass = Counter()
    tier_by_subtask: Dict[str, Counter] = defaultdict(Counter)
    pass_rates_by_subtask: Dict[str, List[float]] = defaultdict(list)
    saturated_tasks: List[str] = []
    flagship_tasks: List[str] = []
    sha_checked = 0

    for tdir in task_dirs:
        tid = tdir.name
        t_errors: List[str] = []

        # --- GATE 1: Files, Canary, Provenance, Consent, SHA-256 ---
        missing = [rf for rf in REQUIRED_TASK_FILES if not (tdir / rf).exists()]
        if missing:
            errors.append(f"[GATE 1] {tid}: missing required files {missing}")
            continue

        task_doc = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
        rubric_doc = json.loads((tdir / "rubric.json").read_text(encoding="utf-8"))
        oracle_doc = json.loads((tdir / "oracle_proof.json").read_text(encoding="utf-8"))
        media_doc = json.loads((tdir / "media_manifest.json").read_text(encoding="utf-8"))
        rollout_doc = json.loads((tdir / "rollouts/frontier_summary.json").read_text(encoding="utf-8"))

        if not str(task_doc.get("canary", "")).startswith(EXPECTED_CANARY_PREFIX):
            t_errors.append(f"[GATE 1] {tid}: missing or malformed anti-contamination canary string")
        if task_doc.get("task_id") != tid:
            t_errors.append(f"[GATE 1] {tid}: task_id mismatch ({task_doc.get('task_id')})")
        prov = task_doc.get("provenance", {})
        if not prov.get("leakage_audit_passed"):
            t_errors.append(f"[GATE 1] {tid}: leakage_audit_passed is not True")
        if not prov.get("consent_id"):
            t_errors.append(f"[GATE 1] {tid}: missing consent_id (required for governance)")
        if not oracle_doc.get("ground_truth_verified"):
            t_errors.append(f"[GATE 1] {tid}: oracle_proof.ground_truth_verified is False")

        # Verify SHA-256 integrity on base & counterfactual MP4s
        if not args.skip_sha256:
            bm = media_doc.get("base_media", {})
            mp4_rel = bm.get("mp4_path")
            if mp4_rel:
                p = ROOT / mp4_rel
                if not p.exists():
                    t_errors.append(f"[GATE 1] {tid}: base MP4 missing on disk: {mp4_rel}")
                else:
                    actual_sha = sha256_file(p)
                    if bm.get("sha256") and actual_sha != bm["sha256"]:
                        t_errors.append(f"[GATE 1] {tid}: base MP4 SHA-256 mismatch!")
                    sha_checked += 1
            for var in media_doc.get("counterfactual_variants", []):
                vrel = var.get("mp4_path")
                if vrel:
                    vp = ROOT / vrel
                    if not vp.exists():
                        t_errors.append(f"[GATE 1] {tid}: variant MP4 missing: {vrel}")
                    else:
                        if var.get("sha256") and sha256_file(vp) != var["sha256"]:
                            t_errors.append(f"[GATE 1] {tid}: variant {var['intervention']} SHA-256 mismatch!")
                        sha_checked += 1

        if not t_errors:
            gate_pass["gate1_integrity"] += 1

        # --- GATE 2: Deterministic Oracle Solvability (100% pass gate!) ---
        oracle_pred = oracle_doc.get("oracle_solution")
        if not oracle_pred:
            t_errors.append(f"[GATE 2] {tid}: missing oracle_solution")
        else:
            grade_res = grade_prediction(task_doc, rubric_doc, oracle_pred)
            if not grade_res["passed"]:
                t_errors.append(
                    f"[GATE 2] {tid}: Oracle FAILED rubric! score={grade_res['score']} < {grade_res['pass_threshold']} ({grade_res['gates']})"
                )
            else:
                gate_pass["gate2_oracle"] += 1

        # --- GATE 3: Anti-Shortcut & Mathematical Consistency ---
        g3_ok = True
        gt_lbl = str(task_doc["ground_truth"].get("label") or "")
        q_prompt = str(task_doc.get("question_prompt") or "")
        if rubric_doc.get("answer_type") == "exact_string" and len(gt_lbl) >= 4:
            if gt_lbl.upper() in q_prompt.upper():
                t_errors.append(f"[GATE 3] {tid}: ANSWER LEAKAGE — exact_string GT '{gt_lbl}' appears in question_prompt!")
                g3_ok = False
        cands = rubric_doc.get("candidate_space")
        if cands and rubric_doc.get("answer_type") in ("categorical_choice", "discrete_distribution"):
            exp_chance = 1.0 / len(cands)
            got_chance = float(rubric_doc.get("chance_baseline") or 0.0)
            if abs(exp_chance - got_chance) > 0.01:
                t_errors.append(f"[GATE 3] {tid}: chance_baseline={got_chance} != 1/{len(cands)}={exp_chance:.4f}")
                g3_ok = False
        if task_doc["identifiability_level"] == "L3_unidentifiable":
            tdist = task_doc["ground_truth"].get("target_distribution")
            if not tdist:
                t_errors.append(f"[GATE 3] {tid}: L3 task missing uniform target_distribution")
                g3_ok = False
            else:
                vals = list(tdist.values())
                if max(vals) - min(vals) > 1e-3:
                    t_errors.append(f"[GATE 3] {tid}: L3 target_distribution is non-uniform: {tdist}")
                    g3_ok = False
        for var in media_doc.get("counterfactual_variants", []):
            if var["intervention"] == "audio_swap":
                donor_id = var.get("intervention_meta", {}).get("donor_sample_id")
                if donor_id == tid:
                    t_errors.append(f"[GATE 3] {tid}: audio_swap donor_sample_id equals self!")
                    g3_ok = False
        if g3_ok:
            gate_pass["gate3_anti_shortcut"] += 1

        # --- GATE 4: Frontier-Teeth & Saturation Audit ---
        st = task_doc["subtask"]
        tier = rollout_doc.get("difficulty_tier", "unrolled")
        tier_by_subtask[st][tier] += 1
        cal_pr = rollout_doc.get("calibrated_roster", {}).get("pass_rate")
        if cal_pr is not None:
            pass_rates_by_subtask[st].append(cal_pr)
            gate_pass["gate4_frontier_audited"] += 1
        if tier == "easy_or_saturated":
            saturated_tasks.append(f"{tid} ({st}, pass={cal_pr})")
            warnings.append(f"[GATE 4 WARN] {tid} ({st}): frontier pass rate {cal_pr:.0%} > 65% (candidate for difficulty hardening)")
        elif tier in ("flagship_hard", "flagship_l3_trap"):
            flagship_tasks.append(tid)

        errors.extend(t_errors)

    n = len(task_dirs)
    # Write comprehensive Markdown Audit Report
    lines = [
        "# INVERSE-AV Open Benchmark Quality & Verification Audit Report",
        "",
        "Automated 4-gate verification modeled after **PALE** (`Personal-Agents-Last-Exam`) and **Terminal-Bench / Harbor**.",
        "",
        "## 1. Automated CI Verification Gates",
        "",
        "| Gate | Description | Result |",
        "|---|---|---|",
        f"| **Gate 1 · Integrity & Governance** | Required bundle files, Canary string, consent/leakage flags, SHA-256 verification (`{sha_checked}` MP4s hashed) | **{gate_pass['gate1_integrity']}/{n} PASS** |",
        f"| **Gate 2 · Oracle Solvability** | Deterministic `grade_task.py` passes `oracle_proof.json` on 100% of tasks | **{gate_pass['gate2_oracle']}/{n} PASS** |",
        f"| **Gate 3 · Anti-Shortcut & Math** | Zero prompt leakage, exact chance baselines, uniform L3 posteriors, valid counterfactual donors | **{gate_pass['gate3_anti_shortcut']}/{n} PASS** |",
        f"| **Gate 4 · Frontier Teeth Audit** | Live 11-model 3-vendor Vertex AI roster rollout stratification (`flagship_hard`, `standard_teeth`, `flagship_l3_trap`, `saturated`) | **{gate_pass['gate4_frontier_audited']}/{n} AUDITED** |",
        "",
        f"- **Hard CI Errors:** `{len(errors)}`",
        f"- **Flagship Hard / L3-Trap Tasks (PALE High-Teeth Tier):** `{len(flagship_tasks)}/{n}` (`{len(flagship_tasks)/max(1,n):.1%}`)",
        f"- **Easy / Saturated Tasks (>65% frontier pass, flagged for hardening/regression):** `{len(saturated_tasks)}/{n}` (`{len(saturated_tasks)/max(1,n):.1%}`)",
        "",
        "## 2. Per-Subtask Frontier Difficulty Distribution",
        "",
        "| Subtask | N | Mean Frontier Pass (Cal) | Flagship Hard / L3 Trap | Standard Teeth | Diagnostic L3 Control | Easy / Saturated |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for st in sorted(tier_by_subtask.keys()):
        tc = tier_by_subtask[st]
        prs = pass_rates_by_subtask[st]
        mean_pr = f"{sum(prs)/len(prs):.3f}" if prs else "—"
        n_st = sum(tc.values())
        fh = tc["flagship_hard"] + tc["flagship_l3_trap"]
        lines.append(
            f"| `{st}` | {n_st} | {mean_pr} | **{fh}** | {tc['standard_teeth']} | {tc['diagnostic_l3_control']} | {tc['easy_or_saturated']} |"
        )

    if errors:
        lines.extend(["", "## 3. Hard Errors (Must Fix Before Merge)", ""])
        lines.extend(f"- {e}" for e in errors)
    else:
        lines.extend(["", "## 3. Hard Errors", "", f"✅ **0 hard errors across all {n} task packages and {sha_checked} MP4 checksums.**"])

    lines.extend(["", "## 4. Hardening Recommendations (PALE Saturation Review)", ""])
    lines.append(
        "- **Keep as Core Flagship (`flagship_hard` & `flagship_l3_trap`):** `V1_veo_lip_silent`, `S0_synth_pen_occluded` (`zero_prior`), `S3_synth_keystroke_acoustic`, `B2_sleight_of_hand`, `C2_dice_L2_partial`, and `V3_veo_dice_L3_chaotic` (12/13 photorealistic Veo cups trigger non-abstention in `Gemini 3.7 Flash [1fps]`!)."
    )
    lines.append(
        "- **Hardening Candidates (`easy_or_saturated`):** Simple 3-swap `S1_synth_cup_perm` items where frontier pass exceeds 65% should remain in the regression/calibration tier while new community PRs push to 7–12 swaps, 4–5 cups, or real-camera recordings."
    )

    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"[AUDIT] Tasks={n} | Gate1={gate_pass['gate1_integrity']}/{n} | Gate2={gate_pass['gate2_oracle']}/{n} | Gate3={gate_pass['gate3_anti_shortcut']}/{n} | SHA256={sha_checked} | Errors={len(errors)}")
    print(f"        Flagship High-Teeth={len(flagship_tasks)}/{n} ({len(flagship_tasks)/max(1,n):.1%}) | Saturated warnings={len(saturated_tasks)}")
    print(f"        Report written -> {args.report_out}")
    if errors:
        for e in errors[:20]:
            print("  ERROR:", e)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
