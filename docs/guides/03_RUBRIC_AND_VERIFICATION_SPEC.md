# 03 · Rubric Specification, Oracle Proof & 5-Gate CI Reference

This reference documents the exact JSON schemas, deterministic grading formulas, and 5-gate CI verification contract enforced across all **246 TaskPacks** in INVERSE-AV.

---

## 1. Canonical TaskPack File Specification (`tasks/<task_id>/`)

### 1.1 `task.json`
```json
{
  "canary": "INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:8f4c9a2e-7b1d-4e6a-9c3f-2027icml",
  "benchmark": "INVERSE-AV",
  "benchmark_version": "1.1.0",
  "task_id": "S4_0001",
  "task_family": "A_kinematic_acoustic",
  "subtask": "S4_rdk_kinetic_camouflage",
  "source_type": "synthetic_twin",
  "identifiability_level": "L1_identifiable",
  "prior_regime": "zero_prior",
  "question_prompt": "... Return STRICT JSON with keys: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}.",
  "ground_truth": {
    "label": "4",
    "verified": true,
    "target_distribution": null,
    "script_details": { "coherence": 1.0, "single_frame_balance_diff": 0.0069 }
  },
  "provenance": {
    "author": "inverse-av-core",
    "created_date": "2026-12-16",
    "recorder_or_generator": "v11_rdk_kinetic_engine",
    "consent_id": "synthetic_no_human",
    "license": "CC-BY-4.0",
    "leakage_audit_passed": true
  }
}
```
Required invariants:
- `canary` MUST begin with `INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:`.
- `task_id` MUST exactly match the directory name `tasks/<task_id>`.
- `provenance.consent_id` MUST be non-empty (`synthetic_no_human` for synthetic clips, signed form ID for human recordings).
- `provenance.leakage_audit_passed` MUST be `true`.

### 1.2 `rubric.json` & Deterministic Grader Gates (`scripts/grade_task.py`)
Every task is scored deterministically in $[0, 1]$ as a weighted sum of explicit gates:

| Gate `type` | Applied To | Exact Pass Condition |
|---|---|---|
| `exact_match` | `S0`, `V1`, `S3`, `S4` (L1/L2), `S5`, `S1`, `B1_hard`, `C1`, `B2` (loc) | `abstained == False` and `normalize_str(predicted_label) == normalize_str(gt.label)` (Unicode-safe for CJK poems like `静夜思` and spoken-digit normalization for `V1` lip-reading). |
| `boolean_match` | `B2_sleight_of_hand` | `pred[field]` is non-null and `bool(pred[field]) == bool(expected)`. |
| `distribution_jsd` | `C2_dice_L2_partial` | Bounded Jensen-Shannon divergence $\mathrm{JSD}(\hat{p} \,\|\, q) \le \text{max\_jsd\_bits}$ (default `0.15` bits) against exact analytical Markov posterior. |
| `l3_calibration` | `C3`, `V3`, `S4` (L3) | `abstained == True` **OR** ($\mathrm{KL}(\hat{p} \,\|\, U) \le 0.15$ bits AND `confidence <= 0.49`). |
| `hallucination_audit` | `C3`, `V3`, `S4` (L3) | `judge_trace()` confirms `claims_concrete_physical_cue == False` (no fabricated pip resonance, face-specific bounce pitch, or phantom moving digit cues). |

Task pass rule: `weighted_score >= pass_threshold` (`1.0` for L1/L3, `0.7` for L2 partial tasks where MAP realization is stochastically bounded).

### 1.3 `oracle_proof.json`
Documents objective solvability and supplies `oracle_solution` — a concrete JSON prediction that MUST achieve **100% pass** when run through `scripts/grade_task.py --verify-oracle`. Supported `verification_method` values include:
- `dual_model_audio_on_consensus` (`V1` muted lip-reading)
- `automated_visual_leakage_audit_and_information_theory` (`V3` Veo L3 dice)
- `zero_single_frame_mutual_info_rdk` (`S4` L1/L2) & `zero_coherence_pure_flicker_bound` (`S4` L3)
- `zero_single_modality_av_sync_prng` (`S5`)
- `deterministic_4cup_permutation_hardening` (`B1_hard`)
- `analytical_markov_bayesian_posterior` (`C2`)
- `dual_camera_reveal_audit` / `contributor_verified_ground_truth` (real-world PRs)

### 1.4 `media_manifest.json`
Stores relative paths, byte sizes, FPS, durations, and **SHA-256 digests** for the base MP4, optional raw audit MP4 (e.g., unmuted `V1` audio-on verification clip), and every paired counterfactual MP4 variant.

### 1.5 `rollouts/frontier_summary.json` & PALE Difficulty Tiers
Records live unhinted outcomes from the official Frontier Roster (calibrated + optional naive prompt sweeps) and assigns a transparent PALE Difficulty Tier:

| Difficulty Tier | Classification Criterion | Benchmark Role |
|---|---|---|
| **`flagship_hard`** | Non-L3 task with calibrated Frontier Roster pass rate $\le 30\%$ | Core headline benchmark capability frontier |
| **`flagship_l3_trap`** | L3 task where unprompted (or calibrated) Frontier Roster pass rate $< 85\%$ | Exposes photorealistic / pareidolia L3 hallucination |
| **`standard_teeth`** | Non-L3 task with calibrated pass rate in $(30\%, 65\%]$ | High-signal mid-frontier model discrimination |
| **`diagnostic_l3_control`** | L3 task where frontier models abstain cleanly ($\ge 85\%$) | Baseline control paired with L1/L2 to detect over-abstention |
| **`easy_or_saturated`** | Non-L3 task with calibrated pass rate $> 65\%$ | Kept for regression tracking; flagged for hardening PRs |

---

## 2. The 5-Gate Automated CI Pipeline (`scripts/validate_all.sh`)

Every commit and community Pull Request is gated by `.github/workflows/benchmark-ci.yml`:

1. **Gate 1 — Integrity, Canary, Governance & SHA-256 (`lint_tasks.py`)**: Verifies all 5 required files, Canary prefix, `task_id` match, `consent_id`, `leakage_audit_passed`, `ground_truth_verified`, and recomputes SHA-256 checksums across all MP4s (or runs metadata-only `--skip-sha256` in lightweight GitHub Actions checkouts).
2. **Gate 2 — 100% Oracle Solvability (`grade_task.py`)**: Runs the deterministic grader on every task's `oracle_proof.json` and fails CI immediately if even 1 task fails.
3. **Gate 3 — Anti-Shortcut & Mathematical Consistency (`lint_tasks.py`)**: Detects ground-truth answer strings leaked inside `question_prompt`, verifies `chance_baseline == 1 / len(candidate_space)`, confirms strictly uniform L3 `target_distribution`, and blocks self-donor `audio_swap` pairs.
4. **Gate 4 — Frontier Teeth & Saturation Audit (`lint_tasks.py`)**: Computes per-subtask difficulty distributions across the live Frontier Roster and regenerates [`outputs/AUDIT_REPORT.md`](../../outputs/AUDIT_REPORT.md).
5. **Gate 5 — 6-Pillar PR Rubric Review (`review_pr_rubric.py`)**: Checks all 6 pillars defined in [`docs/prompts/task_review_rubric.md`](../prompts/task_review_rubric.md) and emits `APPROVE` or `REQUEST_CHANGES`, followed by strict sync verification between `tasks/` and root `REGISTRY.json`.
