## Summary of Task Contribution

- **Task ID(s) / Family:** 
- **Related Design Proposal Issue:** #
- **Source Type:** [ ] Real-world camera/mic recording  [ ] Dual-verified generative video (Veo)  [ ] Parametric physics twin
- **Identifiability Level(s):** [ ] `L1_identifiable`  [ ] `L2_partial`  [ ] `L3_unidentifiable`

## Frontier Roster Rollout & Failure Analysis (PALE Teeth Gate)
*Summarize unhinted rollout pass rates across at least 3 models from the official Frontier Roster and document key failure modes:*

| Model | Eval Mode / FPS | Pass Rate | Observed Failure / Hallucination Mode |
|---|---|---:|---|
| | | | |
| | | | |
| | | | |

## Mandatory 5-Gate Verification Checklist

- [ ] **Gate 1 (Structure, Canary & SHA-256):** Every task package includes `task.json` (with exact Canary string), `rubric.json`, `oracle_proof.json`, `media_manifest.json` (verified SHA-256), and `rollouts/frontier_summary.json`.
- [ ] **Gate 2 (Oracle 100% Solvability):** `python3 scripts/grade_task.py --task-dir tasks/<id> --verify-oracle` passes at 100%.
- [ ] **Gate 3 (Anti-Shortcut & Zero Leakage):** Audited for reflections, paper translucency, subtitle overlays, prompt answer leakage, and uniform L3 controls.
- [ ] **Gate 4 (PALE Frontier Teeth):** Frontier rollouts confirm the task has clear diagnostic teeth (or is explicitly paired as an L1 calibration control).
- [ ] **Gate 5 (Local CI & Rubric Passed):** Ran `bash scripts/validate_all.sh` and `python3 scripts/review_pr_rubric.py --task-ids <ids>` locally with **0 errors**.
- [ ] **Ethics & Consent:** All human faces/hands/voices have signed `consent_id` and contain zero PII or real passwords.
- [ ] **Contributor Attestation:** I personally verified all ground-truth labels, physics/audio integrity, and failure analyses (no unverified AI slop).
