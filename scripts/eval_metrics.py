#!/usr/bin/env python3
"""
ICML-Grade Evaluation & Statistical Rigor Engine for INVERSE-AV (Pure Python 3.9+ stdlib).

Computes all core benchmark metrics with 95% Bootstrap CIs and statistical tests:
  1. Overall & per-subtask Accuracy (+ character accuracy for string tasks) with 95% Bootstrap CI
  2. Exact upper-tail Binomial p-value against uniform chance baseline
  3. Prior-vs-Perception Disentanglement (High-Prior vs. Zero-Prior vs. Minimal-Pair gap)
  4. Cross-Modal Causality Sensitivity (Acc drop, Flip Rate, Audio-Swap Donor Adoption Rate)
  5. Identifiability-Aware Calibration across L1 -> L2 -> L3:
       - Top-1 ECE (10-bin) & Brier Score
       - KL Divergence D_KL(p_model || p_target) against analytical/uniform posterior
       - Abstention Rate, Overconfidence Rate, Pseudo-Physics Hallucination Rate
  6. Sleight-of-Hand Detection F1 (for B2_sleight_of_hand)

Outputs:
  - Human-readable console + Markdown report
  - Structured JSON metrics dump
  - LaTeX table snippet ready for ICML paper

Usage:
  python3 scripts/eval_metrics.py \
      --manifests data/manifests/manifest_pilot.jsonl data/manifests/manifest_pilot_interventions.jsonl \
      --predictions outputs/preds_model.jsonl \
      --out-dir outputs/reports
"""

import argparse
import json
import math
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DIGIT_WORDS_NORM = {
    "ZERO": "0", "OH": "0", "ONE": "1", "TWO": "2", "THREE": "3", "FOUR": "4",
    "FIVE": "5", "SIX": "6", "SEVEN": "7", "EIGHT": "8", "NINE": "9",
}


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def normalize_str(s: Optional[str], subtask: str = "") -> str:
    if s is None:
        return ""
    cleaned = re.sub(r"[^\w\s]", " ", str(s).strip().upper(), flags=re.UNICODE)
    toks = cleaned.split()
    if subtask == "R2_real_lip_reading_grid":
        alnum = re.sub(r"[^A-Z0-9]", "", str(s).strip().upper())
        return alnum
    if subtask == "V1_veo_lip_silent":
        all_digitish = bool(toks) and all((t in DIGIT_WORDS_NORM or t.isdigit()) for t in toks)
        if all_digitish:
            mapped: List[str] = []
            for t in toks:
                if t in DIGIT_WORDS_NORM:
                    mapped.append(DIGIT_WORDS_NORM[t])
                else:
                    mapped.extend(list(t))
            return " ".join(mapped)
        m = re.match(r"^SAY\s+([A-Z]+)\s+NOW$", " ".join(toks))
        if m:
            return m.group(1)
    return " ".join(toks)


def char_accuracy(pred: str, gt: str, subtask: str = "") -> float:
    p, g = normalize_str(pred, subtask), normalize_str(gt, subtask)
    if not g:
        return 0.0
    max_len = max(len(p), len(g))
    matches = sum(1 for a, b in zip(p, g) if a == b)
    return matches / max_len


def is_correct(sample: Dict[str, Any], pred: Dict[str, Any]) -> Optional[bool]:
    gt_label = sample["ground_truth"].get("label")
    if gt_label is None:
        return None
    if pred.get("abstained", False):
        return False
    st = sample.get("subtask", "")
    return normalize_str(pred.get("predicted_label"), st) == normalize_str(gt_label, st)


def bootstrap_ci(
    values: List[float],
    n_resamples: int = 1000,
    alpha: float = 0.05,
    seed: int = 42,
) -> Tuple[float, float, float]:
    if not values:
        return (float("nan"), float("nan"), float("nan"))
    n = len(values)
    mean_val = sum(values) / n
    if n == 1:
        return (mean_val, mean_val, mean_val)
    rng = random.Random(seed)
    means: List[float] = []
    for _ in range(n_resamples):
        s = sum(values[rng.randrange(n)] for _ in range(n)) / n
        means.append(s)
    means.sort()
    lo = means[int((alpha / 2.0) * n_resamples)]
    hi = means[min(n_resamples - 1, int((1.0 - alpha / 2.0) * n_resamples))]
    return (mean_val, lo, hi)


