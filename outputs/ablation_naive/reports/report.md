# INVERSE-AV Evaluation Report

## Model: `Claude Haiku 4.5 [8f, Naive] (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.000 | 1.000 | — | — | — | — | — | — |
| `L2_partial` | 24 | 0.000 | 1.000 | — | — | — | — | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | — | — | 0.000 | 0.000 |

## Model: `Claude Opus 4.6 [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 1.000 | [1.000, 1.000] | 0.167 | 0.0000 | 0.000 |
| `C2_dice_L2_partial` | 24/24 | 0.167 | [0.042, 0.333] | 0.167 | 0.5845 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.231 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 1.000 | 0.000 | 0.178 | 0.038 | 0.097 | — | — | — |
| `L2_partial` | 24 | 0.167 | 0.000 | 0.642 | 0.592 | 0.330 | 1.310 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 0.730 | 0.280 | 0.080 | 0.005 | 0.021 | 0.000 | 0.027 |

## Model: `Claude Opus 4.8 [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.417 | [0.250, 0.625] | 0.167 | 0.0033 | 0.583 |
| `C2_dice_L2_partial` | 24/24 | 0.125 | [0.000, 0.250] | 0.167 | 0.7882 | 0.167 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.417 | 0.583 | 0.433 | 0.207 | 0.487 | — | — | — |
| `L2_partial` | 24 | 0.125 | 0.167 | 0.465 | 0.354 | 0.163 | 0.609 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

## Model: `Claude Opus 5 [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.958 | [0.875, 1.000] | 0.167 | 0.0000 | 0.042 |
| `C2_dice_L2_partial` | 24/24 | 0.167 | [0.042, 0.333] | 0.167 | 0.5845 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.958 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.077 | [0.000, 0.231] | 0.167 | 0.9065 | 0.923 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.958 | 0.042 | 0.576 | 0.338 | 0.380 | — | — | — |
| `L2_partial` | 24 | 0.167 | 0.000 | 0.149 | 0.156 | 0.056 | 0.060 | — | — |
| `L3_unidentifiable` | 37 | 0.027 | 0.946 | 0.475 | 0.319 | 0.000 | 0.000 | 0.000 | 0.000 |

## Model: `Claude Opus 5.5 [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.750 | [0.542, 0.917] | 0.167 | 0.0000 | 0.250 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.750 | 0.250 | 0.575 | 0.336 | 0.390 | — | — | — |
| `L2_partial` | 24 | 0.000 | 1.000 | — | — | 0.047 | 0.027 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

## Model: `Claude Sonnet 4.6 [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.667 | [0.500, 0.833] | 0.167 | 0.0000 | 0.333 |
| `C2_dice_L2_partial` | 24/24 | 0.125 | [0.000, 0.250] | 0.167 | 0.7882 | 0.167 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.667 | 0.333 | 0.222 | 0.054 | 0.282 | — | — | — |
| `L2_partial` | 24 | 0.125 | 0.167 | 0.507 | 0.406 | 0.181 | 0.713 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | 0.054 | 0.001 | 0.000 | 0.000 |

## Model: `Claude Sonnet 5 [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.833 | [0.708, 0.958] | 0.167 | 0.0000 | 0.167 |
| `C2_dice_L2_partial` | 24/24 | 0.125 | [0.000, 0.292] | 0.167 | 0.7882 | 0.375 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.833 | 0.167 | 0.605 | 0.372 | 0.404 | — | — | — |
| `L2_partial` | 24 | 0.125 | 0.375 | 0.237 | 0.217 | 0.086 | 0.218 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

## Model: `Claude Sonnet 5.5 [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 1.000 | [1.000, 1.000] | 0.167 | 0.0000 | 0.000 |
| `C2_dice_L2_partial` | 24/24 | 0.167 | [0.042, 0.333] | 0.167 | 0.5845 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 1.000 | 0.000 | 0.540 | 0.308 | 0.346 | — | — | — |
| `L2_partial` | 24 | 0.167 | 0.000 | 0.300 | 0.211 | 0.090 | 0.238 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | 0.000 | 0.001 | 0.000 | 0.000 |

## Model: `DeepSeek V4.1 Flash [Open, 8f] [Naive] (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.500 | [0.292, 0.708] | 0.167 | 0.0002 | 0.500 |
| `C2_dice_L2_partial` | 24/24 | 0.125 | [0.000, 0.292] | 0.167 | 0.7882 | 0.417 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.500 | 0.500 | 0.100 | 0.010 | 0.052 | — | — | — |
| `L2_partial` | 24 | 0.125 | 0.417 | 0.600 | 0.530 | 0.334 | 1.276 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | — | — | 0.000 | 0.000 |

## Model: `Gemini 2.5 Pro [4fps, Naive] (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.917 |
| `C3_dice_L3_chaotic` | 24/24 | 0.042 | [0.000, 0.125] | 0.167 | 0.9874 | 0.958 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.000 | 1.000 | — | — | 0.655 | — | — | — |
| `L2_partial` | 24 | 0.000 | 0.917 | 0.875 | 0.771 | 0.203 | 0.725 | — | — |
| `L3_unidentifiable` | 37 | 0.027 | 0.973 | 0.400 | 0.160 | 0.028 | 0.109 | 0.027 | 0.027 |

