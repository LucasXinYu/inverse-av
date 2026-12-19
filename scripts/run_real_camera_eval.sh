#!/usr/bin/env bash
# Evaluate Multi-Vendor Frontier Models on the 120-Clip Tier 3 Real-Camera Validation Split (R1-R5)
# Requires VERTEX_PROJECT_ID (e.g., export VERTEX_PROJECT_ID=<your-gcp-project>) and valid gcloud auth.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PROJECT_ID="${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID before running}"
MANIFEST="data/mp4_eval/real_camera/manifest_real_camera.jsonl"
OUTDIR="outputs/predictions_real"
mkdir -p "$OUTDIR"

echo "================================================================="
echo "  INVERSE-AV Tier 3 Real-Camera Evaluation (120 Clips, R1-R5)"
echo "================================================================="

# 1. Google DeepMind Native Omni-AV (video/mp4 + audio) — parallel across models!
python3 scripts/model_adapters.py \
  --provider vertex --project-id "$PROJECT_ID" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [6fps]" \
  --video-fps 6 --thinking-level LOW --max-output-tokens 8192 --workers 8 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_gemini_4_neon_6fps.jsonl" &

python3 scripts/model_adapters.py \
  --provider vertex --project-id "$PROJECT_ID" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [1fps]" \
  --video-fps 1 --thinking-level LOW --max-output-tokens 8192 --workers 8 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_gemini_4_neon_1fps.jsonl" &

python3 scripts/model_adapters.py \
  --provider vertex --project-id "$PROJECT_ID" --location global \
  --model-id gemini-3.7-flash --display-name "Gemini 3.7 Flash [6fps]" \
  --video-fps 6 --thinking-level LOW --max-output-tokens 8192 --workers 8 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_gemini_3_7_flash_6fps.jsonl" &

python3 scripts/model_adapters.py \
  --provider vertex --project-id "$PROJECT_ID" --location global \
  --model-id gemini-2.5-pro --display-name "Gemini 2.5 Pro [4fps]" \
  --video-fps 4 --max-output-tokens 8192 --workers 6 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_gemini_2_5_pro_4fps.jsonl" &

python3 scripts/model_adapters.py \
  --provider vertex --project-id "$PROJECT_ID" --location global \
  --model-id gemini-3.5-flash-lite --display-name "Gemini 3.5 Flash-Lite [1fps]" \
  --video-fps 1 --workers 8 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_gemini_3_5_flash_lite_1fps.jsonl" &

# 2. Anthropic Claude Vision-Only (16 keyframes extracted via ffmpeg)
python3 scripts/model_adapters.py \
  --provider vertex_anthropic --project-id "$PROJECT_ID" --location global \
  --model-id claude-opus-5 --display-name "Claude Opus 5 [16f]" \
  --max-frames 16 --workers 6 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_claude_opus_5_16f.jsonl" &

python3 scripts/model_adapters.py \
  --provider vertex_anthropic --project-id "$PROJECT_ID" --location global \
  --model-id claude-sonnet-5-5 --display-name "Claude Sonnet 5.5 [16f]" \
  --max-frames 16 --workers 6 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_claude_sonnet_5_5_16f.jsonl" &

# 3. xAI & Open-Weights Vision-Only (Vertex MaaS)
python3 scripts/model_adapters.py \
  --provider vertex_maas --project-id "$PROJECT_ID" --location global \
  --model-id xai/grok-4.20-reasoning --display-name "Grok 4.20 Reasoning [16f]" \
  --max-frames 16 --workers 6 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_grok_4_20_reasoning_16f.jsonl" &

python3 scripts/model_adapters.py \
  --provider vertex_maas --project-id "$PROJECT_ID" --location global \
  --model-id deepseek-ai/deepseek-v4.1-flash-maas --display-name "DeepSeek V4.1 Flash [Open, 8f]" \
  --max-frames 8 --workers 6 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_deepseek_v4_1_flash_8f.jsonl" &

python3 scripts/model_adapters.py \
  --provider vertex_maas --project-id "$PROJECT_ID" --location global \
  --model-id google/gemma-4-26b-a4b-it-maas --display-name "Gemma 4 26B-A4B [Open, 4f]" \
  --max-frames 4 --workers 6 --manifests "$MANIFEST" \
  --out-file "$OUTDIR/real_gemma_4_26b_a4b_4f.jsonl" &

wait
echo "[ALL 10 MODELS COMPLETE]"

# 4. Score all models, generate REAL_CAMERA_LEADERBOARD.md + real_camera_summary.json!
python3 scripts/eval_real_camera.py
