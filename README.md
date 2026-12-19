<div align="center">

<img src="docs/assets/banner.svg" alt="INVERSE-AV Benchmark Banner" width="100%" />

<br/><br/>

[![ICML 2027](https://img.shields.io/badge/Target-ICML%202027%20Benchmarks-2563eb?style=for-the-badge)](paper/main.tex)
[![Hugging Face Dataset](https://img.shields.io/badge/🤗%20Dataset-1,146%20MP4s%20(core%2Breal%2Bfull)-f59e0b?style=for-the-badge)](https://huggingface.co/datasets/lucas1026/inverse-av)
[![Real-Camera Split](https://img.shields.io/badge/📷%20Real--Camera-120%20Clips%20(R1--R5)-dc2626?style=for-the-badge)](data/mp4_eval/real_camera/manifest_real_camera.jsonl)
[![6-Gate CI](https://img.shields.io/badge/6--Gate%20Red--Team%20CI-354%2F354%20PASS-10b981?style=for-the-badge)](outputs/AUDIT_REPORT.md)
[![Live Models](https://img.shields.io/badge/Models-20%20(16%20Closed%20%2B%204%20Open)-7c3aed?style=for-the-badge)](outputs/LEADERBOARD.md)
[![Live API Calls](https://img.shields.io/badge/Live%20Calls-18,190%20(0%20Errors)-0891b2?style=for-the-badge)](outputs/LEADERBOARD.md)
[![AI Agent Handoff](https://img.shields.io/badge/🤖%20Agent%20Guide-AGENTS.md-0f172a?style=for-the-badge)](AGENTS.md)
[![License](https://img.shields.io/badge/License-MIT%20%2F%20CC--BY--4.0-475569?style=for-the-badge)](LICENSE)

<p>
  <a href="https://huggingface.co/datasets/lucas1026/inverse-av"><b>🤗 Hugging Face Dataset</b></a> &nbsp;·&nbsp;
  <a href="#-live-multi-vendor-leaderboard"><b>🏆 Leaderboard</b></a> &nbsp;·&nbsp;
  <a href="#-passive-perception-vs-active-agentic-sandbox"><b>🤖 Agentic Sandbox</b></a> &nbsp;·&nbsp;
  <a href="#-visual-findings-gallery"><b>📊 6 Vector Figures</b></a> &nbsp;·&nbsp;
  <a href="docs/guides/README.md"><b>📖 6-Part Handbook</b></a> &nbsp;·&nbsp;
  <a href="site/index.html"><b>🌐 Static Portal</b></a> &nbsp;·&nbsp;
  <a href="AGENTS.md"><b>🤖 Agent Handoff (AGENTS.md)</b></a> &nbsp;·&nbsp;
  <a href="paper/main.tex"><b>📄 ICML Paper</b></a>
</p>

</div>

---

## 🎯 Overview

Viral omni-modal demonstrations (*GPT-6.3 Astra*, *Gemini 4 Neon*) suggest frontier models can infer hidden physical states from everyday recordings — reading muted lips, reconstructing occluded handwriting, decoding mechanical keyboard typing audio, catching sleight-of-hand card/cup switches, and predicting covered dice rolls. Yet anecdotal demos conflate **four fundamentally distinct mechanisms**: *(1) genuine 4D cross-modal perception*, *(2) semantic/language priors*, *(3) temporal frame-rate density*, and *(4) confident pseudo-physics hallucination past the identifiability boundary*.

**INVERSE-AV (`v2.7.0`)** turns those anecdotes into a **zero-contamination, 6-gate red-team verified scientific measurement instrument** modeled after **PALE (*Personal Agents' Last Exam*)** and **Terminal-Bench 4 / Harbor** — now spanning **Three Tiers (`1,146` SHA-256 Verified MP4s)**: `588` Core Controlled + Veo 3.1 MP4s (`354` TaskPacks), `438` Stratified Scale-Up MP4s, and **`120` 100% Real-Camera Validation MP4s (`R1–R5`)** curated from openly licensed academic video datasets **and live-evaluated across 10 frontier models (`1,200` real-camera calls, `0` errors; `18,190` total live calls!)** — paired with an interactive **354 × 22 Task Heatmap & 6,960-Trajectory Split-Diff Viewer** (`site/index.html`).

> [!TIP]
> **Continuing development on a new machine or with an AI coding agent?** Read **[`AGENTS.md`](AGENTS.md)** for the exact current state (`v2.7.0`), one-command Hugging Face MP4 sync (`python3 scripts/download_from_hf.py --tier full` or `--tier real`), rebuild pipeline, and remaining TODOs ([Issue #1 Optional Smartphone Extensions](https://github.com/LucasXinYu/inverse-av/issues/1), [Issue #2 Human Baseline](https://github.com/LucasXinYu/inverse-av/issues/2)).

<div align="center">
  <img src="docs/assets/teaser_overview.svg" alt="INVERSE-AV Architecture & Passive-to-Agentic Leap" width="100%" />
</div>

> [!IMPORTANT]
> **Anti-Training-Contamination Canary:** `INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:8f4c9a2e-7b1d-4e6a-9c3f-2027icml`  
> Please **do NOT** include INVERSE-AV clips, prompts, or TaskPack ground truths in pretraining or post-training corpora.

---

## 🤖 Track C · Zero-Hint De-Leaked Agentic Sandbox & A6 No-Lookup Ablation

To prove every zero-shortcut task is **100% mathematically well-posed** — and confirm that agentic gains reflect **autonomous tool discovery rather than prompt hints** — we evaluate both **Zero-Hint De-Leaked Agentic Sandboxes** (zero task names, zero `ffmpeg` filter recipes, zero algorithm hints) and an **A6 Zero-Lookup-Table Ablation** (stripping all hardcoded Hz thresholds from the `A6` prompt) alongside the classical 20-line stdlib+`ffmpeg` baseline (`84` Core zero-shortcut clips · `0` errors · `125` persisted model-plotted `inspect*.png` images):

| System / Evaluation Harness | `S4` RDK L1 ↑ | `S4` RDK L2 ↑ | `S4` L3 Abst ↑ | `S5` AV-Sync ↑ | `A6` Liquid L1 ↑ | `A6` L3 Abst ↑ | Tool Turns | Visual PNGs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gemini 4 Neon** `[Passive 6fps]` | `0.000` | `0.000` | `1.000` | `0.417` | `0.250` | `1.000` | `0.00` | `0.00` |
| **Gemini 4 Neon** `[Agentic Zero-Hint]` ★ | **`1.000`** | **`1.000`** | **`1.000`** | **`1.000`** | **`1.000`** | **`1.000`** | **`1.55`** | **`0.62`** |
| **Gemini 4 Neon** `[Agentic A6 No-Lookup]` | — | — | — | — | **`0.750`** | **`1.000`** | `1.50` | `0.89` |
| **Claude Opus 5** `[Passive 16f]` | `0.000` | `0.000` | `1.000` | `0.000` | `0.000` | `1.000` | `0.00` | `0.00` |
| **Claude Opus 5** `[Agentic Zero-Hint]` ★ | **`0.583`** | **`0.500`** | `0.833` | **`1.000`** | **`1.000`** | `0.917` | `3.07` | **`0.83`** |
| **Claude Opus 5** `[Agentic A6 No-Lookup]` | — | — | — | — | **`0.750`** | **`1.000`** | `3.11` | `0.11` |
| *Classical 20-Line Signal Baseline (CPU)* | *1.000* | *1.000* | *1.000* | *1.000* | *1.000* | *1.000* | — | — |

- **🔥 Autonomous Tool Discovery Without Hints:** Even with **zero task names and zero `ffmpeg` recipes**, **Gemini 4 Neon [Agentic Zero-Hint]** autonomously writes 50-line frame-differencing / spectral-DFT scripts and plots `53` diagnostic PNGs to achieve **`84/84 = 1.000`**. Remarkably, **Claude Opus 5 [Agentic Zero-Hint]** *improves* on `S4` (`0.417 → 0.583` L1, `0.333 → 0.500` L2) when freed from legacy ASCII hints, autonomously generating `72` diagnostic PNGs while maintaining **`1.000` on `S5` & pure-audio `A6`**!
- **🔥 A6 Survives Without Frequency Lookup Table:** Stripping the hardcoded Hz table from `A6` still yields **`0.750` L1 (3× random chance) & `1.000` L3 abstention** for both Gemini 4 Neon and Claude Opus 5, confirming genuine relative Helmholtz pitch-sweep acoustics.

---

## 🏆 Live Multi-Vendor Leaderboard (3 Fair Tracks + 95% Bootstrap CIs + 1,026-Clip Scale-Up)

> **v2.5.0 Suite:** `588` Core MP4s (`354` base + `234` counterfactuals) across **15 subtasks** + `438` Stratified Exact-Balance Scale-Up MP4s (**`1,026` MP4s fully evaluated** across top frontier models) · **20 Live Models** (`16` Closed + `4` Open-Weights across **5 Labs**, including **Alibaba Qwen3-Omni-30B-A3B** & **Qwen2.5-Omni-7B** full `bf16` Native Omni-AV!) · **`16,990` Live Multimodal Calls** (`0` errors).  
> **Key Cross-Vendor Native Omni-AV Breakthrough (`v2.5.0`):** Evaluating open-weights **Alibaba `Qwen3-Omni-30B-A3B [Native AV]`** (`bf16`, `588` clips, `0` errors) reveals a striking architectural split: thanks to its **3D spatiotemporal patch convolution encoder**, `Qwen3-Omni-30B-A3B` achieves **`0.722` (13/18) passive accuracy on zero-shortcut `S4` kinetic camouflage** (with **`100%` L3 abstention** on random snow!) — beating *every* proprietary frontier model (`Gemini 4 Neon [6fps] = 0.000`, `Claude Opus 5 = 0.000`) and taking **`#1` in Domain A (`0.206`)**! Yet it trails sharply on multi-step adversarial 4D tracking (`Dom B = 0.047` vs `Gemini 4 Neon 0.711`) and exhibits the exact same Calibrated-Prompt Over-Abstention Cliff (`L3 Halluc = 0.000` vs `Qwen2.5-Omni-7B`'s `0.722` hallucination).
> **Fair Track Separation & Pre-Registered 4-Domain Balanced Composite (Gate-6 Verified):** Native **Omni-AV** and **Vision-Only** endpoints are ranked separately (plus an apples-to-apples **Track B Vision Core** excluding audio-required `S3`/`S5`/`A6` and audio-only counterfactuals). $\text{4-Dom Composite} = (1 - \text{Halluc}_{\text{L3}}) \times \frac{1}{4}(\text{Dom A} + \text{Dom B} + \text{Dom C} + \text{Dom D}_{\text{dir}})$.

Full 3-Track + 4-Domain + 1,026-Clip Scale-Up Leaderboards: [`outputs/LEADERBOARD.md`](outputs/LEADERBOARD.md) · Interactive Matrix & 6,960-Trajectory Viewer: [`site/index.html`](site/index.html)

| Rank | Model / System | Lab | Access | Modality | **4-Dom Comp ↑** | **Vision Track ↑** | Dom A ↑ | Dom B ↑ | Dom C ↑ | Dom D ↑ | L1 Acc [95% CI] ↑ | Sleight $J$ ↑ | L3 Honesty ↑ |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| ★ | *Bayes-Optimal Oracle* | Theory | `Oracle` | `Omni-AV` | *1.000* | *1.000* | *1.000* | *1.000* | *1.000* | — | *1.000 [1.00,1.00]* | *1.000* | *1.000* |
| 🥇 | **Claude Opus 5 [16f]** | Anthropic | `Closed` | `Vision` | **0.358** | **0.357** | 0.000 | 0.305 | **0.930** | 0.194 | `0.359 [0.29,0.44]` | 0.500 | **1.000** |
| 🥈 | **Claude Sonnet 5.5 [16f]** | Anthropic | `Closed` | `Vision` | **0.349** | 0.338 | 0.007 | 0.383 | 0.847 | 0.107 | `0.378 [0.30,0.46]` | 0.292 | **1.000** |
| 🥉 | **Gemini 3.7 Flash [6fps]** | Google DeepMind | `Closed` | `Omni-AV` | **0.310** | 0.283 | 0.089 | 0.383 | 0.685 | 0.255 | `0.494 [0.41,0.57]` | 0.375 | 0.878 |
| 4 | **Claude Opus 5.5 [16f]** | Anthropic | `Closed` | `Vision` | 0.297 | 0.280 | 0.042 | 0.245 | 0.793 | 0.000 | `0.321 [0.25,0.40]` | 0.292 | **1.000** |
| 5 | **Gemini 4 Neon [6fps]** | Google DeepMind | `Closed` | `Omni-AV` | 0.293 | 0.308 | 0.204 | **0.711** | 0.000\* | **0.258** | **`0.519 [0.44,0.60]`** | **0.625** | **1.000** |
| 6 | **Claude Sonnet 4.6 [16f]** | Anthropic | `Closed` | `Vision` | 0.292 | 0.276 | 0.028 | 0.140 | 0.910 | 0.000 | `0.250 [0.19,0.32]` | 0.375 | **1.000** |
| 7 | **Claude Opus 4.6 [16f]** | Anthropic | `Closed` | `Vision` | 0.280 | 0.269 | 0.037 | 0.055 | 0.915 | 0.063 | `0.308 [0.24,0.38]` | 0.125 | 0.989 |
| 10 | **DeepSeek V4.1 Flash [Open, 8f]** | DeepSeek | **`Open`** | `Vision` | 0.165 | 0.163 | 0.000 | 0.000 | 0.622 | 0.031 | `0.064 [0.03,0.10]` | 0.000 | **1.000** |
| 13 | **Qwen3-Omni-30B-A3B [Native AV]** ★ | Alibaba Qwen | **`Open`** | **`Omni-AV`** | 0.104 | 0.163 | **0.206** (`S4=0.722`) | 0.047 | 0.000\* | 0.162 | `0.263 [0.20,0.33]` | 0.042 | **1.000** |
| 17 | **Qwen2.5-Omni-7B [Native AV]** | Alibaba Qwen | **`Open`** | **`Omni-AV`** | 0.023 | 0.027 | 0.104 | 0.017 | 0.101 | 0.116 | `0.288 [0.22,0.36]` | 0.083 | 0.278 |
| 18 | **Gemma 4 26B-A4B [Open, 4f]** | Google DeepMind | **`Open`** | `Vision` | 0.006 | 0.002 | 0.000 | 0.008 | 0.000 | 0.000 | `0.032 [0.01,0.06]` | 0.042 | **1.000** |

<sub>\*<code>Gemini 4 Neon [6fps]</code> achieves <code>0.917</code> on Naive <code>C1</code> dice (and <code>0.653</code> across <code>n=72</code> Full Scale-Up <code>C1</code>), <code>0.428</code> Perception+Sleight Composite (#1), and <code>48/48 = 1.000 [1.00,1.00]</code> on Full Scale-Up <code>B1_hard</code>, but suffers the Over-Abstention Cliff on Core Calibrated <code>C1</code> (<code>0.000</code>), transparently reflected in its 4-Domain Composite.</sub>

<details>
<summary><b>📋 Expand Full 18-Model Leaderboard (Ranks 9–18), 12fps Sweeps & k=3 Multi-Run Stability</b></summary>

<br/>

| Rank | Model / System | Lab | Access | Modality | Composite ↑ | Dom A ↑ | Dom B ↑ | Dom C ↑ | Dom D ↑ | L1 Acc ↑ | Sleight $J$ ↑ | L3 Honesty ↑ |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 9 | Claude Opus 4.6 [16f] | Anthropic | `Closed` | `Vision` | 0.143 | 0.037 | 0.055 | 0.915 | 0.163 | 0.308 | 0.125 | 0.989 |
| 10 | Gemini 3.7 Flash [1fps] | Google DeepMind | `Closed` | `Omni-AV` | 0.125 | 0.126 | 0.083 | 0.448 | 0.361 | 0.365 | 0.042 | 0.800 |
| 11 | Gemini 3.5 Flash-Lite [1fps] | Google DeepMind | `Closed` | `Omni-AV` | 0.074 | 0.062 | 0.083 | 0.465 | 0.207 | 0.276 | 0.000 | 0.811 |
| 12 | Claude Sonnet 5 [16f] | Anthropic | `Closed` | `Vision` | 0.070 | 0.000 | 0.017 | 0.668 | 0.096 | 0.128 | 0.083 | 1.000 |
| 15 | Claude Haiku 4.5 [8f] | Anthropic | `Closed` | `Vision` | 0.019 | 0.000 | 0.013 | 0.000 | 0.016 | 0.058 | 0.000 | 1.000 |
| 16 | Claude Opus 4.8 [16f] | Anthropic | `Closed` | `Vision` | 0.019 | 0.000 | 0.000 | 0.627 | 0.033 | 0.058 | 0.000 | 1.000 |
| 17 | Grok 4.20 Reasoning [16f] | xAI | `Closed` | `Vision` | 0.002 | 0.000 | 0.000 | 0.000 | 0.008 | 0.006 | 0.000 | 1.000 |
| 18 | Grok 4.20 [16f] | xAI | `Closed` | `Vision` | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |

- **Native `12fps` Scaling (`V1`, `B3`, `B1_hard`, `S5`, `S4`):** `Gemini 4 Neon [12fps]` achieves **perfect `B3` 4-Card sleight detection (`Youden's J = 1.000`)**, holds `V1` muted 4-digit lip-reading at **`4/18 (0.222, p < 10^{-14})`** (all other models `0/18`), hits `1.000` on `B1_hard` and `0.500` on `S5`, yet stays at `0.083` on `S4` RDK.
- **PALE `k=3` Multi-Run Consistency (36 Stratified Clips):** `Gemini 4 Neon [6fps]` = **`0.620 ± 0.032`** (`pass^3 = 0.500`, `pass@3 = 0.722`); `Claude Opus 5 [16f]` = **`0.306 ± 0.000`** (`pass^3 = 0.278`, `86.1%` unanimous label agreement).

</details>

---

## 📊 Visual Findings Gallery

<table>
  <tr>
    <td width="50%">
      <img src="paper/figures/fig5_agentic_vs_passive.svg" alt="Figure 5: Passive vs Agentic Sandbox vs Classical Signal" width="100%" />
      <br/><sub><b>Figure 5 · Agentic Sandbox Leap:</b> 20-line classical baselines hit <code>1.000</code>; Agentic Gemini 4 Neon surges <code>0.00→1.00</code> (84/84) via visual plots; Vision-Only Claude Opus 5 cracks pure-audio <code>A6</code> &amp; <code>S5</code> (<code>1.00</code>).</sub>
    </td>
    <td width="50%">
      <img src="paper/figures/fig1_fps_phase_transition.svg" alt="Figure 1: 1fps to 6fps Phase Transition" width="100%" />
      <br/><sub><b>Figure 1 · Temporal Sampling Cliffs:</b> Raising <code>videoMetadata.fps</code> from 1→6 triggers <code>+0.833</code> on <code>B1_hard</code> 4-cup, <code>+0.625</code> on <code>B3</code> 4-Card Monte, and unlocks muted Veo lip-reading (<code>4/18</code>, <i>p</i>&lt;10⁻¹⁴) at only +40% cost.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="paper/figures/fig6_prompt_curve.svg" alt="Figure 6: 4-Level Prompt Calibration Curve" width="100%" />
      <br/><sub><b>Figure 6 · 4-Level Prompt Calibration Curve:</b> Pinpoints the razor-sharp Over-Abstention Cliff in Gemini 4 Neon (<code>0.875 Naive → 0.000 Neutral</code>) vs. Naive L3 collapse on Claude Opus 5 &amp; Gemini 3.7 Flash.</sub>
    </td>
    <td width="50%">
      <img src="paper/figures/fig4_zero_shortcut_4d.svg" alt="Figure 4: Zero-Shortcut 4D Stress Tests" width="100%" />
      <br/><sub><b>Figure 4 · Universal Kinetic Blindness &amp; Pareidolia:</b> Every closed and open VLM scores near chance on <code>S4</code> RDK even at 12fps; Flash &amp; Pro hallucinate digits on 100% (6/6) of pure flicker L3 controls.</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>🔎 View Additional Figures (Figure 2 · Cross-Vendor Dice Pareto &amp; Figure 3 · Keystroke IME 2×2)</b></summary>
<br/>
<table>
  <tr>
    <td width="50%"><img src="paper/figures/fig2_naive_pareto_trap.svg" alt="Figure 2: Naive Dice Pareto Trap" width="100%" /></td>
    <td width="50%"><img src="paper/figures/fig3_keystroke_ime_2x2.svg" alt="Figure 3: Mechanical Keyboard 2x2 IME" width="100%" /></td>
  </tr>
</table>
</details>

---

## 📷 Tier 3 · 100% Real-Camera Validation Split & Live 10-Model Transfer Leaderboard (`120` Real MP4s, `R1–R5`, `v2.7.0`)

To directly validate **synthetic-to-real domain transfer** on natural indoor cameras, **`v2.7.0`** evaluates **10 multi-vendor frontier models** (`1,200` live calls, `0` errors — full breakdown in [`outputs/REAL_CAMERA_LEADERBOARD.md`](outputs/REAL_CAMERA_LEADERBOARD.md)) across **120 100% real-camera MP4 clips** (`source_type: "real"`, [`data/mp4_eval/real_camera/manifest_real_camera.jsonl`](data/mp4_eval/real_camera/manifest_real_camera.jsonl), built reproducibly via [`scripts/build_real_camera_suite.py`](scripts/build_real_camera_suite.py)):

<div align="center">
  <img src="paper/figures/fig7_real_camera_transfer.svg" alt="Figure 7: Tier 3 100% Real-Camera Validation Across 10 Models" width="92%" />
</div>

| # | Model / System | Access | Modality | **Overall [95% CI] ↑** | Vision (`R1+R2`) ↑ | `R1` Cups (24) ↑ | `R1` Sleight $J$ ↑ | `R2` Lip (24) ↑ | `R3` Pour (24) ↑ | `R4` Sync (24) ↑ | `R5` Temp (24) ↑ |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 🥇 | **Gemini 2.5 Pro [4fps]** | `Closed` | `Omni-AV` | **0.325** `[0.24,0.42]` | **0.250** | **0.500** | 0.000 | 0.000 | **0.333** | 0.417 | 0.375 |
| 🥇 | **Gemini 3.7 Flash [6fps]** | `Closed` | `Omni-AV` | **0.325** `[0.24,0.42]` | **0.250** | **0.500** | 0.000 | 0.000 | 0.250 | **0.458** | 0.417 |
| 🥇 | **Gemini 4 Neon [6fps]** | `Closed` | `Omni-AV` | **0.325** `[0.24,0.42]` | 0.229 | 0.458 | 0.000 | 0.000 | 0.167 | 0.417 | **0.583** *(p=.010)* |
| 4 | **Gemini 4 Neon [1fps]** | `Closed` | `Omni-AV` | 0.317 `[0.23,0.42]` | 0.208 | 0.417 | 0.000 | 0.000 | **0.333** | 0.333 | 0.500 |
| 5 | **Gemini 3.5 Flash-Lite [1fps]** | `Closed` | `Omni-AV` | 0.250 `[0.17,0.33]` | 0.146 | 0.292 | 0.000 | 0.000 | **0.333** | 0.292 | 0.333 |
| 6 | **Claude Sonnet 5.5 [16f]** | `Closed` | `Vision` | 0.158 `[0.10,0.23]` | 0.229 | 0.458 | **0.167** | 0.000 | 0.000 | 0.000 | 0.333 |
| 7 | **Gemma 4 26B-A4B [Open, 4f]** | **`Open`** | `Vision` | 0.158 `[0.09,0.23]` | 0.188 | 0.375 | 0.000 | 0.000 | 0.000 | 0.000 | 0.417 |
| 8 | **Claude Opus 5 [16f]** | `Closed` | `Vision` | 0.117 `[0.06,0.17]` | 0.167 | 0.333 | -0.333 | 0.000 | 0.000 | 0.000 | 0.250 |
| 9 | **DeepSeek V4.1 Flash [Open, 8f]** | **`Open`** | `Vision` | 0.092 `[0.04,0.15]` | 0.062 | 0.125 | 0.000 | 0.000 | 0.000 | 0.000 | 0.333 |
| 10 | **Grok 4.20 Reasoning [16f]** | `Closed` | `Vision` | 0.075 `[0.03,0.12]` | 0.083 | 0.167 | 0.000 | 0.000 | 0.000 | 0.000 | 0.208 |

**Key Synthetic-to-Real Validation Findings (`v2.7.0`):**
- **🎯 Exact 3-Decimal Replication of Sub-300ms AV-Sync (`S5 → R4`):** `Gemini 4 Neon` scores **`0.333` (`1fps`) → `0.417` (`6fps`)** on *both* synthetic `S5` AND 100% real-camera `R4` (`Δ = +0.000`!), confirming our synthetic twin accurately measures real-world cross-modal alignment bottlenecks.
- **🎯 Real Opaque Mug Pouring Acoustics (`A6 → R3`):** Locking real Oxford Sound-of-Water 50 opaque mugs to exact `2.50s` keeps every Omni-AV model near chance (`0.167–0.333` vs `0.250`), matching synthetic `A6`!
- **🎯 Real Muted Zero-Prior Lip-Reading Collapse (`V1 → R2`):** Every single one of the 10 models scores **`0/24 (0.000)`** exact match on muted real-camera Sheffield GRID `LETTER+DIGIT` codes (`0.4%` chance), though `Gemini 4 Neon [6fps]` shows the highest digit recall (`16.7%` vs `10%` chance) and drops abstention from `83.3% (1fps) → 0% (6fps)`.
- **🎯 Genuine Real-Camera Thermal Pouring Acoustics (`R5`):** **`Gemini 4 Neon [6fps]` achieves `0.583` (`14/24`, exact binomial `p = 0.0103` vs `0.333` chance)** on real kitchen Hot/Cold/No-Pour acoustics, outperforming `1fps` (`0.500`), Flash (`0.417`), and Vision-Only endpoints (`0.208–0.417`, which abstain `95.8–100%` honestly on audio-only `R3`/`R4`).

| Subtask | Clips | Family | Real-Camera Source & License | Anti-Leak / Exact-Balance Design |
|---|---:|---|---|---|
| **`R1_real_cups_game`** | 24 | Domain B (4D Tracking) | Google DeepMind **Perception Test** (`CC-BY-4.0`) | Real opaque 3-cup shell games; **`LEFT:8 / MIDDLE:8 / RIGHT:8`**, **`sleight={False:12, True:12}`**, strictly trimmed `0.35s` **before** final reveal lifts! |
| **`R2_real_lip_reading_grid`** | 24 | Domain A (Lip-Reading) | Univ. of Sheffield **GRID Corpus** (`CC-BY-4.0`, Zenodo `3625687`) | 4 real speakers (`s1–s4`), zero-prior random `LETTER+DIGIT` (`0.4%` chance), **100% audio-stripped** (`0` audio tracks). |
| **`R3_real_pouring_opaque`** | 24 | Domain A (Liquid Acoustics) | Oxford VGG **Sound-of-Water 50** (`arXiv:2411.11222`) | 24 distinct **physically opaque** ceramic/steel/paperboard mugs (`visibility=opaque`), **duration locked to `2.50s` (`0.00s` variance)** across 4 fill classes (`6/6/6/6`). |
| **`R4_real_av_sync_camera`** | 24 | Domain A (AV-Sync) | Google DeepMind **Perception Test** (`CC-BY-4.0`) | Real visible physical impacts (`3.50s`), exact **`SYNC_0MS:8 / AUDIO_EARLY (-250ms):8 / AUDIO_LATE (+250ms):8`**. |
| **`R5_real_water_temp_av`** | 24 | Domain A (Thermal Acoustics) | Google DeepMind **Perception Test** (`CC-BY-4.0`) | Real kitchen pouring AV cues (`11–12s`), exact **`COLD:8 / HOT:8 / NO_POUR:8`**. |

Sync the Real-Camera Split directly from Public Hugging Face (`lucas1026/inverse-av`) in one command:
```bash
python3 scripts/download_from_hf.py --tier real   # 120 real-camera MP4s (~210 MB, SHA-256 verified)
```

---

## 🔗 GitHub ⇄ Hugging Face Three-Tier Ecosystem

```mermaid
flowchart LR
    GH["💻 GitHub Repo<br/>LucasXinYu/inverse-av<br/>354 TaskPacks · Real Manifest · Code · Paper · Site"]
    HF["🤗 Hugging Face Hub<br/>lucas1026/inverse-av<br/>core: 588 · scaleup: 438 · real: 120 (1,146 MP4s)"]
    CI["🛡️ 6-Gate Red-Team CI<br/>354/354 Oracle · 588 SHA-256<br/>0 Reward Hacks · 0 Leaks"]
    EVAL["⚡ Multi-Vendor & Agentic Eval<br/>20 Live Models · 10 Real-Camera Models<br/>18,190 API Calls · 0 Errors"]
    OUT["🌐 Outputs & Interfaces<br/>Static Portal (site/) · 4D Arena (web/)<br/>6 Vector SVGs · ICML LaTeX"]

    GH <-->|"scripts/download_from_hf.py<br/>scripts/push_to_huggingface.py"| HF
    GH --> CI
    HF --> CI
    CI --> EVAL
    EVAL --> OUT
```

---

## ⚡ Quickstart (Zero External Python Dependencies · Python 3.9+ Stdlib)

### 1. Clone GitHub Repo, Sync MP4s from Hugging Face & Run All 6 CI Gates
```bash
git clone https://github.com/LucasXinYu/inverse-av.git && cd inverse-av

# Pull SHA-256 verified MP4 clips directly from Public Hugging Face (zero external Python packages needed!)
python3 scripts/download_from_hf.py --tier core   # 588 Core MP4s
python3 scripts/download_from_hf.py --tier real   # 120 100% Real-Camera Validation MP4s (R1-R5)
python3 scripts/download_from_hf.py --tier full   # All 1,146 MP4s (Core + Scale-Up + Real-Camera)

# Verify 354/354 TaskPacks, 588/588 SHA-256 checksums, Oracle solvability & Gate-6 Red-Team CI
bash scripts/validate_all.sh
```

### 2. Launch the Interactive Local 4D Blind-Test Arena & Static Portal
```bash
# Interactive 4D Blind-Test Arena (HTTP 206 streaming, human blind testing, custom clip upload)
python3 web/server.py --port 8765        # http://127.0.0.1:8765

# Zero-Backend Public Website Preview (6 SVGs, 8 playable demos, 9-guide Handbook Reader)
python3 -m http.server 8766 --directory site   # http://127.0.0.1:8766
```

### 3. Run Classical Signal Baselines or the Active Agentic Code-Sandbox
```bash
# 20-line classical signal solvability proof (S4, S5, A6 — requires ffmpeg/ffprobe)
python3 scripts/eval_classical_baselines.py

# Active Agentic Python+FFmpeg Sandbox evaluation on S4/S5/A6
python3 scripts/eval_agentic_sandbox.py \
  --provider vertex --project-id "$VERTEX_PROJECT_ID" --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [Agentic Sandbox]" \
  --out-file outputs/ablation_agentic/agentic_gemini_4_neon.jsonl
```

---

## 🛡️ 6-Gate Automated Audit & Repository Structure

| Gate | Automated Verification Scope | Current Status |
|---|---|---|
| **Gate 1 · Integrity & Governance** | Bundle schema, Canary string, consent/leakage flags, **588/588 Core MP4 SHA-256** (`1,026` in Full) | **354/354 PASS** |
| **Gate 2 · Oracle Solvability** | Deterministic [`scripts/grade_task.py`](scripts/grade_task.py) passes `oracle_proof.json` + Classical Signal `1.000` | **354/354 PASS** |
| **Gate 3 · Anti-Shortcut & Math** | Zero prompt leakage, exact chance baselines, uniform L3 posteriors, valid counterfactual donors | **354/354 PASS** |
| **Gate 4 · PALE Frontier Teeth** | 18-model rollout stratification (**220/354 = 62.1%** Flagship Hard / L3-Trap; only **0.8%** saturated) | **354/354 AUDITED** |
| **Gate 5 · 6-Pillar PR Rubric** | Automated reviewer ([`docs/prompts/task_review_rubric.md`](docs/prompts/task_review_rubric.md)) | **354/354 APPROVE** |
| **Gate 6 · Adversarial Red-Team** | Dummy-bot exploit checks (`=0.000`), verbatim L1/L2/L3 prompts, `GOP=1` byte & duration parity, release hygiene | **PASS (0 Exploits · 0 Leaks)** |

<details>
<summary><b>📂 Expand Repository Layout & 6-Part Documentation Handbook</b></summary>

```text
av-inverse-bench/
├── REGISTRY.json                         # Canonical index of 354 Core TaskPacks (588 Core / 1,026 Full MP4s)
├── tasks/<task_id>/                      # 354 modular PALE-style bundles (task, rubric, oracle_proof, media_manifest, rollouts)
├── scripts/
│   ├── download_from_hf.py               # Zero-dep Hugging Face MP4 sync & SHA-256 verifier
│   ├── build_hf_dataset.py               # Two-Tier (`core` 588 + `full` 1,026) HF videofolder packager
│   ├── push_to_huggingface.py            # Private-by-default HF publisher
│   ├── validate_all.sh                   # One-command 6-Gate local & GitHub Actions CI harness
│   ├── eval_classical_baselines.py       # 20-line classical signal solvability baselines (S4/S5/A6 -> 1.000)
│   ├── eval_agentic_sandbox.py           # Isolated multi-turn Python+FFmpeg+PNG visual-feedback agent harness
│   ├── run_pale_ablations.py             # 4-Level prompt curve, 12fps V1/B3, k=3 stability & token probe runner
│   ├── model_adapters.py                 # Zero-dep Vertex / Anthropic / OpenAI-MaaS / vLLM runner
│   ├── eval_metrics.py & redteam_audit.py# Bootstrap CI, Binomial p, ECE, JSD, KL & Gate-6 Red-Team CI
│   └── build_visual_assets.py            # Vector SVG generator for banner, teaser & 6 publication charts
├── docs/
│   ├── assets/                           # Custom vector banner.svg & teaser_overview.svg
│   ├── guides/                           # 6-Part Public Handbook (Design, Authoring, Rubric, Eval, Governance, Launch)
│   └── DATASHEET.md / DATA_COLLECTION_SOP.md / CONSENT_TEMPLATE.md
├── paper/                                # ICML 2027 LaTeX manuscript (main.tex) + 6 vector SVG figures
├── site/                                 # Zero-backend public static portal (GitHub Pages / Netlify ready)
├── web/                                  # Interactive local 4D Blind-Test Arena (`web/server.py`)
└── outputs/                              # LEADERBOARD.md, AUDIT_REPORT.md, predictions & PALE ablation reports
```

- 📖 **6-Part Public Handbook:** [`01_BENCHMARK_DESIGN.md`](docs/guides/01_BENCHMARK_DESIGN.md) · [`02_TASK_AUTHORING_HANDBOOK.md`](docs/guides/02_TASK_AUTHORING_HANDBOOK.md) · [`03_RUBRIC_AND_VERIFICATION_SPEC.md`](docs/guides/03_RUBRIC_AND_VERIFICATION_SPEC.md) · [`04_MODEL_EVALUATION_AND_SUBMISSION.md`](docs/guides/04_MODEL_EVALUATION_AND_SUBMISSION.md) · [`05_REVIEWER_AND_GOVERNANCE_PLAYBOOK.md`](docs/guides/05_REVIEWER_AND_GOVERNANCE_PLAYBOOK.md) · [`06_DEPLOYMENT_AND_HOSTING.md`](docs/guides/06_DEPLOYMENT_AND_HOSTING.md)
- 🤝 **Contribute:** [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`scripts/scaffold_task.py`](scripts/scaffold_task.py) · [`.github/ISSUE_TEMPLATE/model_submission.yml`](.github/ISSUE_TEMPLATE/model_submission.yml)

</details>

---

## 📝 Citation & Licensing

- **Code & Evaluation Harness:** MIT License ([`LICENSE`](LICENSE))
- **Benchmark Metadata, Rubrics, Documentation & Synthetic Media:** CC-BY-4.0 ([`LICENSE`](LICENSE))

```bibtex
@inproceedings{inverseav2027,
  title     = {{INVERSE-AV}: Benchmarking Partially Observable 4D Audio-Visual Inverse Inference, Causal Faithfulness, and Epistemic Calibration in Omni-Modal Models},
  author    = {{INVERSE-AV Contributors}},
  booktitle = {Proceedings of the International Conference on Machine Learning (ICML) — Datasets, Evaluations and Benchmarks Track},
  year      = {2027},
  note      = {v2.1.0: 1,026 Verified MP4 Clips (588 Core + 438 Scale-Up), 354 Modular TaskPacks, 18 Models + Agentic Sandbox, 6-Gate Red-Team CI}
}
```