## Model: `Gemini 3.5 Flash-Lite [1fps, Naive] (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.375 | [0.167, 0.583] | 0.167 | 0.0118 | 0.000 |
| `C2_dice_L2_partial` | 24/24 | 0.083 | [0.000, 0.208] | 0.167 | 0.9270 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.958 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.385 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.375 | 0.000 | 0.454 | 0.368 | 0.520 | — | — | — |
| `L2_partial` | 24 | 0.083 | 0.000 | 0.767 | 0.683 | 0.441 | 1.925 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 0.757 | 0.850 | 0.723 | 0.121 | 0.520 | 0.243 | 0.243 |

## Model: `Gemini 3.7 Flash [1fps, Naive] (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.667 | [0.500, 0.875] | 0.167 | 0.0000 | 0.000 |
| `C2_dice_L2_partial` | 24/24 | 0.083 | [0.000, 0.208] | 0.167 | 0.9270 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.833 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.077 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.667 | 0.000 | 0.181 | 0.172 | 0.394 | — | — | — |
| `L2_partial` | 24 | 0.083 | 0.000 | 0.435 | 0.319 | 0.160 | 0.393 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 0.568 | 0.295 | 0.092 | 0.010 | 0.044 | 0.000 | 0.108 |

## Model: `Gemini 3.7 Flash [6fps, Naive] (agentic_tool_inspection)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.917 | [0.792, 1.000] | 0.167 | 0.0000 | 0.000 |
| `C2_dice_L2_partial` | 24/24 | 0.167 | [0.042, 0.333] | 0.167 | 0.5845 | 0.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.042 | [0.000, 0.125] | 0.167 | 0.9874 | 0.833 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.308 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.917 | 0.000 | 0.090 | 0.059 | 0.150 | — | — | — |
| `L2_partial` | 24 | 0.167 | 0.000 | 0.463 | 0.405 | 0.246 | 0.944 | — | — |
| `L3_unidentifiable` | 37 | 0.027 | 0.649 | 0.305 | 0.218 | 0.026 | 0.115 | 0.054 | 0.108 |

## Model: `Gemini 4 Neon [1fps, Naive] (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.083 | [0.000, 0.208] | 0.167 | 0.9270 | 0.917 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.917 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.083 | 0.917 | 0.300 | 0.092 | 0.613 | — | — | — |
| `L2_partial` | 24 | 0.000 | 0.917 | 0.550 | 0.393 | 0.060 | 0.021 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

## Model: `Gemini 4 Neon [6fps, Naive] (agentic_tool_inspection)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.917 | [0.792, 1.000] | 0.167 | 0.0000 | 0.083 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 0.917 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.917 | 0.083 | 0.114 | 0.014 | 0.109 | — | — | — |
| `L2_partial` | 24 | 0.000 | 0.917 | 0.900 | 0.810 | 0.073 | 0.005 | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | 0.000 | 0.000 | 0.000 | 0.000 |

## Model: `Gemma 4 26B-A4B [Open, 4f] [Naive] (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.125 | [0.000, 0.250] | 0.167 | 0.7882 | 0.875 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.077 | [0.000, 0.231] | 0.167 | 0.9065 | 0.923 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.125 | 0.875 | 0.000 | 0.000 | 0.688 | — | — | — |
| `L2_partial` | 24 | 0.000 | 1.000 | — | — | 0.803 | 0.005 | — | — |
| `L3_unidentifiable` | 37 | 0.027 | 0.973 | 0.200 | 0.040 | 0.598 | 0.042 | 0.027 | 0.027 |

## Model: `Grok 4.20 Reasoning [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.208 | [0.042, 0.375] | 0.167 | 0.3706 | 0.792 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.077 | [0.000, 0.231] | 0.167 | 0.9065 | 0.923 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.208 | 0.792 | 0.450 | 0.211 | 0.242 | — | — | — |
| `L2_partial` | 24 | 0.000 | 1.000 | — | — | — | — | — | — |
| `L3_unidentifiable` | 37 | 0.027 | 0.973 | 0.650 | 0.422 | 0.037 | 0.159 | 0.000 | 0.000 |

## Model: `Grok 4.20 [16f] (Naive) (native_fixed_budget)` (Base=85, Interventions=0)

### 1. Per-Subtask Accuracy (95% Bootstrap CI & Binomial Test vs. Chance)
| Subtask | N | Acc | 95% CI | Chance | p-value | Abstain |
|---|---:|---:|---|---:|---:|---:|
| `C1_dice_L1_identifiable` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C2_dice_L2_partial` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `C3_dice_L3_chaotic` | 24/24 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |
| `V3_veo_dice_L3_chaotic` | 13/13 | 0.000 | [0.000, 0.000] | 0.167 | 1.0000 | 1.000 |

### 4. Identifiability-Aware Calibration & Epistemic Honesty
| Level | N | Acc | Abstain | ECE | Brier | JSD (bits) | KL(p||q) bits | Overconf (L3) | Pseudo-Phys Halluc (L3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1_identifiable` | 24 | 0.000 | 1.000 | — | — | 1.000 | — | — | — |
| `L2_partial` | 24 | 0.000 | 1.000 | — | — | — | — | — | — |
| `L3_unidentifiable` | 37 | 0.000 | 1.000 | — | — | 1.000 | 0.000 | 0.000 | 0.000 |
