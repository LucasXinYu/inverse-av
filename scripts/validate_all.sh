#!/usr/bin/env bash
# Single-command Open Benchmark CI & Contributor Verification Harness for INVERSE-AV
# Modeled after PALE (`bash scripts/validate_all.sh`) and Terminal-Bench/Harbor CI.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "============================================================"
echo "  INVERSE-AV Open Benchmark 6-Gate Verification Pipeline"
echo "============================================================"

echo "[1/4] Running Gates 1-4 (Structure, Canary, SHA-256, Oracle Solvability, Anti-Shortcut, Frontier Teeth)..."
python3 scripts/lint_tasks.py "$@"

echo "[2/4] Running Gate 5 (6-Pillar PR Implementation Rubric Review across all task packages)..."
python3 scripts/review_pr_rubric.py --all --summary-only

echo "[3/4] Verifying REGISTRY.json matches tasks/ directory..."
python3 - << 'PYEOF'
import json
from pathlib import Path

reg = json.loads(Path("REGISTRY.json").read_text(encoding="utf-8"))
task_dirs = sorted(p.name for p in Path("tasks").iterdir() if p.is_dir())
reg_ids = sorted(t["task_id"] for t in reg["tasks"])
assert task_dirs == reg_ids, f"REGISTRY.json out of sync with tasks/: {len(task_dirs)} dirs vs {len(reg_ids)} entries"
print(f"[OK] REGISTRY.json verified in sync ({len(reg_ids)} task packages, {reg['n_total_clips']} total clips)")
PYEOF

echo "[4/4] Running Gate 6 (Adversarial Red-Team Anti-Reward-Hacking & Release Hygiene Audit)..."
REDTEAM_FLAGS="--ci"
for arg in "$@"; do
  if [[ "$arg" == "--skip-sha256" ]]; then
    REDTEAM_FLAGS="--ci --skip-mp4"
  fi
done
python3 scripts/redteam_audit.py $REDTEAM_FLAGS

echo "============================================================"
echo "  ALL 6 VERIFICATION GATES PASSED!"
echo "============================================================"
