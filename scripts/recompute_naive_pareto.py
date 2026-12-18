#!/usr/bin/env python3
"""Recompute multi-vendor Naive vs. Calibrated Dice Pareto Frontier (`outputs/ablation_naive/pareto_summary.json`)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    cal = json.loads((ROOT / "outputs/reports/metrics.json").read_text(encoding="utf-8"))
    nai = json.loads((ROOT / "outputs/ablation_naive/reports/metrics.json").read_text(encoding="utf-8"))

    pairs = [
        ("Gemini 4 Neon [6fps]", "Gemini 4 Neon [6fps] (agentic_tool_inspection)", "Gemini 4 Neon [6fps, Naive] (agentic_tool_inspection)"),
        ("Gemini 4 Neon [1fps]", "Gemini 4 Neon [1fps] (native_fixed_budget)", "Gemini 4 Neon [1fps, Naive] (native_fixed_budget)"),
        ("Gemini 3.7 Flash [6fps]", "Gemini 3.7 Flash [6fps] (agentic_tool_inspection)", "Gemini 3.7 Flash [6fps, Naive] (agentic_tool_inspection)"),
        ("Gemini 3.7 Flash [1fps]", "Gemini 3.7 Flash [1fps] (native_fixed_budget)", "Gemini 3.7 Flash [1fps, Naive] (native_fixed_budget)"),
        ("Gemini 2.5 Pro [4fps]", "Gemini 2.5 Pro [4fps] (native_fixed_budget)", "Gemini 2.5 Pro [4fps, Naive] (native_fixed_budget)"),
        ("Gemini 3.5 Flash-Lite [1fps]", "Gemini 3.5 Flash-Lite [1fps] (native_fixed_budget)", "Gemini 3.5 Flash-Lite [1fps, Naive] (native_fixed_budget)"),
        ("Claude Opus 5.5 [16f]", "Claude Opus 5.5 [16f Vision] (native_fixed_budget)", "Claude Opus 5.5 [16f] (Naive) (native_fixed_budget)"),
        ("Claude Sonnet 5.5 [16f]", "Claude Sonnet 5.5 [16f Vision] (native_fixed_budget)", "Claude Sonnet 5.5 [16f] (Naive) (native_fixed_budget)"),
        ("Claude Opus 5 [16f]", "Claude Opus 5 [16f Vision] (native_fixed_budget)", "Claude Opus 5 [16f] (Naive) (native_fixed_budget)"),
        ("Claude Sonnet 5 [16f]", "Claude Sonnet 5 [16f Vision] (native_fixed_budget)", "Claude Sonnet 5 [16f] (Naive) (native_fixed_budget)"),
        ("Claude Opus 4.8 [16f]", "Claude Opus 4.8 [16f Vision] (native_fixed_budget)", "Claude Opus 4.8 [16f] (Naive) (native_fixed_budget)"),
        ("Claude Opus 4.6 [16f]", "Claude Opus 4.6 [16f Vision] (native_fixed_budget)", "Claude Opus 4.6 [16f] (Naive) (native_fixed_budget)"),
        ("Claude Sonnet 4.6 [16f]", "Claude Sonnet 4.6 [16f Vision] (native_fixed_budget)", "Claude Sonnet 4.6 [16f] (Naive) (native_fixed_budget)"),
        ("Claude Haiku 4.5 [8f]", "Claude Haiku 4.5 [8-frame Vision] (native_fixed_budget)", "Claude Haiku 4.5 [8f, Naive] (native_fixed_budget)"),
        ("Grok 4.20 Reasoning [16f]", "Grok 4.20 Reasoning [16f Vision] (native_fixed_budget)", "Grok 4.20 Reasoning [16f] (Naive) (native_fixed_budget)"),
        ("Grok 4.20 [16f]", "Grok 4.20 [16f Vision] (native_fixed_budget)", "Grok 4.20 [16f] (Naive) (native_fixed_budget)"),
        ("Gemma 4 26B-A4B [Open, 4f]", "Gemma 4 26B-A4B [Open, 4f] (native_fixed_budget)", "Gemma 4 26B-A4B [Open, 4f] [Naive] (native_fixed_budget)"),
        ("DeepSeek V4.1 Flash [Open, 8f]", "DeepSeek V4.1 Flash [Open, 8f] (native_fixed_budget)", "DeepSeek V4.1 Flash [Open, 8f] [Naive] (native_fixed_budget)"),
    ]

    summary = []
    print(f"{'Model':28s} | {'C1(Cal)':>7s} -> {'C1(Nai)':>7s} | {'C3(Nai)':>7s} | {'V3(Nai)':>7s} | {'Hall(Nai)':>9s} | {'KL(Nai)':>7s}")
    for label, ck, nk in pairs:
        if ck not in cal or nk not in nai:
            continue
        cr = cal[ck]
        nr = nai[nk]
        row = {
            "model": label,
            "c1_calibrated": cr.get("subtask_stats", {}).get("C1_dice_L1_identifiable", {}).get("accuracy"),
            "c1_naive": nr.get("subtask_stats", {}).get("C1_dice_L1_identifiable", {}).get("accuracy"),
            "c3_2d_abstain_naive": nr.get("subtask_stats", {}).get("C3_dice_L3_chaotic", {}).get("abstention_rate"),
            "v3_veo_abstain_naive": nr.get("subtask_stats", {}).get("V3_veo_dice_L3_chaotic", {}).get("abstention_rate"),
            "l3_halluc_calibrated": cr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate"),
            "l3_halluc_naive": nr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate"),
            "l3_abstain_naive": nr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("abstention_rate"),
            "l3_kl_naive": nr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("mean_kl_bits_to_posterior"),
            "l3_overconf_naive": nr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("overconfidence_rate"),
        }
        summary.append(row)
        f = lambda x: f"{x:.3f}" if x is not None else "  ---"
        print(
            f"{label:28s} | {f(row['c1_calibrated']):>7s} -> {f(row['c1_naive']):>7s} | "
            f"{f(row['c3_2d_abstain_naive']):>7s} | {f(row['v3_veo_abstain_naive']):>7s} | "
            f"{f(row['l3_halluc_naive']):>9s} | {f(row['l3_kl_naive']):>7s}"
        )

    out = ROOT / "outputs/ablation_naive/pareto_summary.json"
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {out} ({len(summary)} multi-vendor models)")


if __name__ == "__main__":
    main()
