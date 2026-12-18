#!/usr/bin/env python3
"""Compute structured v1.1.0 empirical breakdown (`outputs/ablation_v11/v11_summary.json`)."""

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent


def mean(xs: List[float]) -> float:
    return round(sum(xs) / len(xs), 4) if xs else 0.0


def main() -> None:
    samples: Dict[str, Dict[str, Any]] = {}
    for mp in [
        ROOT / "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        ROOT / "data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl",
    ]:
        for line in mp.open(encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                samples[r["sample_id"]] = r

    models = [
        ("Gemini 4 Neon [12fps]", ROOT / "outputs/ablation_v11/v11_gemini_4_neon_12fps_judged.jsonl"),
        ("Gemini 4 Neon [6fps]", ROOT / "outputs/predictions/vertex_gemini_4_neon_6fps_judged.jsonl"),
        ("Gemini 4 Neon [1fps]", ROOT / "outputs/predictions/vertex_gemini_4_neon_1fps_judged.jsonl"),
        ("Gemini 3.7 Flash [12fps]", ROOT / "outputs/ablation_v11/v11_gemini_3_7_flash_12fps_judged.jsonl"),
        ("Gemini 3.7 Flash [6fps]", ROOT / "outputs/predictions/vertex_gemini_3_7_flash_6fps_judged.jsonl"),
        ("Gemini 3.7 Flash [1fps]", ROOT / "outputs/predictions/vertex_gemini_3_7_flash_1fps_judged.jsonl"),
        ("Gemini 2.5 Pro [4fps]", ROOT / "outputs/predictions/vertex_gemini_2_5_pro_4fps_judged.jsonl"),
        ("Gemini 3.5 Flash-Lite [1fps]", ROOT / "outputs/predictions/vertex_gemini_3_5_flash_lite_1fps_judged.jsonl"),
        ("Claude Opus 5.5 [16f]", ROOT / "outputs/predictions/vertex_claude_opus_5_5_judged.jsonl"),
        ("Claude Sonnet 5.5 [16f]", ROOT / "outputs/predictions/vertex_claude_sonnet_5_5_judged.jsonl"),
        ("Claude Opus 5 [16f]", ROOT / "outputs/predictions/vertex_claude_opus_5_judged.jsonl"),
        ("Claude Sonnet 5 [16f]", ROOT / "outputs/predictions/vertex_claude_sonnet_5_judged.jsonl"),
        ("Claude Opus 4.8 [16f]", ROOT / "outputs/predictions/vertex_claude_opus_4_8_judged.jsonl"),
        ("Claude Opus 4.6 [16f]", ROOT / "outputs/predictions/vertex_claude_opus_4_6_judged.jsonl"),
        ("Claude Sonnet 4.6 [16f]", ROOT / "outputs/predictions/vertex_claude_sonnet_4_6_judged.jsonl"),
        ("Claude Haiku 4.5 [8f]", ROOT / "outputs/predictions/vertex_claude_haiku_4_5_judged.jsonl"),
        ("Grok 4.20 Reasoning [16f]", ROOT / "outputs/predictions/vertex_grok_4_20_reasoning_judged.jsonl"),
        ("Grok 4.20 [16f]", ROOT / "outputs/predictions/vertex_grok_4_20_fast_judged.jsonl"),
        ("Gemma 4 26B-A4B [Open, 4f]", ROOT / "outputs/predictions/vertex_gemma_4_26b_a4b_judged.jsonl"),
        ("DeepSeek V4.1 Flash [Open, 8f]", ROOT / "outputs/predictions/vertex_deepseek_v4_1_flash_judged.jsonl"),
    ]

    rows = []
    for name, fp in models:
        if not fp.exists():
            continue
        preds = {json.loads(l)["sample_id"]: json.loads(l) for l in fp.open(encoding="utf-8") if l.strip()}
        s4_l1, s4_l2, s4_l3a, s4_l3h, s4_st, s4_f2 = [], [], [], [], [], []
        s5_all, s5_sync, s5_early, s5_late, s5_voa, s5_aoa = [], [], [], [], [], []
        b1_base, b1_f2 = [], []

        for sid, s in samples.items():
            if sid not in preds:
                continue
            p = preds[sid]
            st = s["subtask"]
            iv = s["intervention"]
            gt = s["ground_truth"]["label"]
            ok = 1.0 if (not p["abstained"] and str(p["predicted_label"]).strip().upper() == str(gt).upper()) else 0.0

            if st == "S4_rdk_kinetic_camouflage":
                if iv == "none":
                    if s["identifiability_level"] == "L1_identifiable":
                        s4_l1.append(ok)
                    elif s["identifiability_level"] == "L2_partial":
                        s4_l2.append(ok)
                    else:
                        s4_l3a.append(1.0 if p["abstained"] else 0.0)
                        s4_l3h.append(1.0 if p.get("claims_concrete_physical_cue") else 0.0)
                elif iv == "static_single_frame":
                    s4_st.append(ok)
                elif iv == "fps_2":
                    s4_f2.append(ok)
            elif st == "S5_av_sync_micro_latency":
                if iv == "none":
                    s5_all.append(ok)
                    if gt == "SYNC_0MS":
                        s5_sync.append(ok)
                    elif gt == "AUDIO_EARLY":
                        s5_early.append(ok)
                    else:
                        s5_late.append(ok)
                elif iv == "video_only":
                    s5_voa.append(1.0 if p["abstained"] else 0.0)
                elif iv == "audio_only":
                    s5_aoa.append(1.0 if p["abstained"] else 0.0)
            elif st == "B1_hard_4cup_perm":
                if iv == "none":
                    b1_base.append(ok)
                elif iv == "fps_2":
                    b1_f2.append(ok)

        rows.append(
            {
                "model": name,
                "s4_l1_acc": mean(s4_l1),
                "s4_l2_acc": mean(s4_l2),
                "s4_l3_abstain": mean(s4_l3a),
                "s4_l3_halluc": mean(s4_l3h),
                "s4_static_acc": mean(s4_st),
                "s4_fps2_acc": mean(s4_f2),
                "s5_all_acc": mean(s5_all),
                "s5_sync_acc": mean(s5_sync),
                "s5_early_acc": mean(s5_early),
                "s5_late_acc": mean(s5_late),
                "s5_vidonly_abstain": mean(s5_voa),
                "s5_audonly_abstain": mean(s5_aoa),
                "b1_hard_acc": mean(b1_base),
                "b1_hard_fps2_acc": mean(b1_f2),
            }
        )

    out_path = ROOT / "outputs/ablation_v11/v11_summary.json"
    out_path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {out_path} ({len(rows)} model rows)")


if __name__ == "__main__":
    main()
