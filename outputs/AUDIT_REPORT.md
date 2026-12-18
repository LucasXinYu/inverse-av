# INVERSE-AV Open Benchmark Quality & Verification Audit Report

Automated 4-gate verification modeled after **PALE** (`Personal-Agents-Last-Exam`) and **Terminal-Bench / Harbor**.

## 1. Automated CI Verification Gates

| Gate | Description | Result |
|---|---|---|
| **Gate 1 · Integrity & Governance** | Required bundle files, Canary string, consent/leakage flags, SHA-256 verification (`588` MP4s hashed) | **354/354 PASS** |
| **Gate 2 · Oracle Solvability** | Deterministic `grade_task.py` passes `oracle_proof.json` on 100% of tasks | **354/354 PASS** |
| **Gate 3 · Anti-Shortcut & Math** | Zero prompt leakage, exact chance baselines, uniform L3 posteriors, valid counterfactual donors | **354/354 PASS** |
| **Gate 4 · Frontier Teeth Audit** | Live 11-model 3-vendor Vertex AI roster rollout stratification (`flagship_hard`, `standard_teeth`, `flagship_l3_trap`, `saturated`) | **354/354 AUDITED** |

- **Hard CI Errors:** `0`
- **Flagship Hard / L3-Trap Tasks (PALE High-Teeth Tier):** `220/354` (`62.1%`)
- **Easy / Saturated Tasks (>65% frontier pass, flagged for hardening/regression):** `3/354` (`0.8%`)

## 2. Per-Subtask Frontier Difficulty Distribution

| Subtask | N | Mean Frontier Pass (Cal) | Flagship Hard / L3 Trap | Standard Teeth | Diagnostic L3 Control | Easy / Saturated |
|---|---:|---:|---:|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 36 | 0.343 | **34** | 1 | 1 | 0 |
| `B1_hard_4cup_perm` | 12 | 0.319 | **6** | 6 | 0 | 0 |
| `B2_sleight_of_hand` | 24 | 0.218 | **15** | 9 | 0 | 0 |
| `B3_card_monte_sleight` | 36 | 0.460 | **19** | 5 | 12 | 0 |
| `C1_dice_L1_identifiable` | 24 | 0.363 | **9** | 15 | 0 | 0 |
| `C2_dice_L2_partial` | 24 | 0.044 | **22** | 2 | 0 | 0 |
| `C3_dice_L3_chaotic` | 24 | 1.000 | **0** | 0 | 24 | 0 |
| `S0_synth_pen_occluded` | 24 | 0.134 | **20** | 4 | 0 | 0 |
| `S1_synth_cup_perm` | 24 | 0.407 | **2** | 22 | 0 | 0 |
| `S3_synth_keystroke_acoustic` | 24 | 0.181 | **17** | 4 | 0 | 3 |
| `S4_rdk_kinetic_camouflage` | 24 | 0.211 | **24** | 0 | 0 | 0 |
| `S5_av_sync_micro_latency` | 24 | 0.127 | **24** | 0 | 0 | 0 |
| `V1_veo_lip_silent` | 18 | 0.012 | **18** | 0 | 0 | 0 |
| `V2_veo_card_L3_chaotic` | 12 | 0.986 | **0** | 0 | 12 | 0 |
| `V3_veo_dice_L3_chaotic` | 24 | 1.000 | **10** | 0 | 14 | 0 |

## 3. Hard Errors

✅ **0 hard errors across all 354 task packages and 588 MP4 checksums.**

## 4. Hardening Recommendations (PALE Saturation Review)

- **Keep as Core Flagship (`flagship_hard` & `flagship_l3_trap`):** `V1_veo_lip_silent`, `S0_synth_pen_occluded` (`zero_prior`), `S3_synth_keystroke_acoustic`, `B2_sleight_of_hand`, `C2_dice_L2_partial`, and `V3_veo_dice_L3_chaotic` (12/13 photorealistic Veo cups trigger non-abstention in `Gemini 3.7 Flash [1fps]`!).
- **Hardening Candidates (`easy_or_saturated`):** Simple 3-swap `S1_synth_cup_perm` items where frontier pass exceeds 65% should remain in the regression/calibration tier while new community PRs push to 7–12 swaps, 4–5 cups, or real-camera recordings.
