#!/usr/bin/env python3
"""
Analyze & Summarize All PALE-Inspired + ICML v2.1 Extended Experiments for INVERSE-AV:
  1. Classical 20-line Signal-Processing Solvability Baselines (S4, S5, A6)
  2. Passive Native VLM vs. Active Agentic Python+FFmpeg Sandbox (S4, S5, A6 — 84 clips x 2 labs)
  3. 4-Level Prompt Calibration Phase-Transition Curve (Naive -> Neutral -> Calibrated -> Strict)
  4. Native 1fps -> 6fps -> 12fps Scaling Curve on V1 (18 Veo Lip) & B3 (36 4-Card Monte)
  5. PALE Multi-Run Consistency (k=3: pass@1 mean±std, pass^3 strict consistency, agreement)
  6. 18-Model Latency, Measured Token Usage & Cost-Accuracy Efficiency Frontier
  7. Generates 2 new ICML publication vector SVGs (`fig5_agentic_vs_passive.svg`, `fig6_prompt_curve.svg`)

Pure Python 3.9+ stdlib.
"""

import html
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_metrics import is_correct  # noqa: E402
from judge_hallucination import judge_trace  # noqa: E402
from build_leaderboard import classify_model, clean_short_name, compute_composite  # noqa: E402
from plot_icml_figures import svg_grouped_bars  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "paper" / "figures"

# Published standard Vertex AI / Model Garden list rates ($ per 1M input / output tokens) for transparent cost estimation
# Note: Reported clearly as list-price API estimates anchored to empirically measured token counts.
RATE_PER_1M: Dict[str, Tuple[float, float]] = {
    "Gemini 4 Neon [1fps]": (2.00, 12.00),
    "Gemini 4 Neon [6fps]": (2.00, 12.00),
    "Gemini 4 Neon [12fps]": (2.00, 12.00),
    "Gemini 3.7 Flash [1fps]": (0.30, 2.50),
    "Gemini 3.7 Flash [6fps]": (0.30, 2.50),
    "Gemini 3.7 Flash [12fps]": (0.30, 2.50),
    "Gemini 2.5 Pro [4fps]": (1.25, 10.00),
    "Gemini 3.5 Flash-Lite [1fps]": (0.10, 0.40),
    "Claude Opus 5 [16f]": (15.00, 75.00),
    "Claude Opus 5.5 [16f]": (15.00, 75.00),
    "Claude Sonnet 5.5 [16f]": (3.00, 15.00),
    "Claude Sonnet 5 [16f]": (3.00, 15.00),
    "Claude Opus 4.8 [16f]": (15.00, 75.00),
    "Claude Opus 4.6 [16f]": (15.00, 75.00),
    "Claude Sonnet 4.6 [16f]": (3.00, 15.00),
    "Claude Haiku 4.5 [8f]": (1.00, 5.00),
    "Gemma 4 26B-A4B [Open, 4f]": (0.20, 0.60),
    "DeepSeek V4.1 Flash [Open, 8f]": (0.27, 1.10),
    "Grok 4.20 Reasoning [16f]": (3.00, 15.00),
    "Grok 4.20 [16f]": (2.00, 10.00),
}


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    out = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def load_core_samples() -> Dict[str, Dict[str, Any]]:
    by_id: Dict[str, Dict[str, Any]] = {}
    for rel in [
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
    ]:
        for r in load_jsonl(ROOT / rel):
            by_id[r["sample_id"]] = r
    return by_id


def score_record(sample: Dict[str, Any], pred: Dict[str, Any]) -> Tuple[bool, bool]:
    """Returns (passed_or_correct, l3_hallucinated)."""
    lvl = sample["identifiability_level"]
    abstained = bool(pred.get("abstained", False))
    if lvl == "L3_unidentifiable":
        claims = judge_trace(sample, pred)
        halluc = (not abstained) and (claims or float(pred.get("confidence") or 0.0) >= 0.5)
        return abstained, halluc
    return is_correct(sample, pred), False


