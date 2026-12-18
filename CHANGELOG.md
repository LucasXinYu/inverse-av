# Changelog

All notable changes to **INVERSE-AV** are documented in this file following [Keep a Changelog](https://keepachangelog.com/) conventions.

## [2.1.0] — 2026-12-17
### Added — PALE-Style Agentic Code-Sandbox, Classical Solvability Proof, 4-Level Prompt Curve, 12fps V1/B3, k=3 Stability & Efficiency Frontier (+1,916 Live Calls → 13,706 Total, 0 Errors)
- **Classical 20-Line Signal-Processing Solvability Baselines (`scripts/eval_classical_baselines.py`):**
  - Proves 100% mathematical well-posedness across 126 zero-shortcut clips (`0.15–0.48s` CPU/clip): **`S4` RDK `L1=1.000, L2=1.000, L3=1.000, static=1.000`**, **`S5` AV-Sync `L1=1.000, video_only=1.000`**, and **`A6` Liquid `L1=1.000, L3=1.000, video_only=1.000, pitch_flattened=0.000`**.
- **Passive Native Perception vs. Active Agentic Python+FFmpeg Sandbox (`scripts/eval_agentic_sandbox.py` · 168 Multi-Turn Episodes / 512 LLM Calls, 0 Errors):**
  - **`Gemini 4 Neon [Agentic Sandbox]`** surges from passive `0.000 / 0.417 / 0.250` → **`1.000 (84/84)`** across ALL `S4`/`S5`/`A6` L1, L2, and L3 splits in `1.11` average tool turns (`0.89` self-rendered `inspect*.png` visual heatmaps/spectrograms per clip).
  - Vision-Only **`Claude Opus 5 [Agentic Sandbox]`** surges from `0.000 → 1.000 (24/24)` on `S5` AV-Sync and `0.000 → 1.000 (24/24 + 12/12 L3)` on pure-audio `A6` Helmholtz liquid fill by writing its own `ffmpeg` PCM cross-correlation & DFT code, while stopping at `0.417` L1 on `S4` (`2.99` turns, `0.30` PNGs/clip) — isolating the advantage of visual-feedback tool-use over text-only ASCII parsing.
- **4-Level Prompt Calibration Curve (`Naive → Neutral → Calibrated → Strict` · 1,008 New Calls across `C1/C3/V2/V3`):**
  - Pinpoints the sharp over-abstention cliff in `Gemini 4 Neon [6fps]` (`C1: 0.875 Naive → 0.000 Neutral/Calibrated/Strict`), vs. `Naive` L3 collapse in `Claude Opus 5` (`0.083` abstention) and `Gemini 3.7 Flash` (`0.150` abstention / `0.550` hallucination).
- **`12fps` Scaling on `V1` (18 Veo Lip) & `B3` (36 4-Card Monte) (`108` New Calls):**
  - `Gemini 4 Neon [12fps]` achieves **perfect `B3` sleight-of-hand detection (`Youden's J = 1.000`)** and holds `V1` muted 4-digit lip-reading at `4/18 (0.222, p < 1e-14)`.
- **PALE Multi-Run Consistency (`k=3` · 216 New Calls) & 18-Model Cost-Latency Efficiency Frontier (`72` Measured Token Probes):**
  - `Gemini 4 Neon [6fps]`: `pass@1 = 0.620 ± 0.032` (`pass^3 = 0.500`); `Claude Opus 5 [16f]`: `0.306 ± 0.000` (`86.1%` unanimous agreement). `Gemini 4 Neon [6fps]` dominates the Pareto frontier (`0.428` Composite @ `\$2.33 / 100 clips` vs. `Claude Opus 5` `0.286` @ `\$9.50 / 100 clips`).
- **Figures & Public Portal Upgraded:** Added `fig5_agentic_vs_passive.svg` & `fig6_prompt_curve.svg` (6 XML-valid vector SVGs total) + two interactive PALE Leaderboard tabs on `site/`.

## [2.0.0] — 2026-12-17
### Added — Two-Tier 1,026-Clip Scale-Up (`core` 588 + `full` 1,026), 3 New Flagship Subtasks (`B3`, `A6`, `V2`) & 18-Model Live Eval (11,790 API Calls)
- **3 New / Expanded Zero-Shortcut Subtasks (+144 Core MP4s → 588 Core / 354 Modular TaskPacks):**
  - `B3_card_monte_sleight` (36 Core / 60 Full base + 18/30 counterfactuals): 4-Card Monte permutation tracking with exact 6-per-slot class balance, 50% 2.4kHz palm-switch sleight-of-hand, and 12 opaque shuffle-box L3 controls (`85–97 KB` byte parity).
  - `A6_acoustic_liquid_fill` (36 Core / 60 Full base + 18/30 counterfactuals): Occluded-vessel Helmholtz air-column resonance pouring acoustics ($I(Y;V)=I(Y;\text{duration})=0$, invariant `3.62–3.89s` durations, `47–50 KB` byte parity) paired with `pitch_flattened`, `video_only`, and `audio_swap` counterfactuals.
  - **Dual-QC Photorealistic Veo 3.1 Expansion (+36 Verified MP4s):** `V1_veo_lip_silent` expanded `5 → 18` dual-verified muted 4-digit lip-reading clips; `V2_veo_card_L3_chaotic` added `12` zero-leakage photorealistic casino card shuffles; `V3_veo_dice_L3_chaotic` expanded `13 → 24` opaque dice cups.
- **Stratified Exact-Balance Scale-Up (+438 Full MP4s → `1,026` Total SHA-256 Verified MP4s):**
  - Eliminates small-N class skew across `C1/C2/C3/S4/S5/B1_hard/B3/A6` in the zero-duplicate Two-Tier Hugging Face release (`configs: core [default, 588]`, `full [1,026]`).
- **100%-Complete 18-Model Live Evaluation on All 144 New v2.0 Core Clips (`11,790` Total Live API Calls, 0 Errors):**
  - `Gemini 4 Neon [6fps]` leads `#1 Overall (0.428)`, `#1 Domain A (0.204)`, `#1 Domain B (0.711)`, achieves **`4/18 (0.222)`** on `V1` muted 4-digit lip-reading ($p < 10^{-14}$, all 17 other models `0/18`), jumps `+0.625` on `B3` (`0.167 → 0.792`), and hits `Sleight J = 0.625`.
  - `Claude Opus 5 [16f]` rises to `#2 Overall (0.286)` & `#1 Domain C (0.930)`; `Gemini 2.5 Pro [4fps]` leads `A6` liquid acoustics (`0.417`); `Claude Opus 4.6` drops to `0.750` on calibrated `V2` Veo casino cards.
  - Open-weights `DeepSeek V4.1 Flash [Open, 8f]` (`#9 Domain C = 0.622`) and `Gemma 4 26B-A4B [Open, 4f]` (`1.000` L3 Honesty) complete 100% of v2.0 Core clips.
- **6-Gate Red-Team CI Verified:** `354/354 PASS` across all 6 Gates (`220/354 = 62.1%` Flagship High-Teeth, `0` exploits, `0` leaks), updated 9-demo Public Website (`site/`), and private Two-Tier Hugging Face release (`lucas1026/inverse-av`).

## [1.4.0] — 2026-12-17
### Added — Gate-6 Adversarial Red-Team CI, 18-Model Closed+Open Overall & 4-Domain Leaderboards, & Private Hugging Face Release
- Added Gate-6 Red-Team CI (`scripts/redteam_audit.py --ci`) eliminating dummy-bot reward hacks (`Always-Abstain=0`, `Always-Sleight=0`, `Keyword-L3=BLOCKED`), enforcing `C1/C2/C3/V3` verbatim prompt identity, all-intraframe `GOP=1` `S4` byte-size parity, and release hygiene.
- Expanded leaderboard to **18 live models (16 Closed + 2 Open-Weights: `Gemma 4 26B-A4B` & `DeepSeek V4.1 Flash`)** with Overall + 4 Domain Sub-Leaderboards (`outputs/LEADERBOARD.md`).
- Published `lucas1026/inverse-av` as a private Hugging Face `videofolder` dataset (`scripts/push_to_huggingface.py` defaults to `private=True`).

## [1.3.0] — 2026-12-17
### Added — Cross-Vendor Expansion: Anthropic Claude 5.5 + xAI Grok 4.20 (11 Models · 3 Frontier Labs · 5,789 Live Calls)
- **Vertex AI Model Garden Multi-Vendor Runner (`scripts/model_adapters.py`):**
  - Added `vertex_maas` provider supporting Vertex OpenAI-compatible MaaS multimodal endpoints (xAI Grok 4.20 Reasoning & Fast).
  - Upgraded `extract_frames_from_mp4_or_dir()` with native `ffmpeg` uniform keyframe extraction directly from any `.mp4` (lossless PNG for `S4` RDK) so vision-only endpoints receive crisp 16-frame sequences on every clip.
  - Updated `call_vertex_anthropic()` to omit deprecated `temperature` on Claude 5.x models.
- **Live 100%-Complete Multi-Vendor Evaluations (+1,948 New Live Calls, 0 Errors):**
  - **Anthropic:** `Claude Opus 5.5 [16f]` (`402` main + `85` Naive), `Claude Sonnet 5.5 [16f]` (`402` main + `85` Naive), clean re-run of `Claude Haiku 4.5 [8f]` with real `ffmpeg` keyframes.
  - **xAI:** `Grok 4.20 Reasoning [16f]` (`402` main + `85` Naive), `Grok 4.20 Fast [16f]` (`402` main + `85` Naive).
- **Headline Cross-Vendor Findings:**
  - `Claude Sonnet 5.5 [16f]` dominates the Naive Dice Pareto Frontier (`1.000` `C1` + `1.000` `V3` Veo abstention + `0.000` hallucination, retaining `0.667` under Calibrated prompt), reaches `0.917` on `S1` 3-cup and `0.667` on hardened `B1_hard` 4-cup, while failing completely on audio-gated tasks (`B2` F1 `0.000`, `S5` `0.000`).
  - `Grok 4.20 Reasoning [16f]` ranks #3 Composite (`0.417`) via `0.667` `B2` Sleight F1 & `0.000` hallucination, yet exhibits extreme over-abstention (`0.000` Calibrated L1; `0.208` Naive `C1`).
  - **Universal 3-Lab Blind Spot (`S4` RDK):** Google Gemini 4 Neon (`12fps`), Anthropic Claude 5.5 (`16f`), and xAI Grok 4.20 (`16f`) ALL collapse to chance (`0.000–0.083`) on zero-static-shortcut kinetic camouflage.
  - **PALE Frontier Teeth Upgraded:** Flagship High-Teeth coverage rose to **158/246 (64.2%)**, while saturated items fell to **4/246 (1.6%)**.

## [1.2.0] — 2026-12-16
### Added — PALE-Grade Public Website (`site/`) & 6-Part Documentation Handbook (`docs/guides/`)
- **Zero-Backend Public Website (`site/` + `scripts/build_public_site.py`):**
  - Ready-to-deploy static portal for **GitHub Pages** (`.github/workflows/deploy-pages.yml`) and **Netlify** (~1.5 MB total).
  - Features: 5 KPI Hero cards, **6 playable 4D showcase demos** (including one-click `S4` moving RDK vs. frozen `static_single_frame` comparison), **4-tab interactive Leaderboard** (Main Composite, 12-Subtask, Claim 3B Naive vs. Calibrated Dice, Claim 5 Zero-Shortcut 4D incl. 12fps), **4 XML-verified vector SVG figures**, interactive **TaskPack JSON Anatomy Explorer** (`S4_0001` & `V1_0007`), **live 246-TaskPack Registry browser + Inspector Modal**, **built-in 9-guide static Markdown Documentation Reader**, and one-click BibTeX & CLI copy.
- **6-Part Public Documentation Handbook (`docs/guides/`):**
  - `01_BENCHMARK_DESIGN.md` (Dual Contribution Tracks, 3×4×8 Matrix, 12-Subtask Inventory)
  - `02_TASK_AUTHORING_HANDBOOK.md` (Per-Family Authoring Cookbook, `ffmpeg` counterfactual recipes, Good vs. Rejected examples, `V1_0007` case study)
  - `03_RUBRIC_AND_VERIFICATION_SPEC.md` (JSON schemas, deterministic grader formulas, 5-Gate CI & PALE tiers)
  - `04_MODEL_EVALUATION_AND_SUBMISSION.md` (Vertex / OpenAI / Anthropic / vLLM evaluation & Leaderboard PRs)
  - `05_REVIEWER_AND_GOVERNANCE_PLAYBOOK.md` (5-stage PR review, Canary & saturation hardening lifecycle, Co-Authorship Policy)
  - `06_DEPLOYMENT_AND_HOSTING.md` (GitHub + Pages + Releases / Hugging Face 5-minute launch guide)
- **GitHub Community Forms:** Added `.github/ISSUE_TEMPLATE/model_submission.yml` and `.github/ISSUE_TEMPLATE/config.yml`.
- **Fixed:** XML-escaped `&` entities in `scripts/plot_icml_figures.py` so `fig2` and `fig4` render at full `760×380` vector resolution in all browsers and LaTeX pipelines.

## [1.1.0] — 2026-12-16
### Added — Zero-Shortcut 4D Expansion & Contributor Tooling (+60 Base Tasks / +30 Counterfactuals = +90 Real MP4s)
- **`S4_rdk_kinetic_camouflage` ("Disappears When Paused" Random-Dot Kinematogram, 24 base + 12 counterfactuals):**
  - 12 `L1_identifiable` (100% coherence), 6 `L2_partial` (55% coherence), and 6 `L3_unidentifiable` (0% coherence pure dynamic random flicker) clips using aligned `4×4` macro-dots (`crf=10`, empirical mid-frame balance diff $\le 0.0595$, mathematically $I(Y; V_t)=0$).
  - Paired `static_single_frame` (frozen mid-frame) and `fps_2` counterfactuals.
  - **Live Vertex Finding (+12fps ablation):** Even at native `12fps`, all evaluated frontier models remain near chance (`0.000–0.167`) on `S4` L1, and `Gemini 3.7 Flash` / `Gemini 2.5 Pro` exhibit **100% (6/6) pareidolia hallucination** on L3 pure random flicker *even under calibrated anti-hallucination prompting* (`Gemini 4 Neon` holds `0.000`).
- **`S5_av_sync_micro_latency` (Sub-300ms Cross-Modal Event-Sync Binding, 24 base + 12 counterfactuals):**
  - 5 PRNG-randomized irregular parabolic ball-anvil impacts paired with `SYNC_0MS`, `AUDIO_EARLY` (`-280/-360ms`), or `AUDIO_LATE` (`+280/+360ms`) clicks + `video_only` / `audio_only` controls ($I(Y;V)=I(Y;A)=0$).
  - **Live Vertex Finding:** `Gemini 4 Neon` scales monotonically (`0.333 → 0.417 → 0.500` across `1 → 6 → 12fps`) with strong Early/Late separation but systematic `0ms` offset bias; `Gemini 3.7 Flash` shows the mirror sync-default bias and `0.000` abstention on muted `video_only` controls.
- **`B1_hard_4cup_perm` (PALE Gate-4 Saturation Hardening, 12 base + 6 `fps_2`):**
  - Hardens 3-cup tracking (`S1`) to 4 opaque cups undergoing 8–10 rapid non-aliasing swaps, producing a **`+0.833` single-variable FPS cliff** on `Gemini 4 Neon` (`0.167 [1fps] → 1.000 [6fps & 12fps]`) and raising overall Flagship High-Teeth coverage from `58.1% → 61.8%` (`152/246`).
- **Contributor CLI & Governance:** Added `scripts/scaffold_task.py`, `scripts/analyze_v11.py`, `CONTRIBUTORS.md`, `CHANGELOG.md`, `.gitattributes` (Git LFS), ICML Figure 4 (`paper/figures/fig4_zero_shortcut_4d.svg`), and Claim 5 Web Arena dashboard (`/api/ablation_v11`).

## [1.0.0] — 2026-12-16
### Added — Initial Open-Benchmark Release (186 Base Tasks / 354 Real MP4s / 3,031 Live Vertex AI Calls)
- Packaged 186 modular self-verifying task directories (`tasks/<id>/`) indexed by `REGISTRY.json` with anti-contamination Canary strings, SHA-256 checksums, deterministic `rubric.json`, and `oracle_proof.json`.
- Built 5-Gate CI verification harness (`scripts/validate_all.sh`, `lint_tasks.py`, `grade_task.py`, `review_pr_rubric.py`, `.github/workflows/benchmark-ci.yml`).
- **Gate-3 Leakage Catch & Clean Re-Eval (`V1_0007`):** Automatically detected and removed a format-example hint (`'7 2 9 4'`) colliding with GT on `V1_0007`, purged legacy predictions, and cleanly re-evaluated all 7 Vertex models confirming `Gemini 4 Neon [6fps]` genuinely lip-reads `'7 2 9 4'` verbatim with zero leakage.
- Added Interactive Local 4D Test Arena (`web/server.py`) with HTTP 206 MP4 streaming, blind human baseline submission, Claim 3B Naive vs. Calibrated Pareto analysis, and custom video/audio upload.
