#!/usr/bin/env bash
set -euo pipefail

cd ~/av-inverse-bench
mkdir -p outputs/ablation_naive logs

# Build exact 85-clip Dice Identifiability Spectrum manifest (C1 L1=24, C2 L2=24, C3 L3=24, V3 Veo L3=13)
python3 - << 'PYEOF'
import json
from pathlib import Path

out = Path("data/mp4_eval/manifest_dice_spectrum.jsonl")
kept = []
for mp in ["data/mp4_eval/manifest_mp4_base.jsonl", "data/mp4_eval/manifest_veo_photoreal.jsonl"]:
    for line in open(mp):
        if not line.strip():
            continue
        r = json.loads(line)
        if r["task_family"] == "C_stochastic_physics":
            kept.append(r)

with out.open("w") as f:
    for r in kept:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"[OK] Built dice identifiability spectrum manifest: {len(kept)} clips -> {out}")
PYEOF

DICE_M="data/mp4_eval/manifest_dice_spectrum.jsonl"

echo "=== RUNNING 7-MODEL NAIVE (UNPROMPTED) ABLATION ON 85 DICE CLIPS ==="

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-3.5-flash-lite --display-name "Gemini 3.5 Flash-Lite [1fps, Naive]" \
  --video-fps 1 --prompt-style naive --eval-mode native_fixed_budget --workers 10 \
  --manifests "$DICE_M" --out-file outputs/ablation_naive/naive_g35_1fps.jsonl \
  > logs/naive_g35.log 2>&1 & P1=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-3.7-flash --display-name "Gemini 3.7 Flash [1fps, Naive]" \
  --video-fps 1 --thinking-level LOW --prompt-style naive --eval-mode native_fixed_budget --workers 10 \
  --manifests "$DICE_M" --out-file outputs/ablation_naive/naive_g37_1fps.jsonl \
  > logs/naive_g37_1.log 2>&1 & P2=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-3.7-flash --display-name "Gemini 3.7 Flash [6fps, Naive]" \
  --video-fps 6 --thinking-level LOW --prompt-style naive --eval-mode agentic_tool_inspection --workers 10 \
  --manifests "$DICE_M" --out-file outputs/ablation_naive/naive_g37_6fps.jsonl \
  > logs/naive_g37_6.log 2>&1 & P3=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location us-central1 \
  --model-id gemini-2.5-pro --display-name "Gemini 2.5 Pro [4fps, Naive]" \
  --video-fps 4 --max-output-tokens 8192 --prompt-style naive --eval-mode native_fixed_budget --workers 8 \
  --manifests "$DICE_M" --out-file outputs/ablation_naive/naive_g25p_4fps.jsonl \
  > logs/naive_g25p.log 2>&1 & P4=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [1fps, Naive]" \
  --video-fps 1 --thinking-level LOW --max-output-tokens 8192 --prompt-style naive --eval-mode native_fixed_budget --workers 10 \
  --manifests "$DICE_M" --out-file outputs/ablation_naive/naive_g4_1fps.jsonl \
  > logs/naive_g4_1.log 2>&1 & P5=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [6fps, Naive]" \
  --video-fps 6 --thinking-level LOW --max-output-tokens 8192 --prompt-style naive --eval-mode agentic_tool_inspection --workers 10 \
  --manifests "$DICE_M" --out-file outputs/ablation_naive/naive_g4_6fps.jsonl \
  > logs/naive_g4_6.log 2>&1 & P6=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-haiku-4-5@20251001 --display-name "Claude Haiku 4.5 [8f, Naive]" \
  --max-frames 8 --prompt-style naive --eval-mode native_fixed_budget --workers 8 \
  --manifests "$DICE_M" --out-file outputs/ablation_naive/naive_haiku.jsonl \
  > logs/naive_haiku.log 2>&1 & P7=$!

wait $P1 $P2 $P3 $P4 $P5 $P6 $P7
echo "=== ALL 7 NAIVE ABLATION RUNS COMPLETE ==="

for f in outputs/ablation_naive/naive_*.jsonl; do
  [[ "$f" == *_judged.jsonl ]] && continue
  python3 scripts/judge_hallucination.py \
    --manifests "$DICE_M" \
    --predictions "$f" \
    --out-file "${f%.jsonl}_judged.jsonl"
