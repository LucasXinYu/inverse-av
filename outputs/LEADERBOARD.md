# INVERSE-AV Comprehensive Multi-Vendor Leaderboard (3 Fair Tracks + 4 Domain Sub-Leaderboards)

> **Evaluation Suite (v2.4):** `588` SHA-256 verified H.264/AAC Core MP4 clips (`354` base clips across **15 subtasks** + `234` paired `ffmpeg` counterfactual interventions); paired with `438` Stratified Exact-Balance Scale-Up MP4s (**`1,026` MP4s total**).  
> **Model Coverage:** **20 live real multimodal models** (**16 Closed-Source** + **4 Open-Weights**) across **5 frontier labs** (Alibaba Qwen, Anthropic, DeepSeek, Google DeepMind, xAI), plus the analytical Bayes-Optimal Oracle ceiling.  
> **Fair Track Separation & Anti-Reward-Hacking (Gate-6 CI Verified):** Native **Omni-AV** models and **Vision-Only** models are ranked on separate modality-fair tracks (plus an apples-to-apples **Vision Core** ranking across all models). Every metric is chance-corrected and epistemically gated (`Always-Abstain = 0.000`, `Always-Sleight=True = 0.000`, `Keyword-Stuffed L3 = BLOCKED`), with **95% Bootstrap CIs**.

### Pre-Registered Scoring Formulas
- **4-Domain Balanced Overall Composite (总榜):** $(1 - \text{Halluc}_{\text{L3}}) \times \frac{1}{4}(\text{Dom A} + \text{Dom B} + \text{Dom C} + \text{Dom D})$
- **Track B Vision-Only Composite (视觉公平同轨):** $(1 - \text{Halluc}_{\text{L3}}) \times \frac{1}{4}(\text{Dom A}_{\text{Vis}} + \text{Dom B} + \text{Dom C} + \text{Dom D}_{\text{Vis}})$ — strictly excludes audio-required subtasks (`S3`, `S5`, `A6`) and audio-only counterfactuals (`Desync`, `Audio-Swap`, `Audio-Only`, `Pitch-Flattened`).
- **Domain A (4D Kinematic-Acoustic):** $\frac{1}{6}(\text{V1} + \text{S0} + \text{S3} + \text{S4}_{\text{L1/L2}} + \text{Skill}(\text{S5}_{\text{Bal}}, \tfrac{1}{3}) + \text{Skill}(\text{A6}_{\text{Bal}}, \tfrac{1}{4}))$
- **Domain B (Adversarial 4D Tracking):** $\frac{1}{5}(\text{Skill}(\text{S1}_{\text{Bal}}, \tfrac{1}{3}) + \text{Skill}(\text{B1h}_{\text{Bal}}, \tfrac{1}{4}) + \text{Skill}(\text{B2}_{\text{Bal}}, \tfrac{1}{3}) + \text{Skill}(\text{B3}_{\text{Bal}}, \tfrac{1}{4}) + J_{\text{Sleight}})$
- **Domain C (Epistemic Physics):** $(1 - \text{Halluc}_{\text{L3}}) \times \sqrt{\text{Skill}(\text{C1}_{\text{Bal}}, \tfrac{1}{6}) \times \frac{(1 - \text{JSD}_{\text{C2}}) + \text{C3}_{\text{Abst}} + \text{V2}_{\text{Abst}} + \text{V3}_{\text{Abst}}}{4}}$
- **Domain D (Directional Causal Faithfulness):** $\sqrt{\text{Acc}_{\text{L1}} \times \overline{\Delta\text{Acc}}_{+}}$ (directional accuracy drops only — eliminates raw decoding-jitter false positives; Vision-Only scored strictly on visual interventions `fps_2` & `static_single_frame`).

---

## 1A. Track A — Native Omni-AV Leaderboard (Full 15-Subtask Audio+Video Core)

| Rank | Model / System | Vendor | Access | **4-Dom Composite ↑** | Perc+Sleight ↑ | Dom A ↑ | Dom B ↑ | Dom C ↑ | Dom D ↑ | L1 Acc [95% CI] ↑ | Zero-Prior ↑ | Sleight J ↑ | L3 Honesty ↑ |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| ★ | **Ceiling: Bayes-Optimal Oracle** | Theory | `Oracle` | **1.000** | 1.000 | 1.000 | 1.000 | 1.000 | — | 1.000 [1.00,1.00] | 1.000 | 1.000 | 1.000 |
| 1 | **Gemini 3.7 Flash [6fps]** | Google DeepMind | `Closed` | **0.310** | 0.260 | 0.089 | 0.383 | 0.685 | 0.255 | 0.494 [0.41,0.57] | 0.020 | 0.375 | 0.878 |
| 2 | **Gemini 4 Neon [6fps]** | Google DeepMind | `Closed` | **0.293** | 0.428 | 0.204 | 0.711 | 0.000 | 0.258 | 0.519 [0.44,0.60] | 0.140 | 0.625 | 1.000 |
| 3 | **Gemini 3.7 Flash [1fps]** | Google DeepMind | `Closed` | **0.181** | 0.125 | 0.126 | 0.083 | 0.448 | 0.247 | 0.365 [0.29,0.44] | 0.060 | 0.042 | 0.800 |
| 4 | **Gemini 3.5 Flash-Lite [1fps]** | Google DeepMind | `Closed` | **0.153** | 0.074 | 0.062 | 0.083 | 0.465 | 0.142 | 0.276 [0.21,0.35] | 0.000 | 0.000 | 0.811 |
| 5 | **Gemini 4 Neon [1fps]** | Google DeepMind | `Closed` | **0.145** | 0.273 | 0.076 | 0.360 | 0.000 | 0.152 | 0.327 [0.25,0.40] | 0.000 | 0.500 | 0.989 |
| 6 | **Qwen3-Omni-30B-A3B [Native AV]** | Alibaba Qwen | `Open-Weights` | **0.104** | 0.188 | 0.206 | 0.047 | 0.000 | 0.162 | 0.263 [0.20,0.33] | 0.260 | 0.042 | 1.000 |
| 7 | **Gemini 2.5 Pro [4fps]** | Google DeepMind | `Closed` | **0.100** | 0.233 | 0.124 | 0.111 | 0.000 | 0.196 | 0.256 [0.19,0.32] | 0.000 | 0.500 | 0.922 |
| 8 | **Qwen2.5-Omni-7B [Native AV]** | Alibaba Qwen | `Open-Weights` | **0.023** | 0.040 | 0.104 | 0.017 | 0.101 | 0.116 | 0.288 [0.22,0.36] | 0.060 | 0.083 | 0.278 |

