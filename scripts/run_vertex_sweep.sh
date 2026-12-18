#!/usr/bin/env bash
set -euo pipefail

cd ~/av-inverse-bench
mkdir -p outputs/predictions_mp4 outputs/reports_mp4 logs

# Ensure no stale concurrent writers from prior wave
pkill -f "scripts/model_adapters.py" || true
sleep 1

MANIFESTS=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
  data/mp4_eval/manifest_mp4_interventions.jsonl
)

echo "=== PARALLEL FINISH: Resume Gemini 2.5 Pro + Launch Gemini 3.7 [6fps] + Gemini 4 Neon [1fps & 6fps] ==="

python3 scripts/model_adapters.py \
  --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location us-central1 \
  --model-id gemini-2.5-pro --display-name "Gemini 2.5 Pro [4fps]" \
  --video-fps 4 --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 10 \
  --manifests "${MANIFESTS[@]}" \
  --out-file outputs/predictions_mp4/vertex_gemini_2_5_pro_4fps.jsonl \
  >> logs/g25p_4fps.log 2>&1 &
P1=$!

python3 scripts/model_adapters.py \
  --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-3.7-flash --display-name "Gemini 3.7 Flash [6fps]" \
  --video-fps 6 --thinking-level LOW --eval-mode agentic_tool_inspection --workers 10 \
  --manifests "${MANIFESTS[@]}" \
  --out-file outputs/predictions_mp4/vertex_gemini_3_7_flash_6fps.jsonl \
  > logs/g37_6fps.log 2>&1 &
P2=$!

python3 scripts/model_adapters.py \
  --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [1fps]" \
  --video-fps 1 --thinking-level LOW --max-output-tokens 8192 --eval-mode native_fixed_budget --workers 10 \
  --manifests "${MANIFESTS[@]}" \
  --out-file outputs/predictions_mp4/vertex_gemini_4_neon_1fps.jsonl \
  > logs/g4_1fps.log 2>&1 &
P3=$!

python3 scripts/model_adapters.py \
  --provider vertex --project-id "${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID}" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [6fps]" \
  --video-fps 6 --thinking-level LOW --max-output-tokens 8192 --eval-mode agentic_tool_inspection --workers 10 \
  --manifests "${MANIFESTS[@]}" \
  --out-file outputs/predictions_mp4/vertex_gemini_4_neon_6fps.jsonl \
  > logs/g4_6fps.log 2>&1 &
P4=$!

wait $P1 $P2 $P3 $P4
echo "=== ALL 7 LIVE VERTEX AI MODELS COMPLETE ==="
wc -l outputs/predictions_mp4/vertex_*.jsonl

echo "=== RUNNING L3 HALLUCINATION JUDGE, ORACLE CEILING, METRICS & LEADERBOARD ==="
for f in outputs/predictions_mp4/vertex_*.jsonl; do
  # Skip already judged files
  [[ "$f" == *_judged.jsonl ]] && continue
  python3 scripts/judge_hallucination.py \
    --manifests "${MANIFESTS[@]}" \
    --predictions "$f" \
    --out-file "${f%.jsonl}_judged.jsonl"
done

python3 - << 'PYEOF'
import json
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
from reference_baselines import run_bayes_oracle

samples = []
for mp in [
    "data/mp4_eval/manifest_mp4_base.jsonl",
    "data/mp4_eval/manifest_veo_photoreal.jsonl",
    "data/mp4_eval/manifest_mp4_interventions.jsonl",
]:
    with open(mp) as f:
        for line in f:
            if line.strip():
                samples.append(json.loads(line))

out = Path("outputs/predictions_mp4/ceiling_bayes_oracle_judged.jsonl")
with out.open("w") as f:
    for s in samples:
        f.write(json.dumps(run_bayes_oracle(s), ensure_ascii=False) + "\n")
print(f"[OK] Wrote Bayes Oracle ceiling for {len(samples)} MP4 clips")
PYEOF

python3 scripts/eval_metrics.py \
  --manifests "${MANIFESTS[@]}" \
  --predictions outputs/predictions_mp4/*_judged.jsonl \
  --out-dir outputs/reports_mp4

python3 scripts/build_leaderboard.py \
  --metrics outputs/reports_mp4/metrics.json \
  --out-file outputs/LEADERBOARD_VERTEX.md

echo "=== FINAL LIVE VERTEX AI LEADERBOARD ==="
cat outputs/LEADERBOARD_VERTEX.md
