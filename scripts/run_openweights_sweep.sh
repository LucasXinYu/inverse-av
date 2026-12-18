#!/usr/bin/env bash
# Evaluate Open-Weights Frontier VLMs (Google Gemma 4 26B-A4B & DeepSeek V4.1 Flash) via Vertex MaaS.
# Requires: export VERTEX_PROJECT_ID="your-gcp-project-id"
set -euo pipefail

PROJECT_ID="${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID to your Google Cloud project ID}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

MANIFESTS=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
  data/mp4_eval/manifest_mp4_interventions.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_base.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl
)

NAIVE_MANIFESTS=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
)

run_model() {
  local MODEL_ID="$1"
  local DISPLAY="$2"
  local SLUG="$3"
  local MAX_FRAMES="$4"
  local MAX_TOK="$5"
  local WORKERS="$6"

  echo "=== [MAIN 402 visual clips] ${DISPLAY} (${MODEL_ID}, ${MAX_FRAMES}f) ==="
  python3 scripts/model_adapters.py \
    --provider vertex_maas \
    --project-id "$PROJECT_ID" \
    --location global \
    --model-id "$MODEL_ID" \
    --display-name "$DISPLAY" \
    --max-frames "$MAX_FRAMES" \
    --max-output-tokens "$MAX_TOK" \
    --workers "$WORKERS" \
    --manifests "${MANIFESTS[@]}" \
    --out-file "outputs/predictions/${SLUG}.jsonl"

  python3 scripts/judge_hallucination.py \
    --manifests "${MANIFESTS[@]}" \
    --predictions "outputs/predictions/${SLUG}.jsonl" \
    --out-file "outputs/predictions/${SLUG}_judged.jsonl"

  echo "=== [NAIVE DICE 85 clips] ${DISPLAY} ==="
  # Filter only C1/C2/C3/V3 dice clips into a temp manifest
  local TMP_DICE="/tmp/naive_dice_${SLUG}.jsonl"
  python3 -c '
import json
out = open("'"$TMP_DICE"'", "w")
for p in ("data/mp4_eval/manifest_mp4_base.jsonl", "data/mp4_eval/manifest_veo_photoreal.jsonl"):
    for line in open(p):
        r = json.loads(line)
        if r.get("task_family") == "C_stochastic_physics":
            out.write(line)
out.close()
'
  python3 scripts/model_adapters.py \
    --provider vertex_maas \
    --project-id "$PROJECT_ID" \
    --location global \
    --model-id "$MODEL_ID" \
    --display-name "${DISPLAY} [Naive]" \
    --prompt-style naive \
    --max-frames "$MAX_FRAMES" \
    --max-output-tokens "$MAX_TOK" \
    --workers "$WORKERS" \
    --manifests "$TMP_DICE" \
    --out-file "outputs/ablation_naive/${SLUG}_naive.jsonl"

  python3 scripts/judge_hallucination.py \
    --manifests "$TMP_DICE" \
    --predictions "outputs/ablation_naive/${SLUG}_naive.jsonl" \
    --out-file "outputs/ablation_naive/${SLUG}_naive_judged.jsonl"
}

run_model "google/gemma-4-26b-a4b-it-maas" "Gemma 4 26B-A4B [Open, 4f]" "vertex_gemma_4_26b_a4b" 4 4096 8 &
PID1=$!

run_model "deepseek-ai/deepseek-v4.1-flash-maas" "DeepSeek V4.1 Flash [Open, 8f]" "vertex_deepseek_v4_1_flash" 8 4096 8 &
PID2=$!

wait "$PID1"
wait "$PID2"
echo "[ALL DONE] Open-weights VLM sweep finished cleanly!"