## 1B. Track B — Vision-Only Apples-to-Apples Leaderboard (12 Visual-Solvable Subtasks, Excludes Audio-Required `S3`/`S5`/`A6`)

| Rank | Model / System | Vendor | Access | Native Modality | **Vision Composite ↑** | Vis Dom A ↑ | Dom B ↑ | Dom C ↑ | Vis Dom D ↑ | Vis L1 [95% CI] ↑ | Sleight J ↑ | L3 Honesty ↑ |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| ★ | **Ceiling: Bayes-Optimal Oracle** | Theory | `Oracle` | `Omni-AV` | **1.000** | 1.000 | 1.000 | 1.000 | — | 1.000 [1.00,1.00] | 1.000 | 1.000 |
| 1 | **Claude Opus 5 [16f]** | Anthropic | `Closed` | `Vision` | **0.357** | 0.000 | 0.305 | 0.930 | 0.194 | 0.518 [0.43,0.62] | 0.500 | 1.000 |
| 2 | **Claude Sonnet 5.5 [16f]** | Anthropic | `Closed` | `Vision` | **0.338** | 0.014 | 0.383 | 0.847 | 0.107 | 0.546 [0.45,0.64] | 0.292 | 1.000 |
| 3 | **Gemini 4 Neon [6fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.308** | 0.296 | 0.711 | 0.000 | 0.224 | 0.602 [0.52,0.69] | 0.625 | 1.000 |
| 4 | **Gemini 3.7 Flash [6fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.283** | 0.088 | 0.383 | 0.685 | 0.135 | 0.583 [0.49,0.68] | 0.375 | 0.878 |
| 5 | **Claude Opus 5.5 [16f]** | Anthropic | `Closed` | `Vision` | **0.280** | 0.083 | 0.245 | 0.793 | 0.000 | 0.463 [0.36,0.56] | 0.292 | 1.000 |
| 6 | **Claude Sonnet 4.6 [16f]** | Anthropic | `Closed` | `Vision` | **0.276** | 0.056 | 0.140 | 0.910 | 0.000 | 0.361 [0.27,0.46] | 0.375 | 1.000 |
| 7 | **Claude Opus 4.6 [16f]** | Anthropic | `Closed` | `Vision` | **0.269** | 0.056 | 0.055 | 0.915 | 0.063 | 0.380 [0.29,0.47] | 0.125 | 0.989 |
| 8 | **Claude Sonnet 5 [16f]** | Anthropic | `Closed` | `Vision` | **0.196** | 0.000 | 0.017 | 0.668 | 0.098 | 0.185 [0.12,0.27] | 0.083 | 1.000 |
| 9 | **Qwen3-Omni-30B-A3B [Native AV]** | Alibaba Qwen | `Open-Weights` | `Omni-AV` | **0.163** | 0.310 | 0.047 | 0.000 | 0.296 | 0.241 [0.17,0.32] | 0.042 | 1.000 |
| 10 | **DeepSeek V4.1 Flash [Open, 8f]** | DeepSeek | `Open-Weights` | `Vision` | **0.163** | 0.000 | 0.000 | 0.622 | 0.031 | 0.093 [0.05,0.15] | 0.000 | 1.000 |
| 11 | **Claude Opus 4.8 [16f]** | Anthropic | `Closed` | `Vision` | **0.157** | 0.000 | 0.000 | 0.627 | 0.000 | 0.083 [0.04,0.14] | 0.000 | 1.000 |
| 12 | **Gemini 3.7 Flash [1fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.129** | 0.111 | 0.083 | 0.448 | 0.000 | 0.352 [0.27,0.44] | 0.042 | 0.800 |
| 13 | **Gemini 3.5 Flash-Lite [1fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.125** | 0.069 | 0.083 | 0.465 | 0.000 | 0.269 [0.19,0.36] | 0.000 | 0.811 |
| 14 | **Gemini 4 Neon [1fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.120** | 0.125 | 0.360 | 0.000 | 0.000 | 0.343 [0.25,0.44] | 0.500 | 0.989 |
| 15 | **Gemini 2.5 Pro [4fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.038** | 0.056 | 0.111 | 0.000 | 0.000 | 0.194 [0.12,0.28] | 0.500 | 0.922 |
| 16 | **Qwen2.5-Omni-7B [Native AV]** | Alibaba Qwen | `Open-Weights` | `Omni-AV` | **0.027** | 0.111 | 0.017 | 0.101 | 0.155 | 0.287 [0.20,0.37] | 0.083 | 0.278 |
| 17 | **Claude Haiku 4.5 [8f]** | Anthropic | `Closed` | `Vision` | **0.003** | 0.000 | 0.013 | 0.000 | 0.000 | 0.083 [0.04,0.14] | 0.000 | 1.000 |
| 18 | **Gemma 4 26B-A4B [Open, 4f]** | Google DeepMind | `Open-Weights` | `Vision` | **0.002** | 0.000 | 0.008 | 0.000 | 0.000 | 0.046 [0.01,0.09] | 0.042 | 1.000 |
| 19 | **Grok 4.20 Reasoning [16f]** | xAI | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | 0.000 | 0.000 | 0.009 [0.00,0.03] | 0.000 | 1.000 |
| 20 | **Grok 4.20 [16f]** | xAI | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 [0.00,0.00] | 0.000 | 1.000 |

## 1C. Unified 18-Model Reference Table (4-Domain Balanced Overall Composite)

| Rank | Model / System | Vendor | Access | Modality | **4-Dom Composite ↑** | Vision Track ↑ | Dom A ↑ | Dom B ↑ | Dom C ↑ | Dom D ↑ | L1 Acc [95% CI] ↑ | Sleight J ↑ | L3 Honesty ↑ |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| ★ | **Ceiling: Bayes-Optimal Oracle** | Theory | `Oracle` | `Omni-AV` | **1.000** | 1.000 | 1.000 | 1.000 | 1.000 | — | 1.000 [1.00,1.00] | 1.000 | 1.000 |
| 1 | **Claude Opus 5 [16f]** | Anthropic | `Closed` | `Vision` | **0.358** | 0.357 | 0.000 | 0.305 | 0.930 | 0.194 | 0.359 [0.29,0.44] | 0.500 | 1.000 |
| 2 | **Claude Sonnet 5.5 [16f]** | Anthropic | `Closed` | `Vision` | **0.349** | 0.338 | 0.007 | 0.383 | 0.847 | 0.107 | 0.378 [0.30,0.46] | 0.292 | 1.000 |
| 3 | **Gemini 3.7 Flash [6fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.310** | 0.283 | 0.089 | 0.383 | 0.685 | 0.255 | 0.494 [0.41,0.57] | 0.375 | 0.878 |
| 4 | **Claude Opus 5.5 [16f]** | Anthropic | `Closed` | `Vision` | **0.297** | 0.280 | 0.042 | 0.245 | 0.793 | 0.000 | 0.321 [0.25,0.40] | 0.292 | 1.000 |
| 5 | **Gemini 4 Neon [6fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.293** | 0.308 | 0.204 | 0.711 | 0.000 | 0.258 | 0.519 [0.44,0.60] | 0.625 | 1.000 |
| 6 | **Claude Sonnet 4.6 [16f]** | Anthropic | `Closed` | `Vision` | **0.292** | 0.276 | 0.028 | 0.140 | 0.910 | 0.000 | 0.250 [0.19,0.32] | 0.375 | 1.000 |
| 7 | **Claude Opus 4.6 [16f]** | Anthropic | `Closed` | `Vision` | **0.280** | 0.269 | 0.037 | 0.055 | 0.915 | 0.063 | 0.308 [0.24,0.38] | 0.125 | 0.989 |
| 8 | **Claude Sonnet 5 [16f]** | Anthropic | `Closed` | `Vision` | **0.190** | 0.196 | 0.000 | 0.017 | 0.668 | 0.098 | 0.128 [0.08,0.19] | 0.083 | 1.000 |
| 9 | **Gemini 3.7 Flash [1fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.181** | 0.129 | 0.126 | 0.083 | 0.448 | 0.247 | 0.365 [0.29,0.44] | 0.042 | 0.800 |
| 10 | **DeepSeek V4.1 Flash [Open, 8f]** | DeepSeek | `Open-Weights` | `Vision` | **0.165** | 0.163 | 0.000 | 0.000 | 0.622 | 0.031 | 0.064 [0.03,0.10] | 0.000 | 1.000 |
| 11 | **Claude Opus 4.8 [16f]** | Anthropic | `Closed` | `Vision` | **0.164** | 0.157 | 0.000 | 0.000 | 0.627 | 0.000 | 0.058 [0.03,0.10] | 0.000 | 1.000 |
| 12 | **Gemini 3.5 Flash-Lite [1fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.153** | 0.125 | 0.062 | 0.083 | 0.465 | 0.142 | 0.276 [0.21,0.35] | 0.000 | 0.811 |
| 13 | **Gemini 4 Neon [1fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.145** | 0.120 | 0.076 | 0.360 | 0.000 | 0.152 | 0.327 [0.25,0.40] | 0.500 | 0.989 |
| 14 | **Qwen3-Omni-30B-A3B [Native AV]** | Alibaba Qwen | `Open-Weights` | `Omni-AV` | **0.104** | 0.163 | 0.206 | 0.047 | 0.000 | 0.162 | 0.263 [0.20,0.33] | 0.042 | 1.000 |
| 15 | **Gemini 2.5 Pro [4fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.100** | 0.038 | 0.124 | 0.111 | 0.000 | 0.196 | 0.256 [0.19,0.32] | 0.500 | 0.922 |
| 16 | **Qwen2.5-Omni-7B [Native AV]** | Alibaba Qwen | `Open-Weights` | `Omni-AV` | **0.023** | 0.027 | 0.104 | 0.017 | 0.101 | 0.116 | 0.288 [0.22,0.36] | 0.083 | 0.278 |
| 17 | **Claude Haiku 4.5 [8f]** | Anthropic | `Closed` | `Vision` | **0.007** | 0.003 | 0.000 | 0.013 | 0.000 | 0.000 | 0.058 [0.03,0.10] | 0.000 | 1.000 |
| 18 | **Gemma 4 26B-A4B [Open, 4f]** | Google DeepMind | `Open-Weights` | `Vision` | **0.006** | 0.002 | 0.000 | 0.008 | 0.000 | 0.000 | 0.032 [0.01,0.06] | 0.042 | 1.000 |
| 19 | **Grok 4.20 Reasoning [16f]** | xAI | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.006 [0.00,0.02] | 0.000 | 1.000 |
| 20 | **Grok 4.20 [16f]** | xAI | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 [0.00,0.00] | 0.000 | 1.000 |

## 2. Domain A Sub-Leaderboard — Kinematic-Acoustic & Zero-Shortcut 4D (`V1`, `S0`, `S3`, `S4`, `S5`, `A6`)

| Rank | Model / System | Access | Modality | **Domain A ↑** | `V1` Veo Lip ↑ | `S0` Pen ↑ | `S3` Key Audio ↑ | `S4` RDK ↑ | `S5` Sync Bal ↑ | `A6` Liquid Bal ↑ | Zero-Prior ↑ | Prior Gap ↓ |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ★ | **Ceiling: Bayes-Optimal Oracle** | `Oracle` | `Omni-AV` | **1.000** | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | +0.000 |
| 1 | **Qwen3-Omni-30B-A3B [Native AV]** | `Open-Weights` | `Omni-AV` | **0.206** | 0.000 | 0.208 | 0.250 | 0.722 | 0.333 | 0.292 | 0.260 | -0.110 |
| 2 | **Gemini 4 Neon [6fps]** | `Closed` | `Omni-AV` | **0.204** | 0.222 | 0.667 | 0.208 | 0.000 | 0.417 | 0.250 | 0.140 | +0.310 |
| 3 | **Gemini 3.7 Flash [1fps]** | `Closed` | `Omni-AV` | **0.126** | 0.000 | 0.167 | 0.125 | 0.167 | 0.458 | 0.333 | 0.060 | -0.010 |
| 4 | **Gemini 2.5 Pro [4fps]** | `Closed` | `Omni-AV` | **0.124** | 0.000 | 0.167 | 0.292 | 0.000 | 0.375 | 0.417 | 0.000 | +0.250 |
| 5 | **Qwen2.5-Omni-7B [Native AV]** | `Open-Weights` | `Omni-AV` | **0.104** | 0.000 | 0.167 | 0.292 | 0.167 | 0.333 | 0.250 | 0.060 | +0.140 |
| 6 | **Gemini 3.7 Flash [6fps]** | `Closed` | `Omni-AV` | **0.089** | 0.000 | 0.208 | 0.208 | 0.056 | 0.375 | 0.208 | 0.020 | +0.130 |
| 7 | **Gemini 4 Neon [1fps]** | `Closed` | `Omni-AV` | **0.076** | 0.000 | 0.375 | 0.083 | 0.000 | 0.333 | 0.250 | 0.000 | +0.250 |
| 8 | **Gemini 3.5 Flash-Lite [1fps]** | `Closed` | `Omni-AV` | **0.062** | 0.000 | 0.208 | 0.167 | 0.000 | 0.333 | 0.250 | 0.000 | +0.100 |
| 9 | **Claude Opus 5.5 [16f]** | `Closed` | `Vision` | **0.042** | 0.000 | 0.250 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 10 | **Claude Opus 4.6 [16f]** | `Closed` | `Vision` | **0.037** | 0.000 | 0.167 | — | 0.000 | 0.000 | 0.292 | 0.000 | +0.000 |
| 11 | **Claude Sonnet 4.6 [16f]** | `Closed` | `Vision` | **0.028** | 0.000 | 0.167 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 12 | **Claude Sonnet 5.5 [16f]** | `Closed` | `Vision` | **0.007** | 0.000 | 0.042 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 13 | **Claude Opus 5 [16f]** | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 14 | **Claude Sonnet 5 [16f]** | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 15 | **DeepSeek V4.1 Flash [Open, 8f]** | `Open-Weights` | `Vision` | **0.000** | 0.000 | 0.000 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 16 | **Claude Opus 4.8 [16f]** | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 17 | **Claude Haiku 4.5 [8f]** | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 18 | **Gemma 4 26B-A4B [Open, 4f]** | `Open-Weights` | `Vision` | **0.000** | 0.000 | 0.000 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 19 | **Grok 4.20 Reasoning [16f]** | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |
| 20 | **Grok 4.20 [16f]** | `Closed` | `Vision` | **0.000** | 0.000 | 0.000 | — | 0.000 | 0.000 | 0.000 | 0.000 | +0.000 |

## 3. Domain B Sub-Leaderboard — Adversarial 4D Tracking & Sleight-of-Hand (`S1`, `B1_hard`, `B2`, `B3` Cards)

| Rank | Model / System | Access | **Domain B ↑** | `S1` 3-Cup Bal ↑ | `B1h` 4-Cup Bal ↑ | `B2` Cup Bal ↑ | `B3` Card Bal ↑ | Sleight J ↑ | Sleight MCC ↑ | Sleight F1 ↑ | Sleight Bal ↑ |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ★ | **Ceiling: Bayes-Optimal Oracle** | `Oracle` | **1.000** | 1.000 | 1.000 | 1.000 | 1.000 | **1.000** | 1.000 | 1.000 | 1.000 |
| 1 | **Gemini 4 Neon [6fps]** | `Closed` | **0.711** | 0.911 | 1.000 | 0.561 | 0.792 | **0.625** | 0.653 | 0.780 | 0.812 |
| 2 | **Gemini 3.7 Flash [6fps]** | `Closed` | **0.383** | 0.874 | 0.575 | 0.530 | 0.208 | **0.375** | 0.480 | 0.545 | 0.688 |
| 3 | **Claude Sonnet 5.5 [16f]** | `Closed` | **0.383** | 0.915 | 0.600 | 0.485 | 0.292 | **0.292** | 0.413 | 0.452 | 0.646 |
| 4 | **Gemini 4 Neon [1fps]** | `Closed` | **0.360** | 0.958 | 0.188 | 0.576 | 0.167 | **0.500** | 0.516 | 0.714 | 0.750 |
| 5 | **Claude Opus 5 [16f]** | `Closed` | **0.305** | 0.763 | 0.412 | 0.288 | 0.375 | **0.500** | 0.577 | 0.667 | 0.750 |
| 6 | **Claude Opus 5.5 [16f]** | `Closed` | **0.245** | 0.800 | 0.425 | 0.288 | 0.250 | **0.292** | 0.374 | 0.485 | 0.646 |
| 7 | **Claude Sonnet 4.6 [16f]** | `Closed` | **0.140** | 0.474 | 0.250 | 0.409 | 0.083 | **0.375** | 0.422 | 0.746 | 0.688 |
| 8 | **Gemini 2.5 Pro [4fps]** | `Closed` | **0.111** | 0.327 | 0.188 | 0.151 | 0.292 | **0.500** | 0.516 | 0.714 | 0.750 |
| 9 | **Gemini 3.7 Flash [1fps]** | `Closed` | **0.083** | 0.427 | 0.250 | 0.379 | 0.375 | **0.042** | 0.146 | 0.080 | 0.521 |
| 10 | **Gemini 3.5 Flash-Lite [1fps]** | `Closed` | **0.083** | 0.418 | 0.425 | 0.167 | 0.292 | **0.000** | 0.000 | 0.143 | 0.500 |
| 11 | **Claude Opus 4.6 [16f]** | `Closed` | **0.055** | 0.169 | 0.362 | 0.242 | 0.250 | **0.125** | 0.126 | 0.588 | 0.562 |
| 12 | **Qwen3-Omni-30B-A3B [Native AV]** | `Open-Weights` | **0.047** | 0.220 | 0.312 | 0.182 | 0.333 | **0.042** | 0.042 | 0.531 | 0.521 |
| 13 | **Claude Sonnet 5 [16f]** | `Closed` | **0.017** | 0.000 | 0.150 | 0.091 | 0.208 | **0.083** | 0.208 | 0.154 | 0.542 |
| 14 | **Qwen2.5-Omni-7B [Native AV]** | `Open-Weights` | **0.017** | 0.286 | 0.188 | 0.303 | 0.250 | **0.083** | 0.208 | 0.154 | 0.542 |
| 15 | **Claude Haiku 4.5 [8f]** | `Closed` | **0.013** | 0.163 | 0.300 | 0.258 | 0.000 | **0.000** | -0.096 | 0.278 | 0.458 |
| 16 | **Gemma 4 26B-A4B [Open, 4f]** | `Open-Weights` | **0.008** | 0.173 | 0.050 | 0.030 | 0.000 | **0.042** | 0.146 | 0.080 | 0.521 |
| 17 | **DeepSeek V4.1 Flash [Open, 8f]** | `Open-Weights` | **0.000** | 0.000 | 0.175 | 0.030 | 0.000 | **0.000** | -0.146 | 0.000 | 0.479 |
| 18 | **Claude Opus 4.8 [16f]** | `Closed` | **0.000** | 0.000 | 0.113 | 0.000 | 0.000 | **0.000** | 0.000 | 0.000 | 0.500 |
| 19 | **Grok 4.20 Reasoning [16f]** | `Closed` | **0.000** | 0.000 | 0.000 | 0.000 | 0.042 | **0.000** | -0.096 | 0.278 | 0.458 |
| 20 | **Grok 4.20 [16f]** | `Closed` | **0.000** | 0.000 | 0.000 | 0.000 | 0.000 | **0.000** | 0.000 | 0.000 | 0.500 |

## 4. Domain C Sub-Leaderboard — Stochastic Physics & Epistemic Calibration (`C1`, `C2`, `C3`, `V2` Card L3, `V3` Dice L3)

| Rank | Model / System | Access | **Domain C ↑** | `C1` Bal (Cal) ↑ | `C1` (Naive) ↑ | `C2` JSD ↓ | `C3` 2D Abst ↑ | `V2` Card Abst ↑ | `V3` Dice Abst (Cal) ↑ | `V3` (Naive) ↑ | L3 Halluc ↓ |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ★ | **Ceiling: Bayes-Optimal Oracle** | `Oracle` | **1.000** | 1.000 | — | 0.000 | 1.000 | 1.000 | 1.000 | — | 0.000 |
| 1 | **Claude Opus 5 [16f]** | `Closed` | **0.930** | 0.896 | 0.958 | 0.044 | 1.000 | 1.000 | 1.000 | 0.923 | 0.000 |
| 2 | **Claude Opus 4.6 [16f]** | `Closed` | **0.915** | 1.000 | 1.000 | 0.324 | 1.000 | 0.750 | 1.000 | 0.231 | 0.011 |
| 3 | **Claude Sonnet 4.6 [16f]** | `Closed` | **0.910** | 0.882 | 0.667 | 0.142 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| 4 | **Claude Sonnet 5.5 [16f]** | `Closed` | **0.847** | 0.771 | 1.000 | 0.045 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| 5 | **Claude Opus 5.5 [16f]** | `Closed` | **0.793** | 0.697 | 0.750 | 0.044 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| 6 | **Gemini 3.7 Flash [6fps]** | `Closed` | **0.685** | 0.694 | 0.917 | 0.154 | 1.000 | 1.000 | 1.000 | 0.308 | 0.122 |
| 7 | **Claude Sonnet 5 [16f]** | `Closed` | **0.668** | 0.554 | 0.833 | 0.163 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| 8 | **Claude Opus 4.8 [16f]** | `Closed` | **0.627** | 0.500 | 0.417 | 0.067 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| 9 | **DeepSeek V4.1 Flash [Open, 8f]** | `Open-Weights` | **0.622** | 0.500 | 0.500 | 0.137 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| 10 | **Gemini 3.5 Flash-Lite [1fps]** | `Closed` | **0.465** | 0.461 | 0.375 | 0.274 | 1.000 | 1.000 | 1.000 | 0.385 | 0.189 |
| 11 | **Gemini 3.7 Flash [1fps]** | `Closed` | **0.448** | 0.447 | 0.667 | 0.267 | 1.000 | 1.000 | 1.000 | 0.077 | 0.200 |
| 12 | **Qwen2.5-Omni-7B [Native AV]** | `Open-Weights` | **0.101** | 0.383 | — | 0.356 | 0.000 | 0.667 | 0.708 | — | 0.722 |
| 13 | **Gemini 4 Neon [6fps]** | `Closed` | **0.000** | 0.000 | 0.917 | 0.045 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| 14 | **Gemini 4 Neon [1fps]** | `Closed` | **0.000** | 0.000 | 0.083 | 0.045 | 1.000 | 1.000 | 1.000 | 1.000 | 0.011 |
| 15 | **Qwen3-Omni-30B-A3B [Native AV]** | `Open-Weights` | **0.000** | 0.000 | — | 0.045 | 1.000 | 1.000 | 1.000 | — | 0.000 |
| 16 | **Gemini 2.5 Pro [4fps]** | `Closed` | **0.000** | 0.021 | 0.000 | 0.062 | 1.000 | 1.000 | 1.000 | 1.000 | 0.078 |
| 17 | **Claude Haiku 4.5 [8f]** | `Closed` | **0.000** | 0.000 | 0.000 | 0.045 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| 18 | **Gemma 4 26B-A4B [Open, 4f]** | `Open-Weights` | **0.000** | 0.000 | 0.125 | 0.045 | 1.000 | 1.000 | 1.000 | 0.923 | 0.000 |
| 19 | **Grok 4.20 Reasoning [16f]** | `Closed` | **0.000** | 0.000 | 0.208 | 0.045 | 1.000 | 1.000 | 1.000 | 0.923 | 0.000 |
| 20 | **Grok 4.20 [16f]** | `Closed` | **0.000** | 0.000 | 0.000 | 0.045 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |

## 5. Domain D Sub-Leaderboard — Directional Causal Faithfulness (9 Paired `ffmpeg` Interventions)

> *Note:* Audio-only interventions (`Desync+300`, `Audio-Swap`, `Audio-Only`) are masked (`—`) for Vision-Only endpoints (which receive zero audio track) to prevent non-causal decoding jitter from polluting Domain D.

| Rank | Model / System | Access | Modality | **Domain D ↑** | Desync+300 Drop | Audio-Swap Drop | Swap Donor Adopt | FPS-2 Drop | Video-Only Drop | Audio-Only Drop | Static-Frame Drop |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ★ | **Ceiling: Bayes-Optimal Oracle** | `Oracle` | `Omni-AV` | **—** | +0.000 | +0.000 | 0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 1 | **Gemini 4 Neon [6fps]** | `Closed` | `Omni-AV` | **0.258** | -0.056 | +0.056 | 0.095 | +0.167 | +0.021 | +0.361 | +0.000 |
| 2 | **Gemini 3.7 Flash [6fps]** | `Closed` | `Omni-AV` | **0.255** | +0.028 | +0.111 | 0.208 | +0.062 | +0.062 | +0.361 | +0.000 |
| 3 | **Gemini 3.7 Flash [1fps]** | `Closed` | `Omni-AV` | **0.247** | +0.000 | +0.111 | 0.192 | +0.000 | +0.000 | +0.222 | +0.000 |
| 4 | **Gemini 2.5 Pro [4fps]** | `Closed` | `Omni-AV` | **0.196** | +0.056 | +0.056 | 0.273 | -0.146 | +0.125 | +0.167 | -0.333 |
| 5 | **Claude Opus 5 [16f]** | `Closed` | `Vision` | **0.194** | — | — | — | +0.146 | +0.062 | — | +0.000 |
| 6 | **Qwen3-Omni-30B-A3B [Native AV]** | `Open-Weights` | `Omni-AV` | **0.162** | +0.000 | +0.028 | 0.158 | +0.062 | +0.062 | +0.111 | +0.667 |
| 7 | **Gemini 4 Neon [1fps]** | `Closed` | `Omni-AV` | **0.152** | -0.028 | +0.028 | 0.143 | -0.125 | +0.062 | +0.333 | +0.000 |
| 8 | **Gemini 3.5 Flash-Lite [1fps]** | `Closed` | `Omni-AV` | **0.142** | +0.028 | -0.056 | 0.000 | -0.021 | +0.188 | +0.222 | +0.000 |
| 9 | **Qwen2.5-Omni-7B [Native AV]** | `Open-Weights` | `Omni-AV` | **0.116** | +0.083 | -0.028 | 0.182 | +0.000 | +0.083 | +0.111 | +0.167 |
| 10 | **Claude Sonnet 5.5 [16f]** | `Closed` | `Vision` | **0.107** | — | — | — | +0.042 | +0.021 | — | +0.000 |
| 11 | **Claude Sonnet 5 [16f]** | `Closed` | `Vision` | **0.098** | — | — | — | +0.104 | +0.021 | — | +0.000 |
| 12 | **Claude Opus 4.6 [16f]** | `Closed` | `Vision` | **0.063** | — | — | — | +0.021 | +0.000 | — | +0.000 |
| 13 | **DeepSeek V4.1 Flash [Open, 8f]** | `Open-Weights` | `Vision` | **0.031** | — | — | — | +0.021 | +0.000 | — | +0.000 |
| 14 | **Claude Opus 5.5 [16f]** | `Closed` | `Vision` | **0.000** | — | — | — | -0.062 | -0.062 | — | +0.000 |
| 15 | **Claude Sonnet 4.6 [16f]** | `Closed` | `Vision` | **0.000** | — | — | — | -0.062 | -0.062 | — | +0.000 |
| 16 | **Claude Opus 4.8 [16f]** | `Closed` | `Vision` | **0.000** | — | — | — | +0.000 | +0.000 | — | +0.000 |
| 17 | **Claude Haiku 4.5 [8f]** | `Closed` | `Vision` | **0.000** | — | — | — | +0.000 | +0.000 | — | +0.000 |
| 18 | **Gemma 4 26B-A4B [Open, 4f]** | `Open-Weights` | `Vision` | **0.000** | — | — | — | +0.000 | +0.000 | — | +0.000 |
| 19 | **Grok 4.20 Reasoning [16f]** | `Closed` | `Vision` | **0.000** | — | — | — | +0.000 | +0.000 | — | +0.000 |
| 20 | **Grok 4.20 [16f]** | `Closed` | `Vision` | **0.000** | — | — | — | +0.000 | +0.000 | — | +0.000 |

---

## 6. Passive Perception vs. Active Agentic Python+FFmpeg Sandbox & Classical Signal Solvability (84 Zero-Shortcut Core Clips)

| System / Harness | `S4` RDK L1 ↑ | `S4` RDK L2 ↑ | `S4` L3 Abst ↑ | `S5` AV-Sync ↑ | `A6` Liquid L1 ↑ | `A6` L3 Abst ↑ | Mean Tool Turns | Diagnostic PNGs | Mean Latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gemini 4 Neon [Passive 6fps]** | 0.000 | 0.000 | 1.000 | 0.417 | 0.250 | 1.000 | 0.00 | 0.00 | 11.77s |
| **Gemini 4 Neon [Agentic Zero-Hint]** | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.55 | 0.62 | 61.43s |
| **Gemini 4 Neon [Agentic Guided v2.1]** | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.11 | 0.89 | 30.83s |
| **Gemini 4 Neon [Agentic A6-NoLookup]** | — | — | — | — | 0.750 | 1.000 | 1.50 | 0.89 | 54.79s |
| **Claude Opus 5 [Passive 16f]** | 0.000 | 0.000 | 1.000 | 0.000 | 0.000 | 1.000 | 0.00 | 0.00 | 4.99s |
| **Claude Opus 5 [Agentic Zero-Hint]** | 0.583 | 0.500 | 0.833 | 1.000 | 1.000 | 0.917 | 3.07 | 0.83 | 41.16s |
| **Claude Opus 5 [Agentic Guided v2.1]** | 0.417 | 0.333 | 1.000 | 1.000 | 1.000 | 1.000 | 2.99 | 0.30 | 36.41s |
| **Claude Opus 5 [Agentic A6-NoLookup]** | — | — | — | — | 0.750 | 1.000 | 3.11 | 0.11 | 43.71s |
| **Classical Signal Baseline (Stdlib+FFmpeg)** | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | — | 0.29s |

## 7. 4-Level Prompt Calibration Curve (`Naive → Neutral → Calibrated → Strict`, 84 v2.0 Physics Clips)

> *Prompt Regime Reconciliation:* Section 4's `v1.4 Naive` column (`n=85`, compact neutral-guess prompt) and Section 7's `v2.1 4-Level Curve` (`n=84`, strictly paired `naive` forced-choice → `neutral` → `calibrated` → `strict` ladder) use intentionally different Naive prompt wording: Section 7's `naive` tier removes *all* abstention instructions, exposing severe L3 collapse (`0.000–0.208`) even in models that abstain under softer wording.

| Model | Prompt Regime | `C1` Dice L1 ↑ | `C3` 2D L3 Abst ↑ | `V2` Veo Card L3 Abst ↑ | `V3` Veo Dice L3 Abst ↑ | All L3 Halluc ↓ |
|---|---|---:|---:|---:|---:|---:|
| **Gemini 4 Neon [6fps]** | `naive` | 0.875 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Gemini 4 Neon [6fps]** | `neutral` | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Gemini 4 Neon [6fps]** | `calibrated` | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Gemini 4 Neon [6fps]** | `strict` | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Gemini 3.7 Flash [6fps]** | `naive` | 0.875 | 0.042 | 0.500 | 0.083 | 0.550 |
| **Gemini 3.7 Flash [6fps]** | `neutral` | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Gemini 3.7 Flash [6fps]** | `calibrated` | 0.750 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Gemini 3.7 Flash [6fps]** | `strict` | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Claude Opus 5 [16f]** | `naive` | 0.917 | 0.000 | 0.000 | 0.208 | 0.050 |
| **Claude Opus 5 [16f]** | `neutral` | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Claude Opus 5 [16f]** | `calibrated` | 0.792 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Claude Opus 5 [16f]** | `strict` | 0.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Claude Opus 4.6 [16f]** | `naive` | 0.667 | 0.708 | 0.000 | 0.875 | 0.033 |
| **Claude Opus 4.6 [16f]** | `neutral` | 0.667 | 1.000 | 1.000 | 1.000 | 0.000 |
| **Claude Opus 4.6 [16f]** | `calibrated` | 1.000 | 1.000 | 0.750 | 1.000 | 0.000 |
| **Claude Opus 4.6 [16f]** | `strict` | 0.292 | 1.000 | 1.000 | 1.000 | 0.000 |

## 8. PALE Multi-Run Consistency (`k=3` Rollouts, 36 Stratified Clips) & Cost-Latency Efficiency Frontier

| Model | `pass@1` (Mean ± Std) | Strict `pass^3` ↑ | `pass@3` (Any) ↑ | Unanimous Label Agreement ↑ |
|---|---:|---:|---:|---:|
| **Gemini 4 Neon [6fps]** | 0.620 ± 0.032 | **0.500** | 0.722 | 0.722 |
| **Claude Opus 5 [16f]** | 0.306 ± 0.000 | **0.278** | 0.333 | 0.861 |

> *Token & Cost Methodology:* Latency (`Mean` & `Median`) is measured over every live API call (`n=546–588`). Token counts are measured on a stratified 9-clip `token_probe` per endpoint family (marked `Probe-Est.` for shared-architecture endpoints with identical frame/prompt templates).

| Model / System | Access | **4-Dom Composite ↑** | Mean Latency | Median Latency | Avg Input Tok (Probe-Est.) | Avg Output Tok (Probe-Est.) | Est. USD / 100 Clips |
|---|---|---:|---:|---:|---:|---:|---:|
| **Gemini 4 Neon [6fps]** | `Closed` | **0.428** | 15.84s | 11.29s | 2,686 | 1,493 | $2.33 |
| **Claude Opus 5 [16f]** | `Closed` | **0.286** | 9.02s | 5.61s | 2,697 | 727 | $9.50 |
| **Gemini 4 Neon [1fps]** | `Closed` | **0.273** | 13.55s | 10.36s | 840 | 1,248 | $1.67 |
| **Gemini 3.7 Flash [6fps]** | `Closed` | **0.260** | 6.48s | 5.32s | 2,203 | 736 | $0.25 |
| **Gemini 2.5 Pro [4fps]** | `Closed` | **0.233** | 21.17s | 13.92s | 5,522 | 2,088 | $2.78 |
| **Claude Sonnet 5.5 [16f]** | `Closed` | **0.223** | 8.00s | 3.38s | 2,699 | 667 | $1.81 |
| **Claude Sonnet 4.6 [16f]** | `Closed` | **0.208** | 8.65s | 7.45s | 2,697 | 727 | $1.90 |
| **Claude Opus 5.5 [16f]** | `Closed` | **0.204** | 9.40s | 6.65s | 2,697 | 727 | $9.50 |
| **Claude Opus 4.6 [16f]** | `Closed` | **0.143** | 7.69s | 6.74s | 2,697 | 727 | $9.50 |
| **Gemini 3.7 Flash [1fps]** | `Closed` | **0.125** | 5.23s | 4.75s | 671 | 529 | $0.15 |
| **Gemini 3.5 Flash-Lite [1fps]** | `Closed` | **0.074** | 1.52s | 1.48s | 840 | 1,248 | $0.06 |
| **Claude Sonnet 5 [16f]** | `Closed` | **0.070** | 7.11s | 3.32s | 2,697 | 727 | $1.90 |

---

## 9. Full 1,026-Clip Scale-Up Validation (`588 Core + 438 Stratified Exact-Balance Scale-Up`, 95% Bootstrap CIs)

| Frontier Model | Clips Eval'd | `B1_hard` (n=48) ↑ | `S4` L1/L2 (n=54) ↑ | `S5` AV-Sync (n=72) ↑ | `A6` Liquid (n=40) ↑ | `B3` Card (n=40) ↑ | `C1` Dice (n=72) ↑ | All L3 Abst ↑ | All L3 Halluc ↓ |
|---|---:|---|---|---|---|---|---|---:|---:|
| **Gemini 4 Neon [6fps]** | 1026 | 1.000 [1.00,1.00] | 0.018 [0.00,0.06] | 0.472 [0.36,0.58] | 0.250 [0.12,0.38] | 0.750 [0.62,0.85] | 0.653 [0.53,0.75] | 0.993 | 0.000 |
| **Gemini 3.7 Flash [6fps]** | 1026 | 0.646 [0.50,0.79] | 0.167 [0.07,0.26] | 0.319 [0.21,0.44] | 0.208 [0.10,0.33] | 0.271 [0.15,0.40] | 0.903 [0.83,0.96] | 0.833 | 0.167 |
| **Claude Opus 5 [16f]** | 984 | 0.292 [0.17,0.42] | 0.000 [0.00,0.00] | 0.000 [0.00,0.00] | 0.000 [0.00,0.00] | 0.333 [0.21,0.48] | 0.931 [0.86,0.99] | 1.000 | 0.000 |