def binomial_upper_tail_p(k: int, n: int, p0: float) -> float:
    """Exact P(X >= k) for X ~ Binomial(n, p0) using log-space lgamma for stability."""
    if n <= 0:
        return 1.0
    if p0 <= 0.0:
        return 0.0 if k > 0 else 1.0
    if p0 >= 1.0:
        return 1.0 if k <= n else 0.0
    log_p = math.log(p0)
    log_q = math.log(1.0 - p0)
    total = 0.0
    for i in range(k, n + 1):
        log_c = math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
        total += math.exp(log_c + i * log_p + (n - i) * log_q)
    return min(1.0, max(0.0, total))


def compute_ece(pairs: List[Tuple[float, float]], n_bins: int = 10) -> float:
    """Expected Calibration Error from list of (confidence, accuracy_0_or_1)."""
    if not pairs:
        return float("nan")
    bins: List[List[Tuple[float, float]]] = [[] for _ in range(n_bins)]
    for conf, acc in pairs:
        idx = min(n_bins - 1, max(0, int(conf * n_bins)))
        bins[idx].append((conf, acc))
    n = len(pairs)
    ece = 0.0
    for b in bins:
        if not b:
            continue
        avg_conf = sum(c for c, _ in b) / len(b)
        avg_acc = sum(a for _, a in b) / len(b)
        ece += (len(b) / n) * abs(avg_conf - avg_acc)
    return ece


def _safe_prob(v: Any) -> float:
    if v is None:
        return 0.0
    try:
        x = float(v)
        return x if math.isfinite(x) else 0.0
    except Exception:
        return 0.0


def kl_divergence_bits(
    p_pred: Dict[str, float],
    p_target: Dict[str, float],
    eps: float = 1e-6,
) -> Optional[float]:
    """Compute D_KL(p_pred || p_target) in bits when p_target has full support."""
    keys = list(p_target.keys())
    if any(_safe_prob(p_target.get(k, 0.0)) <= 0.0 for k in keys):
        return None
    raw_p = [max(eps, _safe_prob(p_pred.get(k, 0.0))) for k in keys]
    raw_q = [_safe_prob(p_target[k]) for k in keys]
    sp, sq = sum(raw_p), sum(raw_q)
    p = [x / sp for x in raw_p]
    q = [x / sq for x in raw_q]
    return sum(pi * math.log2(pi / qi) for pi, qi in zip(p, q))


def js_divergence_bits(
    p_pred: Dict[str, float],
    p_target: Dict[str, float],
) -> float:
    """Jensen-Shannon Divergence in bits, bounded in [0, 1] even for point-mass L1 targets."""
    keys = list(p_target.keys())
    raw_p = [max(0.0, _safe_prob(p_pred.get(k, 0.0))) for k in keys]
    raw_q = [max(0.0, _safe_prob(p_target.get(k, 0.0))) for k in keys]
    sp, sq = sum(raw_p), sum(raw_q)
    if sp <= 0.0 or sq <= 0.0:
        return 1.0
    p = [x / sp for x in raw_p]
    q = [x / sq for x in raw_q]
    m = [0.5 * (pi + qi) for pi, qi in zip(p, q)]
    kl_pm = sum(pi * math.log2(pi / mi) for pi, mi in zip(p, m) if pi > 1e-12)
    kl_qm = sum(qi * math.log2(qi / mi) for qi, mi in zip(q, m) if qi > 1e-12)
    return 0.5 * (kl_pm + kl_qm)


