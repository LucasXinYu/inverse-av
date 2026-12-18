#!/usr/bin/env bash
set -euo pipefail

cd ~/av-inverse-bench
mkdir -p outputs/predictions_mp4 outputs/reports_mp4 logs

python3 scripts/generate_keystroke_suite.py --out-dir data/mp4_eval/keystroke --mux-mp4 --seed 20270122

KEY_M=(
  data/mp4_eval/keystroke/manifest_keystroke_base.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl
)

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-3.5-flash-lite --display-name "Gemini 3.5 Flash-Lite [1fps]" \
  --video-fps 1 --eval-mode native_fixed_budget --workers 8 \
  --manifests "${KEY_M[@]}" --out-file outputs/predictions_mp4/vertex_gemini_3_5_flash_lite_1fps.jsonl \
  > logs/s3_g35.log 2>&1 &
P1=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-3.7-flash --display-name "Gemini 3.7 Flash [1fps]" \
  --video-fps 1 --thinking-level LOW --eval-mode native_fixed_budget --workers 8 \
  --manifests "${KEY_M[@]}" --out-file outputs/predictions_mp4/vertex_gemini_3_7_flash_1fps.jsonl \
  > logs/s3_g37_1.log 2>&1 &
P2=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-3.7-flash --display-name "Gemini 3.7 Flash [6fps]" \
  --video-fps 6 --thinking-level LOW --eval-mode agentic_tool_inspection --workers 8 \
  --manifests "${KEY_M[@]}" --out-file outputs/predictions_mp4/vertex_gemini_3_7_flash_6fps.jsonl \
  > logs/s3_g37_6.log 2>&1 &
P3=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location us-central1 \
  --model-id gemini-2.5-pro --display-name "Gemini 2.5 Pro [4fps]" \
  --video-fps 4 --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 6 \
  --manifests "${KEY_M[@]}" --out-file outputs/predictions_mp4/vertex_gemini_2_5_pro_4fps.jsonl \
  > logs/s3_g25p.log 2>&1 &
P4=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [1fps]" \
  --video-fps 1 --thinking-level LOW --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 8 \
  --manifests "${KEY_M[@]}" --out-file outputs/predictions_mp4/vertex_gemini_4_neon_1fps.jsonl \
  > logs/s3_g4_1.log 2>&1 &
P5=$!

python3 scripts/model_adapters.py --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [6fps]" \
  --video-fps 6 --thinking-level HIGH --max-output-tokens 16384 --eval-mode agentic_tool_inspection --workers 8 \
  --manifests "${KEY_M[@]}" --out-file outputs/predictions_mp4/vertex_gemini_4_neon_6fps.jsonl \
  > logs/s3_g4_6.log 2>&1 &
P6=$!

wait $P1 $P2 $P3 $P4 $P5 $P6

ALL_M=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
  data/mp4_eval/manifest_mp4_interventions.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_base.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl
)

for f in outputs/predictions_mp4/vertex_*.jsonl; do
  [[ "$f" == *_judged.jsonl ]] && continue
  python3 scripts/judge_hallucination.py \
    --manifests "${ALL_M[@]}" \
    --predictions "$f" \
    --out-file "${f%.jsonl}_judged.jsonl"
done

python3 - << "PYEOF"
import json, sys
from pathlib import Path
sys.path.insert(0, "scripts")
from reference_baselines import run_bayes_oracle

samples = []
for mp in [
    "data/mp4_eval/manifest_mp4_base.jsonl",
    "data/mp4_eval/manifest_veo_photoreal.jsonl",
    "data/mp4_eval/manifest_mp4_interventions.jsonl",
    "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
    "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
]:
    with open(mp) as f:
        for line in f:
            if line.strip():
                samples.append(json.loads(line))

with open("outputs/predictions_mp4/ceiling_bayes_oracle_judged.jsonl", "w") as f:
    for s in samples:
        f.write(json.dumps(run_bayes_oracle(s), ensure_ascii=False) + "\n")
print(f"[OK] Updated Bayes Oracle for {len(samples)} total clips")
PYEOF

python3 scripts/eval_metrics.py \
  --manifests "${ALL_M[@]}" \
  --predictions outputs/predictions_mp4/*_judged.jsonl \
  --out-dir outputs/reports_mp4

python3 scripts/build_leaderboard.py \
  --metrics outputs/reports_mp4/metrics.json \
  --out-file outputs/LEADERBOARD_VERTEX.md

echo "=== UPDATED LEADERBOARD WITH S3 KEYSTROKE ==="
cat outputs/LEADERBOARD_VERTEX.md
