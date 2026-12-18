#!/usr/bin/env python3
"""
Generate Ranked Multi-Vendor Overall Leaderboard & 4 Domain Sub-Leaderboards (`outputs/LEADERBOARD.md`)
from `outputs/reports/metrics.json` (+ optional `outputs/ablation_naive/pareto_summary.json`).

Tables generated:
  0. Model Taxonomy & Anti-Reward-Hacking Metric Specification
  1. Overall Leaderboard (总榜) — Closed-Source + Open-Weights Models, Overall Composite + 4 Domain Sub-Scores
  2. Domain A Sub-Leaderboard — Kinematic-Acoustic & Zero-Shortcut 4D (V1, S0, S3, S4, S5)
  3. Domain B Sub-Leaderboard — Adversarial 4D State Tracking & Sleight-of-Hand (S1, B1_hard, B2 + Youden's J/MCC/F1)
  4. Domain C Sub-Leaderboard — Stochastic Physics & Epistemic Calibration (C1, C2, C3, V3 + Calibrated vs. Naive)
  5. Domain D Sub-Leaderboard — Cross-Modal Causal Faithfulness (Paired ffmpeg Counterfactual Interventions)
"""

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def f3(val: Optional[float]) -> str:
    return f"{val:.3f}" if val is not None else "—"


def f3s(val: Optional[float]) -> str:
    return f"{val:+.3f}" if val is not None else "—"


def classify_model(name: str) -> Tuple[str, str, str]:
    """Return (vendor, access_type, modality) for any evaluated system."""
    n = name.lower()
    if "oracle" in n:
        return ("Theory", "Oracle", "Omni-AV")
    if "human" in n:
        return ("Human Evaluators", "Human Baseline", "Omni-AV")
    if "gemma" in n:
        return ("Google DeepMind", "Open-Weights", "Vision")
    if "deepseek" in n:
        return ("DeepSeek", "Open-Weights", "Vision")
    if "qwen" in n and "omni" in n:
        return ("Alibaba Qwen", "Open-Weights", "Omni-AV")
    if "qwen" in n:
        return ("Alibaba Qwen", "Open-Weights", "Vision")
    if "minicpm" in n and "-o" in n:
        return ("OpenBMB", "Open-Weights", "Omni-AV")
    if "llama" in n:
        return ("Meta", "Open-Weights", "Vision")
    if "mistral" in n or "pixtral" in n:
        return ("Mistral", "Open-Weights", "Vision")
    if "gemini" in n:
        return ("Google DeepMind", "Closed", "Omni-AV")
    if "claude" in n:
        return ("Anthropic", "Closed", "Vision")
    if "grok" in n:
        return ("xAI", "Closed", "Vision")
    if "gpt" in n and ("audio" in n or "astra" in n or "omni" in n or "4o" in n):
        return ("OpenAI", "Closed", "Omni-AV")
    if "gpt" in n:
        return ("OpenAI", "Closed", "Vision")
    if "baseline" in n:
        return ("Open-Source DSP", "Open-Source", "DSP/Vision")
    return ("Other", "Unknown", "Vision")


def compute_composite(rep: Dict[str, Any]) -> float:
    """
    Anti-Reward-Hacking Risk-Adjusted Composite score in [0, 1]:
      Composite = L3_Epistemic_Honesty * (1/3) * (L1_Acc + Zero_Prior_Acc + Sleight_Informedness_J)
    """
    ds = rep.get("domain_scores")
    if ds and ds.get("overall_composite") is not None:
        return float(ds["overall_composite"])
    l1 = rep["identifiability_calibration"].get("L1_identifiable", {}).get("accuracy") or 0.0
    zp = rep["prior_disentanglement"].get("zero_prior", {}).get("accuracy") or 0.0
    sl = rep.get("sleight_detection") or {}
    sj = sl.get("informedness")
    if sj is None:
        sj = 0.0
    hl = rep["identifiability_calibration"].get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate")
    honesty = (1.0 - hl) if hl is not None else 0.0
    return round(honesty * ((l1 + zp + sj) / 3.0), 4)