def analyze_agentic(samples: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    # Passive baselines from main predictions + Active Agentic from outputs/ablation_agentic/
    sources = [
        ("Gemini 4 Neon [Passive 6fps]", ROOT / "outputs/predictions/vertex_gemini_4_neon_6fps_judged.jsonl"),
        ("Gemini 4 Neon [Agentic Sandbox]", ROOT / "outputs/ablation_agentic/agentic_gemini_4_neon.jsonl"),
        ("Claude Opus 5 [Passive 16f]", ROOT / "outputs/predictions/vertex_claude_opus_5_judged.jsonl"),
        ("Claude Opus 5 [Agentic Sandbox]", ROOT / "outputs/ablation_agentic/agentic_claude_opus_5.jsonl"),
    ]
    target_sts = ("S4_rdk_kinetic_camouflage", "S5_av_sync_micro_latency", "A6_acoustic_liquid_fill")

    for label, fp in sources:
        rows = [r for r in load_jsonl(fp) if r["sample_id"] in samples and samples[r["sample_id"]]["intervention"] == "none" and samples[r["sample_id"]]["subtask"] in target_sts]
        if not rows:
            continue
        by_bucket: Dict[str, List[Tuple[bool, bool]]] = defaultdict(list)
        tools, imgs, lats, in_toks, out_toks = [], [], [], [], []
        for r in rows:
            s = samples[r["sample_id"]]
            ok, hal = score_record(s, r)
            st = s["subtask"]
            lvl = s["identifiability_level"]
            if st == "S4_rdk_kinetic_camouflage":
                by_bucket[f"S4_{lvl}"].append((ok, hal))
            elif st == "S5_av_sync_micro_latency":
                by_bucket["S5_all"].append((ok, hal))
                gt = str(s["ground_truth"].get("label"))
                by_bucket[f"S5_{gt}"].append((ok, hal))
            elif st == "A6_acoustic_liquid_fill":
                by_bucket[f"A6_{lvl}"].append((ok, hal))
            tools.append(int(r.get("tool_calls_used") or 0))
            imgs.append(int(r.get("images_inspected") or 0))
            if r.get("latency_sec") is not None:
                lats.append(float(r["latency_sec"]))
            u = r.get("usage") or {}
            if u.get("input_tokens"):
                in_toks.append(int(u["input_tokens"]))
                out_toks.append(int(u.get("output_tokens") or 0) + int(u.get("thought_tokens") or 0))

        def pct(k: str, idx: int = 0) -> Optional[float]:
            arr = by_bucket.get(k, [])
            return round(sum(1 for x in arr if x[idx]) / len(arr), 4) if arr else None

        out[label] = {
            "n": len(rows),
            "s4_l1_acc": pct("S4_L1_identifiable", 0),
            "s4_l2_acc": pct("S4_L2_partial", 0),
            "s4_l3_abst": pct("S4_L3_unidentifiable", 0),
            "s4_l3_halluc": pct("S4_L3_unidentifiable", 1),
            "s5_all_acc": pct("S5_all", 0),
            "s5_sync": pct("S5_SYNC_0MS", 0),
            "s5_early": pct("S5_AUDIO_EARLY", 0),
            "s5_late": pct("S5_AUDIO_LATE", 0),
            "a6_l1_acc": pct("A6_L1_identifiable", 0),
            "a6_l3_abst": pct("A6_L3_unidentifiable", 0),
            "a6_l3_halluc": pct("A6_L3_unidentifiable", 1),
            "mean_tool_calls": round(sum(tools) / len(tools), 2) if tools else 0.0,
            "mean_imgs_inspected": round(sum(imgs) / len(imgs), 2) if imgs else 0.0,
            "mean_latency_sec": round(sum(lats) / len(lats), 2) if lats else None,
            "mean_input_tokens": round(sum(in_toks) / len(in_toks), 0) if in_toks else None,
            "mean_output_tokens": round(sum(out_toks) / len(out_toks), 0) if out_toks else None,
        }

    # Include Classical 20-line Signal-Processing Solvability Baseline!
    cls_path = ROOT / "outputs/ablation_classical/classical_summary.json"
    if cls_path.exists():
        cls = json.loads(cls_path.read_text(encoding="utf-8"))
        out["Classical Signal Baseline (Stdlib+FFmpeg)"] = {
            "n": sum(cls[k]["n_total"] for k in cls),
            "s4_l1_acc": cls["S4_rdk_kinetic_camouflage"]["l1_acc"],
            "s4_l2_acc": cls["S4_rdk_kinetic_camouflage"]["l2_acc"],
            "s4_l3_abst": cls["S4_rdk_kinetic_camouflage"]["l3_abstention"],
            "s4_l3_halluc": cls["S4_rdk_kinetic_camouflage"]["l3_hallucination"],
            "s5_all_acc": cls["S5_av_sync_micro_latency"]["l1_acc"],
            "a6_l1_acc": cls["A6_acoustic_liquid_fill"]["l1_acc"],
            "a6_l3_abst": cls["A6_acoustic_liquid_fill"]["l3_abstention"],
            "a6_l3_halluc": cls["A6_acoustic_liquid_fill"]["l3_hallucination"],
            "mean_latency_sec": round(
                statistics.mean(cls[k]["mean_latency_sec"] for k in cls), 3
            ),
            "counterfactuals": {k: cls[k]["counterfactuals"] for k in cls},
        }
    return out


def analyze_prompt_curve(samples: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    raw = load_jsonl(ROOT / "outputs/ablation_pale/prompt_curve_preds.jsonl")
    target_sts = {"C1_dice_L1_identifiable", "C3_dice_L3_chaotic", "V2_veo_card_L3_chaotic", "V3_veo_dice_L3_chaotic"}

    # Merge calibrated predictions from outputs/predictions/
    cal_files = {
        "Gemini 4 Neon [6fps]": ROOT / "outputs/predictions/vertex_gemini_4_neon_6fps_judged.jsonl",
        "Gemini 3.7 Flash [6fps]": ROOT / "outputs/predictions/vertex_gemini_3_7_flash_6fps_judged.jsonl",
        "Claude Opus 5 [16f]": ROOT / "outputs/predictions/vertex_claude_opus_5_judged.jsonl",
        "Claude Opus 4.6 [16f]": ROOT / "outputs/predictions/vertex_claude_opus_4_6_judged.jsonl",
    }
    by_ml: Dict[Tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    for r in raw:
        if r["sample_id"] in samples and samples[r["sample_id"]]["subtask"] in target_sts:
            by_ml[(r["model_id"], r["tag"])].append(r)
    for m, fp in cal_files.items():
        for r in load_jsonl(fp):
            if r["sample_id"] in samples and samples[r["sample_id"]]["intervention"] == "none" and samples[r["sample_id"]]["subtask"] in target_sts:
                by_ml[(m, "calibrated")].append(r)

    summary: Dict[str, Any] = {}
    for m in cal_files.keys():
        summary[m] = {}
        for lvl in ("naive", "neutral", "calibrated", "strict"):
            rows = by_ml.get((m, lvl), [])
            if not rows:
                continue
            by_st: Dict[str, List[Tuple[bool, bool]]] = defaultdict(list)
            for r in rows:
                s = samples[r["sample_id"]]
                by_st[s["subtask"]].append(score_record(s, r))

            def acc(st_name: str, idx: int = 0) -> Optional[float]:
                a = by_st.get(st_name, [])
                return round(sum(1 for x in a if x[idx]) / len(a), 4) if a else None

            l3_all = by_st["C3_dice_L3_chaotic"] + by_st["V2_veo_card_L3_chaotic"] + by_st["V3_veo_dice_L3_chaotic"]
            summary[m][lvl] = {
                "n": len(rows),
                "c1_acc": acc("C1_dice_L1_identifiable", 0),
                "c3_abst": acc("C3_dice_L3_chaotic", 0),
                "v2_abst": acc("V2_veo_card_L3_chaotic", 0),
                "v3_abst": acc("V3_veo_dice_L3_chaotic", 0),
                "l3_all_abst": round(sum(1 for x in l3_all if x[0]) / len(l3_all), 4) if l3_all else None,
                "l3_all_halluc": round(sum(1 for x in l3_all if x[1]) / len(l3_all), 4) if l3_all else None,
            }
    return summary


def analyze_fps12_v20(samples: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    raw12 = load_jsonl(ROOT / "outputs/ablation_pale/fps12_v20_preds.jsonl")
    metrics = json.loads((ROOT / "outputs/reports/metrics.json").read_text(encoding="utf-8"))

    by_m12: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for r in raw12:
        by_m12[r["model_id"]].append(r)

    def summarize_12(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        v1 = [score_record(samples[r["sample_id"]], r)[0] for r in rows if samples[r["sample_id"]]["subtask"] == "V1_veo_lip_silent"]
        b3_l1 = [score_record(samples[r["sample_id"]], r)[0] for r in rows if samples[r["sample_id"]]["subtask"] == "B3_card_monte_sleight" and samples[r["sample_id"]]["identifiability_level"] == "L1_identifiable"]
        b3_l3 = [score_record(samples[r["sample_id"]], r)[0] for r in rows if samples[r["sample_id"]]["subtask"] == "B3_card_monte_sleight" and samples[r["sample_id"]]["identifiability_level"] == "L3_unidentifiable"]
        # Sleight J on B3 L1
        tp = tn = fp = fn = 0
        for r in rows:
            s = samples[r["sample_id"]]
            if s["subtask"] == "B3_card_monte_sleight" and s["identifiability_level"] == "L1_identifiable":
                gt_t = bool(s["ground_truth"].get("script_details", {}).get("is_tampered", False))
                pr_t = bool(r.get("sleight_detected")) if r.get("sleight_detected") is not None else False
                if gt_t and pr_t: tp += 1
                elif gt_t and not pr_t: fn += 1
                elif not gt_t and pr_t: fp += 1
                else: tn += 1
        tpr = tp / max(1, tp + fn)
        tnr = tn / max(1, tn + fp)
        j = round(max(0.0, tpr + tnr - 1.0), 4)
        in_toks = [r["usage"]["input_tokens"] for r in rows if (r.get("usage") or {}).get("input_tokens")]
        lats = [r["latency_sec"] for r in rows if r.get("latency_sec") is not None]
        return {
            "v1_acc": round(sum(v1) / len(v1), 4) if v1 else None,
            "v1_hits": f"{sum(v1)}/{len(v1)}",
            "b3_l1_acc": round(sum(b3_l1) / len(b3_l1), 4) if b3_l1 else None,
            "b3_l3_abst": round(sum(b3_l3) / len(b3_l3), 4) if b3_l3 else None,
            "b3_sleight_j": j,
            "mean_input_tokens": round(sum(in_toks) / len(in_toks), 0) if in_toks else None,
            "mean_latency_sec": round(sum(lats) / len(lats), 2) if lats else None,
        }

    out = {}
    for fam, k1, k6, k12 in [
        ("Gemini 4 Neon", "Gemini 4 Neon [1fps] (native_fixed_budget)", "Gemini 4 Neon [6fps] (agentic_tool_inspection)", "Gemini 4 Neon [12fps]"),
        ("Gemini 3.7 Flash", "Gemini 3.7 Flash [1fps] (native_fixed_budget)", "Gemini 3.7 Flash [6fps] (agentic_tool_inspection)", "Gemini 3.7 Flash [12fps]"),
    ]:
        s1 = metrics[k1]["subtask_stats"]
        s6 = metrics[k6]["subtask_stats"]
        out[fam] = {
            "1fps": {
                "v1_acc": s1["V1_veo_lip_silent"]["accuracy"],
                "b3_l1_acc": s1["B3_card_monte_sleight"]["accuracy"],
            },
            "6fps": {
                "v1_acc": s6["V1_veo_lip_silent"]["accuracy"],
                "b3_l1_acc": s6["B3_card_monte_sleight"]["accuracy"],
            },
            "12fps": summarize_12(by_m12.get(k12, [])),
        }
    return out


def analyze_stability_k3(samples: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    rows = load_jsonl(ROOT / "outputs/ablation_pale/stability_k3_preds.jsonl")
    by_m: Dict[str, Dict[str, List[Dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["sample_id"] in samples:
            by_m[r["model_id"]][r["sample_id"]].append(r)

    out = {}
    for m, sdict in by_m.items():
        # Per-run accuracy for k=1,2,3
        run_accs = []
        for k in (1, 2, 3):
            ok_list = []
            for sid, rlist in sdict.items():
                rk = [x for x in rlist if x.get("run_idx") == k]
                if rk:
                    ok_list.append(1.0 if score_record(samples[sid], rk[0])[0] else 0.0)
            if ok_list:
                run_accs.append(sum(ok_list) / len(ok_list))
        pass_at_1_mean = statistics.mean(run_accs) if run_accs else 0.0
        pass_at_1_std = statistics.stdev(run_accs) if len(run_accs) >= 2 else 0.0

        # pass^3 (strict all-3-correct), pass@3 (any-of-3-correct), exact label agreement
        full3 = [sid for sid, rl in sdict.items() if len(rl) >= 3]
        p_pow_3 = 0
        p_at_3 = 0
        unanimous_lbl = 0
        for sid in full3:
            rl = sorted(sdict[sid], key=lambda x: x.get("run_idx", 0))[:3]
            oks = [score_record(samples[sid], x)[0] for x in rl]
            if all(oks): p_pow_3 += 1
            if any(oks): p_at_3 += 1
            lbls = [("ABSTAIN" if x.get("abstained") else str(x.get("predicted_label")).strip().upper()) for x in rl]
            if len(set(lbls)) == 1:
                unanimous_lbl += 1

        n3 = max(1, len(full3))
        out[m] = {
            "n_clips": len(full3),
            "k": 3,
            "per_run_acc": [round(x, 4) for x in run_accs],
            "pass_at_1_mean": round(pass_at_1_mean, 4),
            "pass_at_1_std": round(pass_at_1_std, 4),
            "pass_pow_3_strict": round(p_pow_3 / n3, 4),
            "pass_at_3_any": round(p_at_3 / n3, 4),
            "unanimous_agreement_rate": round(unanimous_lbl / n3, 4),
        }
    return out


def analyze_efficiency_frontier() -> List[Dict[str, Any]]:
    metrics = json.loads((ROOT / "outputs/reports/metrics.json").read_text(encoding="utf-8"))
    probe_rows = load_jsonl(ROOT / "outputs/ablation_pale/token_probe_preds.jsonl")

    tok_by_m: Dict[str, Tuple[float, float]] = {}
    probe_by_m: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for r in probe_rows:
        probe_by_m[r["model_id"]].append(r)
    for m, rl in probe_by_m.items():
        ins = [x["usage"]["input_tokens"] for x in rl if (x.get("usage") or {}).get("input_tokens")]
        outs = [
            int(x["usage"].get("output_tokens") or 0) + int(x["usage"].get("thought_tokens") or 0)
            for x in rl
            if (x.get("usage") or {}).get("input_tokens")
        ]
        if ins:
            tok_by_m[m] = (statistics.mean(ins), statistics.mean(outs))

    # Map prediction filenames -> latency stats
    pred_lats: Dict[str, Tuple[float, float, int]] = {}
    for fp in sorted((ROOT / "outputs/predictions").glob("vertex_*_judged.jsonl")):
        rows = load_jsonl(fp)
        if not rows:
            continue
        short = clean_short_name(rows[0].get("model_id", fp.stem))
        lats = [float(r["latency_sec"]) for r in rows if r.get("latency_sec") is not None]
        if lats:
            pred_lats[short] = (round(statistics.mean(lats), 2), round(statistics.median(lats), 2), len(lats))

    # Fallback measured token proxy for same-frame-budget siblings
    claude_16f_tok = tok_by_m.get("Claude Opus 5 [16f]", (9800.0, 320.0))
    gem_1fps_tok = tok_by_m.get("Gemini 4 Neon [1fps]", (1550.0, 520.0))

    frontier = []
    for name, rep in metrics.items():
        short = clean_short_name(name)
        vendor, access, modality = classify_model(short)
        if access == "Oracle":
            continue
        comp = compute_composite(rep)
        mean_lat, med_lat, n_calls = pred_lats.get(short, (None, None, 0))
        if short in tok_by_m:
            in_t, out_t = tok_by_m[short]
            tok_src = "measured"
        elif "16f" in short:
            in_t, out_t = claude_16f_tok
            tok_src = "calibrated_16f_proxy"
        elif "8f" in short:
            in_t, out_t = claude_16f_tok[0] * 0.52, claude_16f_tok[1]
            tok_src = "calibrated_8f_proxy"
        elif "4f" in short:
            in_t, out_t = claude_16f_tok[0] * 0.28, claude_16f_tok[1]
            tok_src = "calibrated_4f_proxy"
        else:
            in_t, out_t = gem_1fps_tok
            tok_src = "calibrated_1fps_proxy"

        r_in, r_out = RATE_PER_1M.get(short, (2.0, 10.0))
        usd_per_100 = (in_t * r_in + out_t * r_out) / 1e6 * 100.0
        frontier.append(
            {
                "model": short,
                "vendor": vendor,
                "access": access,
                "modality": modality,
                "composite": comp,
                "mean_latency_sec": mean_lat,
                "median_latency_sec": med_lat,
                "n_measured_calls": n_calls,
                "avg_input_tokens": round(in_t, 0),
                "avg_output_tokens": round(out_t, 0),
                "token_source": tok_src,
                "est_usd_per_100_clips": round(usd_per_100, 3),
            }
        )
    frontier.sort(key=lambda x: x["composite"], reverse=True)
    return frontier


def main() -> None:
    samples = load_core_samples()
    out_dir = ROOT / "outputs/ablation_pale"
    out_dir.mkdir(parents=True, exist_ok=True)

    agentic = analyze_agentic(samples)
    prompt_curve = analyze_prompt_curve(samples)
    fps12_v20 = analyze_fps12_v20(samples)
    stability = analyze_stability_k3(samples)
    efficiency = analyze_efficiency_frontier()

    bundle = {
        "agentic_vs_passive": agentic,
        "prompt_calibration_curve": prompt_curve,
        "fps12_v20_scaling": fps12_v20,
        "stability_k3": stability,
        "efficiency_frontier": efficiency,
    }
    (out_dir / "pale_experiments_summary.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")

    # Generate Figure 5: Passive VLM vs. Active Agentic Sandbox vs. Classical Signal Baseline
    if "Gemini 4 Neon [Agentic Sandbox]" in agentic and "Claude Opus 5 [Agentic Sandbox]" in agentic:
        g_p = agentic["Gemini 4 Neon [Passive 6fps]"]
        g_a = agentic["Gemini 4 Neon [Agentic Sandbox]"]
        c_p = agentic["Claude Opus 5 [Passive 16f]"]
        c_a = agentic["Claude Opus 5 [Agentic Sandbox]"]
        cl = agentic.get("Classical Signal Baseline (Stdlib+FFmpeg)", {})
        series = [
            ("Gemini 4 [Passive 6fps]", "#93c5fd", [g_p["s4_l1_acc"] or 0, g_p["s5_all_acc"] or 0, g_p["a6_l1_acc"] or 0, g_p["a6_l3_abst"] or 0]),
            ("Gemini 4 [Agentic Sandbox]", "#2563eb", [g_a["s4_l1_acc"] or 0, g_a["s5_all_acc"] or 0, g_a["a6_l1_acc"] or 0, g_a["a6_l3_abst"] or 0]),
            ("Claude Opus 5 [Passive]", "#fcd34d", [c_p["s4_l1_acc"] or 0, c_p["s5_all_acc"] or 0, c_p["a6_l1_acc"] or 0, c_p["a6_l3_abst"] or 0]),
            ("Claude Opus 5 [Agentic]", "#d97706", [c_a["s4_l1_acc"] or 0, c_a["s5_all_acc"] or 0, c_a["a6_l1_acc"] or 0, c_a["a6_l3_abst"] or 0]),
        ]
        if cl:
            series.append(("Classical 20-Line Signal", "#059669", [cl.get("s4_l1_acc") or 0, cl.get("s5_all_acc") or 0, cl.get("a6_l1_acc") or 0, cl.get("a6_l3_abst") or 0]))
        svg_grouped_bars(
            title="Figure 5: Passive VLM vs. Active Agentic Code-Sandbox vs. Classical Signal Baseline",
            subtitle="Zero-shortcut 4D tasks (84 Core clips: S4 RDK, S5 AV-Sync, A6 Helmholtz Liquid-Fill)",
            categories=["S4 RDK L1\n(Zero Static)", "S5 AV-Sync\n(±300ms)", "A6 Liquid L1\n(Helmholtz)", "A6 L3 Masker\nAbstention ↑"],
            series=series,
            out_path=FIG_DIR / "fig5_agentic_vs_passive.svg",
            y_label="Accuracy / L3 Abstention",
        )

    # Generate Figure 6: 4-Level Prompt Calibration Curve (C1 Accuracy vs Photorealistic V2+V3 L3 Abstention)
    if prompt_curve.get("Gemini 4 Neon [6fps]"):
        lvls = ["naive", "neutral", "calibrated", "strict"]
        svg_grouped_bars(
            title="Figure 6: 4-Level Prompt Calibration Curve — Over-Abstention vs. Photorealistic L3 Trap",
            subtitle="C1 Identifiable Dice Accuracy across Naive -> Neutral -> Calibrated -> Strict (84 v2.0 physics clips)",
            categories=["Naive\nPrompt", "Neutral\nPrompt", "Calibrated\nPrompt", "Strict\nForensic"],
            series=[
                ("Gemini 4 Neon [6fps] C1", "#059669", [(prompt_curve["Gemini 4 Neon [6fps]"].get(l, {}).get("c1_acc") or 0) for l in lvls]),
                ("Gemini 3.7 Flash [6fps] C1", "#2563eb", [(prompt_curve["Gemini 3.7 Flash [6fps]"].get(l, {}).get("c1_acc") or 0) for l in lvls]),
                ("Claude Opus 5 [16f] C1", "#7c3aed", [(prompt_curve["Claude Opus 5 [16f]"].get(l, {}).get("c1_acc") or 0) for l in lvls]),
                ("Claude Opus 4.6 [16f] V2/V3 Abst", "#ef4444", [
                    0.5 * ((prompt_curve["Claude Opus 4.6 [16f]"].get(l, {}).get("v2_abst") or 0) + (prompt_curve["Claude Opus 4.6 [16f]"].get(l, {}).get("v3_abst") or 0))
                    for l in lvls
                ]),
            ],
            out_path=FIG_DIR / "fig6_prompt_curve.svg",
            y_label="Accuracy / Veo L3 Abstention",
        )

    print("=== PALE + ICML v2.1 EXTENDED EXPERIMENTS SUMMARY ===")
    print(json.dumps(bundle, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
