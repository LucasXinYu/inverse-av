# Contributing to INVERSE-AV (Open 4D Audio-Visual Benchmark)

We welcome community contributions of new **4D physical & audio-visual inverse inference tasks**, **real-world verified recordings**, **counterfactual interventions**, **model adapters**, and **human baselines**.

Our contribution and review lifecycle is modeled after open frontier benchmarks such as **PALE (*Personal Agents' Last Exam*)** and **Terminal-Bench / Harbor**: every accepted task must be **objectively verifiable**, **leakage-audited**, **resistant to prior/single-frame shortcuts**, and **challenging for current frontier omni-models**.

---

## 1. The 5-Stage Contribution Lifecycle

1. **Stage 1 — Task Proposal (GitHub Issue):**
   Open a **Task Proposal** using `.github/ISSUE_TEMPLATE/task_proposal.yml`. Specify the physical/acoustic phenomenon, identifiability level (`L1`/`L2`/`L3`), prior disentanglement plan (`high_prior` vs. `zero_prior` / `minimal_pair`), leakage prevention plan, and deterministic grading method.
2. **Stage 2 — Design Review:**
   Maintainers verify the task is non-redundant, physically grounded, and fits our 6-pillar review rubric (`docs/prompts/task_review_rubric.md`).
3. **Stage 3 — Modular Task Implementation (`tasks/<task_id>/`):**
   Build a self-contained task package matching the canonical layout:
   ```text
   tasks/<task_id>/
   ├── task.json               # Metadata, Canary string, provenance, consent_id, GT
   ├── rubric.json             # Deterministic grading gates (exact_match, JSD, L3 calibration, etc.)
   ├── oracle_proof.json       # Solvability proof (reveal audit / dual-audio QC / analytical posterior)
   ├── media_manifest.json     # Relative media paths + SHA-256 checksums + counterfactual variants
   └── rollouts/
       └── frontier_summary.json  # Official Frontier Roster unhinted rollout outcomes
   ```
4. **Stage 4 — Frontier Roster Rollout & Failure Analysis (PALE Teeth Gate):**
   Run unhinted rollouts across **at least 3 models** from the official Frontier Roster (`Gemini 4 Neon`, `Gemini 3.7 Flash`, `Gemini 2.5 Pro`, `GPT-6.3 Astra`, `Claude`).
   - **Flagship Track:** Mean frontier roster pass rate $\le 30\%$ (or triggers measurable unprompted L3 hallucination / $\ge 25\%$ FPS or Prior gap), while `oracle_proof.json` passes at **100%**.
   - **Standard Track:** At least one flagship model fails (roster pass rate $\le 65\%$) and the task adds diagnostic coverage.
   - **L3 Chaotic / Regression Track:** Paired directly with an L1/L2 counterpart to evaluate over-abstention vs. pseudo-physics hallucination.
5. **Stage 5 — Automated 5-Gate CI & Maintainer Peer Review:**
   Run the full verification suite locally before opening your PR:
   ```bash
   bash scripts/validate_all.sh
   python3 scripts/review_pr_rubric.py --task-ids <your_task_id>
   ```

---

## 2. Contributor Golden Rules

- **Mandatory Canary String:** Every `task.json` MUST include:
  `"canary": "INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:8f4c9a2e-7b1d-4e6a-9c3f-2027icml"`
- **Zero PII & Signed Consent:** Real human recordings (faces, hands, voices) MUST use synthetic/PRNG non-sensitive targets (never real passwords or private data) and include a valid `consent_id` following `docs/CONSENT_TEMPLATE.md`.
- **Zero Unintended Physical Leakage:** Check every clip for table/glass reflections, paper translucency, rim lifts, or audio cue spillover (see `docs/DATA_COLLECTION_SOP.md` Section 5).
- **No Unverified AI Slop:** Contributors may use coding or generation tools to assist, but you are responsible for verifying physical ground truth, explaining every failure mode in your PR, and passing all 5 automated CI gates locally.

---

## 3. Recognition & Co-Authorship Credits

Inspired by open collaborative benchmarks like PALE, significant contributors earn transparent attribution:
- **1+ Accepted Task Package:** Listed in `CONTRIBUTORS.md` and benchmark acknowledgments.
- **10+ Accepted Flagship-Tier Real-World Tasks (or 1 Complete New Verified Task Family + Counterfactual Suite + Rollout Analysis):** Eligible for **co-authorship** on upcoming benchmark technical reports and conference submissions (ICML / NeurIPS / ICLR), subject to full participation in quality auditing and paper review.
