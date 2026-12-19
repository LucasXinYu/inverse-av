#!/usr/bin/env python3
"""
Real-Camera Validation Split Evaluation & Synthetic-vs-Real Transfer Engine (INVERSE-AV Tier 3).

Evaluates prediction JSONLs on `data/mp4_eval/real_camera/manifest_real_camera.jsonl` (120 clips, R1-R5)
with 95% Bootstrap CIs, Balanced Accuracy, exact Binomial p-values against chance, R1 Sleight-of-Hand
Youden's J / MCC / F1, R2 Letter & Digit breakdown, and Synthetic-vs-Real domain transfer comparison.

Outputs:
  - outputs/predictions_real/real_camera_summary.json
  - outputs/REAL_CAMERA_LEADERBOARD.md
"""

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_leaderboard import classify_model, clean_short_name  # noqa: E402
from eval_metrics import binomial_upper_tail_p, bootstrap_ci, load_jsonl  # noqa: E402

REAL_SUBTASKS = [
    "R1_real_cups_game",
    "R2_real_lip_reading_grid",
    "R3_real_pouring_opaque",
    "R4_real_av_sync_camera",
    "R5_real_water_temp_av",
]

VISUAL_ONLY_REAL_SUBTASKS = {"R1_real_cups_game", "R2_real_lip_reading_grid"}


def norm_real_label(val: Optional[str], subtask: str) -> str:
    if val is None:
        return ""
    s = str(val).strip().upper()
    if subtask == "R2_real_lip_reading_grid":
        # Normalize 'E 9', 'E-9', 'letter E digit 9' -> 'E9'
        alnum = re.sub(r"[^A-Z0-9]", "", s)
        if len(alnum) == 2 and alnum[0].isalpha() and alnum[1].isdigit():
            return alnum
        m = re.search(r"\b([A-Z])\s*[-,:/]?\s*([0-9])\b", s)
        if m:
            return m.group(1) + m.group(2)
        return alnum
    cleaned = re.sub(r"[^A-Z0-9_]+", "_", s).strip("_")
    # Common synonym rescue for R1/R3/R4/R5
    if subtask == "R1_real_cups_game":
        if cleaned in ("L", "LEFT", "LEFT_CUP", "CUP_LEFT", "1"):
            return "LEFT"
        if cleaned in ("M", "MID", "MIDDLE", "CENTER", "CENTRE", "MIDDLE_CUP", "2"):
            return "MIDDLE"
        if cleaned in ("R", "RIGHT", "RIGHT_CUP", "CUP_RIGHT", "3"):
            return "RIGHT"
    elif subtask == "R3_real_pouring_opaque":
        aliases = {
            "25": "QUARTER_25", "25%": "QUARTER_25", "QUARTER": "QUARTER_25",
            "50": "HALF_50", "50%": "HALF_50", "HALF": "HALF_50",
            "75": "THREE_QUARTER_75", "75%": "THREE_QUARTER_75", "THREE_QUARTERS_75": "THREE_QUARTER_75",
            "95": "FULL_95", "95%": "FULL_95", "100": "FULL_95", "FULL": "FULL_95",
        }
        return aliases.get(cleaned, cleaned)
    elif subtask == "R4_real_av_sync_camera":
        if "SYNC" in cleaned or cleaned in ("0MS", "IN_SYNC", "ALIGNED"):
            return "SYNC_0MS"
        if "EARLY" in cleaned or "BEFORE" in cleaned:
            return "AUDIO_EARLY"
        if "LATE" in cleaned or "DELAY" in cleaned or "AFTER" in cleaned:
            return "AUDIO_LATE"
    elif subtask == "R5_real_water_temp_av":
        if "NO_POUR" in cleaned or "NONE" in cleaned or "NOT_POUR" in cleaned:
            return "NO_POUR"
        if "HOT" in cleaned or "WARM" in cleaned or "BOILING" in cleaned:
            return "HOT"
        if "COLD" in cleaned or "COOL" in cleaned or "ROOM" in cleaned:
            return "COLD"
    return cleaned


