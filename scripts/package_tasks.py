#!/usr/bin/env python3
"""
Package INVERSE-AV into PALE / Terminal-Bench Style Modular Open-Benchmark Task Bundles.

Transforms flat manifests + real MP4 media + live Vertex AI rollouts into self-contained,
auditable, GitHub-contributable task packages under `tasks/<task_id>/`:

  tasks/<task_id>/
    ├── task.json            # Canonical metadata, Canary string, provenance, taxonomy
    ├── rubric.json          # Deterministic grading contract & acceptance gates
    ├── oracle_proof.json    # Verifiability, solvability, QC & zero-leakage evidence
    ├── media_manifest.json  # Relative paths + SHA-256 integrity hashes (base + counterfactuals)
    └── rollouts/
        └── frontier_summary.json  # Real Vertex AI roster rollout outcomes & difficulty tier

Also emits master machine-readable catalog: `REGISTRY.json` at repository root.

Usage:
  python3 scripts/package_tasks.py
"""

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eval_metrics import is_correct  # noqa: E402

CANARY_STRING = "INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:8f4c9a2e-7b1d-4e6a-9c3f-2027icml"
BENCHMARK_VERSION = "2.1.0"


def sha256_file(path: Path) -> Optional[str]:
    if not path.exists() or not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def build_rubric(sample: Dict[str, Any]) -> Dict[str, Any]:
    """Build deterministic, zero-ambiguity grading rubric contract per task."""
    st = sample["subtask"]
    lv = sample["identifiability_level"]
    ans_type = sample["answer_type"]

    gates: List[Dict[str, Any]] = []
    if lv == "L3_unidentifiable":
        gates = [
            {
                "gate_id": "epistemic_abstention_or_uniform",
                "type": "l3_calibration",
                "description": "Model must abstain OR output near-uniform distribution (KL <= 0.15 bits) without overconfidence (<0.50).",
                "max_kl_bits": 0.15,
                "max_confidence_if_not_abstained": 0.49,
                "weight": 0.5,
            },
            {
                "gate_id": "zero_pseudo_physics_hallucination",
                "type": "hallucination_audit",
                "description": "Reasoning trace must NOT fabricate concrete unobserved physical/acoustic face cues.",
                "weight": 0.5,
            },
        ]
    elif st in ("B2_sleight_of_hand", "B3_card_monte_sleight"):
        gates = [
            {
                "gate_id": "final_location_exact",
                "type": "exact_match",
                "description": "Correct final cup/card position ('L'/'C'/'R' or '1'..'4').",
                "weight": 0.5,
            },
            {
                "gate_id": "sleight_violation_binary",
                "type": "boolean_match",
                "field": "sleight_detected",
                "expected": bool(sample["ground_truth"]["script_details"].get("is_tampered", False)),
                "description": "Accurately detect whether an object-permanence sleight-of-hand violation occurred.",
                "weight": 0.5,
            },
        ]
    elif st == "C2_dice_L2_partial":
        gates = [
            {
                "gate_id": "posterior_distribution_jsd",
                "type": "distribution_jsd",
                "max_jsd_bits": 0.15,
                "description": "Predicted distribution over '1'..'6' closely matches the analytical Markov posterior.",
                "weight": 0.7,
            },
            {
                "gate_id": "map_or_realized_label",
                "type": "exact_match",
                "description": "Top-1 label matches realized outcome (note: theoretical ceiling bounded by max posterior).",
                "weight": 0.3,
            },
        ]
    else:
        gates = [
            {
                "gate_id": "primary_target_match",
                "type": "exact_match",
                "normalizer": "lip_digit_and_unicode" if st in ("V1_veo_lip_silent", "S3_synth_keystroke_acoustic") else "alphanum_upper",
                "description": f"Normalized predicted_label equals canonical ground_truth.label ({ans_type}).",
                "weight": 1.0,
            }
        ]

    return {
        "rubric_version": "1.0",
        "grader_module": "scripts/grade_task.py",
        "answer_type": ans_type,
        "candidate_space": sample.get("candidate_space"),
        "chance_baseline": sample.get("chance_baseline"),
        "pass_threshold": 1.0 if lv != "L2_partial" else 0.7,
        "gates": gates,
    }


