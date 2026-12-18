#!/usr/bin/env bash
set -euo pipefail

cd ~/av-inverse-bench
mkdir -p outputs/predictions_mp4 outputs/ablation_naive logs

VISUAL_M=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
  data/mp4_eval/manifest_mp4_interventions.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_base.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl
)

DICE_M=(data/mp4_eval/manifest_dice_spectrum.jsonl)

echo "=== [1/4] Purging old 0-frame Claude Haiku 4.5 predictions on v11/V1/V3 to re-run with real ffmpeg frames ==="
python3 - << 'PYEOF'
import json
from pathlib import Path
p = Path("outputs/predictions_mp4/vertex_claude_haiku_4_5.jsonl")
if p.exists():
    kept = []
    for line in p.open():
        if not line.strip():
            continue
        r = json.loads(line)
        sid = r["sample_id"]
        if sid.startswith(("S4_", "S5_", "B1H_", "V1_", "V3_")):
            continue
        kept.append(line)
    p.write_text("".join(kept), encoding="utf-8")
    print(f"[OK] Kept {len(kept)} non-v11/Veo rows for Claude Haiku 4.5 (will re-eval v11 + Veo with real ffmpeg frames)")
PYEOF

echo "=== [2/4] Launching Multi-Vendor Calibrated Sweep (Anthropic Claude 5.5 Opus/Sonnet + Haiku 4.5 + xAI Grok 4.20 Reasoning/Non-Reasoning) ==="

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-opus-5-5 --display-name "Claude Opus 5.5 [16f Vision]" \
  --max-frames 16 --max-output-tokens 2048 --eval-mode native_fixed_budget --workers 5 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_claude_opus_5_5.jsonl \
  > logs/mv_opus55.log 2>&1 &
P1=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-sonnet-5-5 --display-name "Claude Sonnet 5.5 [16f Vision]" \
  --max-frames 16 --max-output-tokens 2048 --eval-mode native_fixed_budget --workers 6 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_claude_sonnet_5_5.jsonl \
  > logs/mv_sonnet55.log 2>&1 &
P2=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-haiku-4-5@20251001 --display-name "Claude Haiku 4.5 [8-frame Vision]" \
  --max-frames 8 --max-output-tokens 2048 --eval-mode native_fixed_budget --workers 6 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_claude_haiku_4_5.jsonl \
  > logs/mv_haiku45.log 2>&1 &
P3=$!

python3 scripts/model_adapters.py --provider vertex_maas --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id xai/grok-4.20-reasoning --display-name "Grok 4.20 Reasoning [16f Vision]" \
  --max-frames 16 --max-output-tokens 4096 --eval-mode native_fixed_budget --workers 6 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_grok_4_20_reasoning.jsonl \
  > logs/mv_grok_r.log 2>&1 &
P4=$!

python3 scripts/model_adapters.py --provider vertex_maas --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id xai/grok-4.20-non-reasoning --display-name "Grok 4.20 [16f Vision]" \
  --max-frames 16 --max-output-tokens 2048 --eval-mode native_fixed_budget --workers 6 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_grok_4_20_fast.jsonl \
  > logs/mv_grok_nr.log 2>&1 &
P5=$!

wait $P1 $P2 $P3 $P4 $P5

echo "=== [3/4] Launching Multi-Vendor Unprompted (Naive) 85-Clip Dice Ablation (Claude 5.5 + Grok 4.20) ==="

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-opus-5-5 --display-name "Claude Opus 5.5 [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 2048 --prompt-style naive --eval-mode native_fixed_budget --workers 5 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_claude_opus_5_5.jsonl \
  > logs/mv_naive_opus55.log 2>&1 &
N1=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-sonnet-5-5 --display-name "Claude Sonnet 5.5 [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 2048 --prompt-style naive --eval-mode native_fixed_budget --workers 6 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_claude_sonnet_5_5.jsonl \
  > logs/mv_naive_sonnet55.log 2>&1 &
N2=$!

python3 scripts/model_adapters.py --provider vertex_maas --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id xai/grok-4.20-reasoning --display-name "Grok 4.20 Reasoning [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 4096 --prompt-style naive --eval-mode native_fixed_budget --workers 6 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_grok_4_20_reasoning.jsonl \
  > logs/mv_naive_grok_r.log 2>&1 &
N3=$!

python3 scripts/model_adapters.py --provider vertex_maas --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id xai/grok-4.20-non-reasoning --display-name "Grok 4.20 [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 2048 --prompt-style naive --eval-mode native_fixed_budget --workers 6 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_grok_4_20_fast.jsonl \
  > logs/mv_naive_grok_nr.log 2>&1 &
N4=$!

wait $N1 $N2 $N3 $N4

echo "=== [4/4] Running L3 Hallucination Judge Across All Multi-Vendor Predictions ==="
ALL_M=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
  data/mp4_eval/manifest_mp4_interventions.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_base.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_base.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl
)

for f in \
  outputs/predictions_mp4/vertex_claude_opus_5_5.jsonl \
  outputs/predictions_mp4/vertex_claude_sonnet_5_5.jsonl \
  outputs/predictions_mp4/vertex_claude_haiku_4_5.jsonl \
  outputs/predictions_mp4/vertex_grok_4_20_reasoning.jsonl \
  outputs/predictions_mp4/vertex_grok_4_20_fast.jsonl \
  outputs/ablation_naive/naive_claude_opus_5_5.jsonl \
  outputs/ablation_naive/naive_claude_sonnet_5_5.jsonl \
  outputs/ablation_naive/naive_grok_4_20_reasoning.jsonl \
  outputs/ablation_naive/naive_grok_4_20_fast.jsonl; do
  python3 scripts/judge_hallucination.py \
    --manifests "${ALL_M[@]}" \
    --predictions "$f" \
    --out-file "${f%.jsonl}_judged.jsonl"
done

echo "=== MULTI-VENDOR LINE COUNTS ==="
wc -l \
  outputs/predictions_mp4/vertex_claude_*_judged.jsonl \
  outputs/predictions_mp4/vertex_grok_*_judged.jsonl \
  outputs/ablation_naive/naive_claude_*_judged.jsonl \
  outputs/ablation_naive/naive_grok_*_judged.jsonl

echo "=== LOG TAILS (CHECK FOR ANY ERRORS) ==="
for lg in logs/mv_*.log; do
  echo "--- $lg ---"
  tail -n 3 "$lg"
done
echo "=== DONE ==="
