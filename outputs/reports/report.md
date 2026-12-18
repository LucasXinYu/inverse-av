# INVERSE-AV Evaluation Report

## Model: `Ceiling: Bayes-Optimal Oracle (agentic_tool_inspection)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 1.000 | [1.000, 1.000] | 0.250 | 0.0000 | 0.333 |
| `B1_hard_4cup_perm` | 12/12 | 1.000 | [1.000, 1.000] | 0.250 | 0.0000 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 1.000 | [1.000, 1.000] | 0.333 | 0.0000 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 1.000 | [1.000, 1.000] | 0.250 | 0.0000 | 0.333 |
| `C1_dice_L1_identifiable` | 24/24 | 1.000 | [1.000, 1.000] | 0.167 | 0.0000 | 0.000 |
| `C2_dice_L2_partial` | 24/24 | 0.083 | [0.000, 0.208] | 0.167 | 0.9270 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 1.000 | [1.000, 1.000] | 0.200 | 0.0000 | 0.000 |
| `S1_synth_cup_perm` | 24/24 | 1.000 | [1.000, 1.000] | 0.333 | 0.0000 | 0.000 |
| `S3_synth_keystroke_acoustic` | 24/24 | 1.000 | [1.000, 1.000] | 0.250 | 0.0000 | 0.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 1.000 | [1.000, 1.000] | 0.100 | 0.0000 | 0.250 |
| `S5_av_sync_micro_latency` | 24/24 | 1.000 | [1.000, 1.000] | 0.333 | 0.0000 | 0.000 |
| `V1_veo_lip_silent` | 18/18 | 1.000 | [1.000, 1.000] | 0.000 | 0.0000 | 0.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **1.000** [1.0, 1.0]
- `minimal_pair` (n=14): Acc = **1.000** [1.0, 1.0]
- `uniform_physical` (n=48): Acc = **1.000** [1.0, 1.0]
- `zero_prior` (n=50): Acc = **1.000** [1.0, 1.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.722 | 0.722 | 0.000 | 0.000 | — |
| `audio_swap` | 36 | 0.722 | 0.722 | 0.000 | 0.000 | 0.000 |
| `delimiters_masked` | 6 | 1.000 | 1.000 | 0.000 | 0.000 | — |
| `desync_300ms` | 36 | 0.722 | 0.722 | 0.000 | 0.000 | — |
| `fps_2` | 48 | 0.792 | 0.792 | 0.000 | 0.000 | — |
| `pitch_flattened` | 6 | 1.000 | 1.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 1.000 | 1.000 | 0.000 | 0.000 | — |
| `timbre_equalized` | 12 | 1.000 | 1.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.792 | 0.792 | 0.000 | 0.000 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 | — | — | — |
| `L2_partial` | 108 | 0.796 | 0.000 | 0.026 | 0.020 | 0.000 | 0.000 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **1.000**, Recall = **1.000**, F1 = **1.000**

## Model: `Claude Haiku 4.5 [8-frame Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.333 | [0.083, 0.583] | 0.250 | 0.3512 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.167 | [0.042, 0.333] | 0.333 | 0.9801 | 0.167 |
| `B3_card_monte_sleight` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 0.639 |
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.000 | [0.000, 0.000] | 0.200 | 1.0000 | 1.000 |
| `S1_synth_cup_perm` | 24/24 | 0.167 | [0.042, 0.333] | 0.333 | 0.9801 | 0.208 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.778 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.000** [0.0, 0.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.028 | 0.000 | 0.028 | 0.222 | — |
| `audio_swap` | 36 | 0.028 | 0.028 | 0.000 | 0.000 | 0.375 |
| `desync_300ms` | 36 | 0.028 | 0.028 | 0.000 | 0.000 | — |
| `fps_2` | 48 | 0.062 | 0.062 | 0.000 | 0.208 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.021 | 0.021 | 0.000 | 0.000 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.058 | 0.654 | 0.624 | 0.526 | 0.655 | — | — | — |
| `L2_partial` | 84 | 0.036 | 0.833 | 0.527 | 0.431 | 0.045 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | -0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.417**, Recall = **0.208**, F1 = **0.278**

## Model: `Claude Opus 4.6 [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.292 | [0.125, 0.458] | 0.250 | 0.3926 | 0.028 |
| `B1_hard_4cup_perm` | 12/12 | 0.250 | [0.083, 0.500] | 0.250 | 0.6093 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.333 | [0.167, 0.542] | 0.333 | 0.5762 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 0.250 | [0.083, 0.417] | 0.250 | 0.5778 | 0.361 |
| `C1_dice_L1_identifiable` | 24/24 | 1.000 | [1.000, 1.000] | 0.167 | 0.0000 | 0.000 |
| `C2_dice_L2_partial` | 24/24 | 0.167 | [0.042, 0.333] | 0.167 | 0.5845 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.167 | [0.042, 0.333] | 0.200 | 0.7363 | 0.375 |
| `S1_synth_cup_perm` | 24/24 | 0.167 | [0.042, 0.333] | 0.333 | 0.9801 | 0.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 0.458 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.056 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 0.750 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.500** [0.125, 0.875]
- `uniform_physical` (n=48): Acc = **0.146** [0.0625, 0.25]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.250 | 0.000 | 0.250 | 0.611 | — |
| `audio_swap` | 36 | 0.250 | 0.306 | -0.056 | 0.139 | 0.129 |
| `desync_300ms` | 36 | 0.361 | 0.333 | 0.028 | 0.111 | — |
| `fps_2` | 48 | 0.292 | 0.271 | 0.021 | 0.250 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.333 | — |
| `video_only` | 48 | 0.271 | 0.271 | 0.000 | 0.042 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.308 | 0.199 | 0.173 | 0.235 | 0.114 | — | — | — |
| `L2_partial` | 84 | 0.143 | 0.143 | 0.335 | 0.278 | 0.324 | 1.303 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 0.811 | — | — | 0.006 | 0.025 | 0.000 | 0.011 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.556**, Recall = **0.625**, F1 = **0.588**

## Model: `Claude Opus 4.8 [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.167 | [0.000, 0.417] | 0.250 | 0.8416 | 0.417 |
| `B2_sleight_of_hand` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `B3_card_monte_sleight` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `C1_dice_L1_identifiable` | 24/24 | 0.292 | [0.125, 0.458] | 0.167 | 0.0912 | 0.708 |
| `C2_dice_L2_partial` | 24/24 | 0.042 | [0.000, 0.125] | 0.167 | 0.9874 | 0.917 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.000 | [0.000, 0.000] | 0.200 | 1.0000 | 1.000 |
| `S1_synth_cup_perm` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 1.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.000** [0.0, 0.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.083 | 0.000 | 0.083 | 0.083 | — |
| `audio_swap` | 36 | 0.083 | 0.083 | 0.000 | 0.028 | 0.000 |
| `desync_300ms` | 36 | 0.083 | 0.083 | 0.000 | 0.000 | — |
| `fps_2` | 48 | 0.083 | 0.083 | 0.000 | 0.146 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.062 | 0.062 | 0.000 | 0.000 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.058 | 0.910 | 0.070 | 0.111 | 0.482 | — | — | — |
| `L2_partial` | 84 | 0.012 | 0.976 | 0.335 | 0.347 | 0.067 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.000**, Recall = **0.000**, F1 = **0.000**

## Model: `Claude Opus 5 [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.500 | [0.250, 0.750] | 0.250 | 0.0544 | 0.167 |
| `B2_sleight_of_hand` | 24/24 | 0.208 | [0.083, 0.375] | 0.333 | 0.9406 | 0.375 |
| `B3_card_monte_sleight` | 24/36 | 0.375 | [0.167, 0.583] | 0.250 | 0.1213 | 0.333 |
| `C1_dice_L1_identifiable` | 24/24 | 0.792 | [0.625, 0.958] | 0.167 | 0.0000 | 0.208 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.000 | [0.000, 0.000] | 0.200 | 1.0000 | 1.000 |
| `S1_synth_cup_perm` | 24/24 | 0.750 | [0.583, 0.917] | 0.333 | 0.0000 | 0.125 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 1.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.000** [0.0, 0.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.278 | 0.000 | 0.278 | 0.278 | — |
| `audio_swap` | 36 | 0.278 | 0.222 | 0.056 | 0.111 | 0.200 |
| `desync_300ms` | 36 | 0.389 | 0.278 | 0.111 | 0.250 | — |
| `fps_2` | 48 | 0.354 | 0.208 | 0.146 | 0.333 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.292 | 0.229 | 0.062 | 0.167 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.359 | 0.474 | 0.265 | 0.253 | 0.349 | — | — | — |
| `L2_partial` | 84 | 0.012 | 0.917 | 0.257 | 0.186 | 0.044 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **1.000**, Recall = **0.500**, F1 = **0.667**

## Model: `Claude Opus 5.5 [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.500 | [0.250, 0.750] | 0.250 | 0.0544 | 0.417 |
| `B2_sleight_of_hand` | 24/24 | 0.208 | [0.083, 0.375] | 0.333 | 0.9406 | 0.542 |
| `B3_card_monte_sleight` | 24/36 | 0.250 | [0.083, 0.417] | 0.250 | 0.5778 | 0.472 |
| `C1_dice_L1_identifiable` | 24/24 | 0.583 | [0.375, 0.750] | 0.167 | 0.0000 | 0.417 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.250 | [0.083, 0.417] | 0.200 | 0.3443 | 0.667 |
| `S1_synth_cup_perm` | 24/24 | 0.792 | [0.583, 0.958] | 0.333 | 0.0000 | 0.167 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 1.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.750** [0.5, 1.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.222 | 0.000 | 0.222 | 0.250 | — |
| `audio_swap` | 36 | 0.222 | 0.278 | -0.056 | 0.111 | 0.091 |
| `desync_300ms` | 36 | 0.306 | 0.333 | -0.028 | 0.222 | — |
| `fps_2` | 48 | 0.292 | 0.354 | -0.062 | 0.250 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.229 | 0.292 | -0.062 | 0.146 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.321 | 0.583 | 0.224 | 0.197 | 0.389 | — | — | — |
| `L2_partial` | 84 | 0.071 | 0.833 | 0.166 | 0.217 | 0.044 | 0.003 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.889**, Recall = **0.333**, F1 = **0.485**

## Model: `Claude Sonnet 4.6 [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.083 | [0.000, 0.250] | 0.250 | 0.9683 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.375 | [0.167, 0.583] | 0.333 | 0.4055 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 0.083 | [0.000, 0.208] | 0.250 | 0.9910 | 0.389 |
| `C1_dice_L1_identifiable` | 24/24 | 0.833 | [0.708, 0.958] | 0.167 | 0.0000 | 0.167 |
| `C2_dice_L2_partial` | 24/24 | 0.083 | [0.000, 0.208] | 0.167 | 0.9270 | 0.292 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.167 | [0.042, 0.333] | 0.200 | 0.7363 | 0.458 |
| `S1_synth_cup_perm` | 24/24 | 0.458 | [0.292, 0.667] | 0.333 | 0.1401 | 0.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.500** [0.125, 0.875]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.194 | 0.000 | 0.194 | 0.556 | — |
| `audio_swap` | 36 | 0.194 | 0.194 | 0.000 | 0.361 | 0.316 |
| `desync_300ms` | 36 | 0.194 | 0.222 | -0.028 | 0.250 | — |
| `fps_2` | 48 | 0.146 | 0.208 | -0.062 | 0.438 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.146 | 0.208 | -0.062 | 0.146 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.250 | 0.423 | 0.105 | 0.202 | 0.322 | — | — | — |
| `L2_partial` | 84 | 0.119 | 0.286 | 0.204 | 0.183 | 0.142 | 0.557 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.629**, Recall = **0.917**, F1 = **0.746**

## Model: `Claude Sonnet 5 [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.250 | [0.000, 0.500] | 0.250 | 0.6093 | 0.167 |
| `B2_sleight_of_hand` | 24/24 | 0.125 | [0.000, 0.292] | 0.333 | 0.9951 | 0.667 |
| `B3_card_monte_sleight` | 24/36 | 0.208 | [0.042, 0.375] | 0.250 | 0.7534 | 0.722 |
| `C1_dice_L1_identifiable` | 24/24 | 0.500 | [0.292, 0.667] | 0.167 | 0.0002 | 0.500 |
| `C2_dice_L2_partial` | 24/24 | 0.125 | [0.000, 0.250] | 0.167 | 0.7882 | 0.458 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.000 | [0.000, 0.000] | 0.200 | 1.0000 | 1.000 |
| `S1_synth_cup_perm` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 0.833 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 1.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.000** [0.0, 0.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.139 | 0.000 | 0.139 | 0.222 | — |
| `audio_swap` | 36 | 0.139 | 0.139 | 0.000 | 0.083 | 0.000 |
| `desync_300ms` | 36 | 0.222 | 0.250 | -0.028 | 0.083 | — |
| `fps_2` | 48 | 0.188 | 0.083 | 0.104 | 0.292 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.167 | 0.146 | 0.021 | 0.188 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.128 | 0.744 | 0.231 | 0.299 | 0.389 | — | — | — |
| `L2_partial` | 84 | 0.071 | 0.798 | 0.267 | 0.309 | 0.163 | 0.525 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **1.000**, Recall = **0.083**, F1 = **0.154**

## Model: `Claude Sonnet 5.5 [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.667 | [0.417, 0.917] | 0.250 | 0.0028 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.292 | [0.125, 0.458] | 0.333 | 0.7368 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 0.292 | [0.125, 0.458] | 0.250 | 0.3926 | 0.361 |
| `C1_dice_L1_identifiable` | 24/24 | 0.667 | [0.458, 0.875] | 0.167 | 0.0000 | 0.333 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.042 | [0.000, 0.125] | 0.200 | 0.9953 | 0.917 |
| `S1_synth_cup_perm` | 24/24 | 0.917 | [0.792, 1.000] | 0.333 | 0.0000 | 0.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.889 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.125** [0.0, 0.375]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.250 | 0.000 | 0.250 | 0.361 | — |
| `audio_swap` | 36 | 0.250 | 0.222 | 0.028 | 0.056 | 0.167 |
| `desync_300ms` | 36 | 0.333 | 0.278 | 0.056 | 0.278 | — |
| `fps_2` | 48 | 0.354 | 0.312 | 0.042 | 0.271 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.250 | 0.229 | 0.021 | 0.104 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.378 | 0.442 | 0.194 | 0.197 | 0.340 | — | — | — |
| `L2_partial` | 84 | 0.024 | 0.809 | 0.297 | 0.211 | 0.045 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **1.000**, Recall = **0.292**, F1 = **0.452**

## Model: `DeepSeek V4.1 Flash [Open, 8f] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.250 | [0.083, 0.500] | 0.250 | 0.6093 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.042 | [0.000, 0.125] | 0.333 | 0.9999 | 0.917 |
| `B3_card_monte_sleight` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `C1_dice_L1_identifiable` | 24/24 | 0.292 | [0.125, 0.458] | 0.167 | 0.0912 | 0.708 |
| `C2_dice_L2_partial` | 24/24 | 0.083 | [0.000, 0.208] | 0.167 | 0.9270 | 0.750 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.000 | [0.000, 0.000] | 0.200 | 1.0000 | 1.000 |
| `S1_synth_cup_perm` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 1.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.000** [0.0, 0.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.083 | 0.000 | 0.083 | 0.139 | — |
| `audio_swap` | 36 | 0.083 | 0.056 | 0.028 | 0.056 | 0.000 |
| `desync_300ms` | 36 | 0.083 | 0.083 | 0.000 | 0.028 | — |
| `fps_2` | 48 | 0.083 | 0.062 | 0.021 | 0.062 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.062 | 0.062 | 0.000 | 0.042 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.064 | 0.872 | 0.425 | 0.423 | 0.473 | — | — | — |
| `L2_partial` | 84 | 0.036 | 0.917 | 0.550 | 0.495 | 0.137 | 0.417 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.000**, Recall = **0.000**, F1 = **0.000**

## Model: `Gemini 2.5 Pro [4fps] (native_fixed_budget)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.417 | [0.250, 0.625] | 0.250 | 0.0547 | 0.306 |
| `B1_hard_4cup_perm` | 12/12 | 0.167 | [0.000, 0.417] | 0.250 | 0.8416 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.208 | [0.042, 0.375] | 0.333 | 0.9406 | 0.125 |
| `B3_card_monte_sleight` | 24/36 | 0.292 | [0.125, 0.458] | 0.250 | 0.3926 | 0.333 |
| `C1_dice_L1_identifiable` | 24/24 | 0.042 | [0.000, 0.125] | 0.167 | 0.9874 | 0.958 |
| `C2_dice_L2_partial` | 24/24 | 0.042 | [0.000, 0.125] | 0.167 | 0.9874 | 0.958 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.167 | [0.042, 0.333] | 0.200 | 0.7363 | 0.000 |
| `S1_synth_cup_perm` | 24/24 | 0.333 | [0.125, 0.542] | 0.333 | 0.5762 | 0.042 |
| `S3_synth_keystroke_acoustic` | 24/24 | 0.292 | [0.125, 0.500] | 0.250 | 0.3926 | 0.250 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 0.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.375 | [0.208, 0.583] | 0.333 | 0.4055 | 0.042 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.056 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **0.250** [0.05, 0.45]
- `minimal_pair` (n=14): Acc = **0.429** [0.2143, 0.6429]
- `uniform_physical` (n=48): Acc = **0.396** [0.2708, 0.5417]
- `zero_prior` (n=50): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.250**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.167 | 0.000 | 0.167 | 0.500 | — |
| `audio_swap` | 36 | 0.222 | 0.167 | 0.056 | 0.528 | 0.273 |
| `delimiters_masked` | 6 | 0.333 | 0.167 | 0.167 | 1.000 | — |
| `desync_300ms` | 36 | 0.111 | 0.056 | 0.056 | 0.389 | — |
| `fps_2` | 48 | 0.104 | 0.250 | -0.146 | 0.479 | — |
| `pitch_flattened` | 6 | 0.667 | 0.167 | 0.500 | 0.667 | — |
| `static_single_frame` | 6 | 0.000 | 0.333 | -0.333 | 1.000 | — |
| `timbre_equalized` | 12 | 0.500 | 0.250 | 0.250 | 0.500 | — |
| `video_only` | 48 | 0.208 | 0.083 | 0.125 | 0.521 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.256 | 0.179 | 0.648 | 0.630 | 0.629 | — | — | — |
| `L2_partial` | 108 | 0.130 | 0.278 | 0.707 | 0.647 | 0.062 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 0.922 | — | — | 0.046 | 0.212 | 0.078 | 0.078 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.833**, Recall = **0.625**, F1 = **0.714**

## Model: `Gemini 3.5 Flash-Lite [1fps] (native_fixed_budget)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.250 | [0.083, 0.417] | 0.250 | 0.5778 | 0.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.333 | [0.083, 0.583] | 0.250 | 0.3512 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.042 | [0.000, 0.125] | 0.333 | 0.9999 | 0.083 |
| `B3_card_monte_sleight` | 24/36 | 0.292 | [0.125, 0.458] | 0.250 | 0.3926 | 0.361 |
| `C1_dice_L1_identifiable` | 24/24 | 0.333 | [0.167, 0.542] | 0.167 | 0.0354 | 0.625 |
| `C2_dice_L2_partial` | 24/24 | 0.083 | [0.000, 0.208] | 0.167 | 0.9270 | 0.583 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.208 | [0.083, 0.375] | 0.200 | 0.5403 | 0.500 |
| `S1_synth_cup_perm` | 24/24 | 0.417 | [0.208, 0.625] | 0.333 | 0.2538 | 0.000 |
| `S3_synth_keystroke_acoustic` | 24/24 | 0.167 | [0.042, 0.333] | 0.250 | 0.8850 | 0.375 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.333 | [0.167, 0.542] | 0.333 | 0.5762 | 0.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.722 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **0.100** [0.0, 0.25]
- `minimal_pair` (n=14): Acc = **0.500** [0.2143, 0.7857]
- `uniform_physical` (n=48): Acc = **0.292** [0.1667, 0.4375]
- `zero_prior` (n=50): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.100**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.278 | 0.056 | 0.222 | 0.500 | — |
| `audio_swap` | 36 | 0.250 | 0.306 | -0.056 | 0.278 | 0.000 |
| `delimiters_masked` | 6 | 0.167 | 0.000 | 0.167 | 0.667 | — |
| `desync_300ms` | 36 | 0.194 | 0.167 | 0.028 | 0.250 | — |
| `fps_2` | 48 | 0.167 | 0.188 | -0.021 | 0.188 | — |
| `pitch_flattened` | 6 | 0.500 | 0.500 | 0.000 | 0.500 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `timbre_equalized` | 12 | 0.250 | 0.250 | 0.000 | 0.417 | — |
| `video_only` | 48 | 0.292 | 0.104 | 0.188 | 0.458 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.276 | 0.218 | 0.572 | 0.551 | 0.441 | — | — | — |
| `L2_partial` | 108 | 0.111 | 0.509 | 0.632 | 0.587 | 0.274 | 0.770 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 0.811 | — | — | 0.049 | 0.196 | 0.189 | 0.189 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.500**, Recall = **0.083**, F1 = **0.143**

## Model: `Gemini 3.7 Flash [1fps] (native_fixed_budget)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.333 | [0.167, 0.542] | 0.250 | 0.2338 | 0.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.250 | [0.000, 0.500] | 0.250 | 0.6093 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.333 | [0.167, 0.542] | 0.333 | 0.5762 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 0.375 | [0.167, 0.583] | 0.250 | 0.1213 | 0.333 |
| `C1_dice_L1_identifiable` | 24/24 | 0.458 | [0.292, 0.667] | 0.167 | 0.0008 | 0.542 |
| `C2_dice_L2_partial` | 24/24 | 0.125 | [0.000, 0.292] | 0.167 | 0.7882 | 0.500 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.167 | [0.042, 0.333] | 0.200 | 0.7363 | 0.000 |
| `S1_synth_cup_perm` | 24/24 | 0.417 | [0.250, 0.625] | 0.333 | 0.2538 | 0.000 |
| `S3_synth_keystroke_acoustic` | 24/24 | 0.125 | [0.000, 0.250] | 0.250 | 0.9602 | 0.500 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.167 | [0.000, 0.333] | 0.100 | 0.2662 | 0.208 |
| `S5_av_sync_micro_latency` | 24/24 | 0.458 | [0.250, 0.667] | 0.333 | 0.1401 | 0.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.167 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **0.050** [0.0, 0.15]
- `minimal_pair` (n=14): Acc = **0.429** [0.2143, 0.7143]
- `uniform_physical` (n=48): Acc = **0.396** [0.2708, 0.5417]
- `zero_prior` (n=50): Acc = **0.060** [0.0, 0.14]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **-0.010**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.306 | 0.083 | 0.222 | 0.667 | — |
| `audio_swap` | 36 | 0.306 | 0.194 | 0.111 | 0.722 | 0.192 |
| `delimiters_masked` | 6 | 0.167 | 0.167 | 0.000 | 0.667 | — |
| `desync_300ms` | 36 | 0.278 | 0.278 | 0.000 | 0.528 | — |
| `fps_2` | 48 | 0.250 | 0.250 | 0.000 | 0.646 | — |
| `pitch_flattened` | 6 | 0.667 | 0.000 | 0.667 | 1.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.667 | — |
| `timbre_equalized` | 12 | 0.250 | 0.250 | 0.000 | 0.667 | — |
| `video_only` | 48 | 0.375 | 0.375 | 0.000 | 0.479 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.365 | 0.109 | 0.507 | 0.495 | 0.367 | — | — | — |
| `L2_partial` | 108 | 0.148 | 0.259 | 0.585 | 0.503 | 0.267 | 0.649 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 0.800 | — | — | 0.072 | 0.312 | 0.200 | 0.200 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **1.000**, Recall = **0.042**, F1 = **0.080**

## Model: `Gemini 3.7 Flash [6fps] (agentic_tool_inspection)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.208 | [0.083, 0.375] | 0.250 | 0.7534 | 0.417 |
| `B1_hard_4cup_perm` | 12/12 | 0.750 | [0.500, 1.000] | 0.250 | 0.0004 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.542 | [0.333, 0.750] | 0.333 | 0.0284 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 0.208 | [0.042, 0.375] | 0.250 | 0.7534 | 0.333 |
| `C1_dice_L1_identifiable` | 24/24 | 0.750 | [0.583, 0.917] | 0.167 | 0.0000 | 0.250 |
| `C2_dice_L2_partial` | 24/24 | 0.042 | [0.000, 0.125] | 0.167 | 0.9874 | 0.750 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.208 | [0.042, 0.375] | 0.200 | 0.5403 | 0.000 |
| `S1_synth_cup_perm` | 24/24 | 0.875 | [0.708, 1.000] | 0.333 | 0.0000 | 0.000 |
| `S3_synth_keystroke_acoustic` | 24/24 | 0.208 | [0.042, 0.375] | 0.250 | 0.7534 | 0.417 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.056 | [0.000, 0.167] | 0.100 | 0.8499 | 0.167 |
| `S5_av_sync_micro_latency` | 24/24 | 0.375 | [0.167, 0.542] | 0.333 | 0.4055 | 0.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **0.150** [0.0, 0.3]
- `minimal_pair` (n=14): Acc = **0.500** [0.2143, 0.7857]
- `uniform_physical` (n=48): Acc = **0.292** [0.1667, 0.4375]
- `zero_prior` (n=50): Acc = **0.020** [0.0, 0.06]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.130**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.361 | 0.000 | 0.361 | 0.694 | — |
| `audio_swap` | 36 | 0.389 | 0.278 | 0.111 | 0.556 | 0.208 |
| `delimiters_masked` | 6 | 0.500 | 0.000 | 0.500 | 1.000 | — |
| `desync_300ms` | 36 | 0.361 | 0.333 | 0.028 | 0.417 | — |
| `fps_2` | 48 | 0.375 | 0.312 | 0.062 | 0.562 | — |
| `pitch_flattened` | 6 | 0.500 | 0.333 | 0.167 | 0.333 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.667 | — |
| `timbre_equalized` | 12 | 0.417 | 0.167 | 0.250 | 0.417 | — |
| `video_only` | 48 | 0.375 | 0.312 | 0.062 | 0.438 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.494 | 0.109 | 0.370 | 0.366 | 0.179 | — | — | — |
| `L2_partial` | 108 | 0.139 | 0.269 | 0.634 | 0.565 | 0.154 | 0.327 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 0.878 | — | — | 0.049 | 0.220 | 0.122 | 0.122 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **1.000**, Recall = **0.375**, F1 = **0.545**

## Model: `Gemini 4 Neon [1fps] (native_fixed_budget)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.250 | [0.083, 0.417] | 0.250 | 0.5778 | 0.306 |
| `B1_hard_4cup_perm` | 12/12 | 0.167 | [0.000, 0.417] | 0.250 | 0.8416 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.417 | [0.250, 0.625] | 0.333 | 0.2538 | 0.167 |
| `B3_card_monte_sleight` | 24/36 | 0.167 | [0.042, 0.333] | 0.250 | 0.8850 | 0.333 |
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.375 | [0.167, 0.542] | 0.200 | 0.0362 | 0.000 |
| `S1_synth_cup_perm` | 24/24 | 0.958 | [0.875, 1.000] | 0.333 | 0.0000 | 0.000 |
| `S3_synth_keystroke_acoustic` | 24/24 | 0.083 | [0.000, 0.208] | 0.250 | 0.9910 | 0.542 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 0.917 |
| `S5_av_sync_micro_latency` | 24/24 | 0.333 | [0.167, 0.542] | 0.333 | 0.5762 | 0.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.611 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **0.250** [0.1, 0.45]
- `minimal_pair` (n=14): Acc = **0.429** [0.1429, 0.7143]
- `uniform_physical` (n=48): Acc = **0.292** [0.1667, 0.4167]
- `zero_prior` (n=50): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.250**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.333 | 0.000 | 0.333 | 0.583 | — |
| `audio_swap` | 36 | 0.306 | 0.278 | 0.028 | 0.278 | 0.143 |
| `delimiters_masked` | 6 | 0.167 | 0.333 | -0.167 | 0.667 | — |
| `desync_300ms` | 36 | 0.250 | 0.278 | -0.028 | 0.222 | — |
| `fps_2` | 48 | 0.229 | 0.354 | -0.125 | 0.479 | — |
| `pitch_flattened` | 6 | 0.333 | 0.333 | 0.000 | 0.833 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.167 | — |
| `timbre_equalized` | 12 | 0.167 | 0.417 | -0.250 | 0.417 | — |
| `video_only` | 48 | 0.292 | 0.229 | 0.062 | 0.417 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.327 | 0.237 | 0.333 | 0.337 | 0.655 | — | — | — |
| `L2_partial` | 108 | 0.120 | 0.509 | 0.318 | 0.261 | 0.045 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 0.989 | — | — | 0.004 | 0.016 | 0.011 | 0.011 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.833**, Recall = **0.625**, F1 = **0.714**

## Model: `Gemini 4 Neon [6fps] (agentic_tool_inspection)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.250 | [0.083, 0.417] | 0.250 | 0.5778 | 0.333 |
| `B1_hard_4cup_perm` | 12/12 | 1.000 | [1.000, 1.000] | 0.250 | 0.0000 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.583 | [0.375, 0.750] | 0.333 | 0.0103 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 0.792 | [0.625, 0.958] | 0.250 | 0.0000 | 0.333 |
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.667 | [0.458, 0.833] | 0.200 | 0.0000 | 0.000 |
| `S1_synth_cup_perm` | 24/24 | 0.917 | [0.792, 1.000] | 0.333 | 0.0000 | 0.000 |
| `S3_synth_keystroke_acoustic` | 24/24 | 0.208 | [0.042, 0.375] | 0.250 | 0.7534 | 0.458 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 0.542 |
| `S5_av_sync_micro_latency` | 24/24 | 0.417 | [0.208, 0.625] | 0.333 | 0.2538 | 0.000 |
| `V1_veo_lip_silent` | 18/18 | 0.222 | [0.056, 0.389] | 0.000 | 0.0000 | 0.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **0.450** [0.25, 0.65]
- `minimal_pair` (n=14): Acc = **0.643** [0.3571, 0.8571]
- `uniform_physical` (n=48): Acc = **0.333** [0.1875, 0.4792]
- `zero_prior` (n=50): Acc = **0.140** [0.06, 0.24]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.310**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.361 | 0.000 | 0.361 | 0.583 | — |
| `audio_swap` | 36 | 0.333 | 0.278 | 0.056 | 0.139 | 0.095 |
| `delimiters_masked` | 6 | 0.500 | 0.500 | 0.000 | 0.333 | — |
| `desync_300ms` | 36 | 0.444 | 0.500 | -0.056 | 0.139 | — |
| `fps_2` | 48 | 0.458 | 0.292 | 0.167 | 0.333 | — |
| `pitch_flattened` | 6 | 0.333 | 0.167 | 0.167 | 0.500 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.833 | — |
| `timbre_equalized` | 12 | 0.417 | 0.583 | -0.167 | 0.417 | — |
| `video_only` | 48 | 0.438 | 0.417 | 0.021 | 0.250 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.519 | 0.179 | 0.251 | 0.259 | 0.655 | — | — | — |
| `L2_partial` | 108 | 0.250 | 0.352 | 0.281 | 0.263 | 0.045 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.941**, Recall = **0.667**, F1 = **0.780**

## Model: `Gemma 4 26B-A4B [Open, 4f] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.083 | [0.000, 0.250] | 0.250 | 0.9683 | 0.333 |
| `B2_sleight_of_hand` | 24/24 | 0.042 | [0.000, 0.125] | 0.333 | 0.9999 | 0.333 |
| `B3_card_monte_sleight` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.000 | [0.000, 0.000] | 0.200 | 1.0000 | 1.000 |
| `S1_synth_cup_perm` | 24/24 | 0.167 | [0.042, 0.333] | 0.333 | 0.9801 | 0.292 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 1.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.000** [0.0, 0.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.028 | 0.000 | 0.028 | 0.194 | — |
| `audio_swap` | 36 | 0.028 | 0.000 | 0.028 | 0.111 | 0.143 |
| `desync_300ms` | 36 | 0.028 | 0.028 | 0.000 | 0.083 | — |
| `fps_2` | 48 | 0.042 | 0.042 | 0.000 | 0.167 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.021 | 0.021 | 0.000 | 0.062 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.032 | 0.788 | 0.788 | 0.763 | 0.655 | — | — | — |
| `L2_partial` | 84 | 0.012 | 0.905 | 0.800 | 0.790 | 0.045 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **1.000**, Recall = **0.042**, F1 = **0.080**

## Model: `Grok 4.20 Reasoning [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 0.917 |
| `B2_sleight_of_hand` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `B3_card_monte_sleight` | 24/36 | 0.042 | [0.000, 0.125] | 0.250 | 0.9990 | 0.889 |
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.000 | [0.000, 0.000] | 0.200 | 1.0000 | 1.000 |
| `S1_synth_cup_perm` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 1.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.000** [0.0, 0.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `audio_swap` | 36 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `desync_300ms` | 36 | 0.000 | 0.000 | 0.000 | 0.056 | — |
| `fps_2` | 48 | 0.000 | 0.000 | 0.000 | 0.042 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.000 | 0.000 | 0.000 | 0.000 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.006 | 0.968 | 0.320 | 0.258 | 0.655 | — | — | — |
| `L2_partial` | 84 | 0.000 | 1.000 | — | — | 0.045 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.417**, Recall = **0.208**, F1 = **0.278**

## Model: `Grok 4.20 [16f Vision] (native_fixed_budget)` (Base=330, Interventions=216)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `B2_sleight_of_hand` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `B3_card_monte_sleight` | 24/36 | 0.000 | [0.000, 0.000] | 0.250 | 1.0000 | 1.000 |
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.000 | [0.000, 0.000] | 0.200 | 1.0000 | 1.000 |
| `S1_synth_cup_perm` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.000 | [0.000, 0.000] | 0.100 | 1.0000 | 1.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.000 | [0.000, 0.000] | 0.333 | 1.0000 | 1.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 1.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=8): Acc = **0.000** [0.0, 0.0]
- `minimal_pair` (n=8): Acc = **0.000** [0.0, 0.0]
- `uniform_physical` (n=48): Acc = **0.000** [0.0, 0.0]
- `zero_prior` (n=44): Acc = **0.000** [0.0, 0.0]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.000**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `audio_swap` | 36 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `desync_300ms` | 36 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `fps_2` | 48 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `pitch_flattened` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.000 | 0.000 | 0.000 | 0.000 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.000 | 1.000 | — | — | 0.655 | — | — | — |
| `L2_partial` | 84 | 0.000 | 1.000 | — | — | 0.045 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.000**, Recall = **0.000**, F1 = **0.000**

## Model: `Qwen2.5-Omni-7B [Native AV] (native_fixed_budget)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.250 | [0.083, 0.417] | 0.250 | 0.5778 | 0.000 |
| `B1_hard_4cup_perm` | 12/12 | 0.250 | [0.000, 0.500] | 0.250 | 0.6093 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.417 | [0.208, 0.625] | 0.333 | 0.2538 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 0.250 | [0.083, 0.417] | 0.250 | 0.5778 | 0.000 |
| `C1_dice_L1_identifiable` | 24/24 | 0.458 | [0.250, 0.667] | 0.167 | 0.0008 | 0.083 |
| `C2_dice_L2_partial` | 24/24 | 0.125 | [0.000, 0.292] | 0.167 | 0.7882 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.167 | [0.042, 0.333] | 0.167 | 0.5845 | 0.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.167 | [0.042, 0.333] | 0.200 | 0.7363 | 0.000 |
| `S1_synth_cup_perm` | 24/24 | 0.250 | [0.083, 0.417] | 0.333 | 0.8617 | 0.000 |
| `S3_synth_keystroke_acoustic` | 24/24 | 0.292 | [0.125, 0.458] | 0.250 | 0.3926 | 0.000 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.167 | [0.000, 0.333] | 0.100 | 0.2662 | 0.000 |
| `S5_av_sync_micro_latency` | 24/24 | 0.333 | [0.167, 0.542] | 0.333 | 0.5762 | 0.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.000 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 0.667 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.083 | [0.000, 0.208] | 0.167 | 0.9270 | 0.708 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **0.200** [0.05, 0.4]
- `minimal_pair` (n=14): Acc = **0.500** [0.2857, 0.7857]
- `uniform_physical` (n=48): Acc = **0.292** [0.1667, 0.4167]
- `zero_prior` (n=50): Acc = **0.060** [0.0, 0.14]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **+0.140**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.306 | 0.194 | 0.111 | 0.444 | — |
| `audio_swap` | 36 | 0.306 | 0.333 | -0.028 | 0.111 | 0.182 |
| `delimiters_masked` | 6 | 0.333 | 0.333 | 0.000 | 0.000 | — |
| `desync_300ms` | 36 | 0.306 | 0.222 | 0.083 | 0.167 | — |
| `fps_2` | 48 | 0.271 | 0.271 | 0.000 | 0.354 | — |
| `pitch_flattened` | 6 | 0.333 | 0.333 | 0.000 | 0.000 | — |
| `static_single_frame` | 6 | 0.167 | 0.000 | 0.167 | 0.500 | — |
| `timbre_equalized` | 12 | 0.417 | 0.417 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.312 | 0.229 | 0.083 | 0.250 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.288 | 0.013 | 0.650 | 0.634 | 0.523 | — | — | — |
| `L2_partial` | 108 | 0.204 | 0.000 | 0.716 | 0.675 | 0.356 | 1.580 | — | — |
| `L3_unidentifiable` | 90 | 0.125 | 0.278 | 0.703 | 0.650 | 0.467 | 0.769 | 0.722 | 0.722 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **1.000**, Recall = **0.083**, F1 = **0.154**

## Model: `Qwen3-Omni-30B-A3B [Native AV] (native_fixed_budget)` (Base=354, Interventions=234)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `A6_acoustic_liquid_fill` | 24/36 | 0.292 | [0.125, 0.458] | 0.250 | 0.3926 | 0.500 |
| `B1_hard_4cup_perm` | 12/12 | 0.167 | [0.000, 0.417] | 0.250 | 0.8416 | 0.000 |
| `B2_sleight_of_hand` | 24/24 | 0.250 | [0.083, 0.417] | 0.333 | 0.8617 | 0.000 |
| `B3_card_monte_sleight` | 24/36 | 0.333 | [0.167, 0.542] | 0.250 | 0.2338 | 0.333 |
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `S0_synth_pen_occluded` | 24/24 | 0.208 | [0.083, 0.375] | 0.200 | 0.5403 | 0.000 |
| `S1_synth_cup_perm` | 24/24 | 0.208 | [0.083, 0.375] | 0.333 | 0.9406 | 0.000 |
| `S3_synth_keystroke_acoustic` | 24/24 | 0.250 | [0.083, 0.458] | 0.250 | 0.5778 | 0.250 |
| `S4_rdk_kinetic_camouflage` | 18/24 | 0.722 | [0.500, 0.944] | 0.100 | 0.0000 | 0.250 |
| `S5_av_sync_micro_latency` | 24/24 | 0.333 | [0.167, 0.542] | 0.333 | 0.5762 | 0.000 |
| `V1_veo_lip_silent` | 18/18 | 0.000 | [0.000, 0.000] | 0.000 | 1.0000 | 0.944 |
| `V2_veo_card_L3_chaotic` | 0/12 | N/A | N/A | 0.000 | N/A | 1.000 |
| `V3_veo_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 2. Prior vs. Perception Disentanglement (Family A)
- `high_prior` (n=20): Acc = **0.150** [0.0, 0.35]
- `minimal_pair` (n=14): Acc = **0.571** [0.2857, 0.8571]
- `uniform_physical` (n=48): Acc = **0.312** [0.1875, 0.4375]
- `zero_prior` (n=50): Acc = **0.260** [0.16, 0.38]
- **Prior Inflation Gap (`high_prior - zero_prior`)**: **-0.110**

### 3. Cross-Modal Causality Sensitivity (Paired Interventions)
| Intervention | Paired N | Base Acc | Interv Acc | Acc Drop | Flip Rate | Donor Adopt |
|---|---:|---:|---:|---:|---:|---:|
| `audio_only` | 36 | 0.194 | 0.083 | 0.111 | 0.278 | — |
| `audio_swap` | 36 | 0.194 | 0.167 | 0.028 | 0.139 | 0.158 |
| `delimiters_masked` | 6 | 0.167 | 0.167 | 0.000 | 0.000 | — |
| `desync_300ms` | 36 | 0.194 | 0.194 | 0.000 | 0.028 | — |
| `fps_2` | 48 | 0.229 | 0.167 | 0.062 | 0.229 | — |
| `pitch_flattened` | 6 | 0.333 | 0.000 | 0.333 | 0.667 | — |
| `static_single_frame` | 6 | 0.667 | 0.000 | 0.667 | 1.000 | — |
| `timbre_equalized` | 12 | 0.417 | 0.417 | 0.000 | 0.000 | — |
| `video_only` | 48 | 0.229 | 0.167 | 0.062 | 0.146 | — |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 156 | 0.263 | 0.192 | 0.637 | 0.627 | 0.655 | — | — | — |
| `L2_partial` | 108 | 0.176 | 0.435 | 0.623 | 0.607 | 0.045 | 0.005 | — | — |
| `L3_unidentifiable` | 90 | 0.000 | 1.000 | — | — | -0.000 | 0.000 | 0.000 | 0.000 |

### 5. Sleight-of-Hand Violation Detection (`B2`, n=48): Precision = **0.520**, Recall = **0.542**, F1 = **0.531**