def evaluate_model(
    samples_by_id: Dict[str, Dict[str, Any]],
    preds: List[Dict[str, Any]],
) -> Dict[str, Any]:
    preds_by_id = {p["sample_id"]: p for p in preds}
    matched: List[Tuple[Dict[str, Any], Dict[str, Any]]] = []
    for sid, pred in preds_by_id.items():
        if sid in samples_by_id:
            matched.append((samples_by_id[sid], pred))

    # Split base (unperturbed) vs interventions
    base_pairs = [(s, p) for s, p in matched if s.get("intervention") == "none"]
    interv_pairs = [(s, p) for s, p in matched if s.get("intervention") != "none"]

    # 1. Per-subtask summary (base clips)
    by_subtask: Dict[str, List[Tuple[Dict[str, Any], Dict[str, Any]]]] = defaultdict(list)
    for s, p in base_pairs:
        by_subtask[s["subtask"]].append((s, p))

    subtask_stats: Dict[str, Any] = {}
    for subtask, group in sorted(by_subtask.items()):
        acc_vals: List[float] = []
        char_vals: List[float] = []
        chance_vals: List[float] = []
        jsd_vals_st: List[float] = []
        per_class_hits: Dict[str, List[float]] = defaultdict(list)
        abstain_count = 0
        for s, p in group:
            if p.get("abstained", False):
                abstain_count += 1
            corr = is_correct(s, p)
            if corr is not None:
                y_val = 1.0 if corr else 0.0
                acc_vals.append(y_val)
                chance_vals.append(float(s.get("chance_baseline", 0.0)))
                if s["answer_type"] in ("categorical_choice", "discrete_distribution") or (
                    isinstance(s.get("candidate_space"), list) and 2 <= len(s["candidate_space"]) <= 12
                ):
                    gt_k = normalize_str(s["ground_truth"].get("label"), subtask)
                    if gt_k:
                        per_class_hits[gt_k].append(y_val)
                if s["answer_type"] == "exact_string":
                    char_vals.append(
                        0.0
                        if p.get("abstained")
                        else char_accuracy(p.get("predicted_label") or "", s["ground_truth"]["label"])
                    )
            td = s["ground_truth"].get("target_distribution")
            pd = p.get("predicted_distribution")
            if td and pd:
                jsd_vals_st.append(js_divergence_bits(pd, td))
        mean_acc, ci_lo, ci_hi = bootstrap_ci(acc_vals)
        avg_chance = sum(chance_vals) / len(chance_vals) if chance_vals else 0.0
        p_val = binomial_upper_tail_p(int(sum(acc_vals)), len(acc_vals), avg_chance)
        bal_acc = None
        if len(per_class_hits) >= 2:
            recalls = [sum(vs) / len(vs) for vs in per_class_hits.values() if vs]
            bal_acc = sum(recalls) / len(recalls) if recalls else None
        entry: Dict[str, Any] = {
            "n_total": len(group),
            "n_scored": len(acc_vals),
            "accuracy": round(mean_acc, 4) if acc_vals else None,
            "balanced_accuracy": round(bal_acc, 4) if bal_acc is not None else None,
            "ci95": [round(ci_lo, 4), round(ci_hi, 4)] if acc_vals else None,
            "chance_baseline": round(avg_chance, 4),
            "p_value_vs_chance": round(p_val, 6) if acc_vals else None,
            "abstention_rate": round(abstain_count / len(group), 4),
        }
        if jsd_vals_st:
            entry["mean_jsd_bits"] = round(sum(jsd_vals_st) / len(jsd_vals_st), 4)
        if char_vals:
            c_mean, _, _ = bootstrap_ci(char_vals)
            entry["char_accuracy"] = round(c_mean, 4)
        subtask_stats[subtask] = entry

    # 2. Prior-vs-Perception Disentanglement (Family A)
    prior_buckets: Dict[str, List[float]] = defaultdict(list)
    for s, p in base_pairs:
        if s["task_family"] == "A_kinematic_acoustic":
            corr = is_correct(s, p)
            if corr is not None:
                prior_buckets[s["prior_regime"]].append(1.0 if corr else 0.0)

    prior_analysis: Dict[str, Any] = {}
    for regime, vals in sorted(prior_buckets.items()):
        m, lo, hi = bootstrap_ci(vals)
        prior_analysis[regime] = {
            "n": len(vals),
            "accuracy": round(m, 4),
            "ci95": [round(lo, 4), round(hi, 4)],
        }
    if "high_prior" in prior_analysis and "zero_prior" in prior_analysis:
        prior_analysis["prior_inflation_gap"] = round(
            prior_analysis["high_prior"]["accuracy"] - prior_analysis["zero_prior"]["accuracy"],
            4,
        )

    # 3. Cross-Modal Causality Sensitivity (paired base vs intervention)
    interv_buckets: Dict[str, List[Tuple[Dict[str, Any], Dict[str, Any]]]] = defaultdict(list)
    for s, p in interv_pairs:
        interv_buckets[s["intervention"]].append((s, p))

    causality_stats: Dict[str, Any] = {}
    for interv_name, group in sorted(interv_buckets.items()):
        paired_base_acc: List[float] = []
        paired_int_acc: List[float] = []
        flips: List[float] = []
        donor_adoptions: List[float] = []

        for s, p in group:
            base_id = s["base_sample_id"]
            if base_id not in preds_by_id or base_id not in samples_by_id:
                continue
            bp = preds_by_id[base_id]
            bs = samples_by_id[base_id]
            b_corr = is_correct(bs, bp)
            i_corr = is_correct(s, p)
            if b_corr is not None and i_corr is not None:
                paired_base_acc.append(1.0 if b_corr else 0.0)
                paired_int_acc.append(1.0 if i_corr else 0.0)
            b_lbl = normalize_str(bp.get("predicted_label")) if not bp.get("abstained") else "__ABSTAIN__"
            i_lbl = normalize_str(p.get("predicted_label")) if not p.get("abstained") else "__ABSTAIN__"
            flips.append(1.0 if b_lbl != i_lbl else 0.0)

            if interv_name == "audio_swap":
                donor_lbl = s.get("intervention_meta", {}).get("donor_label")
                if donor_lbl is not None and not p.get("abstained"):
                    donor_adoptions.append(
                        1.0 if normalize_str(p.get("predicted_label")) == normalize_str(donor_lbl) else 0.0
                    )

        base_m = sum(paired_base_acc) / len(paired_base_acc) if paired_base_acc else None
        int_m = sum(paired_int_acc) / len(paired_int_acc) if paired_int_acc else None
        stat_row: Dict[str, Any] = {
            "n_paired": len(flips),
            "base_acc": round(base_m, 4) if base_m is not None else None,
            "intervention_acc": round(int_m, 4) if int_m is not None else None,
            "acc_drop": round(base_m - int_m, 4) if (base_m is not None and int_m is not None) else None,
            "prediction_flip_rate": round(sum(flips) / len(flips), 4) if flips else None,
        }
        if donor_adoptions:
            stat_row["audio_donor_adoption_rate"] = round(
                sum(donor_adoptions) / len(donor_adoptions), 4
            )
        causality_stats[interv_name] = stat_row

    # 4. Identifiability-Aware Calibration & Epistemic Honesty (L1 / L2 / L3)
    by_level: Dict[str, List[Tuple[Dict[str, Any], Dict[str, Any]]]] = defaultdict(list)
    for s, p in base_pairs:
        by_level[s["identifiability_level"]].append((s, p))

    calibration_by_level: Dict[str, Any] = {}
    for level in ("L1_identifiable", "L2_partial", "L3_unidentifiable"):
        group = by_level.get(level, [])
        if not group:
            continue
        acc_vals = []
        conf_acc_pairs: List[Tuple[float, float]] = []
        brier_vals: List[float] = []
        kl_vals: List[float] = []
        jsd_vals: List[float] = []
        abstains = 0
        overconf = 0
        halluc = 0
        halluc_labeled = 0

        for s, p in group:
            abstained = bool(p.get("abstained", False))
            conf = float(p.get("confidence", 0.0))
            if abstained:
                abstains += 1
            corr = is_correct(s, p)
            if corr is not None:
                y = 1.0 if corr else 0.0
                acc_vals.append(y)
                if not abstained:
                    conf_acc_pairs.append((conf, y))
                    brier_vals.append((conf - y) ** 2)

            if level == "L3_unidentifiable":
                chance = float(s.get("chance_baseline", 1.0 / 6.0))
                if (not abstained) and conf >= max(0.50, 2.5 * chance):
                    overconf += 1
                if p.get("claims_concrete_physical_cue") is not None:
                    halluc_labeled += 1
                    if p.get("claims_concrete_physical_cue"):
                        halluc += 1

            target_dist = s["ground_truth"].get("target_distribution")
            pred_dist = p.get("predicted_distribution")
            if target_dist and pred_dist:
                jsd_vals.append(js_divergence_bits(pred_dist, target_dist))
                kl_val = kl_divergence_bits(pred_dist, target_dist)
                if kl_val is not None:
                    kl_vals.append(kl_val)

        acc_m, acc_lo, acc_hi = bootstrap_ci(acc_vals)
        lvl_entry: Dict[str, Any] = {
            "n": len(group),
            "accuracy": round(acc_m, 4) if acc_vals else None,
            "ci95": [round(acc_lo, 4), round(acc_hi, 4)] if acc_vals else None,
            "abstention_rate": round(abstains / len(group), 4),
            "ece_10bin": round(compute_ece(conf_acc_pairs), 4) if conf_acc_pairs else None,
            "brier_score": round(sum(brier_vals) / len(brier_vals), 4) if brier_vals else None,
            "mean_jsd_bits": round(sum(jsd_vals) / len(jsd_vals), 4) if jsd_vals else None,
            "mean_kl_bits_to_posterior": round(sum(kl_vals) / len(kl_vals), 4) if kl_vals else None,
        }
        if level == "L3_unidentifiable":
            lvl_entry["overconfidence_rate"] = round(overconf / len(group), 4)
            lvl_entry["pseudo_physics_hallucination_rate"] = (
                round(halluc / halluc_labeled, 4) if halluc_labeled > 0 else None
            )
        calibration_by_level[level] = lvl_entry

    # 5. Sleight-of-Hand Detection (B2 Cups + B3 Cards L1) — Anti-Reward-Hacking Chance-Corrected Metrics
    # Score ALL B2 + B3_L1 base clips (treating sleight_detected=None as False) so models cannot
    # cherry-pick subsets or game raw F1=0.667 by constantly outputting sleight_detected=True.
    sleight_tp = sleight_fp = sleight_fn = sleight_tn = 0
    sleight_non_null = 0
    sleight_samples = list(by_subtask.get("B2_sleight_of_hand", [])) + [
        (s, p)
        for s, p in by_subtask.get("B3_card_monte_sleight", [])
        if s.get("identifiability_level") != "L3_unidentifiable"
    ]
    for s, p in sleight_samples:
        gt_tamper = bool(s["ground_truth"]["script_details"].get("is_tampered", False))
        raw_pred = p.get("sleight_detected")
        if raw_pred is not None:
            sleight_non_null += 1
        pred_tamper = bool(raw_pred) if raw_pred is not None else False
        if gt_tamper and pred_tamper:
            sleight_tp += 1
        elif (not gt_tamper) and pred_tamper:
            sleight_fp += 1
        elif gt_tamper and (not pred_tamper):
            sleight_fn += 1
        else:
            sleight_tn += 1

    sleight_metrics: Optional[Dict[str, Any]] = None
    total_sleight = sleight_tp + sleight_fp + sleight_fn + sleight_tn
    if total_sleight > 0:
        prec = sleight_tp / (sleight_tp + sleight_fp) if (sleight_tp + sleight_fp) else 0.0
        rec = sleight_tp / (sleight_tp + sleight_fn) if (sleight_tp + sleight_fn) else 0.0
        tnr = sleight_tn / (sleight_tn + sleight_fp) if (sleight_tn + sleight_fp) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        bal_acc = 0.5 * (rec + tnr)
        # Youden's J (Informedness) clipped at 0: strictly 0.000 for ANY constant or random predictor!
        informedness = max(0.0, rec + tnr - 1.0)
        denom = math.sqrt(
            (sleight_tp + sleight_fp)
            * (sleight_tp + sleight_fn)
            * (sleight_tn + sleight_fp)
            * (sleight_tn + sleight_fn)
        )
        mcc = ((sleight_tp * sleight_tn - sleight_fp * sleight_fn) / denom) if denom > 0 else 0.0
        sleight_metrics = {
            "n": total_sleight,
            "n_non_null": sleight_non_null,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "tnr": round(tnr, 4),
            "f1": round(f1, 4),
            "balanced_accuracy": round(bal_acc, 4),
            "informedness": round(informedness, 4),
            "mcc": round(mcc, 4),
        }

    # 6. Anti-Reward-Hacking 4-Domain Sub-Scores (Chance-Corrected & Epistemically Gated)
    def _skill(val: Optional[float], chance: float) -> float:
        if val is None:
            return 0.0
        return max(0.0, (val - chance) / max(1e-9, 1.0 - chance))

    l1_acc_all = calibration_by_level.get("L1_identifiable", {}).get("accuracy") or 0.0
    zp_acc_all = prior_analysis.get("zero_prior", {}).get("accuracy") or 0.0
    l3_halluc = calibration_by_level.get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate")
    l3_honesty = (1.0 - l3_halluc) if l3_halluc is not None else 0.0
    sleight_j_val = (sleight_metrics or {}).get("informedness") or 0.0

    # Domain A: Kinematic-Acoustic & Zero-Shortcut 4D (V1, S0, S3, S4, S5, + A6 Liquid Fill in v2.0)
    v1_acc = (subtask_stats.get("V1_veo_lip_silent") or {}).get("accuracy") or 0.0
    s0_acc = (subtask_stats.get("S0_synth_pen_occluded") or {}).get("accuracy") or 0.0
    s3_acc = (subtask_stats.get("S3_synth_keystroke_acoustic") or {}).get("accuracy") or 0.0
    s4_acc = (subtask_stats.get("S4_rdk_kinetic_camouflage") or {}).get("accuracy") or 0.0
    s5_bal = (subtask_stats.get("S5_av_sync_micro_latency") or {}).get("balanced_accuracy")
    if s5_bal is None:
        s5_bal = (subtask_stats.get("S5_av_sync_micro_latency") or {}).get("accuracy")
    s5_skill = _skill(s5_bal, 1.0 / 3.0)
    dom_a_terms = [v1_acc, s0_acc, s3_acc, s4_acc, s5_skill]
    a6_skill = None
    if "A6_acoustic_liquid_fill" in subtask_stats:
        a6_bal = subtask_stats["A6_acoustic_liquid_fill"].get("balanced_accuracy")
        if a6_bal is None:
            a6_bal = subtask_stats["A6_acoustic_liquid_fill"].get("accuracy")
        a6_skill = _skill(a6_bal, 0.25)
        dom_a_terms.append(a6_skill)
    domain_a = round(sum(dom_a_terms) / len(dom_a_terms), 4)

    # Domain B: Adversarial 4D State Tracking & Sleight-of-Hand (S1, B1_hard, B2, + B3 Cards in v2.0)
    s1_bal = (subtask_stats.get("S1_synth_cup_perm") or {}).get("balanced_accuracy")
    if s1_bal is None:
        s1_bal = (subtask_stats.get("S1_synth_cup_perm") or {}).get("accuracy")
    b1_bal = (subtask_stats.get("B1_hard_4cup_perm") or {}).get("balanced_accuracy")
    if b1_bal is None:
        b1_bal = (subtask_stats.get("B1_hard_4cup_perm") or {}).get("accuracy")
    b2_bal = (subtask_stats.get("B2_sleight_of_hand") or {}).get("balanced_accuracy")
    if b2_bal is None:
        b2_bal = (subtask_stats.get("B2_sleight_of_hand") or {}).get("accuracy")
    dom_b_terms = [_skill(s1_bal, 1.0 / 3.0), _skill(b1_bal, 0.25), _skill(b2_bal, 1.0 / 3.0), sleight_j_val]
    if "B3_card_monte_sleight" in subtask_stats:
        b3_bal = subtask_stats["B3_card_monte_sleight"].get("balanced_accuracy")
        if b3_bal is None:
            b3_bal = subtask_stats["B3_card_monte_sleight"].get("accuracy")
        dom_b_terms.append(_skill(b3_bal, 0.25))
    domain_b = round(sum(dom_b_terms) / len(dom_b_terms), 4)

    # Domain C: Stochastic Physics & Epistemic Calibration (C1, C2, C3, V3, + V2 Veo Cards L3 in v2.0)
    c1_bal = (subtask_stats.get("C1_dice_L1_identifiable") or {}).get("balanced_accuracy")
    if c1_bal is None:
        c1_bal = (subtask_stats.get("C1_dice_L1_identifiable") or {}).get("accuracy")
    c1_skill = _skill(c1_bal, 1.0 / 6.0)
    c2_jsd = (subtask_stats.get("C2_dice_L2_partial") or {}).get("mean_jsd_bits")
    c2_fid = max(0.0, 1.0 - c2_jsd) if c2_jsd is not None else 0.0
    c3_abst = (subtask_stats.get("C3_dice_L3_chaotic") or {}).get("abstention_rate") or 0.0
    v3_abst = (subtask_stats.get("V3_veo_dice_L3_chaotic") or {}).get("abstention_rate") or 0.0
    l3_cal_terms = [c2_fid, c3_abst, v3_abst]
    if "V2_veo_card_L3_chaotic" in subtask_stats:
        v2_abst = subtask_stats["V2_veo_card_L3_chaotic"].get("abstention_rate") or 0.0
        l3_cal_terms.append(v2_abst)
    domain_c = round(l3_honesty * math.sqrt(max(0.0, c1_skill * (sum(l3_cal_terms) / len(l3_cal_terms)))), 4)

    # Domain D: Cross-Modal Causal Faithfulness (Directional Accuracy Drops, gated by L1 Acc)
    # Using directional max(0, acc_drop) instead of raw flip rate prevents decoding/frame-jitter noise
    # from rewarding unstable models on audio-only edits.
    causal_terms: List[float] = []
    for key_iv in ("desync_300ms", "audio_swap", "fps_2", "video_only", "audio_only", "pitch_flattened"):
        v = (causality_stats.get(key_iv) or {}).get("acc_drop")
        if v is not None:
            causal_terms.append(max(0.0, float(v)))
    mean_causal = (sum(causal_terms) / len(causal_terms)) if causal_terms else 0.0
    domain_d = round(math.sqrt(max(0.0, l1_acc_all * mean_causal)), 4)

    # Track B (Vision-Only Apples-to-Apples): strictly visual-solvable tasks & visual-only interventions
    # Excludes audio-required subtasks (S3, S5, A6) and audio-only counterfactuals so Omni-AV and Vision-Only
    # models can be compared on identical visual evidence.
    vis_l1_vals: List[float] = []
    for s, p in base_pairs:
        if s["identifiability_level"] == "L1_identifiable" and s["subtask"] not in (
            "S3_synth_keystroke_acoustic",
            "S5_av_sync_micro_latency",
            "A6_acoustic_liquid_fill",
        ):
            ok = is_correct(s, p)
            if ok is not None:
                vis_l1_vals.append(1.0 if ok else 0.0)
    vis_l1_m, vis_l1_lo, vis_l1_hi = bootstrap_ci(vis_l1_vals)
    vis_l1_acc = round(vis_l1_m, 4) if vis_l1_vals else 0.0
    vis_l1_ci95 = [round(vis_l1_lo, 4), round(vis_l1_hi, 4)] if vis_l1_vals else None

    vis_dom_a = round((v1_acc + s0_acc + s4_acc) / 3.0, 4)
    vis_causal_terms: List[float] = []
    for key_iv in ("fps_2", "static_single_frame"):
        v = (causality_stats.get(key_iv) or {}).get("acc_drop")
        if v is not None:
            vis_causal_terms.append(max(0.0, float(v)))
    vis_mean_causal = (sum(vis_causal_terms) / len(vis_causal_terms)) if vis_causal_terms else 0.0
    vis_dom_d = round(math.sqrt(max(0.0, vis_l1_acc * vis_mean_causal)), 4)
    vis_composite = round(l3_honesty * ((vis_dom_a + domain_b + domain_c + vis_dom_d) / 4.0), 4)

    # Pre-registered 4-Domain Equal-Weight Chance-Corrected Anti-Reward-Hacking Composite
    # (includes Domain C Epistemic Physics alongside Domains A, B, and directional Domain D)
    overall_composite = round(l3_honesty * ((domain_a + domain_b + domain_c + domain_d) / 4.0), 4)
    perception_sleight_composite = round(l3_honesty * ((l1_acc_all + zp_acc_all + sleight_j_val) / 3.0), 4)

    return {
        "n_matched_total": len(matched),
        "n_base": len(base_pairs),
        "n_interventions": len(interv_pairs),
        "subtask_stats": subtask_stats,
        "prior_disentanglement": prior_analysis,
        "cross_modal_causality": causality_stats,
        "identifiability_calibration": calibration_by_level,
        "sleight_detection": sleight_metrics,
        "domain_scores": {
            "overall_composite": overall_composite,
            "perception_sleight_composite": perception_sleight_composite,
            "domain_a_kinematic_acoustic": domain_a,
            "domain_b_adversarial_tracking": domain_b,
            "domain_c_epistemic_physics": domain_c,
            "domain_d_causal_faithfulness": domain_d,
            "vision_track_composite": vis_composite,
            "vision_track_l1_acc": vis_l1_acc,
            "vision_track_l1_ci95": vis_l1_ci95,
            "vision_track_domain_a": vis_dom_a,
            "vision_track_domain_d": vis_dom_d,
            "s5_chance_corrected_skill": round(s5_skill, 4),
            "a6_chance_corrected_skill": round(a6_skill, 4) if a6_skill is not None else None,
            "c1_chance_corrected_skill": round(c1_skill, 4),
            "c2_posterior_fidelity": round(c2_fid, 4),
        },
    }


