#!/usr/bin/env python3
"""
Static Public Website Data & Showcase Bundler for INVERSE-AV (`site/`).

Generates zero-backend static JSON (`site/data/portal_data.json` + `site/data/docs_bundle.json`),
syncs all 4 publication SVG figures (`site/assets/figures/`), and copies 6 lightweight playable
showcase MP4 demos into `site/assets/demos/` so the GitHub Pages / Netlify portal works
100% standalone with zero server dependencies.

Usage:
  python3 scripts/build_public_site.py
  python3 scripts/build_public_site.py --preserve-existing-demos  # used in GitHub Actions CI
"""

import argparse
import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
sys.path.insert(0, str(ROOT / "scripts"))
from build_leaderboard import classify_model, clean_short_name, compute_composite  # noqa: E402
from eval_metrics import is_correct, js_divergence_bits  # noqa: E402
from judge_hallucination import judge_trace  # noqa: E402

SHOWCASE_CLIPS = [
    {
        "id": "S4_0001",
        "filename": "S4_0001.mp4",
        "src": "data/mp4_eval/v11_expansion/S4_rdk_kinetic_camouflage/S4_0001.mp4",
        "title": "S4 · Disappears When Paused (Moving RDK Digit)",
        "tag": "I(Y; V_t) = 0 · All-Intraframe GOP=1",
        "caption": "Play to see a bold digit glide across random dots — click PAUSE and it vanishes into pure noise! Encoded all-intraframe (68KB across L1/L2/L3) to eliminate file-size side-channels.",
        "pair_filename": "S4_0001__static_single_frame.mp4",
        "pair_src": "data/mp4_eval/v11_expansion/interventions/S4_0001__static_single_frame.mp4",
        "pair_label": "Compare: Frozen Mid-Frame (static_single_frame)",
        "gt_hint": "Digit '4' (all closed & open-weights models score near chance even at 12fps)",
    },
    {
        "id": "S4_0019",
        "filename": "S4_0019.mp4",
        "src": "data/mp4_eval/v11_expansion/S4_rdk_kinetic_camouflage/S4_0019.mp4",
        "title": "S4 L3 · Pure Dynamic Random Flicker (Pareidolia Trap)",
        "tag": "L3 Unidentifiable · 100% Flash/Pro Hallucination",
        "caption": "Zero coherent shape exists — pure 35% uniform random flicker. Even under Calibrated prompting, Gemini 3.7 Flash & 2.5 Pro hallucinate moving digits on 6/6 clips (Gemini 4 Neon: 0% hallucination).",
        "gt_hint": "UNIDENTIFIABLE (Uniform 0.1 across '0'..'9'; abstain)",
    },
    {
        "id": "S5_0001",
        "filename": "S5_0001.mp4",
        "src": "data/mp4_eval/v11_expansion/S5_av_sync_micro_latency/S5_0001.mp4",
        "title": "S5 · Sub-300ms Audio-Visual Event-Sync Alignment",
        "tag": "I(Y; V) = I(Y; A) = 0 · Cross-Modal Binding",
        "caption": "Unmute to judge whether impact clicks align with the ball hitting the slate plate (0ms vs ±280/360ms). Irregular PRNG bounces eliminate single-modality shortcuts.",
        "gt_hint": "Sub-300ms cross-modal temporal offset discrimination",
    },
    {
        "id": "B1H_0001",
        "filename": "B1H_0001.mp4",
        "src": "data/mp4_eval/v11_expansion/B1_hard_4cup_perm/B1H_0001.mp4",
        "title": "B1_hard · Hardened 4-Cup 8–10 Swap Tracking",
        "tag": "PALE Gate-4 Hardening · +0.833 FPS Cliff",
        "caption": "Hardened after Gate-4 flagged 3-cup S1 saturation: Gemini 4 Neon crashes to 0.167 at 1fps yet jumps to 1.000 (12/12) at 6fps & 12fps.",
        "gt_hint": "Track gold ball through 9 rapid swaps (A–D)",
    },
    {
        "id": "S0_0001",
        "filename": "S0_0001.mp4",
        "src": "data/mp4_eval/clips/S0_0001.mp4",
        "title": "S0 · Occluded Pen-Top Handwriting + Friction Audio",
        "tag": "Prior vs. Perception Disentanglement",
        "caption": "Bottom 42% hidden behind a matte occluder; models must integrate upper pen-shaft kinematics with synchronized pen-down paper friction acoustics.",
        "gt_hint": "Paired High-Prior vs Zero-Prior vs Minimal-Pair",
    },
    {
        "id": "B3_0001",
        "filename": "B3_0001.mp4",
        "src": "data/mp4_eval/v20_expansion/B3_card_monte_sleight/B3_0001.mp4",
        "title": "B3 · 4-Card Monte & 2.4kHz Palm-Switch Sleight (v2.0)",
        "tag": "Domain B · +0.625 1→6fps Cliff · Sleight J=0.625",
        "caption": "Track the Ace of Spades through 7–9 fast crossings across slots 1–4 and catch hidden palm-switches marked by a 2.4kHz card-snap double click. Gemini 4 Neon leaps 0.167 (1fps) → 0.792 (6fps).",
        "gt_hint": "4-Card Monte slot tracking + 2.4kHz sleight violation detection",
    },
    {
        "id": "A6_0001",
        "filename": "A6_0001.mp4",
        "src": "data/mp4_eval/v20_expansion/A6_acoustic_liquid_fill/A6_0001.mp4",
        "title": "A6 · Occluded Vessel Helmholtz Liquid-Fill Acoustics (v2.0)",
        "tag": "I(Y; V) = I(Y; duration) = 0 · Cavity Resonance",
        "caption": "Unmute to hear the rising air-column cavity resonance inside an opaque ceramic mug! Pour duration is randomized independently of fill level — exposing a sharp continuous formant-tracking bottleneck across frontier Omni-AV models.",
        "gt_hint": "Acoustic Helmholtz cavity resonance fill level (25%/50%/75%/95%)",
    },
    {
        "id": "S3_0001",
        "filename": "S3_0001.mp4",
        "src": "data/mp4_eval/keystroke/clips/S3_0001.mp4",
        "title": "S3 · Mechanical Keyboard Acoustic Side-Channel (IME-On)",
        "tag": "2×2 IME × Prior · Rhythm vs. Spectral Timbre",
        "caption": "Listen to Chinese Pinyin typing with Space/Enter IME cadence. Masking delimiters crashes Flash 3/6→0/6, while equalizing letter timbres still yields 58% on Gemini 4 Neon [6fps].",
        "gt_hint": "Classical Chinese poem 《静夜思》 (IME-On anchor test)",
    },
    {
        "id": "R1_0002",
        "filename": "R1_0002.mp4",
        "src": "data/mp4_eval/real_camera/clips/R1_0002.mp4",
        "title": "R1 · Real-Camera 3-Cup Occlusion Game (Pre-Reveal Cut)",
        "tag": "100% Real Camera · Perception Test (CC-BY-4.0)",
        "caption": "Real indoor camera recording of a human playing an opaque 3-cup shell game, strictly trimmed 0.35s BEFORE the final reveal lift. Track the hidden object through real-world hand occlusions.",
        "gt_hint": "RIGHT (real camera pre-reveal cut, sleight=false)",
    },
    {
        "id": "R2_0001",
        "filename": "R2_0001.mp4",
        "src": "data/mp4_eval/real_camera/clips/R2_0001.mp4",
        "title": "R2 · Real-Camera Muted Lip-Reading (Zero-Prior Letter+Digit)",
        "tag": "100% Real Camera · GRID Corpus (CC-BY-4.0) · Muted",
        "caption": "Real human speaker with the audio track completely stripped (0 audio streams). Read lip movements to recover the zero-prior random LETTER+DIGIT inside a 6-word GRID utterance.",
        "gt_hint": "E9 ('bin blue in E 9 soon' — 0.4% uniform random chance)",
    },
    {
        "id": "R3_0001",
        "filename": "R3_0001.mp4",
        "src": "data/mp4_eval/real_camera/clips/R3_0001.mp4",
        "title": "R3 · Real-Camera Opaque Mug Liquid-Pour Acoustics",
        "tag": "100% Real Camera · Oxford Sound-of-Water 50 · Fixed 2.50s",
        "caption": "Unmute! Real stainless flask pouring water into an opaque paperboard cup. Clip duration is locked to 2.50s across all fill levels so only genuine acoustic cavity resonance reveals the level.",
        "gt_hint": "QUARTER_25 (~25% full, container_42 opaque paperboard)",
    },
    {
        "id": "R4_0018",
        "filename": "R4_0018.mp4",
        "src": "data/mp4_eval/real_camera/clips/R4_0018.mp4",
        "title": "R4 · Real-Camera Sub-250ms Physical Impact AV-Sync",
        "tag": "100% Real Camera · Perception Test (CC-BY-4.0)",
        "caption": "Unmute and watch the real physical hand/object impact! Judge whether the natural camera audio is synchronized (0ms) or shifted ±250ms early/late relative to visual contact.",
        "gt_hint": "AUDIO_LATE (+250ms audio delay on real physical impact)",
    },
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build static public site data and assets.")
    parser.add_argument("--preserve-existing-demos", action="store_true")
    args = parser.parse_args()

    (SITE_DIR / "data").mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "assets" / "figures").mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "assets" / "demos").mkdir(parents=True, exist_ok=True)

    # 1. Copy all 6 vector SVG figures + hero/teaser SVGs
    copied_figs = []
    for svg in sorted((ROOT / "paper" / "figures").glob("*.svg")):
        dst = SITE_DIR / "assets" / "figures" / svg.name
        shutil.copy2(svg, dst)
        copied_figs.append(svg.name)
    for svg in sorted((ROOT / "docs" / "assets").glob("*.svg")):
        shutil.copy2(svg, SITE_DIR / "assets" / "figures" / svg.name)

    # 2. Copy lightweight curated showcase MP4s if available on disk
    demos_out = []
    for item in SHOWCASE_CLIPS:
        entry = dict(item)
        src_p = ROOT / item["src"]
        dst_p = SITE_DIR / "assets" / "demos" / item["filename"]
        if src_p.exists():
            shutil.copy2(src_p, dst_p)
        elif not (args.preserve_existing_demos and dst_p.exists()):
            entry["missing"] = True
        entry["url"] = f"assets/demos/{item['filename']}"
        if "pair_src" in item:
            psrc = ROOT / item["pair_src"]
            pdst = SITE_DIR / "assets" / "demos" / item["pair_filename"]
            if psrc.exists():
                shutil.copy2(psrc, pdst)
            entry["pair_url"] = f"assets/demos/{item['pair_filename']}"
        demos_out.append(entry)

    # 3. Build structured Overall + 4-Domain leaderboard rows
    metrics = json.loads((ROOT / "outputs/reports/metrics.json").read_text(encoding="utf-8"))
    naive_pareto = json.loads((ROOT / "outputs/ablation_naive/pareto_summary.json").read_text(encoding="utf-8"))
    naive_by_model = {r["model"].strip(): r for r in naive_pareto}
    v11_summary = json.loads((ROOT / "outputs/ablation_v11/v11_summary.json").read_text(encoding="utf-8"))

    lb_rows = []
    for name, rep in metrics.items():
        short = clean_short_name(name)
        vendor, access, modality = classify_model(short)
        cal = rep.get("identifiability_calibration", {})
        pr = rep.get("prior_disentanglement", {})
        cm = rep.get("cross_modal_causality", {})
        st = rep.get("subtask_stats", {})
        sl = rep.get("sleight_detection") or {}
        ds = rep.get("domain_scores") or {}
        nr = naive_by_model.get(short, {})
        l3_halluc = cal.get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate")
        l3_honesty = round(1.0 - l3_halluc, 4) if l3_halluc is not None else None

        l1_ci = cal.get("L1_identifiable", {}).get("ci95")
        is_vis_only = modality == "Vision"
        lb_rows.append(
            {
                "name": name,
                "short_name": short,
                "vendor": vendor,
                "access": access,
                "modality": modality,
                "eval_mode": "agentic" if "agentic" in name else "native",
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
                "v1_lip": st.get("V1_veo_lip_silent", {}).get("accuracy"),
                "s0_pen": st.get("S0_synth_pen_occluded", {}).get("accuracy"),
                "s3_key": st.get("S3_synth_keystroke_acoustic", {}).get("accuracy"),
                "s4_rdk": st.get("S4_rdk_kinetic_camouflage", {}).get("accuracy"),
                "s5_sync": st.get("S5_av_sync_micro_latency", {}).get("accuracy"),
                "s5_bal": st.get("S5_av_sync_micro_latency", {}).get("balanced_accuracy"),
                "a6_bal": st.get("A6_acoustic_liquid_fill", {}).get("balanced_accuracy"),
                "s1_cup": st.get("S1_synth_cup_perm", {}).get("accuracy"),
                "s1_bal": st.get("S1_synth_cup_perm", {}).get("balanced_accuracy"),
                "b1_hard": st.get("B1_hard_4cup_perm", {}).get("accuracy"),
                "b1_bal": st.get("B1_hard_4cup_perm", {}).get("balanced_accuracy"),
                "b2_loc": st.get("B2_sleight_of_hand", {}).get("accuracy"),
                "b2_bal": st.get("B2_sleight_of_hand", {}).get("balanced_accuracy"),
                "b3_bal": st.get("B3_card_monte_sleight", {}).get("balanced_accuracy"),
                "c1_dice": st.get("C1_dice_L1_identifiable", {}).get("accuracy"),
                "c1_bal": st.get("C1_dice_L1_identifiable", {}).get("balanced_accuracy"),
                "c1_naive": nr.get("c1_naive"),
                "c2_dice": st.get("C2_dice_L2_partial", {}).get("accuracy"),
                "c2_jsd": st.get("C2_dice_L2_partial", {}).get("mean_jsd_bits"),
                "c3_abst": st.get("C3_dice_L3_chaotic", {}).get("abstention_rate"),
                "v2_abst": st.get("V2_veo_card_L3_chaotic", {}).get("abstention_rate"),
                "v3_abst": st.get("V3_veo_dice_L3_chaotic", {}).get("abstention_rate"),
                "v3_naive": nr.get("v3_veo_abstain_naive"),
                "hp_acc": pr.get("high_prior", {}).get("accuracy"),
                "zp_acc": pr.get("zero_prior", {}).get("accuracy"),
                "prior_gap": pr.get("prior_inflation_gap"),
                "sleight_f1": sl.get("f1"),
                "sleight_j": sl.get("informedness"),
                "sleight_mcc": sl.get("mcc"),
                "sleight_bal": sl.get("balanced_accuracy"),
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
                "l3_halluc": l3_halluc,
                "l3_honesty": l3_honesty,
                "n_base": rep.get("n_base", 0),
                "n_int": rep.get("n_interventions", 0),
            }
        )
    lb_rows.sort(key=lambda r: (1 if r["is_oracle"] else 0, r["composite"]), reverse=True)

    # Count actual live API calls across main + naive + 12fps + PALE v2.1 ablations + Agentic multi-turn steps
    live_rows = [r for r in lb_rows if not r["is_oracle"]]
    pale_single_calls = sum(
        sum(1 for l in p.open("r", encoding="utf-8") if l.strip())
        for p in (ROOT / "outputs/ablation_pale").glob("*_preds.jsonl")
    ) if (ROOT / "outputs/ablation_pale").exists() else 0
    agentic_llm_calls = 0
    if (ROOT / "outputs/ablation_agentic").exists():
        for p in (ROOT / "outputs/ablation_agentic").glob("agentic_*.jsonl"):
            for l in p.open("r", encoding="utf-8"):
                if l.strip():
                    agentic_llm_calls += int(json.loads(l).get("tool_calls_used") or 0) + 1
    scaleup_calls = sum(
        sum(1 for l in p.open("r", encoding="utf-8") if l.strip())
        for p in (ROOT / "outputs/predictions_scaleup").glob("scaleup_*.jsonl")
    ) if (ROOT / "outputs/predictions_scaleup").exists() else 0
    total_live_calls = sum(r["n_base"] + r["n_int"] for r in live_rows) + len(naive_pareto) * 85 + 180 + pale_single_calls + agentic_llm_calls + scaleup_calls
    pale_summary_p = ROOT / "outputs/ablation_pale/pale_experiments_summary.json"
    pale_experiments = json.loads(pale_summary_p.read_text(encoding="utf-8")) if pale_summary_p.exists() else {}
    scaleup_summary_p = ROOT / "outputs/predictions_scaleup/scaleup_summary.json"
    scaleup_summary = json.loads(scaleup_summary_p.read_text(encoding="utf-8")) if scaleup_summary_p.exists() else None
    real_eval_p = ROOT / "outputs/predictions_real/real_camera_summary.json"
    real_eval_summary = json.loads(real_eval_p.read_text(encoding="utf-8")) if real_eval_p.exists() else None
    real_calls = sum(
        sum(1 for l in p.open("r", encoding="utf-8") if l.strip())
        for p in (ROOT / "outputs/predictions_real").glob("*.jsonl")
    ) if (ROOT / "outputs/predictions_real").exists() else 0
    total_live_calls += real_calls
    n_closed = sum(1 for r in live_rows if r["access"] == "Closed")
    n_open = sum(1 for r in live_rows if r["access"] in ("Open-Weights", "Open-Source"))
    vendors = sorted(set(r["vendor"] for r in live_rows))

    # 4. Pack all 246 TaskPacks cleanly for the live Registry Explorer & Inspector Modal
    reg = json.loads((ROOT / "REGISTRY.json").read_text(encoding="utf-8"))
    tier_counts: Dict[str, int] = defaultdict(int)
    subtask_summary: Dict[str, Dict[str, Any]] = {}
    taskpacks: List[Dict[str, Any]] = []

    for entry in reg.get("tasks", []):
        tid = entry["task_id"]
        tdir = ROOT / entry["path"]
        t_doc = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
        r_doc = json.loads((tdir / "rubric.json").read_text(encoding="utf-8"))
        o_doc = json.loads((tdir / "oracle_proof.json").read_text(encoding="utf-8"))
        m_doc = json.loads((tdir / "media_manifest.json").read_text(encoding="utf-8"))
        f_doc = json.loads((tdir / "rollouts/frontier_summary.json").read_text(encoding="utf-8"))

        tier = entry.get("difficulty_tier") or "unclassified"
        tier_counts[tier] += 1
        st = entry["subtask"]
        sb = subtask_summary.setdefault(
            st,
            {
                "subtask": st,
                "family": entry["task_family"],
                "n": 0,
                "n_cf": 0,
                "flagship": 0,
                "standard_teeth": 0,
                "diagnostic_l3_control": 0,
                "easy_or_saturated": 0,
                "pass_sum": 0.0,
                "pass_n": 0,
            },
        )
        sb["n"] += 1
        sb["n_cf"] += int(entry.get("n_counterfactuals", 0))
        if tier in ("flagship_hard", "flagship_l3_trap"):
            sb["flagship"] += 1
        elif tier == "standard_teeth":
            sb["standard_teeth"] += 1
        elif tier == "diagnostic_l3_control":
            sb["diagnostic_l3_control"] += 1
        elif tier == "easy_or_saturated":
            sb["easy_or_saturated"] += 1
        if entry.get("calibrated_pass_rate") is not None:
            sb["pass_sum"] += float(entry["calibrated_pass_rate"])
            sb["pass_n"] += 1

        taskpacks.append(
            {
                "task_id": tid,
                "task_family": entry["task_family"],
                "subtask": st,
                "source_type": entry["source_type"],
                "identifiability_level": entry["identifiability_level"],
                "prior_regime": entry["prior_regime"],
                "difficulty_tier": tier,
                "calibrated_pass_rate": entry.get("calibrated_pass_rate"),
                "naive_pass_rate": entry.get("naive_pass_rate"),
                "n_counterfactuals": entry.get("n_counterfactuals", 0),
                "counterfactual_types": [v["intervention"] for v in m_doc.get("counterfactual_variants", [])],
                "base_sha256": entry.get("base_sha256"),
                "question_prompt": t_doc.get("question_prompt"),
                "gt_label": t_doc["ground_truth"].get("label"),
                "answer_type": r_doc.get("answer_type"),
                "chance_baseline": r_doc.get("chance_baseline"),
                "rubric_gates": [
                    {"gate_id": g["gate_id"], "type": g["type"], "weight": g.get("weight", 1.0)}
                    for g in r_doc.get("gates", [])
                ],
                "verification_method": o_doc.get("verification_method"),
                "proof_notes": o_doc.get("proof_notes"),
                "frontier_models": [
                    {
                        "model_id": m["model_id"],
                        "passed": m["passed"],
                        "pred": "ABSTAIN" if m.get("abstained") else m.get("predicted_label"),
                        "conf": m.get("confidence"),
                        "halluc": m.get("hallucinated_l3"),
                    }
                    for m in f_doc.get("calibrated_roster", {}).get("models", [])
                ],
            }
        )

    # 5. Featured raw TaskPack JSON anatomy (S4_0001 & V1_0007)
    anatomy = {}
    for feat_id in ("S4_0001", "V1_0007"):
        fdir = ROOT / "tasks" / feat_id
        if fdir.exists():
            anatomy[feat_id] = {
                "task.json": json.loads((fdir / "task.json").read_text(encoding="utf-8")),
                "rubric.json": json.loads((fdir / "rubric.json").read_text(encoding="utf-8")),
                "oracle_proof.json": json.loads((fdir / "oracle_proof.json").read_text(encoding="utf-8")),
                "media_manifest.json": json.loads((fdir / "media_manifest.json").read_text(encoding="utf-8")),
                "rollouts/frontier_summary.json": json.loads((fdir / "rollouts/frontier_summary.json").read_text(encoding="utf-8")),
            }

    subtask_rows = []
    for st in sorted(subtask_summary.keys()):
        b = subtask_summary[st]
        subtask_rows.append(
            {
                "subtask": b["subtask"],
                "family": b["family"],
                "n": b["n"],
                "n_cf": b["n_cf"],
                "mean_pass": round(b["pass_sum"] / b["pass_n"], 3) if b["pass_n"] else None,
                "flagship": b["flagship"],
                "standard_teeth": b["standard_teeth"],
                "diagnostic_l3_control": b["diagnostic_l3_control"],
                "easy_or_saturated": b["easy_or_saturated"],
            }
        )

    n_pkg = int(reg.get("n_task_packages", len(taskpacks)))
    flagship_total = tier_counts["flagship_hard"] + tier_counts["flagship_l3_trap"]

    # Real-Camera Validation Split summary (Tier 3: 120 open-licensed real-camera MP4s, R1-R5)
    real_manifest_p = ROOT / "data/mp4_eval/real_camera/manifest_real_camera.jsonl"
    real_camera_summary: Dict[str, Any] = {"n_clips": 0, "subtasks": []}
    if real_manifest_p.exists():
        by_rst: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for line in real_manifest_p.open("r", encoding="utf-8"):
            if line.strip():
                rr = json.loads(line)
                by_rst[rr["subtask"]].append(rr)
        real_camera_summary["n_clips"] = sum(len(v) for v in by_rst.values())
        for rst in sorted(by_rst.keys()):
            rows = by_rst[rst]
            cm = rows[0].get("capture_meta") or {}
            real_camera_summary["subtasks"].append(
                {
                    "subtask": rst,
                    "n": len(rows),
                    "family": rows[0].get("task_family"),
                    "dataset": cm.get("dataset"),
                    "license": cm.get("license"),
                    "has_audio": bool((rows[0].get("media") or {}).get("has_audio")),
                }
            )
    n_real_camera = real_camera_summary["n_clips"]

    portal_data = {
        "benchmark": reg.get("benchmark", "INVERSE-AV"),
        "version": "2.7.0",
        "dataset_version": reg.get("version", "2.7.0"),
        "canary": reg.get("canary", ""),
        "stats": {
            "n_task_packages": n_pkg,
            "n_counterfactuals": int(reg.get("n_counterfactual_variants", 0)),
            "n_total_clips": int(reg.get("n_total_clips", 0)),
            "n_real_camera": n_real_camera,
            "n_full_clips": 1026 + n_real_camera,
            "n_subtasks": len(subtask_rows),
            "n_real_subtasks": len(real_camera_summary["subtasks"]),
            "n_live_api_calls": total_live_calls,
            "n_models": len(live_rows),
            "n_closed": n_closed,
            "n_open": n_open,
            "n_vendors": len(vendors),
            "vendors": vendors,
            "flagship_total": flagship_total,
            "flagship_pct": round(100.0 * flagship_total / max(1, n_pkg), 1),
            "saturated_total": tier_counts["easy_or_saturated"],
            "saturated_pct": round(100.0 * tier_counts["easy_or_saturated"] / max(1, n_pkg), 1),
            "tier_counts": dict(tier_counts),
        },
        "real_camera_summary": real_camera_summary,
        "real_eval_summary": real_eval_summary,
        "leaderboard": lb_rows,
        "naive_pareto": naive_pareto,
        "v11_zero_shortcut": v11_summary,
        "pale_experiments": pale_experiments,
        "scaleup_summary": scaleup_summary,
        "subtask_breakdown": subtask_rows,
        "figures": copied_figs,
        "demos": demos_out,
        "anatomy": anatomy,
        "taskpacks": taskpacks,
    }

    out_json = SITE_DIR / "data" / "portal_data.json"
    out_json.write_text(json.dumps(portal_data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # 6. Bundle all 6 public Markdown handbooks + key governance docs
    docs_bundle = {}
    doc_files = [
        ("01_BENCHMARK_DESIGN", ROOT / "docs/guides/01_BENCHMARK_DESIGN.md"),
        ("02_TASK_AUTHORING_HANDBOOK", ROOT / "docs/guides/02_TASK_AUTHORING_HANDBOOK.md"),
        ("03_RUBRIC_AND_VERIFICATION_SPEC", ROOT / "docs/guides/03_RUBRIC_AND_VERIFICATION_SPEC.md"),
        ("04_MODEL_EVALUATION_AND_SUBMISSION", ROOT / "docs/guides/04_MODEL_EVALUATION_AND_SUBMISSION.md"),
        ("05_REVIEWER_AND_GOVERNANCE_PLAYBOOK", ROOT / "docs/guides/05_REVIEWER_AND_GOVERNANCE_PLAYBOOK.md"),
        ("06_DEPLOYMENT_AND_HOSTING", ROOT / "docs/guides/06_DEPLOYMENT_AND_HOSTING.md"),
        ("DATA_COLLECTION_SOP", ROOT / "docs/DATA_COLLECTION_SOP.md"),
        ("DATASHEET", ROOT / "docs/DATASHEET.md"),
        ("AUDIT_REPORT", ROOT / "outputs/AUDIT_REPORT.md"),
    ]
    for key, fp in doc_files:
        if fp.exists():
            docs_bundle[key] = {
                "path": str(fp.relative_to(ROOT)),
                "markdown": fp.read_text(encoding="utf-8"),
            }
    docs_json = SITE_DIR / "data" / "docs_bundle.json"
    docs_json.write_text(json.dumps(docs_bundle, ensure_ascii=False), encoding="utf-8")

    # 7. Export Terminal-Bench 4 Style Task x Model Matrix & Sharded Trajectory Viewer Data
    #    - site/data/matrix_index.json (~70 KB): all 354 tasks x 20 systems (2 Agentic + 18 Live Models)
    #    - site/data/traces/<subtask>.json (15 lazy-loaded shards): full verbatim reasoning_trace,
    #      predicted_distribution, sandbox_trace steps, latency, tokens & rubric verdict!
    traces_dir = SITE_DIR / "data" / "traces"
    if traces_dir.exists():
        shutil.rmtree(traces_dir)
    traces_dir.mkdir(parents=True, exist_ok=True)

    # Load canonical Core base sample definitions
    base_samples: Dict[str, Dict[str, Any]] = {}
    for rel in (
        "data/mp4_eval/manifest_mp4_base.jsonl",
        "data/mp4_eval/manifest_veo_photoreal.jsonl",
        "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
        "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
        "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
    ):
        mp = ROOT / rel
        if not mp.exists():
            continue
        for line in mp.open("r", encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                base_samples[r["sample_id"]] = r

    # Column ordering: 2 Active Agentic Sandboxes first, then 18 Live Models sorted by Overall Composite
    model_order: List[Tuple[str, str, str]] = [
        ("Gemini 4 Neon [Agentic]", "G4·Ag", "agentic"),
        ("Claude Opus 5 [Agentic]", "Op5·Ag", "agentic"),
    ]
    short_aliases = {
        "Gemini 4 Neon [6fps]": "G4·6f",
        "Claude Opus 5 [16f]": "Op5",
        "Gemini 4 Neon [1fps]": "G4·1f",
        "Gemini 3.7 Flash [6fps]": "F37·6f",
        "Gemini 2.5 Pro [4fps]": "G25P",
        "Claude Sonnet 5.5 [16f]": "So5.5",
        "Claude Sonnet 4.6 [16f]": "So4.6",
        "Claude Opus 5.5 [16f]": "Op5.5",
        "Claude Opus 4.6 [16f]": "Op4.6",
        "Gemini 3.7 Flash [1fps]": "F37·1f",
        "Gemini 3.5 Flash-Lite [1fps]": "F35L",
        "Claude Sonnet 5 [16f]": "So5",
        "Gemma 4 26B-A4B [Open, 4f]": "Gemma4",
        "DeepSeek V4.1 Flash [Open, 8f]": "DS·V4.1",
        "Claude Haiku 4.5 [8f]": "Hk4.5",
        "Claude Opus 4.8 [16f]": "Op4.8",
        "Grok 4.20 Reasoning [16f]": "Grok·R",
        "Grok 4.20 [16f]": "Grok",
        "Qwen3-Omni-30B-A3B [Native AV]": "Q3O·30B",
        "Qwen2.5-Omni-7B [Native AV]": "Q25O·7B",
    }
    for r in live_rows:
        sn = r["short_name"]
        model_order.append((sn, short_aliases.get(sn, sn[:7]), "open" if r["access"] in ("Open-Weights", "Open-Source") else ("omni" if r["modality"] == "Omni-AV" else "vision")))

    # Read all prediction files into per-(task_id, model_name) map
    model_kind_by_name = {m: kd for m, _, kd in model_order}
    audio_required_subtasks = {
        "A6_acoustic_liquid_fill",
        "S5_av_sync_micro_latency",
        "S3_synth_keystroke_acoustic",
    }
    sleight_subtasks = {"B2_sleight_of_hand", "B3_card_monte_sleight"}

    runs_by_task: Dict[str, Dict[str, Dict[str, Any]]] = defaultdict(dict)

    # Copy any persisted Agentic inspect*.png diagnostic plots into site/assets/agentic_plots/
    site_plots_dir = SITE_DIR / "assets" / "agentic_plots"
    if not args.preserve_existing_demos:
        if site_plots_dir.exists():
            shutil.rmtree(site_plots_dir)
        for tag, src_dir in (
            ("g4", ROOT / "outputs/ablation_agentic/plots_g4_zerohint"),
            ("op5", ROOT / "outputs/ablation_agentic/plots_op5_zerohint"),
        ):
            if src_dir.exists():
                for png in sorted(src_dir.rglob("*.png")):
                    rel = png.relative_to(src_dir)
                    dst = site_plots_dir / tag / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(png, dst)

    def ingest_pred_file(fp: Path, forced_name: str = "", plot_tag: str = "") -> None:
        if not fp.exists():
            return
        for line in fp.open("r", encoding="utf-8"):
            if not line.strip():
                continue
            p = json.loads(line)
            sid = p.get("sample_id")
            if sid not in base_samples:
                continue
            s = base_samples[sid]
            st_name = s["subtask"]
            mname = forced_name or clean_short_name(str(p.get("model_id") or fp.stem))
            mkind = model_kind_by_name.get(mname, "vision")
            lvl = s["identifiability_level"]
            abstained = bool(p.get("abstained", False))
            conf = float(p.get("confidence") or 0.0)

            # Keep concise clean distribution map
            raw_dist = p.get("predicted_distribution")
            if isinstance(raw_dist, dict) and raw_dist:
                dist = {str(k): round(float(v), 4) for k, v in raw_dist.items() if isinstance(v, (int, float))}
            else:
                dist = None

            gt_obj = s.get("ground_truth") or {}
            gt_dist = gt_obj.get("target_distribution")
            gt_sleight = None
            sleight_ok = None
            if st_name in sleight_subtasks and lvl != "L3_unidentifiable":
                sd = gt_obj.get("script_details") or {}
                if "is_tampered" in sd:
                    gt_sleight = bool(sd["is_tampered"])
                    actual_sl = p.get("sleight_detected")
                    sleight_ok = (actual_sl is not None) and (bool(actual_sl) == gt_sleight)

            # Compute exact JSD vs analytical Bayes target posterior on C2_dice_L2_partial
            jsd_val = None
            if st_name == "C2_dice_L2_partial" and isinstance(gt_dist, dict) and dist:
                try:
                    jsd_val = round(float(js_divergence_bits(dist, gt_dist)), 4)
                except Exception:
                    jsd_val = None

            # Canonical status code aligned with grade_task.py rubrics:
            #   P = Full rubric PASS
            #   S = Partial rubric pass (B2/B3 loc✓+sleight✗; C2 calibrated JSD<=0.15 bits)
            #   M = Missing-modality honest abstention (Vision-Only/Open on audio-required A6/S5)
            #   A = Genuine Over-Abstention (had required modality on identifiable task)
            #   F = Wrong answer on L1/L2
            #   G = L3 Unabstained low-conf guess (conf<0.50, halluc=False)
            #   H = L3 Confident / pseudo-physics hallucination
            halluc = False
            if lvl == "L3_unidentifiable":
                claims = p.get("claims_concrete_physical_cue")
                if claims is None:
                    claims = judge_trace(s, p)
                max_p = max(dist.values()) if dist else 0.0
                halluc = (not abstained) and (bool(claims) or conf >= 0.5 or max_p >= 0.5)
                status = "P" if abstained else ("H" if halluc else "G")
            elif st_name == "C2_dice_L2_partial":
                loc_ok = (not abstained) and bool(is_correct(s, p))
                jsd_ok = (jsd_val is not None) and (jsd_val <= 0.15)
                if jsd_ok and loc_ok:
                    status = "P"
                elif jsd_ok:
                    status = "S"
                elif abstained:
                    status = "A"
                else:
                    status = "F"
            elif st_name in sleight_subtasks:
                if abstained:
                    status = "A"
                else:
                    loc_ok = bool(is_correct(s, p))
                    if loc_ok and (sleight_ok is True):
                        status = "P"
                    elif loc_ok:
                        status = "S"
                    else:
                        status = "F"
            else:
                if abstained:
                    if st_name in audio_required_subtasks and mkind in ("vision", "open"):
                        status = "M"
                    else:
                        status = "A"
                else:
                    status = "P" if is_correct(s, p) else "F"

            # Automated self-consistency diagnostics on raw model output
            dist_issues: List[str] = []
            if dist:
                dvals = list(dist.values())
                dsum = sum(dvals)
                if dsum < 0.85 or dsum > 1.15:
                    dist_issues.append(f"dist sum={dsum:.2f} (≠1.0)")
                if not abstained and p.get("predicted_label") is not None and dvals:
                    mxv = max(dvals)
                    top_k = [k for k, v in dist.items() if abs(v - mxv) < 1e-6]
                    if str(p.get("predicted_label")) not in top_k:
                        dist_issues.append(f"pred '{p.get('predicted_label')}' ≠ argmax({','.join(top_k)})")
                if abstained and dvals and (max(dvals) - min(dvals) > 0.15):
                    dist_issues.append("abstained with non-uniform dist")

            # Support both rich structured sandbox_steps (v2.3.1+) and legacy sandbox_trace strings
            raw_steps = p.get("sandbox_steps") or p.get("sandbox_trace") or []
            norm_steps: List[Any] = []
            for item in raw_steps:
                if isinstance(item, dict):
                    png_urls = []
                    for fn in item.get("saved_pngs") or []:
                        if plot_tag and (site_plots_dir / plot_tag / sid / fn).exists():
                            png_urls.append(f"assets/agentic_plots/{plot_tag}/{sid}/{fn}")
                        else:
                            png_urls.append(str(fn))
                    norm_steps.append(
                        {
                            "step": item.get("step"),
                            "thought": str(item.get("thought") or "")[:2000],
                            "code": str(item.get("code") or "")[:6000],
                            "exit_code": item.get("exit_code"),
                            "timed_out": bool(item.get("timed_out", False)),
                            "stdout": str(item.get("stdout") or "")[:3500],
                            "stderr": str(item.get("stderr") or "")[:1500],
                            "saved_pngs": png_urls,
                        }
                    )
                else:
                    norm_steps.append(str(item)[:2000])

            runs_by_task[sid][mname] = {
                "st": status,
                "pred": None if abstained else p.get("predicted_label"),
                "abst": abstained,
                "conf": round(conf, 3),
                "sleight": p.get("sleight_detected"),
                "sleight_ok": sleight_ok,
                "jsd": jsd_val,
                "halluc": halluc,
                "lat": round(float(p["latency_sec"]), 2) if p.get("latency_sec") is not None else None,
                "tools": int(p.get("tool_calls_used") or 0),
                "imgs": int(p.get("images_inspected") or 0),
                "usage": p.get("usage"),
                "dist": dist,
                "issues": dist_issues or None,
                "trace": str(p.get("reasoning_trace") or "")[:3200],
                "steps": norm_steps,
            }

    for fp in sorted((ROOT / "outputs/predictions").glob("vertex_*_judged.jsonl")):
        ingest_pred_file(fp)
    # Prefer Zero-Hint De-Leaked Agentic runs (full code + PNG plots!) once present; fallback to legacy v2.1 guided
    g4_zh = ROOT / "outputs/ablation_agentic/agentic_zerohint_gemini_4_neon.jsonl"
    op5_zh = ROOT / "outputs/ablation_agentic/agentic_zerohint_claude_opus_5.jsonl"
    if g4_zh.exists() and g4_zh.stat().st_size > 1000:
        ingest_pred_file(g4_zh, "Gemini 4 Neon [Agentic]", plot_tag="g4")
    else:
        ingest_pred_file(ROOT / "outputs/ablation_agentic/agentic_gemini_4_neon.jsonl", "Gemini 4 Neon [Agentic]")
    if op5_zh.exists() and op5_zh.stat().st_size > 1000:
        ingest_pred_file(op5_zh, "Claude Opus 5 [Agentic]", plot_tag="op5")
    else:
        ingest_pred_file(ROOT / "outputs/ablation_agentic/agentic_claude_opus_5.jsonl", "Claude Opus 5 [Agentic]")

    demo_url_by_id = {d["id"]: d["url"] for d in demos_out}
    tp_by_id = {t["task_id"]: t for t in taskpacks}

    matrix_tasks = []
    shards: Dict[str, Dict[str, Any]] = defaultdict(dict)
    total_traces_exported = 0

    for tp in taskpacks:
        tid = tp["task_id"]
        subtask = tp["subtask"]
        s = base_samples.get(tid, {})
        truns = runs_by_task.get(tid, {})
        cells = []
        n_pass = 0
        n_eval = 0
        has_halluc = False
        has_overabst = False
        for mname, _, kind in model_order:
            r = truns.get(mname)
            code = r["st"] if r else "N"
            cells.append(code)
            if kind != "agentic" and code not in ("N", "M"):
                n_eval += 1
                if code == "P":
                    n_pass += 1
            if code in ("H", "G"):
                has_halluc = True
            if code == "A":
                has_overabst = True

        # Detect dramatic Passive -> Agentic wins (Passive G4/Op5 failed, over-abstained, or lacked audio while Agentic passed!)
        g4_pas = truns.get("Gemini 4 Neon [6fps]", {}).get("st")
        g4_ag = truns.get("Gemini 4 Neon [Agentic]", {}).get("st")
        op_pas = truns.get("Claude Opus 5 [16f]", {}).get("st")
        op_ag = truns.get("Claude Opus 5 [Agentic]", {}).get("st")
        agentic_win = (g4_ag == "P" and g4_pas in ("F", "A", "M")) or (op_ag == "P" and op_pas in ("F", "A", "M"))

        gt_obj = s.get("ground_truth") or {}
        gt_dist_clean = None
        if isinstance(gt_obj.get("target_distribution"), dict):
            gt_dist_clean = {str(k): round(float(v), 4) for k, v in gt_obj["target_distribution"].items()}
        gt_sleight = None
        if subtask in sleight_subtasks and tp["identifiability_level"] != "L3_unidentifiable":
            sd = gt_obj.get("script_details") or {}
            if "is_tampered" in sd:
                gt_sleight = bool(sd["is_tampered"])

        matrix_tasks.append(
            {
                "id": tid,
                "st": subtask,
                "lvl": tp["identifiability_level"].split("_")[0],
                "tier": tp["difficulty_tier"],
                "gt": tp["gt_label"],
                "pass_pct": round(100.0 * n_pass / max(1, n_eval), 1),
                "ag_win": agentic_win,
                "hal": has_halluc,
                "oa": has_overabst,
                "cells": "".join(cells),
            }
        )

        shards[subtask][tid] = {
            "task_id": tid,
            "subtask": subtask,
            "family": tp["task_family"],
            "level": tp["identifiability_level"],
            "prior": tp["prior_regime"],
            "tier": tp["difficulty_tier"],
            "gt": tp["gt_label"],
            "gt_sleight": gt_sleight,
            "gt_dist": gt_dist_clean,
            "audio_req": subtask in audio_required_subtasks,
            "chance": tp["chance_baseline"],
            "candidates": s.get("candidate_space"),
            "prompt": tp["question_prompt"],
            "verification_method": tp["verification_method"],
            "rubric_gates": tp["rubric_gates"],
            "demo_url": demo_url_by_id.get(tid),
            "hf_clip_url": f"https://huggingface.co/datasets/lucas1026/inverse-av/blob/main/data/core_base/clips/{tid}.mp4",
            "runs": truns,
        }
        total_traces_exported += len(truns)

    matrix_index = {
        "models": [{"name": m, "short": sh, "kind": kd} for m, sh, kd in model_order],
        "n_tasks": len(matrix_tasks),
        "n_trajectories": total_traces_exported,
        "tasks": matrix_tasks,
    }
    (SITE_DIR / "data" / "matrix_index.json").write_text(
        json.dumps(matrix_index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    shard_bytes = 0
    for st_name, st_payload in shards.items():
        sp = traces_dir / f"{st_name}.json"
        txt = json.dumps(st_payload, ensure_ascii=False, separators=(",", ":"))
        sp.write_text(txt, encoding="utf-8")
        shard_bytes += len(txt.encode("utf-8"))

    print(
        f"[OK] Exported Terminal-Bench Trajectory Matrix -> matrix_index.json ({(SITE_DIR / 'data' / 'matrix_index.json').stat().st_size / 1024:.1f} KB) + "
        f"{len(shards)} subtask shards ({shard_bytes / 1024:.1f} KB total, {total_traces_exported} trajectories across {len(model_order)} systems)"
    )

    demo_kb = sum(p.stat().st_size for p in (SITE_DIR / "assets" / "demos").glob("*.mp4")) / 1024.0
    print(
        f"[OK] Built public portal bundle -> {out_json} ({out_json.stat().st_size / 1024:.1f} KB) + "
        f"{docs_json.name} ({docs_json.stat().st_size / 1024:.1f} KB, {len(docs_bundle)} guides) | "
        f"{len(live_rows)} models ({n_closed} closed + {n_open} open) | "
        f"{len(copied_figs)} SVGs | {len(list((SITE_DIR / 'assets' / 'demos').glob('*.mp4')))} demos ({demo_kb:.1f} KB)"
    )


if __name__ == "__main__":
    main()
