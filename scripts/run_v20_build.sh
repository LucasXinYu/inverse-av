#!/usr/bin/env bash
# Generate INVERSE-AV v2.0 parametric flagship + full scaleup + photorealistic Veo 3.1 suites in parallel.
set -euo pipefail

PROJECT_ID="${VERTEX_PROJECT_ID:?Set VERTEX_PROJECT_ID to your Google Cloud project ID}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python3 scripts/generate_v20_expansion.py &
P1=$!

python3 scripts/generate_veo_v20.py --project-id "$PROJECT_ID" &
P2=$!

wait "$P1"
wait "$P2"
echo "[ALL V2.0 DATA GENERATED CLEANLY]"
