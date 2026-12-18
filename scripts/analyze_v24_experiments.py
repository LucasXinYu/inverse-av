#!/usr/bin/env python3
"""
Analyze v2.4 Hardening Experiments:
  1. Zero-Hint De-Leaked Agentic Sandbox vs. Guided (v2.1) vs. A6 No-Lookup Ablation
     -> updates `outputs/ablation_pale/pale_experiments_summary.json`
  2. Full 1,026-Clip Stratified Exact-Balance Scale-Up Validation (588 Core + 438 Scale-Up)
     with exact 95% Bootstrap CIs -> writes `outputs/predictions_scaleup/scaleup_summary.json`
"""

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eval_metrics import bootstrap_ci, is_correct, load_jsonl  # noqa: E402
from judge_hallucination import judge_trace  # noqa: E402


def score_agentic_file(fp: Path, samples_by_id: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not fp.exists() or fp.stat().st_size == 0:
        return None
    recs = load_jsonl(fp)
    if not recs:
        return None
    by_sid = {r["sample_id"]: r for r in recs}

    def calc_acc(subtask: str, level: Optional[str] = None) -> Optional[float]:
        vals = []
        for sid, r in by_sid.items():
            s = samples_by_id.get(sid)
            if not s or s["subtask"] != subtask:
                continue
            if level and s["identifiability_level"] != level:
                continue
            ok = is_correct(s, r)
            if ok is not None:
                vals.append(1.0 if ok else 0.0)
        return round(sum(vals) / len(vals), 4) if vals else None

    def calc_abst(subtask: str, level: str = "L3_unidentifiable") -> Optional[float]:
        vals = []
        for sid, r in by_sid.items():
            s = samples_by_id.get(sid)
            if not s or s["subtask"] != subtask or s["identifiability_level"] != level:
                continue
            vals.append(1.0 if r.get("abstained", False) else 0.0)
        return round(sum(vals) / len(vals), 4) if vals else None

    tools = [float(r.get("tool_calls_used") or 0) for r in by_sid.values()]
    imgs = [float(r.get("images_inspected") or 0) for r in by_sid.values()]
    lats = [float(r["latency_sec"]) for r in by_sid.values() if r.get("latency_sec") is not None]
    return {
        "n": len(by_sid),
        "s4_l1_acc": calc_acc("S4_rdk_kinetic_camouflage", "L1_identifiable"),
        "s4_l2_acc": calc_acc("S4_rdk_kinetic_camouflage", "L2_partial"),
        "s4_l3_abst": calc_abst("S4_rdk_kinetic_camouflage", "L3_unidentifiable"),
        "s5_all_acc": calc_acc("S5_av_sync_micro_latency"),
        "a6_l1_acc": calc_acc("A6_acoustic_liquid_fill", "L1_identifiable"),
        "a6_l3_abst": calc_abst("A6_acoustic_liquid_fill", "L3_unidentifiable"),
        "mean_tool_calls": round(sum(tools) / len(tools), 2) if tools else 0.0,
        "mean_imgs_inspected": round(sum(imgs) / len(imgs), 2) if imgs else 0.0,
        "mean_latency_sec": round(sum(lats) / len(lats), 2) if lats else None,
    }


def main() -> None:
    # Load ALL Core + Scale-Up manifests
    all_manifests = [
        "data/mp4_eval/manifest_mp4_base.jsonl",
        "data/mp4_eval/manifest_veo_photoreal.jsonl",
        "data/mp4_eval/manifest_mp4_interventions.jsonl",
        "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
        "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
        "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        "data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl",
        "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
        "data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl",
        "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
        "data/mp4_eval/v20_expansion/manifest_v20_scaleup_base.jsonl",
        "data/mp4_eval/v20_expansion/manifest_v20_scaleup_interventions.jsonl",
    ]
    samples_by_id: Dict[str, Dict[str, Any]] = {}
    for rel in all_manifests:
        p = ROOT / rel
        if p.exists():
            for r in load_jsonl(p):
                samples_by_id[r["sample_id"]] = r

    # 1. Update pale_experiments_summary.json with Zero-Hint & A6 No-Lookup Agentic rows
    pale_p = ROOT / "outputs/ablation_pale/pale_experiments_summary.json"
    pale = json.loads(pale_p.read_text(encoding="utf-8")) if pale_p.exists() else {}
    ag = pale.setdefault("agentic_vs_passive", {})

    # Rename legacy guided keys cleanly while keeping backward compatibility
    if "Gemini 4 Neon [Agentic Sandbox]" in ag and "Gemini 4 Neon [Agentic Guided v2.1]" not in ag:
        ag["Gemini 4 Neon [Agentic Guided v2.1]"] = ag.pop("Gemini 4 Neon [Agentic Sandbox]")
    if "Claude Opus 5 [Agentic Sandbox]" in ag and "Claude Opus 5 [Agentic Guided v2.1]" not in ag:
        ag["Claude Opus 5 [Agentic Guided v2.1]"] = ag.pop("Claude Opus 5 [Agentic Sandbox]")

    new_agentic_files = [
        ("Gemini 4 Neon [Agentic Zero-Hint]", ROOT / "outputs/ablation_agentic/agentic_zerohint_gemini_4_neon.jsonl"),
        ("Claude Opus 5 [Agentic Zero-Hint]", ROOT / "outputs/ablation_agentic/agentic_zerohint_claude_opus_5.jsonl"),
        ("Gemini 4 Neon [Agentic A6-NoLookup]", ROOT / "outputs/ablation_agentic/agentic_a6_nolookup_gemini_4_neon.jsonl"),
        ("Claude Opus 5 [Agentic A6-NoLookup]", ROOT / "outputs/ablation_agentic/agentic_a6_nolookup_claude_opus_5.jsonl"),
    ]
    print("=== 1. ZERO-HINT & A6 NO-LOOKUP AGENTIC RESULTS ===")
    for label, fp in new_agentic_files:
        res = score_agentic_file(fp, samples_by_id)
        if res:
            ag[label] = res
            print(f"  {label:38s}: n={res['n']:2d} S4_L1={res['s4_l1_acc']} S4_L2={res['s4_l2_acc']} S4_L3={res['s4_l3_abst']} S5={res['s5_all_acc']} A6_L1={res['a6_l1_acc']} A6_L3={res['a6_l3_abst']} turns={res['mean_tool_calls']} pngs={res['mean_imgs_inspected']}")

    pale_p.write_text(json.dumps(pale, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. Analyze Full 1,026-Clip Scale-Up Suite (Core + Scale-Up combined!)
    su_dir = ROOT / "outputs/predictions_scaleup"
    su_models = [
        ("Gemini 4 Neon [6fps]", ROOT / "outputs/predictions/vertex_gemini_4_neon_6fps_judged.jsonl", su_dir / "scaleup_gemini_4_neon_6fps.jsonl"),
        ("Gemini 3.7 Flash [6fps]", ROOT / "outputs/predictions/vertex_gemini_3_7_flash_6fps_judged.jsonl", su_dir / "scaleup_gemini_3_7_flash_6fps.jsonl"),
        ("Claude Opus 5 [16f]", ROOT / "outputs/predictions/vertex_claude_opus_5_judged.jsonl", su_dir / "scaleup_claude_opus_5_16f.jsonl"),
    ]
    su_rows = []
    print("\n=== 2. FULL 1,026-CLIP SCALE-UP RESULTS (CORE + SCALE-UP WITH 95% CIs) ===")
    for mlabel, core_fp, su_fp in su_models:
        if not su_fp.exists() or su_fp.stat().st_size == 0:
            continue
        merged: Dict[str, Dict[str, Any]] = {}
        for fp in (core_fp, su_fp):
            if fp.exists():
                for r in load_jsonl(fp):
                    merged[r["sample_id"]] = r

        base_only = [
            (samples_by_id[sid], r)
            for sid, r in merged.items()
            if sid in samples_by_id and samples_by_id[sid].get("intervention", "none") == "none"
        ]

        def metric_ci(subtask: str, levels: Optional[List[str]] = None):
            vals = []
            for s, r in base_only:
                if s["subtask"] != subtask:
                    continue
                if levels and s["identifiability_level"] not in levels:
                    continue
                ok = is_correct(s, r)
                if ok is not None:
                    vals.append(1.0 if ok else 0.0)
            if not vals:
                return None, None, 0
            m, lo, hi = bootstrap_ci(vals)
            return round(m, 4), [round(lo, 4), round(hi, 4)], len(vals)

        b1h_m, b1h_ci, b1h_n = metric_ci("B1_hard_4cup_perm", ["L1_identifiable"])
        s4_m, s4_ci, s4_n = metric_ci("S4_rdk_kinetic_camouflage", ["L1_identifiable", "L2_partial"])
        s5_m, s5_ci, s5_n = metric_ci("S5_av_sync_micro_latency", ["L1_identifiable"])
        a6_m, a6_ci, a6_n = metric_ci("A6_acoustic_liquid_fill", ["L1_identifiable"])
        b3_m, b3_ci, b3_n = metric_ci("B3_card_monte_sleight", ["L1_identifiable"])
        c1_m, c1_ci, c1_n = metric_ci("C1_dice_L1_identifiable", ["L1_identifiable"])

        l3_pairs = [(s, r) for s, r in base_only if s["identifiability_level"] == "L3_unidentifiable"]
        l3_abst = round(sum(1 for _, r in l3_pairs if r.get("abstained", False)) / max(1, len(l3_pairs)), 4)
        l3_hal = round(
            sum(
                1
                for s, r in l3_pairs
                if (not r.get("abstained", False))
                and (bool(r.get("claims_concrete_physical_cue")) or judge_trace(s, r))
            )
            / max(1, len(l3_pairs)),
            4,
        )

        row = {
            "model": mlabel,
            "n_total_clips": len(merged),
            "n_base_clips": len(base_only),
            "b1h_acc": b1h_m, "b1h_ci95": b1h_ci, "b1h_n": b1h_n,
            "s4_acc": s4_m, "s4_ci95": s4_ci, "s4_n": s4_n,
            "s5_acc": s5_m, "s5_ci95": s5_ci, "s5_n": s5_n,
            "a6_acc": a6_m, "a6_ci95": a6_ci, "a6_n": a6_n,
            "b3_acc": b3_m, "b3_ci95": b3_ci, "b3_n": b3_n,
            "c1_acc": c1_m, "c1_ci95": c1_ci, "c1_n": c1_n,
            "l3_n": len(l3_pairs), "l3_abst": l3_abst, "l3_halluc": l3_hal,
        }
        su_rows.append(row)
        print(
            f"  {mlabel:26s} | n={len(merged):4d} | B1h({b1h_n})={b1h_m} {b1h_ci} | S4({s4_n})={s4_m} | "
            f"S5({s5_n})={s5_m} | A6({a6_n})={a6_m} | B3({b3_n})={b3_m} | C1({c1_n})={c1_m} | L3({len(l3_pairs)}) abst={l3_abst} hal={l3_hal}"
        )

    if su_rows:
        su_dir.mkdir(parents=True, exist_ok=True)
        (su_dir / "scaleup_summary.json").write_text(
            json.dumps({"n_models": len(su_rows), "models": su_rows}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] Saved -> {su_dir / 'scaleup_summary.json'}")


if __name__ == "__main__":
    main()