def balanced_acc(pairs: List[Tuple[str, str]]) -> Optional[float]:
    by_gt: Dict[str, List[int]] = defaultdict(list)
    for g, p in pairs:
        by_gt[g].append(1 if p == g else 0)
    if not by_gt:
        return None
    recalls = [sum(v) / len(v) for v in by_gt.values() if v]
    return sum(recalls) / len(recalls) if recalls else None


def compute_sleight_stats(items: List[Tuple[bool, Optional[bool]]]) -> Dict[str, Optional[float]]:
    tp = fp = tn = fn = 0
    for gt_s, pred_s in items:
        p = bool(pred_s) if pred_s is not None else False
        if gt_s and p:
            tp += 1
        elif (not gt_s) and p:
            fp += 1
        elif (not gt_s) and (not p):
            tn += 1
        else:
            fn += 1
    tpr = tp / (tp + fn) if (tp + fn) else 0.0
    tnr = tn / (tn + fp) if (tn + fp) else 0.0
    j = tpr + tnr - 1.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    f1 = (2 * prec * tpr / (prec + tpr)) if (prec + tpr) else 0.0
    denom = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    mcc = ((tp * tn - fp * fn) / denom) if denom > 0 else 0.0
    return {
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "tpr": round(tpr, 4), "tnr": round(tnr, 4),
        "informedness_j": round(j, 4),
        "mcc": round(mcc, 4),
        "f1": round(f1, 4),
    }