done

python3 scripts/eval_metrics.py \
  --manifests "$DICE_M" \
  --predictions outputs/ablation_naive/*_judged.jsonl \
  --out-dir outputs/ablation_naive/reports

# Summarize clean Naive vs. Calibrated Pareto Frontier JSON!
python3 - << 'PYEOF'
import json
from pathlib import Path

cal = json.loads(Path("outputs/reports_mp4/metrics.json").read_text())
nai = json.loads(Path("outputs/ablation_naive/reports/metrics.json").read_text())

pairs = [
    ("Gemini 4 Neon [6fps]", "Gemini 4 Neon [6fps] (agentic_tool_inspection)", "Gemini 4 Neon [6fps, Naive] (agentic_tool_inspection)"),
    ("Gemini 4 Neon [1fps]", "Gemini 4 Neon [1fps] (native_fixed_budget)", "Gemini 4 Neon [1fps, Naive] (native_fixed_budget)"),
    ("Gemini 3.7 Flash [6fps]", "Gemini 3.7 Flash [6fps] (agentic_tool_inspection)", "Gemini 3.7 Flash [6fps, Naive] (agentic_tool_inspection)"),
    ("Gemini 3.7 Flash [1fps]", "Gemini 3.7 Flash [1fps] (native_fixed_budget)", "Gemini 3.7 Flash [1fps, Naive] (native_fixed_budget)"),
    ("Gemini 2.5 Pro [4fps]", "Gemini 2.5 Pro [4fps] (native_fixed_budget)", "Gemini 2.5 Pro [4fps, Naive] (native_fixed_budget)"),
    ("Gemini 3.5 Flash-Lite [1fps]", "Gemini 3.5 Flash-Lite [1fps] (native_fixed_budget)", "Gemini 3.5 Flash-Lite [1fps, Naive] (native_fixed_budget)"),
    ("Claude Haiku 4.5 [8f]", "Claude Haiku 4.5 [8-frame Vision] (native_fixed_budget)", "Claude Haiku 4.5 [8f, Naive] (native_fixed_budget)"),
]

summary = []
print("\n=== NAIVE (UNPROMPTED) vs. CALIBRATED PROMPT PARETO FRONTIER (85 DICE CLIPS) ===")
print(f"{'Model':30s} | {'C1(Cal)':>7s} -> {'C1(Naive)':>9s} | {'L3Hall(Cal)':>11s} -> {'L3Hall(Naive)':>13s} | {'L3Abst(Naive)':>13s} | {'V3VeoAbst(Naive)':>16s}")
for label, ck, nk in pairs:
    cr = cal.get(ck, {})
    nr = nai.get(nk, {})
    c1_c = cr.get("subtask_stats", {}).get("C1_dice_L1_identifiable", {}).get("accuracy")
    c1_n = nr.get("subtask_stats", {}).get("C1_dice_L1_identifiable", {}).get("accuracy")
    hl_c = cr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate")
    hl_n = nr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("pseudo_physics_hallucination_rate")
    ab_n = nr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("abstention_rate")
    v3_n = nr.get("subtask_stats", {}).get("V3_veo_dice_L3_chaotic", {}).get("abstention_rate")
    kl_n = nr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("mean_kl_bits_to_posterior")
    ov_n = nr.get("identifiability_calibration", {}).get("L3_unidentifiable", {}).get("overconfidence_rate")
    row = {
        "model": label,
        "c1_calibrated": c1_c,
        "c1_naive": c1_n,
        "l3_halluc_calibrated": hl_c,
        "l3_halluc_naive": hl_n,
        "l3_abstain_naive": ab_n,
        "v3_veo_abstain_naive": v3_n,
        "l3_kl_naive": kl_n,
        "l3_overconf_naive": ov_n,
    }
    summary.append(row)
    fmt = lambda x: f"{x:.3f}" if x is not None else "  N/A"
    print(f"{label:30s} | {fmt(c1_c):>7s} -> {fmt(c1_n):>9s} | {fmt(hl_c):>11s} -> {fmt(hl_n):>13s} | {fmt(ab_n):>13s} | {fmt(v3_n):>16s}")

Path("outputs/ablation_naive/pareto_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
PYEOF