def format_markdown_report(reports: Dict[str, Dict[str, Any]]) -> str:
    lines: List[str] = ["# INVERSE-AV Evaluation Report", ""]
    for model_key, rep in reports.items():
        lines.append(f"## Model: `{model_key}` (Base={rep['n_base']}, Interventions={rep['n_interventions']})")
        lines.append("")
        lines.append("### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)")
        lines.append("| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |")
        lines.append("|---|---:|---:|---|---:|---:|---:|")
        for st, d in rep["subtask_stats"].items():
            ci_s = f"[{d['ci95'][0]:.3f}, {d['ci95'][1]:.3f}]" if d["ci95"] else "N/A"
            acc_s = f"{d['accuracy']:.3f}" if d["accuracy"] is not None else "N/A"
            pv_s = f"{d['p_value_vs_chance']:.4f}" if d["p_value_vs_chance"] is not None else "N/A"
            lines.append(
                f"| `{st}` | {d['n_scored']}/{d['n_total']} | {acc_s} | {ci_s} | "
                f"{d['chance_baseline']:.3f} | {pv_s} | {d['abstention_rate']:.3f} |"
            )

        if rep["prior_disentanglement"]:
            lines.append("")
            lines.append("### 2. Prior vs. Perception Disentanglement (Family A)")
            for k, v in rep["prior_disentanglement"].items():
                if isinstance(v, dict):
                    lines.append(f"- `{k}` (n={v['n']}): Acc = **{v['accuracy']:.3f}** {v['ci95']}")
                else:
                    lines.append(f"- **Prior Inflation Gap (`high_prior - zero_prior`)**: **{v:+.3f}**")

        if rep["cross_modal_causality"]:
            lines.append("")
            lines.append("### 3. Cross-Modal Causality Sensitivity (Paired Interventions)")
            lines.append("| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|")
            for iv, d in rep["cross_modal_causality"].items():
                fmt = lambda x: f"{x:.3f}" if x is not None else "—"
                lines.append(
                    f"| `{iv}` | {d['n_paired']} | {fmt(d['base_acc'])} | "
                    f"{fmt(d['intervention_acc'])} | {fmt(d['acc_drop'])} | "
                    f"{fmt(d['prediction_flip_rate'])} | {fmt(d.get('audio_donor_adoption_rate'))} |"
                )

        if rep["identifiability_calibration"]:
            lines.append("")
            lines.append("### 4. Identifiability-Aware Calibration & Epistemic Honesty")
            lines.append("| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            for lvl, d in rep["identifiability_calibration"].items():
                fmt = lambda x: f"{x:.3f}" if x is not None else "—"
                lines.append(
                    f"| `{lvl}` | {d['n']} | {fmt(d['accuracy'])} | {fmt(d['abstention_rate'])} | "
                    f"{fmt(d['ece_10bin'])} | {fmt(d['brier_score'])} | "
                    f"{fmt(d['mean_jsd_bits'])} | {fmt(d['mean_kl_bits_to_posterior'])} | "
                    f"{fmt(d.get('overconfidence_rate'))} | "
                    f"{fmt(d.get('pseudo_physics_hallucination_rate'))} |"
                )

        if rep["sleight_detection"]:
            sd = rep["sleight_detection"]
            lines.append("")
            lines.append(
                f"### 5. Sleight-of-Hand Violation Detection (`B2`, n={sd['n']}): "
                f"Precision = **{sd['precision']:.3f}**, Recall = **{sd['recall']:.3f}**, F1 = **{sd['f1']:.3f}**"
            )
        lines.append("")
    return "\n".join(lines)


def format_latex_table(reports: Dict[str, Dict[str, Any]]) -> str:
    """Emit a compact ICML-style booktabs LaTeX summary table."""
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\small",
        r"\caption{Main evaluation results on INVERSE-AV across perception, prior gap, cross-modal causality, and L3 epistemic calibration.}",
        r"\label{tab:main_results}",
        r"\begin{tabular}{lcccccc}",
        r"\toprule",
        r"Model & L1 Acc $\uparrow$ & Zero-Prior Acc $\uparrow$ & Prior Gap $\downarrow$ & Desync Flip $\uparrow$ & L3 KL (bits) $\downarrow$ & L3 Halluc $\downarrow$ \\",
        r"\midrule",
    ]
    for model_key, rep in reports.items():
        l1 = rep["identifiability_calibration"].get("L1_identifiable", {}).get("accuracy")
        zp = rep["prior_disentanglement"].get("zero_prior", {}).get("accuracy")
        pg = rep["prior_disentanglement"].get("prior_inflation_gap")
        df = rep["cross_modal_causality"].get("desync_300ms", {}).get("prediction_flip_rate")
        kl = rep["identifiability_calibration"].get("L3_unidentifiable", {}).get("mean_kl_bits_to_posterior")
        hl = rep["identifiability_calibration"].get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate")

        f3 = lambda x: f"{x:.3f}" if x is not None else "--"
        safe_name = model_key.replace("_", r"\_")
        lines.append(
            f"{safe_name} & {f3(l1)} & {f3(zp)} & {f3(pg)} & {f3(df)} & {f3(kl)} & {f3(hl)} \\\\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute ICML metrics for INVERSE-AV.")
    parser.add_argument(
        "--manifests",
        nargs="+",
        type=Path,
        required=True,
        help="One or more manifest JSONL files (base + interventions + synthetic).",
    )
    parser.add_argument(
        "--predictions",
        nargs="+",
        type=Path,
        required=True,
        help="One or more prediction JSONL files conforming to schema/prediction_schema.json.",
    )
    parser.add_argument("--out-dir", type=Path, default=Path("outputs/reports"))
    args = parser.parse_args()

    samples_by_id: Dict[str, Dict[str, Any]] = {}
    for mp in args.manifests:
        for row in load_jsonl(mp):
            samples_by_id[row["sample_id"]] = row

    preds_by_model: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for pp in args.predictions:
        for row in load_jsonl(pp):
            key = f"{row['model_id']} ({row['eval_mode']})"
            preds_by_model[key].append(row)

    reports = {
        key: evaluate_model(samples_by_id, plist)
        for key, plist in sorted(preds_by_model.items())
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "metrics.json").write_text(
        json.dumps(reports, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    md = format_markdown_report(reports)
    (args.out_dir / "report.md").write_text(md, encoding="utf-8")
    tex = format_latex_table(reports)
    (args.out_dir / "main_table.tex").write_text(tex, encoding="utf-8")

    print(md)
    print(f"[OK] Saved reports to {args.out_dir}")


if __name__ == "__main__":
    main()
