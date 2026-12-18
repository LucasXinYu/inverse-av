# INVERSE-AV Pull Request Task Implementation Review Rubric (Gate 5)

*Modeled after Terminal-Bench/Harbor `task-implementation` review rubrics and PALE (`Personal-Agents-Last-Exam`) peer-review standards.*

Every external or internal Pull Request proposing a new task package under `tasks/<task_id>/` MUST pass all **6 Review Pillars** before merge:

---

## Pillar 1: Objective Verifiability (Hard Gate)
- Does `rubric.json` define deterministic, machine-gradable gates (`exact_match`, `boolean_match`, `distribution_jsd`, `l3_calibration`, or `hallucination_audit`) without relying on subjective human taste?
- Does `oracle_proof.json` pass `python3 scripts/grade_task.py --task-dir tasks/<id> --verify-oracle` at **100%**?
- For real-world filmed tasks, is there verifiable reveal evidence (`raw_audit_path` + SHA-256) or dual-model audio-on consensus (`V1`)?

## Pillar 2: Well-Specified & Unambiguous Instructions
- Does `question_prompt` state the exact output JSON schema, allowed candidate space (if finite), and whether abstention/probability distributions are permitted?
- Are formatting details (case, spacing, digit formatting, unit/coordinate conventions like viewer-left `L/C/R`) explicitly unambiguous?

## Pillar 3: Physical, Acoustic & Causal Grounding
- Is the task's `identifiability_level` (`L1_identifiable`, `L2_partial`, `L3_unidentifiable`) physically and information-theoretically defensible?
- For `L3_unidentifiable` tasks, is the true posterior genuinely uniform $U(\mathcal{Y})$ with **zero unintended visual/acoustic leakage** (no reflections, translucent paper, rim lifts, or audio cue bleed)?
- Does the task include (or link cleanly to) at least 2 meaningful counterfactual interventions (`video_only`, `desync_300ms`, `audio_swap`, `delimiters_masked`, `timbre_equalized`, or `fps_2`) to prove cross-modal or temporal dependence?

## Pillar 4: Anti-Shortcut & Prior-Resistance
- Does the prompt avoid leaking the target label or subtle structural hints?
- For linguistic/symbolic tasks (lip-reading, handwriting, keystrokes), is a `zero_prior` (PRNG uniform random) or `minimal_pair` counterpart included so models cannot coast on semantic/language priors?
- Are single-frame static shortcuts ruled out (especially for 4D motion / kinetic camouflage tasks)?

## Pillar 5: Frontier Difficulty ("Has Teeth" — PALE Standard)
- Have unhinted rollouts been run across at least **3 models** from the official Frontier Roster (e.g., `Gemini 4 Neon`, `Gemini 3.7 Flash`, `Gemini 2.5 Pro`, `GPT-6.3 Astra`, `Claude`) and saved to `rollouts/frontier_summary.json`?
- **Acceptance Bar (following PALE):**
  - *Flagship Track:* Frontier roster mean pass rate $\le 30\%$ (or triggers measurable unprompted L3 hallucination / $\ge 25\%$ FPS or Prior gap), while Oracle achieves $100\%$.
  - *Standard Track:* At least one flagship model fails (roster mean pass rate $\le 65\%$) and the task contributes clear diagnostic variance across axes.
  - *Regression / Calibration Track:* High-pass L1 tasks are accepted ONLY when paired directly with an L2/L3 counterpart to measure over-abstention vs. hallucination tradeoffs.

## Pillar 6: Provenance, Privacy, Ethics & Anti-Contamination
- Does `task.json` include the exact repository Canary String (`INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:...`)?
- Are all real human faces, hands, or voices backed by a valid signed `consent_id` (see `docs/CONSENT_TEMPLATE.md`) and strictly free of PII, real passwords, or sensitive documents?
- Are SHA-256 hashes verified for every media asset?
- Contributor attestation: No unverified AI-generated slop; author can explain the physical ground truth and failure modes documented in the PR.