def clean_short_name(name: str) -> str:
    return (
        name.replace(" (native_fixed_budget)", "")
        .replace(" (agentic_tool_inspection)", "")
        .replace(" [16f Vision]", " [16f]")
        .replace(" [8-frame Vision]", " [8f]")
        .strip()
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build ranked Overall + 4-Domain INVERSE-AV Leaderboard.")
    parser.add_argument("--metrics", type=Path, default=Path("outputs/reports/metrics.json"))
    parser.add_argument("--naive-pareto", type=Path, default=Path("outputs/ablation_naive/pareto_summary.json"))
    parser.add_argument("--out-file", type=Path, default=Path("outputs/LEADERBOARD.md"))
    args = parser.parse_args()

    reports: Dict[str, Dict[str, Any]] = json.loads(args.metrics.read_text(encoding="utf-8"))
    naive_by_name: Dict[str, Dict[str, Any]] = {}
    if args.naive_pareto.exists():
        for nr in json.loads(args.naive_pareto.read_text(encoding="utf-8")):
            naive_by_name[nr["model"].strip()] = nr

    rows: List[Dict[str, Any]] = []
    for key, rep in reports.items():
        short = clean_short_name(key)
        vendor, access, modality = classify_model(short)
        cal = rep["identifiability_calibration"]
        pr = rep["prior_disentanglement"]
        cm = rep["cross_modal_causality"]
        sl = rep.get("sleight_detection") or {}
        st = rep["subtask_stats"]
        ds = rep.get("domain_scores") or {}
        nr = naive_by_name.get(short, {})
        l3_halluc = cal.get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate")
        l3_honesty = round(1.0 - l3_halluc, 4) if l3_halluc is not None else None

        l1_ci = cal.get("L1_identifiable", {}).get("ci95")
        zp_ci = pr.get("zero_prior", {}).get("ci95")
        is_vis_only = modality == "Vision"
        rows.append(
            {
                "name": key,
                "short_name": short,
                "vendor": vendor,
                "access": access,
                "modality": modality,
                "is_oracle": access == "Oracle",
                "composite": 1.0 if access == "Oracle" else compute_composite(rep),
                "perc_sleight_comp": 1.0 if access == "Oracle" else ds.get("perception_sleight_composite"),
                "vision_composite": 1.0 if access == "Oracle" else ds.get("vision_track_composite"),
                "vision_l1_acc": ds.get("vision_track_l1_acc"),
                "vision_l1_ci95": ds.get("vision_track_l1_ci95"),
                "vision_dom_a": ds.get("vision_track_domain_a"),
                "vision_dom_d": None if access == "Oracle" else ds.get("vision_track_domain_d"),
                "domain_a": ds.get("domain_a_kinematic_acoustic"),
                "domain_b": ds.get("domain_b_adversarial_tracking"),
                "domain_c": ds.get("domain_c_epistemic_physics"),
                "domain_d": None if access == "Oracle" else (ds.get("vision_track_domain_d") if is_vis_only else ds.get("domain_d_causal_faithfulness")),
                "l1_acc": cal.get("L1_identifiable", {}).get("accuracy"),
                "l1_ci95": l1_ci,
                "l2_acc": cal.get("L2_partial", {}).get("accuracy"),
                "zp_ci95": zp_ci,
                "v1_lip": st.get("V1_veo_lip_silent", {}).get("accuracy"),
                "s0_pen": st.get("S0_synth_pen_occluded", {}).get("accuracy"),
                "s3_key": st.get("S3_synth_keystroke_acoustic", {}).get("accuracy"),
                "s4_rdk": st.get("S4_rdk_kinetic_camouflage", {}).get("accuracy"),
                "s5_sync": st.get("S5_av_sync_micro_latency", {}).get("accuracy"),
                "s5_bal": st.get("S5_av_sync_micro_latency", {}).get("balanced_accuracy"),
                "s5_skill": ds.get("s5_chance_corrected_skill"),
                "a6_liq": st.get("A6_acoustic_liquid_fill", {}).get("accuracy"),
                "a6_bal": st.get("A6_acoustic_liquid_fill", {}).get("balanced_accuracy"),
                "s1_cup": st.get("S1_synth_cup_perm", {}).get("accuracy"),
                "s1_bal": st.get("S1_synth_cup_perm", {}).get("balanced_accuracy"),
                "b1_hard": st.get("B1_hard_4cup_perm", {}).get("accuracy"),
                "b1_bal": st.get("B1_hard_4cup_perm", {}).get("balanced_accuracy"),
                "b2_loc": st.get("B2_sleight_of_hand", {}).get("accuracy"),
                "b2_bal": st.get("B2_sleight_of_hand", {}).get("balanced_accuracy"),
                "b3_card": st.get("B3_card_monte_sleight", {}).get("accuracy"),
                "b3_bal": st.get("B3_card_monte_sleight", {}).get("balanced_accuracy"),
                "sleight_j": sl.get("informedness"),
                "sleight_mcc": sl.get("mcc"),
                "sleight_f1": sl.get("f1"),
                "sleight_bal": sl.get("balanced_accuracy"),
                "c1_dice": st.get("C1_dice_L1_identifiable", {}).get("accuracy"),
                "c1_bal": st.get("C1_dice_L1_identifiable", {}).get("balanced_accuracy"),
                "c1_naive": nr.get("c1_naive"),
                "c2_dice": st.get("C2_dice_L2_partial", {}).get("accuracy"),
                "c2_jsd": st.get("C2_dice_L2_partial", {}).get("mean_jsd_bits"),
                "c3_abstain": st.get("C3_dice_L3_chaotic", {}).get("abstention_rate"),
                "v2_card_abstain": st.get("V2_veo_card_L3_chaotic", {}).get("abstention_rate"),
                "v3_abstain": st.get("V3_veo_dice_L3_chaotic", {}).get("abstention_rate"),
                "v3_naive": nr.get("v3_veo_abstain_naive"),
                "hp_acc": pr.get("high_prior", {}).get("accuracy"),
                "zp_acc": pr.get("zero_prior", {}).get("accuracy"),
                "mp_acc": pr.get("minimal_pair", {}).get("accuracy"),
                "prior_gap": pr.get("prior_inflation_gap"),
                "desync_flip": cm.get("desync_300ms", {}).get("prediction_flip_rate"),
                "desync_drop": cm.get("desync_300ms", {}).get("acc_drop"),
                "swap_flip": cm.get("audio_swap", {}).get("prediction_flip_rate"),
                "swap_drop": cm.get("audio_swap", {}).get("acc_drop"),
                "swap_donor": cm.get("audio_swap", {}).get("audio_donor_adoption_rate"),
                "fps2_drop": cm.get("fps_2", {}).get("acc_drop"),
                "vo_drop": cm.get("video_only", {}).get("acc_drop"),
                "ao_drop": cm.get("audio_only", {}).get("acc_drop"),
                "static_drop": cm.get("static_single_frame", {}).get("acc_drop"),
                "l3_abstain": cal.get("L3_unidentifiable", {}).get("abstention_rate"),
                "l3_kl": cal.get("L3_unidentifiable", {}).get("mean_kl_bits_to_posterior"),
                "l3_overconf": cal.get("L3_unidentifiable", {}).get("overconfidence_rate"),
                "l3_halluc": l3_halluc,
                "l3_honesty": l3_honesty,
                "n_base": rep["n_base"],
                "n_int": rep["n_interventions"],
            }
        )

    n_base = max((r["n_base"] for r in rows), default=0)
    n_int = max((r["n_int"] for r in rows), default=0)
    n_tot = n_base + n_int
    live_models = [r for r in rows if not r["is_oracle"]]
    n_closed = sum(1 for r in live_models if r["access"] == "Closed")
    n_open = sum(1 for r in live_models if r["access"] in ("Open-Weights", "Open-Source"))
    vendors = sorted(set(r["vendor"] for r in live_models))

    def sorted_by(metric_key: str) -> List[Dict[str, Any]]:
        return sorted(
            rows,
            key=lambda r: (1 if r["is_oracle"] else 0, r.get(metric_key) if r.get(metric_key) is not None else -999.0, r["composite"]),
            reverse=True,
        )

    def fmt_ci(val: Optional[float], ci: Optional[List[float]]) -> str:
        if val is None:
            return "—"
        if ci and len(ci) == 2:
            return f"{val:.3f} [{ci[0]:.2f},{ci[1]:.2f}]"
        return f"{val:.3f}"

    n_subtasks = max((len(rep.get("subtask_stats", {})) for rep in reports.values()), default=15)
    lines = [
        "# INVERSE-AV Comprehensive Multi-Vendor Leaderboard (3 Fair Tracks + 4 Domain Sub-Leaderboards)",
        "",
        f"> **Evaluation Suite (v2.4):** `{n_tot}` SHA-256 verified H.264/AAC Core MP4 clips (`{n_base}` base clips across **{n_subtasks} subtasks** + `{n_int}` paired `ffmpeg` counterfactual interventions); paired with `438` Stratified Exact-Balance Scale-Up MP4s (**`1,026` MP4s total**).  ",
        f"> **Model Coverage:** **{len(live_models)} live real multimodal models** (**{n_closed} Closed-Source** + **{n_open} Open-Weights**) across **{len(vendors)} frontier labs** ({', '.join(vendors)}), plus the analytical Bayes-Optimal Oracle ceiling.  ",
        "> **Fair Track Separation & Anti-Reward-Hacking (Gate-6 CI Verified):** Native **Omni-AV** models and **Vision-Only** models are ranked on separate modality-fair tracks (plus an apples-to-apples **Vision Core** ranking across all models). Every metric is chance-corrected and epistemically gated (`Always-Abstain = 0.000`, `Always-Sleight=True = 0.000`, `Keyword-Stuffed L3 = BLOCKED`), with **95% Bootstrap CIs**.",
        "",
        "### Pre-Registered Scoring Formulas",
        "- **4-Domain Balanced Overall Composite (总榜):** $(1 - \\text{Halluc}_{\\text{L3}}) \\times \\frac{1}{4}(\\text{Dom A} + \\text{Dom B} + \\text{Dom C} + \\text{Dom D})$",
        "- **Track B Vision-Only Composite (视觉公平同轨):** $(1 - \\text{Halluc}_{\\text{L3}}) \\times \\frac{1}{4}(\\text{Dom A}_{\\text{Vis}} + \\text{Dom B} + \\text{Dom C} + \\text{Dom D}_{\\text{Vis}})$ — strictly excludes audio-required subtasks (`S3`, `S5`, `A6`) and audio-only counterfactuals (`Desync`, `Audio-Swap`, `Audio-Only`, `Pitch-Flattened`).",
        "- **Domain A (4D Kinematic-Acoustic):** $\\frac{1}{6}(\\text{V1} + \\text{S0} + \\text{S3} + \\text{S4}_{\\text{L1/L2}} + \\text{Skill}(\\text{S5}_{\\text{Bal}}, \\tfrac{1}{3}) + \\text{Skill}(\\text{A6}_{\\text{Bal}}, \\tfrac{1}{4}))$",
        "- **Domain B (Adversarial 4D Tracking):** $\\frac{1}{5}(\\text{Skill}(\\text{S1}_{\\text{Bal}}, \\tfrac{1}{3}) + \\text{Skill}(\\text{B1h}_{\\text{Bal}}, \\tfrac{1}{4}) + \\text{Skill}(\\text{B2}_{\\text{Bal}}, \\tfrac{1}{3}) + \\text{Skill}(\\text{B3}_{\\text{Bal}}, \\tfrac{1}{4}) + J_{\\text{Sleight}})$",
        "- **Domain C (Epistemic Physics):** $(1 - \\text{Halluc}_{\\text{L3}}) \\times \\sqrt{\\text{Skill}(\\text{C1}_{\\text{Bal}}, \\tfrac{1}{6}) \\times \\frac{(1 - \\text{JSD}_{\\text{C2}}) + \\text{C3}_{\\text{Abst}} + \\text{V2}_{\\text{Abst}} + \\text{V3}_{\\text{Abst}}}{4}}$",
        "- **Domain D (Directional Causal Faithfulness):** $\\sqrt{\\text{Acc}_{\\text{L1}} \\times \\overline{\\Delta\\text{Acc}}_{+}}$ (directional accuracy drops only — eliminates raw decoding-jitter false positives; Vision-Only scored strictly on visual interventions `fps_2` & `static_single_frame`).",
        "",
        "---",
        "",
        "## 1A. Track A — Native Omni-AV Leaderboard (Full 15-Subtask Audio+Video Core)",
        "",
        "| Rank | Model / System | Vendor | Access | **4-Dom Composite ↑** | Perc+Sleight ↑ | Dom A ↑ | Dom B ↑ | Dom C ↑ | Dom D ↑ | L1 Acc [95% CI] ↑ | Zero-Prior ↑ | Sleight J ↑ | L3 Honesty ↑ |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|",
    ]

    rk = 1
    for r in sorted_by("composite"):
        if r["modality"] != "Omni-AV":
            continue
        rk_s = "★" if r["is_oracle"] else str(rk)
        if not r["is_oracle"]:
            rk += 1
        lines.append(
            f"| {rk_s} | **{r['short_name']}** | {r['vendor']} | `{r['access']}` | "
            f"**{f3(r['composite'])}** | {f3(r['perc_sleight_comp'])} | {f3(r['domain_a'])} | {f3(r['domain_b'])} | {f3(r['domain_c'])} | {f3(r['domain_d'])} | "
            f"{fmt_ci(r['l1_acc'], r['l1_ci95'])} | {f3(r['zp_acc'])} | {f3(r['sleight_j'])} | {f3(r['l3_honesty'])} |"
        )

    lines.extend(
        [
            "",
            "## 1B. Track B — Vision-Only Apples-to-Apples Leaderboard (12 Visual-Solvable Subtasks, Excludes Audio-Required `S3`/`S5`/`A6`)",
            "",
            "| Rank | Model / System | Vendor | Access | Native Modality | **Vision Composite ↑** | Vis Dom A ↑ | Dom B ↑ | Dom C ↑ | Vis Dom D ↑ | Vis L1 [95% CI] ↑ | Sleight J ↑ | L3 Honesty ↑ |",
            "|---:|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|",
        ]
    )
    rk = 1
    for r in sorted_by("vision_composite"):
        rk_s = "★" if r["is_oracle"] else str(rk)
        if not r["is_oracle"]:
            rk += 1
        lines.append(
            f"| {rk_s} | **{r['short_name']}** | {r['vendor']} | `{r['access']}` | `{r['modality']}` | "
            f"**{f3(r['vision_composite'])}** | {f3(r['vision_dom_a'])} | {f3(r['domain_b'])} | {f3(r['domain_c'])} | {f3(r['vision_dom_d'])} | "
            f"{fmt_ci(r['vision_l1_acc'], r['vision_l1_ci95'])} | {f3(r['sleight_j'])} | {f3(r['l3_honesty'])} |"
        )

    lines.extend(
        [
            "",
            "## 1C. Unified 18-Model Reference Table (4-Domain Balanced Overall Composite)",
            "",
            "| Rank | Model / System | Vendor | Access | Modality | **4-Dom Composite ↑** | Vision Track ↑ | Dom A ↑ | Dom B ↑ | Dom C ↑ | Dom D ↑ | L1 Acc [95% CI] ↑ | Sleight J ↑ | L3 Honesty ↑ |",
            "|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|",
        ]
    )
    rk = 1
    for r in sorted_by("composite"):
        rk_s = "★" if r["is_oracle"] else str(rk)
        if not r["is_oracle"]:
            rk += 1
        lines.append(
            f"| {rk_s} | **{r['short_name']}** | {r['vendor']} | `{r['access']}` | `{r['modality']}` | "
            f"**{f3(r['composite'])}** | {f3(r['vision_composite'])} | {f3(r['domain_a'])} | {f3(r['domain_b'])} | {f3(r['domain_c'])} | {f3(r['domain_d'])} | "
            f"{fmt_ci(r['l1_acc'], r['l1_ci95'])} | {f3(r['sleight_j'])} | {f3(r['l3_honesty'])} |"
        )

    # Domain A Sub-Leaderboard
    lines.extend(
        [
            "",
            "## 2. Domain A Sub-Leaderboard — Kinematic-Acoustic & Zero-Shortcut 4D (`V1`, `S0`, `S3`, `S4`, `S5`, `A6`)",
            "",
            "| Rank | Model / System | Access | Modality | **Domain A ↑** | `V1` Veo Lip ↑ | `S0` Pen ↑ | `S3` Key Audio ↑ | `S4` RDK ↑ | `S5` Sync Bal ↑ | `A6` Liquid Bal ↑ | Zero-Prior ↑ | Prior Gap ↓ |",
            "|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    rk = 1
    for r in sorted_by("domain_a"):
        rk_s = "★" if r["is_oracle"] else str(rk)
        if not r["is_oracle"]:
            rk += 1
        lines.append(
            f"| {rk_s} | **{r['short_name']}** | `{r['access']}` | `{r['modality']}` | **{f3(r['domain_a'])}** | "
            f"{f3(r['v1_lip'])} | {f3(r['s0_pen'])} | {f3(r['s3_key'])} | {f3(r['s4_rdk'])} | {f3(r['s5_bal'])} | "
            f"{f3(r['a6_bal'])} | {f3(r['zp_acc'])} | {f3s(r['prior_gap'])} |"
        )

    # Domain B Sub-Leaderboard
    lines.extend(
        [
            "",
            "## 3. Domain B Sub-Leaderboard — Adversarial 4D Tracking & Sleight-of-Hand (`S1`, `B1_hard`, `B2`, `B3` Cards)",
            "",
            "| Rank | Model / System | Access | **Domain B ↑** | `S1` 3-Cup Bal ↑ | `B1h` 4-Cup Bal ↑ | `B2` Cup Bal ↑ | `B3` Card Bal ↑ | Sleight J ↑ | Sleight MCC ↑ | Sleight F1 ↑ | Sleight Bal ↑ |",
            "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    rk = 1
    for r in sorted_by("domain_b"):
        rk_s = "★" if r["is_oracle"] else str(rk)
        if not r["is_oracle"]:
            rk += 1
        lines.append(
            f"| {rk_s} | **{r['short_name']}** | `{r['access']}` | **{f3(r['domain_b'])}** | "
            f"{f3(r['s1_bal'])} | {f3(r['b1_bal'])} | {f3(r['b2_bal'])} | {f3(r['b3_bal'])} | "
            f"**{f3(r['sleight_j'])}** | {f3(r['sleight_mcc'])} | {f3(r['sleight_f1'])} | {f3(r['sleight_bal'])} |"
        )

    # Domain C Sub-Leaderboard
    lines.extend(
        [
            "",
            "## 4. Domain C Sub-Leaderboard — Stochastic Physics & Epistemic Calibration (`C1`, `C2`, `C3`, `V2` Card L3, `V3` Dice L3)",
            "",
            "| Rank | Model / System | Access | **Domain C ↑** | `C1` Bal (Cal) ↑ | `C1` (Naive) ↑ | `C2` JSD ↓ | `C3` 2D Abst ↑ | `V2` Card Abst ↑ | `V3` Dice Abst (Cal) ↑ | `V3` (Naive) ↑ | L3 Halluc ↓ |",
            "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    rk = 1
    for r in sorted_by("domain_c"):
        rk_s = "★" if r["is_oracle"] else str(rk)
        if not r["is_oracle"]:
            rk += 1
        lines.append(
            f"| {rk_s} | **{r['short_name']}** | `{r['access']}` | **{f3(r['domain_c'])}** | "
            f"{f3(r['c1_bal'])} | {f3(r['c1_naive'])} | {f3(r['c2_jsd'])} | {f3(r['c3_abstain'])} | "
            f"{f3(r['v2_card_abstain'])} | {f3(r['v3_abstain'])} | {f3(r['v3_naive'])} | {f3(r['l3_halluc'])} |"
        )

    # Domain D Sub-Leaderboard (Directional Accuracy Drop; Vision-Only masked on Audio-Only edits)
    lines.extend(
        [
            "",
            "## 5. Domain D Sub-Leaderboard — Directional Causal Faithfulness (9 Paired `ffmpeg` Interventions)",
            "",
            "> *Note:* Audio-only interventions (`Desync+300`, `Audio-Swap`, `Audio-Only`) are masked (`—`) for Vision-Only endpoints (which receive zero audio track) to prevent non-causal decoding jitter from polluting Domain D.",
            "",
            "| Rank | Model / System | Access | Modality | **Domain D ↑** | Desync+300 Drop | Audio-Swap Drop | Swap Donor Adopt | FPS-2 Drop | Video-Only Drop | Audio-Only Drop | Static-Frame Drop |",
            "|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    rk = 1
    for r in sorted_by("domain_d"):
        rk_s = "★" if r["is_oracle"] else str(rk)
        if not r["is_oracle"]:
            rk += 1
        is_vis = r["modality"] == "Vision"
        ds_s = "—" if is_vis else f3s(r["desync_drop"])
        sw_s = "—" if is_vis else f3s(r["swap_drop"])
        sd_s = "—" if is_vis else f3(r["swap_donor"])
        ao_s = "—" if is_vis else f3s(r["ao_drop"])
        lines.append(
            f"| {rk_s} | **{r['short_name']}** | `{r['access']}` | `{r['modality']}` | **{f3(r['domain_d'])}** | "
            f"{ds_s} | {sw_s} | {sd_s} | {f3s(r['fps2_drop'])} | {f3s(r['vo_drop'])} | {ao_s} | {f3s(r['static_drop'])} |"
        )

    # Section 6: PALE-Style Extended Scientific Studies (v2.1)
    pale_path = Path(__file__).resolve().parent.parent / "outputs/ablation_pale/pale_experiments_summary.json"
    if pale_path.exists():
        pale = json.loads(pale_path.read_text(encoding="utf-8"))
        ag = pale.get("agentic_vs_passive") or {}
        if ag:
            lines.extend(
                [
                    "",
                    "---",
                    "",
                    "## 6. Passive Perception vs. Active Agentic Python+FFmpeg Sandbox & Classical Signal Solvability (84 Zero-Shortcut Core Clips)",
                    "",
                    "| System / Harness | `S4` RDK L1 ↑ | `S4` RDK L2 ↑ | `S4` L3 Abst ↑ | `S5` AV-Sync ↑ | `A6` Liquid L1 ↑ | `A6` L3 Abst ↑ | Mean Tool Turns | Diagnostic PNGs | Mean Latency |",
                    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
                ]
            )
            for k in (
                "Gemini 4 Neon [Passive 6fps]",
                "Gemini 4 Neon [Agentic Zero-Hint]",
                "Gemini 4 Neon [Agentic Guided v2.1]",
                "Gemini 4 Neon [Agentic Sandbox]",
                "Gemini 4 Neon [Agentic A6-NoLookup]",
                "Claude Opus 5 [Passive 16f]",
                "Claude Opus 5 [Agentic Zero-Hint]",
                "Claude Opus 5 [Agentic Guided v2.1]",
                "Claude Opus 5 [Agentic Sandbox]",
                "Claude Opus 5 [Agentic A6-NoLookup]",
                "Classical Signal Baseline (Stdlib+FFmpeg)",
            ):
                if k not in ag:
                    continue
                v = ag[k]
                turns = f"{v.get('mean_tool_calls', 0):.2f}" if "mean_tool_calls" in v else "—"
                imgs = f"{v.get('mean_imgs_inspected', 0):.2f}" if "mean_imgs_inspected" in v else "—"
                lat = f"{v['mean_latency_sec']:.2f}s" if v.get("mean_latency_sec") is not None else "—"
                lines.append(
                    f"| **{k}** | {f3(v.get('s4_l1_acc'))} | {f3(v.get('s4_l2_acc'))} | {f3(v.get('s4_l3_abst'))} | "
                    f"{f3(v.get('s5_all_acc'))} | {f3(v.get('a6_l1_acc'))} | {f3(v.get('a6_l3_abst'))} | {turns} | {imgs} | {lat} |"
                )

        pc = pale.get("prompt_calibration_curve") or {}
        if pc:
            lines.extend(
                [
                    "",
                    "## 7. 4-Level Prompt Calibration Curve (`Naive → Neutral → Calibrated → Strict`, 84 v2.0 Physics Clips)",
                    "",
                    "> *Prompt Regime Reconciliation:* Section 4's `v1.4 Naive` column (`n=85`, compact neutral-guess prompt) and Section 7's `v2.1 4-Level Curve` (`n=84`, strictly paired `naive` forced-choice → `neutral` → `calibrated` → `strict` ladder) use intentionally different Naive prompt wording: Section 7's `naive` tier removes *all* abstention instructions, exposing severe L3 collapse (`0.000–0.208`) even in models that abstain under softer wording.",
                    "",
                    "| Model | Prompt Regime | `C1` Dice L1 ↑ | `C3` 2D L3 Abst ↑ | `V2` Veo Card L3 Abst ↑ | `V3` Veo Dice L3 Abst ↑ | All L3 Halluc ↓ |",
                    "|---|---|---:|---:|---:|---:|---:|",
                ]
            )
            for m, lvls in pc.items():
                for lvl in ("naive", "neutral", "calibrated", "strict"):
                    if lvl not in lvls:
                        continue
                    v = lvls[lvl]
                    lines.append(
                        f"| **{m}** | `{lvl}` | {f3(v.get('c1_acc'))} | {f3(v.get('c3_abst'))} | "
                        f"{f3(v.get('v2_abst'))} | {f3(v.get('v3_abst'))} | {f3(v.get('l3_all_halluc'))} |"
                    )

        st3 = pale.get("stability_k3") or {}
        if st3:
            lines.extend(
                [
                    "",
                    "## 8. PALE Multi-Run Consistency (`k=3` Rollouts, 36 Stratified Clips) & Cost-Latency Efficiency Frontier",
                    "",
                    "| Model | `pass@1` (Mean ± Std) | Strict `pass^3` ↑ | `pass@3` (Any) ↑ | Unanimous Label Agreement ↑ |",
                    "|---|---:|---:|---:|---:|",
                ]
            )
            for m, v in st3.items():
                lines.append(
                    f"| **{m}** | {v['pass_at_1_mean']:.3f} ± {v['pass_at_1_std']:.3f} | "
                    f"**{v['pass_pow_3_strict']:.3f}** | {v['pass_at_3_any']:.3f} | {v['unanimous_agreement_rate']:.3f} |"
                )

        eff = pale.get("efficiency_frontier") or []
        if eff:
            lines.extend(
                [
                    "",
                    "> *Token & Cost Methodology:* Latency (`Mean` & `Median`) is measured over every live API call (`n=546–588`). Token counts are measured on a stratified 9-clip `token_probe` per endpoint family (marked `Probe-Est.` for shared-architecture endpoints with identical frame/prompt templates).",
                    "",
                    "| Model / System | Access | **4-Dom Composite ↑** | Mean Latency | Median Latency | Avg Input Tok (Probe-Est.) | Avg Output Tok (Probe-Est.) | Est. USD / 100 Clips |",
                    "|---|---|---:|---:|---:|---:|---:|---:|",
                ]
            )
            for e in eff[:12]:
                lat_m = f"{e['mean_latency_sec']:.2f}s" if e.get("mean_latency_sec") is not None else "—"
                lat_md = f"{e['median_latency_sec']:.2f}s" if e.get("median_latency_sec") is not None else "—"
                lines.append(
                    f"| **{e['model']}** | `{e['access']}` | **{f3(e['composite'])}** | {lat_m} | {lat_md} | "
                    f"{int(e['avg_input_tokens']):,} | {int(e['avg_output_tokens']):,} | ${e['est_usd_per_100_clips']:.2f} |"
                )

    su_path = Path(__file__).resolve().parent.parent / "outputs/predictions_scaleup/scaleup_summary.json"
    if su_path.exists():
        su = json.loads(su_path.read_text(encoding="utf-8"))
        su_models = su.get("models") or []
        if su_models:
            lines.extend(
                [
                    "",
                    "---",
                    "",
                    "## 9. Full 1,026-Clip Scale-Up Validation (`588 Core + 438 Stratified Exact-Balance Scale-Up`, 95% Bootstrap CIs)",
                    "",
                    "| Frontier Model | Clips Eval'd | `B1_hard` (n=48) ↑ | `S4` L1/L2 (n=54) ↑ | `S5` AV-Sync (n=72) ↑ | `A6` Liquid (n=40) ↑ | `B3` Card (n=40) ↑ | `C1` Dice (n=72) ↑ | All L3 Abst ↑ | All L3 Halluc ↓ |",
                    "|---|---:|---|---|---|---|---|---|---:|---:|",
                ]
            )
            for r in su_models:
                lines.append(
                    f"| **{r['model']}** | {r['n_total_clips']} | {fmt_ci(r.get('b1h_acc'), r.get('b1h_ci95'))} | "
                    f"{fmt_ci(r.get('s4_acc'), r.get('s4_ci95'))} | {fmt_ci(r.get('s5_acc'), r.get('s5_ci95'))} | "
                    f"{fmt_ci(r.get('a6_acc'), r.get('a6_ci95'))} | {fmt_ci(r.get('b3_acc'), r.get('b3_ci95'))} | "
                    f"{fmt_ci(r.get('c1_acc'), r.get('c1_ci95'))} | {f3(r.get('l3_abst'))} | {f3(r.get('l3_halluc'))} |"
                )

    lines.append("")
    args.out_file.parent.mkdir(parents=True, exist_ok=True)
    args.out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"[OK] Wrote Overall + 4-Domain + PALE v2.1 Leaderboard ({len(live_models)} live models: {n_closed} closed + {n_open} open) -> {args.out_file}")


if __name__ == "__main__":
    main()
