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
ALL_M=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
  data/mp4_eval/manifest_mp4_interventions.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_base.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_base.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl
)

echo "=== [1/3] Launching 5 New Anthropic Claude Models (402 Visual Clips, 16f, max_tokens=8192) ==="

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-opus-5 --display-name "Claude Opus 5 [16f Vision]" \
  --max-frames 16 --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 5 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_claude_opus_5.jsonl \
  > logs/cl_opus5.log 2>&1 &
P1=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-sonnet-5 --display-name "Claude Sonnet 5 [16f Vision]" \
  --max-frames 16 --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 6 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_claude_sonnet_5.jsonl \
  > logs/cl_sonnet5.log 2>&1 &
P2=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-opus-4-8 --display-name "Claude Opus 4.8 [16f Vision]" \
  --max-frames 16 --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 5 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_claude_opus_4_8.jsonl \
  > logs/cl_opus48.log 2>&1 &
P3=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-opus-4-6 --display-name "Claude Opus 4.6 [16f Vision]" \
  --max-frames 16 --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 5 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_claude_opus_4_6.jsonl \
  > logs/cl_opus46.log 2>&1 &
P4=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-sonnet-4-6 --display-name "Claude Sonnet 4.6 [16f Vision]" \
  --max-frames 16 --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 6 \
  --manifests "${VISUAL_M[@]}" --out-file outputs/predictions_mp4/vertex_claude_sonnet_4_6.jsonl \
  > logs/cl_sonnet46.log 2>&1 &
P5=$!

wait $P1 $P2 $P3 $P4 $P5

echo "=== [2/3] Launching 85-Clip Unprompted (Naive) Dice Ablation Across All 5 New Claude Models ==="

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-opus-5 --display-name "Claude Opus 5 [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 8192 --prompt-style naive --eval-mode native_fixed_budget --workers 5 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_claude_opus_5.jsonl \
  > logs/cl_naive_opus5.log 2>&1 &
N1=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-sonnet-5 --display-name "Claude Sonnet 5 [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 8192 --prompt-style naive --eval-mode native_fixed_budget --workers 6 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_claude_sonnet_5.jsonl \
  > logs/cl_naive_sonnet5.log 2>&1 &
N2=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-opus-4-8 --display-name "Claude Opus 4.8 [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 8192 --prompt-style naive --eval-mode native_fixed_budget --workers 5 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_claude_opus_4_8.jsonl \
  > logs/cl_naive_opus48.log 2>&1 &
N3=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-opus-4-6 --display-name "Claude Opus 4.6 [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 8192 --prompt-style naive --eval-mode native_fixed_budget --workers 5 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_claude_opus_4_6.jsonl \
  > logs/cl_naive_opus46.log 2>&1 &
N4=$!

python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id claude-sonnet-4-6 --display-name "Claude Sonnet 4.6 [16f] (Naive)" \
  --max-frames 16 --max-output-tokens 8192 --prompt-style naive --eval-mode native_fixed_budget --workers 6 \
  --manifests "${DICE_M[@]}" --out-file outputs/ablation_naive/naive_claude_sonnet_4_6.jsonl \
  > logs/cl_naive_sonnet46.log 2>&1 &
N5=$!

wait $N1 $N2 $N3 $N4 $N5

echo "=== [3/3] Auto-Resume Any Transient Failures + Run L3 Hallucination Judge ==="
for pair in \
  "claude-opus-5|Claude Opus 5 [16f Vision]|outputs/predictions_mp4/vertex_claude_opus_5.jsonl" \
  "claude-sonnet-5|Claude Sonnet 5 [16f Vision]|outputs/predictions_mp4/vertex_claude_sonnet_5.jsonl" \
  "claude-opus-4-8|Claude Opus 4.8 [16f Vision]|outputs/predictions_mp4/vertex_claude_opus_4_8.jsonl" \
  "claude-opus-4-6|Claude Opus 4.6 [16f Vision]|outputs/predictions_mp4/vertex_claude_opus_4_6.jsonl" \
  "claude-sonnet-4-6|Claude Sonnet 4.6 [16f Vision]|outputs/predictions_mp4/vertex_claude_sonnet_4_6.jsonl"; do
  IFS='|' read -r mid dname outf <<< "$pair"
  python3 scripts/model_adapters.py --provider vertex_anthropic --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
    --model-id "$mid" --display-name "$dname" --max-frames 16 --max-output-tokens 8192 --workers 3 \
    --manifests "${VISUAL_M[@]}" --out-file "$outf"
done

for f in \
  outputs/predictions_mp4/vertex_claude_opus_5.jsonl \
  outputs/predictions_mp4/vertex_claude_sonnet_5.jsonl \
  outputs/predictions_mp4/vertex_claude_opus_4_8.jsonl \
  outputs/predictions_mp4/vertex_claude_opus_4_6.jsonl \
  outputs/predictions_mp4/vertex_claude_sonnet_4_6.jsonl \
  outputs/ablation_naive/naive_claude_opus_5.jsonl \
  outputs/ablation_naive/naive_claude_sonnet_5.jsonl \
  outputs/ablation_naive/naive_claude_opus_4_8.jsonl \
  outputs/ablation_naive/naive_claude_opus_4_6.jsonl \
  outputs/ablation_naive/naive_claude_sonnet_4_6.jsonl; do
  python3 scripts/judge_hallucination.py --manifests "${ALL_M[@]}" --predictions "$f" --out-file "${f%.jsonl}_judged.jsonl"
done

wc -l \
  outputs/predictions_mp4/vertex_claude_*_judged.jsonl \
  outputs/ablation_naive/naive_claude_*_judged.jsonl
echo "=== DONE ==="