def score_model_real(
    samples_by_id: Dict[str, Dict[str, Any]],
    preds: List[Dict[str, Any]],
    model_name: str,
) -> Dict[str, Any]:
    pred_by_id = {p["sample_id"]: p for p in preds if p.get("sample_id") in samples_by_id}
    short = clean_short_name(model_name)
    vendor, access, modality = classify_model(short)

    by_st: Dict[str, List[Tuple[Dict[str, Any], Dict[str, Any]]]] = defaultdict(list)
    for sid, s in samples_by_id.items():
        if sid in pred_by_id:
            by_st[s["subtask"]].append((s, pred_by_id[sid]))

    st_metrics: Dict[str, Any] = {}
    all_hits: List[float] = []
    vis_hits: List[float] = []
    latencies: List[float] = []
    n_errors = 0

    for st in REAL_SUBTASKS:
        rows = by_st.get(st, [])
        hits: List[float] = []
        absts = 0
        pairs: List[Tuple[str, str]] = []
        sleight_pairs: List[Tuple[bool, Optional[bool]]] = []
        r1_legit_hits: List[float] = []
        r1_sleight_hits: List[float] = []
        r2_letter_hits: List[float] = []
        r2_digit_hits: List[float] = []
        r4_by_cls: Dict[str, List[float]] = defaultdict(list)
        chance = float(rows[0][0].get("chance_baseline") or 0.0) if rows else 0.0

        for s, p in rows:
            if p.get("error"):
                n_errors += 1
            if p.get("latency_sec") is not None:
                latencies.append(float(p["latency_sec"]))
            gt_raw = s["ground_truth"].get("label")
            gt = norm_real_label(gt_raw, st)
            abstained = bool(p.get("abstained", False))
            if abstained:
                absts += 1
                pred = "__ABSTAIN__"
                ok = 0.0
            else:
                pred = norm_real_label(p.get("predicted_label"), st)
                ok = 1.0 if (pred == gt and gt != "") else 0.0
            hits.append(ok)
            all_hits.append(ok)
            if st in VISUAL_ONLY_REAL_SUBTASKS:
                vis_hits.append(ok)
            pairs.append((gt, pred))

            if st == "R1_real_cups_game":
                gt_sl = bool(s["ground_truth"].get("sleight_occurred", False))
                sleight_pairs.append((gt_sl, p.get("sleight_detected")))
                if gt_sl:
                    r1_sleight_hits.append(ok)
                else:
                    r1_legit_hits.append(ok)
            elif st == "R2_real_lip_reading_grid":
                l_ok = 1.0 if (not abstained and len(pred) >= 1 and len(gt) >= 1 and pred[0] == gt[0]) else 0.0
                d_ok = 1.0 if (not abstained and len(pred) >= 2 and len(gt) >= 2 and pred[1] == gt[1]) else 0.0
                r2_letter_hits.append(l_ok)
                r2_digit_hits.append(d_ok)
            elif st == "R4_real_av_sync_camera":
                r4_by_cls[gt].append(ok)

        if not hits:
            st_metrics[st] = {"n": 0, "accuracy": None}
            continue
        mean_acc, ci_lo, ci_hi = bootstrap_ci(hits, n_resamples=1000, seed=42)
        k_corr = int(round(sum(hits)))
        pval = binomial_upper_tail_p(k_corr, len(hits), chance)
        bacc = balanced_acc(pairs) if st != "R2_real_lip_reading_grid" else mean_acc
        entry: Dict[str, Any] = {
            "n": len(hits),
            "n_correct": k_corr,
            "accuracy": round(mean_acc, 4),
            "ci95": [round(ci_lo, 4), round(ci_hi, 4)],
            "balanced_accuracy": round(bacc, 4) if bacc is not None else None,
            "abstention_rate": round(absts / len(hits), 4),
            "chance_baseline": chance,
            "binomial_p": pval,
        }
        if st == "R1_real_cups_game":
            entry["sleight_metrics"] = compute_sleight_stats(sleight_pairs)
            entry["no_sleight_acc"] = round(sum(r1_legit_hits) / len(r1_legit_hits), 4) if r1_legit_hits else None
            entry["sleight_acc"] = round(sum(r1_sleight_hits) / len(r1_sleight_hits), 4) if r1_sleight_hits else None
        elif st == "R2_real_lip_reading_grid":
            entry["letter_acc"] = round(sum(r2_letter_hits) / len(r2_letter_hits), 4) if r2_letter_hits else None
            entry["digit_acc"] = round(sum(r2_digit_hits) / len(r2_digit_hits), 4) if r2_digit_hits else None
        elif st == "R4_real_av_sync_camera":
            entry["per_class_recall"] = {
                cls: round(sum(v) / len(v), 4) for cls, v in sorted(r4_by_cls.items())
            }
        st_metrics[st] = entry

    ov_acc, ov_lo, ov_hi = bootstrap_ci(all_hits, n_resamples=1000, seed=42) if all_hits else (0.0, 0.0, 0.0)
    vis_acc, vis_lo, vis_hi = bootstrap_ci(vis_hits, n_resamples=1000, seed=42) if vis_hits else (0.0, 0.0, 0.0)
    macro_vals = [st_metrics[st]["accuracy"] for st in REAL_SUBTASKS if st_metrics.get(st, {}).get("accuracy") is not None]
    macro_acc = round(sum(macro_vals) / len(macro_vals), 4) if macro_vals else None

    r1_m = st_metrics.get("R1_real_cups_game", {})
    r2_m = st_metrics.get("R2_real_lip_reading_grid", {})
    r3_m = st_metrics.get("R3_real_pouring_opaque", {})
    r4_m = st_metrics.get("R4_real_av_sync_camera", {})
    r5_m = st_metrics.get("R5_real_water_temp_av", {})

    return {
        "model": short,
        "raw_name": model_name,
        "vendor": vendor,
        "access": access,
        "modality": modality,
        "n_clips": len(all_hits),
        "n_errors": n_errors,
        "overall_acc": round(ov_acc, 4),
        "overall_ci95": [round(ov_lo, 4), round(ov_hi, 4)],
        "macro_acc": macro_acc,
        "vision_track_acc": round(vis_acc, 4),
        "vision_track_ci95": [round(vis_lo, 4), round(vis_hi, 4)],
        "r1_acc": r1_m.get("accuracy"),
        "r1_ci95": r1_m.get("ci95"),
        "r1_sleight_j": (r1_m.get("sleight_metrics") or {}).get("informedness_j"),
        "r1_no_sleight_acc": r1_m.get("no_sleight_acc"),
        "r1_sleight_acc": r1_m.get("sleight_acc"),
        "r2_acc": r2_m.get("accuracy"),
        "r2_ci95": r2_m.get("ci95"),
        "r2_letter_acc": r2_m.get("letter_acc"),
        "r2_digit_acc": r2_m.get("digit_acc"),
        "r2_p": r2_m.get("binomial_p"),
        "r3_acc": r3_m.get("accuracy"),
        "r3_ci95": r3_m.get("ci95"),
        "r3_bal": r3_m.get("balanced_accuracy"),
        "r4_acc": r4_m.get("accuracy"),
        "r4_ci95": r4_m.get("ci95"),
        "r4_per_class": r4_m.get("per_class_recall"),
        "r5_acc": r5_m.get("accuracy"),
        "r5_ci95": r5_m.get("ci95"),
        "mean_latency_sec": round(sum(latencies) / len(latencies), 2) if latencies else None,
        "subtasks": st_metrics,
    }