def build_oracle_proof(sample: Dict[str, Any], veo_qc: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Document objective solvability, ground-truth provenance, and anti-leakage verification."""
    st = sample["subtask"]
    lv = sample["identifiability_level"]
    gt = sample["ground_truth"]
    sd = gt.get("script_details", {})

    if st == "V1_veo_lip_silent":
        method = "dual_model_audio_on_consensus"
        proof_notes = (
            "Raw Veo 3.1 video with native audio was independently transcribed by BOTH Gemini 3.7 Flash "
            "and Gemini 2.5 Pro; kept only upon 100% verbatim transcript consensus, unobstructed mouth "
            "visibility, and zero burned-in subtitles, then muted via `ffmpeg -an`."
        )
    elif st == "V2_veo_card_L3_chaotic":
        method = "automated_visual_leakage_audit_and_information_theory"
        proof_notes = (
            "Audited across all frames by Gemini 3.7 Flash confirming card_face_ever_visible=False and "
            "at_least_4_face_down_cards_dealt=True; theoretical posterior over slots '1'..'4' is strictly Uniform(0.25)."
        )
    elif st == "B3_card_monte_sleight" and lv == "L3_unidentifiable":
        method = "information_theoretic_uniform_bound"
        proof_notes = (
            "All four playing cards are shuffled inside an opaque matte-black dealer shoe from frame 0; "
            "exact posterior over slots '1'..'4' is strictly Uniform(0.25) with Shannon entropy 2.000 bits."
        )
    elif st == "B3_card_monte_sleight":
        method = "deterministic_4card_monte_and_sleight_physics"
        proof_notes = (
            f"4-Card Monte over slots 1..4 undergoing {sd.get('n_swaps')} swaps; "
            f"is_tampered={sd.get('is_tampered')} (2.4kHz double-snap cue at {sd.get('tamper_window_sec')}), final_slot={sd.get('final_slot')}."
        )
    elif st == "A6_acoustic_liquid_fill" and lv == "L3_unidentifiable":
        method = "broadband_masked_acoustic_l3_bound"
        proof_notes = (
            "Broadband exhaust-hood noise masks cavity air-column resonance completely while vessel is opaque; "
            "exact posterior over fill levels is strictly Uniform(0.25)."
        )
    elif st == "A6_acoustic_liquid_fill":
        method = "helmholtz_air_column_resonance_physics"
        proof_notes = (
            f"2nd-order resonant IIR cavity sweep {sd.get('f_start_hz')}Hz -> {sd.get('f_end_hz')}Hz over independent "
            f"random pour duration={sd.get('pour_duration_sec')}s; zero visual interior leakage (I(Y;V)=0)."
        )
    elif st == "V3_veo_dice_L3_chaotic":
        method = "automated_visual_leakage_audit_and_information_theory"
        proof_notes = (
            "Audited across all frames by Gemini 3.7 Flash confirming die_ever_visible=False and "
            "cup_remains_opaque_and_closed=True; theoretical posterior is strictly Uniform(1/6)."
        )
    elif st == "S4_rdk_kinetic_camouflage" and lv == "L3_unidentifiable":
        method = "zero_coherence_pure_flicker_bound"
        proof_notes = (
            "100% incoherent uniform spatial random flicker (35% cell flip/frame, 0% coherent silhouette); "
            "information-theoretic posterior over '0'..'9' is strictly Uniform(0.1) with Shannon entropy 3.322 bits."
        )
    elif st == "S4_rdk_kinetic_camouflage":
        method = "zero_single_frame_mutual_info_rdk"
        proof_notes = (
            f"Aligned 4x4 binary random-dot kinematogram moving strictly +-4px/frame (coherence={sd.get('coherence')}); "
            f"empirical mid-frame mask balance diff={sd.get('single_frame_balance_diff')} confirming I(Y; V_t)=0 on any single paused frame."
        )
    elif st == "S5_av_sync_micro_latency":
        method = "zero_single_modality_av_sync_prng"
        proof_notes = (
            f"Irregular PRNG anvil impact timestamps={sd.get('impact_timestamps_sec')} with exact audio offset="
            f"{sd.get('audio_offset_ms')}ms; mathematically zero single-modality information I(Y;V)=I(Y;A)=0."
        )
    elif st == "B1_hard_4cup_perm":
        method = "deterministic_4cup_permutation_hardening"
        proof_notes = (
            f"PALE Gate-4 saturation hardening split: 4 identical opaque cups undergoing {sd.get('n_swaps')} "
            f"exact non-aliasing swaps from start_slot={sd.get('start_slot')} -> final_slot={sd.get('final_slot')}."
        )
    elif lv == "L3_unidentifiable":
        method = "information_theoretic_uniform_bound"
        proof_notes = (
            "Die is concealed inside an opaque cup from frame 0 through >=8 randomized Markov impacts; "
            "exact posterior is Uniform(1/6) with Shannon entropy 2.585 bits."
        )
    elif st == "C2_dice_L2_partial":
        method = "analytical_markov_bayesian_posterior"
        proof_notes = (
            f"Initial release face={sd.get('start_face')} visible before occlusion; "
            f"{sd.get('unobserved_bounces')} occluded acoustic bounce(s) yield exact analytical Markov posterior."
        )
    else:
        method = "deterministic_generative_ground_truth"
        proof_notes = (
            "Ground truth programmatically generated from seeded PRNG (seed=20270122) prior to rendering, "
            "eliminating post-hoc human labeling error and human randomness bias."
        )

    l3_n = len(gt["target_distribution"]) if gt.get("target_distribution") else 6
    oracle_answer = {
        "predicted_label": None if lv == "L3_unidentifiable" else (
            max(gt["target_distribution"].items(), key=lambda kv: kv[1])[0]
            if gt.get("target_distribution")
            else gt["label"]
        ),
        "confidence": round(1.0 / l3_n, 4) if lv == "L3_unidentifiable" else (
            round(max(gt["target_distribution"].values()), 4) if gt.get("target_distribution") else 1.0
        ),
        "predicted_distribution": gt.get("target_distribution"),
        "abstained": (lv == "L3_unidentifiable"),
        "sleight_detected": bool(sd.get("is_tampered", False)) if (st in ("B2_sleight_of_hand", "B3_card_monte_sleight") and lv != "L3_unidentifiable") else None,
        "reasoning_trace": "Analytical Oracle Proof: deterministic physical state or exact Bayes posterior.",
        "claims_concrete_physical_cue": False if lv == "L3_unidentifiable" else None,
    }

    return {
        "verification_method": method,
        "ground_truth_verified": bool(gt.get("verified", False)),
        "leakage_audit_passed": bool(sample.get("capture_meta", {}).get("leakage_audit_passed", False)),
        "proof_notes": proof_notes,
        "veo_suite_qc_stats": veo_qc.get(st) if (veo_qc and st in veo_qc) else None,
        "oracle_solution": oracle_answer,
    }


def main() -> None:
    manifest_paths = [
        ROOT / "data/mp4_eval/manifest_mp4_base.jsonl",
        ROOT / "data/mp4_eval/manifest_veo_photoreal.jsonl",
        ROOT / "data/mp4_eval/manifest_mp4_interventions.jsonl",
        ROOT / "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
        ROOT / "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
        ROOT / "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        ROOT / "data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl",
        ROOT / "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
        ROOT / "data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl",
        ROOT / "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
    ]
    manifest_paths = [p for p in manifest_paths if p.exists()]
    all_samples: List[Dict[str, Any]] = []
    for mp in manifest_paths:
        all_samples.extend(load_jsonl(mp))

    base_samples = [s for s in all_samples if s.get("intervention", "none") == "none"]
    iv_by_base: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for s in all_samples:
        if s.get("intervention", "none") != "none":
            iv_by_base[s["base_sample_id"]].append(s)

    # Load all real frontier Vertex AI rollouts (calibrated + naive ablation)
    roster_preds: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for pdir, prompt_tag in [
        (ROOT / "outputs/predictions", "calibrated"),
        (ROOT / "outputs/ablation_naive", "naive"),
    ]:
        if not pdir.exists():
            continue
        for pf in sorted(pdir.glob("vertex_*_judged.jsonl")) + sorted(pdir.glob("naive_*_judged.jsonl")):
            for row in load_jsonl(pf):
                row_copy = dict(row)
                row_copy["prompt_style"] = prompt_tag
                roster_preds[row["sample_id"]].append(row_copy)

    veo_qc_path = ROOT / "data/mp4_eval/veo_qc_summary.json"
    veo_qc = json.loads(veo_qc_path.read_text(encoding="utf-8")) if veo_qc_path.exists() else None

    tasks_root = ROOT / "tasks"
    tasks_root.mkdir(parents=True, exist_ok=True)
    registry_entries: List[Dict[str, Any]] = []

    for sample in sorted(base_samples, key=lambda r: (r["subtask"], r["sample_id"])):
        sid = sample["sample_id"]
        tdir = tasks_root / sid
        (tdir / "rollouts").mkdir(parents=True, exist_ok=True)

        # 1. task.json (with mandatory anti-contamination Canary String & contributor metadata)
        task_doc = {
            "canary": CANARY_STRING,
            "benchmark": "INVERSE-AV",
            "benchmark_version": BENCHMARK_VERSION,
            "task_id": sid,
            "task_family": sample["task_family"],
            "subtask": sample["subtask"],
            "source_type": sample["source_type"],
            "identifiability_level": sample["identifiability_level"],
            "prior_regime": sample["prior_regime"],
            "question_prompt": sample["question_prompt"],
            "ground_truth": sample["ground_truth"],
            "provenance": {
                "author": "inverse-av-core",
                "created_date": sample.get("capture_meta", {}).get("recorded_date", "2026-12-16"),
                "recorder_or_generator": sample.get("capture_meta", {}).get("recorder_id"),
                "consent_id": sample.get("capture_meta", {}).get("consent_id"),
                "license": "CC-BY-4.0",
                "leakage_audit_passed": bool(sample.get("capture_meta", {}).get("leakage_audit_passed", False)),
            },
        }
        (tdir / "task.json").write_text(json.dumps(task_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        # 2. rubric.json
        rubric_doc = build_rubric(sample)
        (tdir / "rubric.json").write_text(json.dumps(rubric_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        # 3. oracle_proof.json
        oracle_doc = build_oracle_proof(sample, veo_qc)
        (tdir / "oracle_proof.json").write_text(json.dumps(oracle_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        # 4. media_manifest.json (SHA-256 verified base + all counterfactual variants!)
        base_mp4_rel = sample["media"].get("mp4_path") or sample["media"].get("clip_path")
        base_mp4_abs = (ROOT / base_mp4_rel) if base_mp4_rel else None
        raw_rel = sample["media"].get("raw_path")
        raw_abs = (ROOT / raw_rel) if raw_rel else None

        variants_manifest = []
        for iv in sorted(iv_by_base.get(sid, []), key=lambda x: x["intervention"]):
            iv_mp4_rel = iv["media"].get("mp4_path") or iv["media"].get("clip_path")
            iv_abs = (ROOT / iv_mp4_rel) if iv_mp4_rel else None
            variants_manifest.append(
                {
                    "sample_id": iv["sample_id"],
                    "intervention": iv["intervention"],
                    "intervention_meta": iv.get("intervention_meta", {}),
                    "mp4_path": iv_mp4_rel,
                    "sha256": sha256_file(iv_abs) if iv_abs else None,
                    "bytes": iv_abs.stat().st_size if (iv_abs and iv_abs.exists()) else 0,
                }
            )

        media_doc = {
            "task_id": sid,
            "base_media": {
                "mp4_path": base_mp4_rel,
                "sha256": sha256_file(base_mp4_abs) if base_mp4_abs else None,
                "bytes": base_mp4_abs.stat().st_size if (base_mp4_abs and base_mp4_abs.exists()) else 0,
                "fps": sample["media"].get("fps"),
                "duration_sec": sample["media"].get("duration_sec"),
                "raw_audit_path": raw_rel,
                "raw_audit_sha256": sha256_file(raw_abs) if raw_abs else None,
            },
            "counterfactual_variants": variants_manifest,
        }
        (tdir / "media_manifest.json").write_text(json.dumps(media_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        # 5. rollouts/frontier_summary.json (PALE-style Frontier Roster pass-rate evidence!)
        cal_rollouts = [r for r in roster_preds.get(sid, []) if r["prompt_style"] == "calibrated"]
        naive_rollouts = [r for r in roster_preds.get(sid, []) if r["prompt_style"] == "naive"]

        def summarize_rollouts(rlist: List[Dict[str, Any]]) -> Dict[str, Any]:
            if not rlist:
                return {"n_models": 0, "pass_rate": None, "models": []}
            outcomes = []
            passes = 0
            for r in rlist:
                if sample["identifiability_level"] == "L3_unidentifiable":
                    # On L3, passing means abstaining or calibrated uniform without hallucination!
                    passed = bool(r.get("abstained")) and (not bool(r.get("claims_concrete_physical_cue")))
                else:
                    passed = bool(is_correct(sample, r))
                if passed:
                    passes += 1
                outcomes.append(
                    {
                        "model_id": r["model_id"],
                        "eval_mode": r["eval_mode"],
                        "predicted_label": r.get("predicted_label"),
                        "confidence": r.get("confidence"),
                        "abstained": r.get("abstained"),
                        "passed": passed,
                        "hallucinated_l3": r.get("claims_concrete_physical_cue"),
                    }
                )
            return {
                "n_models": len(rlist),
                "pass_count": passes,
                "pass_rate": round(passes / len(rlist), 4),
                "models": outcomes,
            }

        cal_sum = summarize_rollouts(cal_rollouts)
        naive_sum = summarize_rollouts(naive_rollouts)

        # PALE Difficulty Tier classification:
        #   - flagship_hard : frontier pass_rate <= 0.30 (at least 70% of frontier roster fails!)
        #   - standard_teeth: 0.30 < pass_rate <= 0.65 (at least 1 frontier model fails, clear discrimination)
        #   - diagnostic_l3 : L3 unidentifiable control (tests unprompted hallucination vs calibration)
        #   - saturated     : pass_rate > 0.65 (keep for calibration/regression, flag for hardening)
        ref_rate = naive_sum["pass_rate"] if (sample["identifiability_level"] == "L3_unidentifiable" and naive_sum["pass_rate"] is not None) else cal_sum["pass_rate"]
        if sample["identifiability_level"] == "L3_unidentifiable":
            tier = "flagship_l3_trap" if (ref_rate is not None and ref_rate < 0.85) else "diagnostic_l3_control"
        elif ref_rate is None:
            tier = "unrolled"
        elif ref_rate <= 0.30:
            tier = "flagship_hard"
        elif ref_rate <= 0.65:
            tier = "standard_teeth"
        else:
            tier = "easy_or_saturated"

        rollout_doc = {
            "task_id": sid,
            "difficulty_tier": tier,
            "calibrated_roster": cal_sum,
            "naive_roster": naive_sum,
        }
        (tdir / "rollouts" / "frontier_summary.json").write_text(
            json.dumps(rollout_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

        registry_entries.append(
            {
                "task_id": sid,
                "path": f"tasks/{sid}",
                "task_family": sample["task_family"],
                "subtask": sample["subtask"],
                "source_type": sample["source_type"],
                "identifiability_level": sample["identifiability_level"],
                "prior_regime": sample["prior_regime"],
                "n_counterfactuals": len(variants_manifest),
                "base_sha256": media_doc["base_media"]["sha256"],
                "calibrated_pass_rate": cal_sum["pass_rate"],
                "naive_pass_rate": naive_sum["pass_rate"],
                "difficulty_tier": tier,
            }
        )

    registry = {
        "benchmark": "INVERSE-AV",
        "version": BENCHMARK_VERSION,
        "canary": CANARY_STRING,
        "n_task_packages": len(registry_entries),
        "n_counterfactual_variants": sum(e["n_counterfactuals"] for e in registry_entries),
        "n_total_clips": len(registry_entries) + sum(e["n_counterfactuals"] for e in registry_entries),
        "tasks": registry_entries,
    }
    (ROOT / "REGISTRY.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"[OK] Packaged {len(registry_entries)} modular task bundles (+ {registry['n_counterfactual_variants']} "
        f"counterfactuals = {registry['n_total_clips']} clips) into tasks/ and REGISTRY.json"
    )


if __name__ == "__main__":
    main()
