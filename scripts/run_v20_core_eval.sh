#!/usr/bin/env bash
# Evaluate ALL 18 Multi-Vendor Frontier Models (16 Closed + 2 Open-Weights) on
# INVERSE-AV v2.0 New Core Flagship Clips (144 clips: B3 Cards 54 + A6 Liquid 54 + Veo v2.0 36).
# Writes non-destructively to `outputs/predictions_v20/<slug>.jsonl` (auto-resumes on retry!).
set -euo pipefail

PROJECT_ID="${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID to your Google Cloud project ID}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p outputs/predictions_v20

V20_MANIFESTS=(
  data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl
  data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl
  data/mp4_eval/veo_v20/manifest_veo_v20.jsonl
)

run_gemini() {
  local MID="$1" DISPLAY="$2" SLUG="$3" LOC="$4" FPS="$5" MODE="$6" THINK="$7"
  echo "=== [v2.0 CORE 144] ${DISPLAY} ==="
  local EXTRA=()
  if [[ -n "$THINK" ]]; then EXTRA+=(--thinking-level "$THINK"); fi
  if [[ "$FPS" != "0" ]]; then EXTRA+=(--video-fps "$FPS"); fi
  python3 scripts/model_adapters.py \
    --provider vertex --project-id "$PROJECT_ID" --location "$LOC" \
    --model-id "$MID" --display-name "$DISPLAY" --eval-mode "$MODE" \
    --max-output-tokens 4096 --workers 8 "${EXTRA[@]}" \
    --manifests "${V20_MANIFESTS[@]}" \
    --out-file "outputs/predictions_v20/${SLUG}.jsonl"
}

run_claude() {
  local MID="$1" DISPLAY="$2" SLUG="$3" FRAMES="$4"
  echo "=== [v2.0 CORE 144] ${DISPLAY} ==="
  python3 scripts/model_adapters.py \
    --provider vertex_anthropic --project-id "$PROJECT_ID" --location global \
    --model-id "$MID" --display-name "$DISPLAY" \
    --max-frames "$FRAMES" --max-output-tokens 8192 --workers 6 \
    --manifests "${V20_MANIFESTS[@]}" \
    --out-file "outputs/predictions_v20/${SLUG}.jsonl"
}

run_maas() {
  local MID="$1" DISPLAY="$2" SLUG="$3" FRAMES="$4"
  echo "=== [v2.0 CORE 144] ${DISPLAY} ==="
  python3 scripts/model_adapters.py \
    --provider vertex_maas --project-id "$PROJECT_ID" --location global \
    --model-id "$MID" --display-name "$DISPLAY" \
    --max-frames "$FRAMES" --max-output-tokens 4096 --workers 8 \
    --manifests "${V20_MANIFESTS[@]}" \
    --out-file "outputs/predictions_v20/${SLUG}.jsonl"
}

(
  run_gemini "gemini-4-neon" "Gemini 4 Neon [6fps]" "vertex_gemini_4_neon_6fps" "global" "6" "agentic_tool_inspection" "LOW"
  run_gemini "gemini-4-neon" "Gemini 4 Neon [1fps]" "vertex_gemini_4_neon_1fps" "global" "0" "native_fixed_budget" "LOW"
  run_gemini "gemini-3.7-flash" "Gemini 3.7 Flash [6fps]" "vertex_gemini_3_7_flash_6fps" "global" "6" "agentic_tool_inspection" "LOW"
  run_gemini "gemini-3.7-flash" "Gemini 3.7 Flash [1fps]" "vertex_gemini_3_7_flash_1fps" "global" "0" "native_fixed_budget" "LOW"
  run_gemini "gemini-2.5-pro" "Gemini 2.5 Pro [4fps]" "vertex_gemini_2_5_pro_4fps" "us-central1" "4" "native_fixed_budget" ""
  run_gemini "gemini-3.5-flash-lite" "Gemini 3.5 Flash-Lite [1fps]" "vertex_gemini_3_5_flash_lite_1fps" "global" "0" "native_fixed_budget" ""
) &
P_GEM=$!

(
  run_claude "claude-sonnet-5-5" "Claude Sonnet 5.5 [16f Vision]" "vertex_claude_sonnet_5_5" 16
  run_claude "claude-opus-5-5" "Claude Opus 5.5 [16f Vision]" "vertex_claude_opus_5_5" 16
  run_claude "claude-opus-5" "Claude Opus 5 [16f Vision]" "vertex_claude_opus_5" 16
  run_claude "claude-sonnet-5" "Claude Sonnet 5 [16f Vision]" "vertex_claude_sonnet_5" 16
) &
P_CL1=$!

(
  run_claude "claude-opus-4-8" "Claude Opus 4.8 [16f Vision]" "vertex_claude_opus_4_8" 16
  run_claude "claude-opus-4-6" "Claude Opus 4.6 [16f Vision]" "vertex_claude_opus_4_6" 16
  run_claude "claude-sonnet-4-6" "Claude Sonnet 4.6 [16f Vision]" "vertex_claude_sonnet_4_6" 16
  run_claude "claude-haiku-4-5" "Claude Haiku 4.5 [8-frame Vision]" "vertex_claude_haiku_4_5" 8
) &
P_CL2=$!

(
  run_maas "google/gemma-4-26b-a4b-it-maas" "Gemma 4 26B-A4B [Open, 4f]" "vertex_gemma_4_26b_a4b" 4
  run_maas "deepseek-ai/deepseek-v4.1-flash-maas" "DeepSeek V4.1 Flash [Open, 8f]" "vertex_deepseek_v4_1_flash" 8
  run_maas "xai/grok-4.20-reasoning" "Grok 4.20 Reasoning [16f Vision]" "vertex_grok_4_20_reasoning" 16
  run_maas "xai/grok-4.20-non-reasoning" "Grok 4.20 [16f Vision]" "vertex_grok_4_20_fast" 16
) &
P_MAAS=$!

wait "$P_GEM"
wait "$P_CL1"
wait "$P_CL2"
wait "$P_MAAS"
echo "[ALL 18 MODELS EVALUATED ON 144 NEW v2.0 CORE CLIPS!]"