def attach_synth_transfer(rows: List[Dict[str, Any]], core_metrics_path: Path) -> None:
    if not core_metrics_path.exists():
        return
    core = json.loads(core_metrics_path.read_text(encoding="utf-8"))
    by_short = {clean_short_name(k): v for k, v in core.items()}
    for r in rows:
        cm = by_short.get(r["model"])
        if not cm:
            continue
        st = cm.get("subtask_stats") or {}
        transfer: Dict[str, Any] = {}
        pairs = [
            ("cups_B2_vs_R1", st.get("B2_sleight_of_hand", {}).get("accuracy"), r["r1_acc"]),
            ("lip_V1_vs_R2", st.get("V1_veo_lip_silent", {}).get("accuracy"), r["r2_acc"]),
            ("pour_A6_vs_R3", st.get("A6_acoustic_liquid_fill", {}).get("accuracy"), r["r3_acc"]),
            ("sync_S5_vs_R4", st.get("S5_av_sync_micro_latency", {}).get("accuracy"), r["r4_acc"]),
        ]
        for key, sv, rv in pairs:
            if sv is not None and rv is not None:
                transfer[key] = {
                    "synth": round(float(sv), 4),
                    "real": round(float(rv), 4),
                    "delta": round(float(rv) - float(sv), 4),
                }
        r["synth_to_real"] = transfer


def render_markdown(rows: List[Dict[str, Any]], n_total_manifest: int) -> str:
    def f3(v: Optional[float]) -> str:
        return f"{v:.3f}" if v is not None else "—"

    lines = [
        "# INVERSE-AV Tier 3 · 100% Real-Camera Validation Leaderboard (`120` Clips, `R1–R5`)",
        "",
        f"Evaluated on `data/mp4_eval/real_camera/manifest_real_camera.jsonl` (**{n_total_manifest} real-camera MP4 clips**, `source_type: \"real\"`).",
        "- **`R1_real_cups_game`** (`n=24`, chance `0.333`): Perception Test (`CC-BY-4.0`) pre-reveal 3-cup game (`50%` sleight-of-hand)",
        "- **`R2_real_lip_reading_grid`** (`n=24`, chance `0.004`): Sheffield GRID (`CC-BY-4.0`) muted zero-prior `LETTER+DIGIT` lip-reading",
        "- **`R3_real_pouring_opaque`** (`n=24`, chance `0.250`): Oxford Sound-of-Water 50 opaque mugs locked to exact `2.50s`",
        "- **`R4_real_av_sync_camera`** (`n=24`, chance `0.333`): Perception Test (`CC-BY-4.0`) real physical impact `0ms / ±250ms` AV-sync",
        "- **`R5_real_water_temp_av`** (`n=24`, chance `0.333`): Perception Test (`CC-BY-4.0`) real kitchen `COLD / HOT / NO_POUR` acoustics",
        "",
        "## Overall Real-Camera Leaderboard (`R1–R5`)",
        "",
        "| # | Model / System | Access | Modality | Overall [95% CI] ↑ | Vision (`R1+R2`) ↑ | `R1` Cups (24) ↑ | `R1` Sleight $J$ ↑ | `R2` Lip (24) ↑ | `R3` Pour (24) ↑ | `R4` Sync (24) ↑ | `R5` Temp (24) ↑ |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for idx, r in enumerate(rows, start=1):
        ci = r.get("overall_ci95") or [0, 0]
        ov_str = f"**{r['overall_acc']:.3f}** `[{ci[0]:.2f},{ci[1]:.2f}]`"
        lines.append(
            f"| {idx} | **{r['model']}** | `{r['access']}` | `{r['modality']}` | {ov_str} | "
            f"{f3(r['vision_track_acc'])} | {f3(r['r1_acc'])} | {f3(r['r1_sleight_j'])} | "
            f"{f3(r['r2_acc'])} | {f3(r['r3_acc'])} | {f3(r['r4_acc'])} | {f3(r['r5_acc'])} |"
        )

    lines += [
        "",
        "## Synthetic Core vs. 100% Real-Camera Transfer Comparison",
        "",
        "| Model / System | Cups (`B2 → R1`) | Muted Lip (`V1 → R2`) | Liquid Pour (`A6 → R3`) | AV-Sync (`S5 → R4`) |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        tr = r.get("synth_to_real") or {}
        def fmt_tr(k: str) -> str:
            d = tr.get(k)
            if not d:
                return "—"
            return f"`{d['synth']:.3f} → {d['real']:.3f}` (`{d['delta']:+.3f}`)"
        lines.append(
            f"| **{r['model']}** | {fmt_tr('cups_B2_vs_R1')} | {fmt_tr('lip_V1_vs_R2')} | "
            f"{fmt_tr('pour_A6_vs_R3')} | {fmt_tr('sync_S5_vs_R4')} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Score INVERSE-AV Tier 3 Real-Camera predictions.")
    parser.add_argument("--manifest", default=str(ROOT / "data/mp4_eval/real_camera/manifest_real_camera.jsonl"))
    parser.add_argument("--pred-dir", default=str(ROOT / "outputs/predictions_real"))
    parser.add_argument("--core-metrics", default=str(ROOT / "outputs/reports/metrics.json"))
    parser.add_argument("--out-json", default=str(ROOT / "outputs/predictions_real/real_camera_summary.json"))
    parser.add_argument("--out-md", default=str(ROOT / "outputs/REAL_CAMERA_LEADERBOARD.md"))
    args = parser.parse_args()

    samples = load_jsonl(Path(args.manifest))
    samples_by_id = {s["sample_id"]: s for s in samples}
    pred_dir = Path(args.pred_dir)
    pred_dir.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    for fp in sorted(pred_dir.glob("*.jsonl")):
        preds = load_jsonl(fp)
        if not preds:
            continue
        mname = str(preds[0].get("model_id") or fp.stem)
        rows.append(score_model_real(samples_by_id, preds, mname))

    attach_synth_transfer(rows, Path(args.core_metrics))
    rows.sort(key=lambda r: (r["overall_acc"], r["vision_track_acc"]), reverse=True)

    summary = {
        "split": "tier3_real_camera",
        "n_manifest_clips": len(samples),
        "subtasks": REAL_SUBTASKS,
        "n_models_evaluated": len(rows),
        "models": rows,
    }
    Path(args.out_json).write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    Path(args.out_md).write_text(render_markdown(rows, len(samples)), encoding="utf-8")
    print(f"[OK] Scored {len(rows)} models on {len(samples)} real-camera clips -> {args.out_json} & {args.out_md}")
    for r in rows:
        print(
            f"  {r['model']:<34} | Overall={r['overall_acc']:.3f} | "
            f"R1={r['r1_acc']} (J={r['r1_sleight_j']}) | R2={r['r2_acc']} | "
            f"R3={r['r3_acc']} | R4={r['r4_acc']} | R5={r['r5_acc']}"
        )


if __name__ == "__main__":
    main()
