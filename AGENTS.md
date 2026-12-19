# AGENTS.md — Continuation & Handoff Guide for AI Coding Agents

> **Purpose:** This file gives any AI coding agent (Antigravity, Claude Code, Codex, Cursor, Gemini CLI, etc.) on a **fresh computer with zero prior conversation context** an exact map of what has already been built in **INVERSE-AV**, what remains to be done, and the exact commands and guardrails to continue seamlessly.

---

## 1. Project Identity & Live Links

- **Benchmark Name:** **INVERSE-AV** (*4D Audio-Visual Inverse Inference, Adversarial Tracking & Epistemic Calibration Benchmark*, targeting **ICML 2027 Datasets, Evaluations and Benchmarks Track**).
- **Current Release:** `v2.7.0`
- **GitHub Repository (PUBLIC — Code, Metadata, 354 TaskPacks, Real-Camera Manifest & 10-Model Real Eval, Predictions, Static Portal, Paper):**
  - `https://github.com/LucasXinYu/inverse-av`
- **Live GitHub Pages Portal:**
  - `https://lucasxinyu.github.io/inverse-av/`
- **Hugging Face Dataset (PUBLIC — Canonical 1,146 SHA-256 Verified MP4 Clips: 588 Core + 438 Scale-Up + 120 Real-Camera):**
  - `https://huggingface.co/datasets/lucas1026/inverse-av`
- **Active GitHub TODO Issues (What Remains for Next-Session Work):**
  - **Issue #1 (Real-Camera Videos & Eval):** `https://github.com/LucasXinYu/inverse-av/issues/1` *(120 open-licensed real-camera MP4s `R1–R5` are ALREADY built, visually QC'd, uploaded to HF, AND live-evaluated across 10 multi-vendor frontier models = 1,200 calls, 0 errors! Remaining optional items: evaluate `Qwen3-Omni-30B-A3B` / `GPT-4o-Audio` on `R1–R5`, or add smartphone-recorded real dice `C1–C3` / keyboard `S3` clips)*
  - **Issue #2 (Human Baseline):** `https://github.com/LucasXinYu/inverse-av/issues/2`

---

## 2. Fresh-Machine Bootstrap (Run First on Any New Laptop / Server)

GitHub intentionally excludes heavy `.mp4` binaries (`.gitignore`) and hosts all **1,146** verified MP4s publicly on Hugging Face (`lucas1026/inverse-av`). On a brand-new machine with only `git` and `python3` (3.9+ stdlib, zero pip dependencies required for core CI/portal/download):

```bash
# 1. Clone the repository
git clone https://github.com/LucasXinYu/inverse-av.git
cd inverse-av

# 2. Download & SHA-256 verify MP4 clips anonymously from Public Hugging Face (pure Python stdlib!)
#    --tier core : 588 Core MP4s (~110 MB)
#    --tier real : 120 100% Real-Camera Validation MP4s R1-R5 (~210 MB)
#    --tier full : All 1,146 MP4s (~405 MB = 588 Core + 438 Scale-Up + 120 Real-Camera)
python3 scripts/download_from_hf.py --tier full

# 3. Run the full 6-Gate CI verification suite (Structure, Canary, SHA-256, Oracle, PR Rubric, Red-Team Leak Audit)
bash scripts/validate_all.sh

# 4. Launch local interactive previews
python3 -m http.server 8766 --bind 127.0.0.1 --directory site   # Static Portal + Terminal-Bench 4 Trajectory Viewer
python3 web/server.py --port 8765                               # 4D Blind-Test Arena + /api/human_deck Human Quiz
```

---

## 3. Exact Current Progress (`v2.7.0` — What Is ALREADY 100% Completed)

Do **NOT** redo any of the following — they are complete, audited, and verified by all 6 CI gates:

1. **Three-Tier Audio-Visual Dataset (`1,146` SHA-256 Verified Real H.264+AAC MP4s):**
   - **Tier 1 · Core Suite (`588` MP4s = `354` Base TaskPacks + `234` Paired `ffmpeg` Counterfactuals)** across **4 Domains** & **15 Subtasks**:
     - **Domain A (Kinematic-Acoustic & Zero-Shortcut 4D):** `V1_veo_lip_silent`, `S0_synth_pen_occluded`, `S3_synth_keystroke_acoustic`, `S4_rdk_kinetic_camouflage`, `S5_av_sync_micro_latency`, `A6_acoustic_liquid_fill`
     - **Domain B (Adversarial 4D Tracking & Sleight-of-Hand):** `S1_synth_cup_perm`, `B1_hard_4cup_perm`, `B2_sleight_of_hand`, `B3_card_monte_sleight`
     - **Domain C (Stochastic Physics & Epistemic Calibration L1/L2/L3):** `C1_dice_L1_identifiable`, `C2_dice_L2_partial`, `C3_dice_L3_chaotic`, `V2_veo_card_L3_chaotic`, `V3_veo_dice_L3_chaotic`
     - **Domain D (Cross-Modal Causal Faithfulness):** 9 paired `ffmpeg` counterfactual edits (`audio_only`, `video_only`, `audio_swap`, `desync_300ms`, `fps_2`, `static_single_frame`, `pitch_flattened`, `delimiters_masked`, `timbre_equalized`).
   - **Tier 2 · Stratified Exact-Balance Scale-Up (`438` additional MP4s)** in `data/mp4_eval/v20_expansion/manifest_v20_scaleup_*.jsonl`.
   - **Tier 3 · 100% Real-Camera Validation Split (`120` Real MP4s, `R1–R5`, `source_type: "real"` — LIVE EVALUATED ACROSS 10 FRONTIER MODELS!):** Built reproducibly by `scripts/build_real_camera_suite.py` (`data/mp4_eval/real_camera/manifest_real_camera.jsonl` + hosted on HF at `data/real_camera/clips/R*.mp4`), scored by `scripts/eval_real_camera.py` -> `outputs/REAL_CAMERA_LEADERBOARD.md` + `outputs/predictions_real/real_camera_summary.json` + `paper/figures/fig7_real_camera_transfer.svg`:
     - **10 Multi-Vendor Models Evaluated (`1,200/1,200`, `0` errors):** `Gemini 2.5 Pro [4fps]` (`0.325`), `Gemini 3.7 Flash [6fps]` (`0.325`), `Gemini 4 Neon [6fps]` (`0.325`, `R5=0.583 p=0.0103`), `Gemini 4 Neon [1fps]` (`0.317`), `Gemini 3.5 Flash-Lite [1fps]` (`0.250`), `Claude Sonnet 5.5 [16f]` (`0.158`, `R1 Sleight J=0.167`), `Gemma 4 26B-A4B [Open, 4f]` (`0.158`), `Claude Opus 5 [16f]` (`0.117`), `DeepSeek V4.1 Flash [Open, 8f]` (`0.092`), `Grok 4.20 Reasoning [16f]` (`0.075`).
     - **Key Validation:** `Gemini 4 Neon` replicates synthetic `S5` AV-sync to 3 decimal places on real-camera `R4` (`0.333 @1fps → 0.417 @6fps`, `Δ = 0.000`); `R3` opaque mug pouring stays near 25% chance (`0.167–0.333`); `R2` muted GRID lip-reading is `0/24` across all 10 models; Vision-Only models abstain `95.8–100%` honestly on audio-required `R3`/`R4`.
     - **`R1_real_cups_game` (24 clips):** DeepMind Perception Test (`CC-BY-4.0`) opaque 3-cup shell games, exact `LEFT:8 / MIDDLE:8 / RIGHT:8`, `sleight={False:12, True:12}`, strictly trimmed `0.35s` BEFORE final reveal lifts (`pre_reveal_cut=true`, visually QC'd).
     - **`R2_real_lip_reading_grid` (24 clips):** Univ. of Sheffield GRID Corpus (`CC-BY-4.0`, Zenodo `3625687`), 4 real speakers (`s1–s4`), zero-prior random `LETTER+DIGIT` (`0.4%` chance), 100% audio-stripped (`has_audio=false`).
     - **`R3_real_pouring_opaque` (24 clips):** Oxford VGG Sound-of-Water 50 (`bpiyush/sound-of-water`, `arXiv:2411.11222`), 24 distinct physically opaque ceramic/steel/paperboard mugs, exact `2.50s` duration lock (`0.00s` variance), `6/6/6/6` across `QUARTER_25 / HALF_50 / THREE_QUARTER_75 / FULL_95`.
     - **`R4_real_av_sync_camera` (24 clips):** DeepMind Perception Test (`CC-BY-4.0`) visible physical impacts (`3.50s`), exact `SYNC_0MS:8 / AUDIO_EARLY (-250ms):8 / AUDIO_LATE (+250ms):8`.
     - **`R5_real_water_temp_av` (24 clips):** DeepMind Perception Test (`CC-BY-4.0`) real pouring thermal acoustics, exact `COLD:8 / HOT:8 / NO_POUR:8`.
   - **Provenance Hygiene:** Every clip carries accurate `"source_type"` (`"synthetic_twin"`, `"synthetic_generative_video"`, or `"real"`) plus exact upstream license & `capture_meta`.
2. **3-Track Fair Multi-Vendor Evaluation (`20` Models across `5` Labs — Closed + Open-Weights, Native Omni-AV + Vision-Only):**
   - **Track A · Native Omni-AV (`8` models):** Google Gemini family (`Gemini 4 Neon [6fps/1fps]`, `Gemini 3.7 Flash [6fps/1fps]`, `Gemini 3.5 Flash-Lite`, `Gemini 2.5 Pro [4fps]`) **+ Alibaba Qwen Open-Weights Native Omni-AV (`Qwen3-Omni-30B-A3B [Native AV]` & `Qwen2.5-Omni-7B [Native AV]`, full `bf16` simultaneous audio+video across all 588 clips, `0` errors!)**:
     - **`Qwen3-Omni-30B-A3B [Native AV]`**: **`S4` RDK Kinetic Camouflage = `0.722` (13/18, `#1` passive across ALL 20 models!)**, **`Dom A = 0.206` (`#1`)**, `L3 Abst = 1.000`, `L3 Halluc = 0.000`, `Dom B = 0.047`, `Dom D = 0.162`, `Overall = 0.104`, `PercSleight = 0.188`.
     - **`Qwen2.5-Omni-7B [Native AV]`**: `L1 Acc = 0.288` (`C1 = 0.458`, `B2 = 0.417`, `S3 = 0.292`), `Dom D = 0.116`, **`L3 Halluc = 0.722`** (`L3 Abst = 0.278`), `Overall = 0.023`.
   - **Track B · Vision-Only Apples-to-Apples (`20` models ranked on 12 visual-solvable subtasks):** Anthropic Claude (`Opus 5.5/5/4.8/4.6`, `Sonnet 5.5/5/4.6`, `Haiku 4.5`), xAI (`Grok 4.20 Reasoning/Fast`), Open-Weights Vision (`DeepSeek V4.1 Flash`, `Gemma 4 26B-A4B`), plus all Track A models scored fairly on the visual subset.
   - **Track C · Active Agentic Sandbox (`Zero-Hint De-Leaked` + `A6-NoLookup` Ablation):**
     - `scripts/eval_agentic_sandbox.py --prompt-mode zero_hint` (zero task names, zero `ffmpeg` recipes, zero algorithm hints) with **full untruncated Python source code + stdout + 125 model-authored `inspect*.png` plots** stored in `site/assets/agentic_plots/` and rendered inline in the Trajectory Viewer.
     - `Gemini 4 Neon [Agentic Zero-Hint]`: `84/84 = 1.000` (`53` plots); `Claude Opus 5 [Agentic Zero-Hint]`: `S4 L1 = 0.583`, `S4 L2 = 0.500`, `S5/A6 L1 = 1.000` (`72` plots).
     - `A6-NoLookup` ablation (hardcoded frequency lookup table removed): both models score `0.750` L1 (3× chance) & `1.000` L3 abstention.
   - **Full `1,026`-Clip Scale-Up Validation (`outputs/predictions_scaleup/`):** Completed for `Gemini 4 Neon [6fps]`, `Gemini 3.7 Flash [6fps]`, and `Claude Opus 5 [16f]` with 95% Bootstrap CIs.
   - **Naive vs. Calibrated Prompt Ablation (`outputs/ablation_naive/`):** Prompt-sensitivity Pareto frontier completed.
3. **Interactive Static Portal + Terminal-Bench 4 Style Trajectory Viewer (`site/`):**
   - Pure vanilla HTML/CSS/JS (zero build step, GitHub Pages ready), `354 × 22` Task × Model Heatmap Matrix + Split-Diff Viewer with **full untruncated Zero-Hint Python code + inline `inspect*.png` plots**.
4. **Community Ecosystem Tooling & Paper Draft:**
   - `scripts/ingest_real_camera.py`: privacy-scrubbing (`-map_metadata -1`) real-camera smartphone TaskPack builder (single clip or batch CSV).
   - `scripts/evaluate_submission.py`: 1-command OpenAI-compatible / vLLM Omni-AV (`--send-audio`) community evaluation & PR submission bundler.
   - `scripts/eval_qwen_omni_gpu.py` & `scripts/eval_qwen3_omni_vllm.py`: reproducible single-GPU A100/H100 `bf16` native Omni-AV runners for `Qwen2.5-Omni-7B` and `Qwen3-Omni-30B-A3B-Instruct`.
   - `web/server.py`: 4D Blind-Test Arena + `GET /api/human_deck` (stratified 30-clip GT-stripped Human Baseline deck).
   - `paper/main.tex`: complete ICML 2027 Benchmark Track LaTeX manuscript synced with all `v2.5.0` tables and figures.
   - `docs/guides/`: 9-part open-benchmark engineering & contributor handbook.

---

## 4. Remaining TODOs (What Future Agents / Humans Should Do Next)

### TODO 1 (Optional Extension) — Additional Models on Real-Camera Split & Hand-Recorded Real Dice/Keyboard ([GitHub Issue #1](https://github.com/LucasXinYu/inverse-av/issues/1))
- **Already Completed (`v2.7.0`):** `120` 100% real-camera MP4 clips (`R1–R5`, `source_type: "real"`) are built, visually QC'd, SHA-256 hashed, uploaded to Public Hugging Face (`data/real_camera/`), AND live-evaluated across **10 multi-vendor frontier models (`1,200` calls, `0` errors)** in `outputs/REAL_CAMERA_LEADERBOARD.md` + `paper/figures/fig7_real_camera_transfer.svg` + `site/`.
- **Optional Future Extensions:**
  - Evaluate open-weights native Omni-AV (`Qwen3-Omni-30B-A3B` via `scripts/eval_qwen3_omni_vllm.py`) or `GPT-4o-Audio` on `data/mp4_eval/real_camera/manifest_real_camera.jsonl`, then re-run `python3 scripts/eval_real_camera.py && python3 scripts/build_real_camera_figure.py && python3 scripts/build_public_site.py`.
  - Optionally record real covered dice rolls (`C1/C2/C3`) or real mechanical keyboard typing (`S3`) on a smartphone and ingest via `python3 scripts/ingest_real_camera.py --csv /path/to/real_clips.csv`.
- **Rule:** NEVER fabricate or relabel synthetic/Veo videos as `"real"`. Only actual camera recordings receive `"source_type": "real"`.

### TODO 2 — Stratified 30-Clip Human Baseline ([GitHub Issue #2](https://github.com/LucasXinYu/inverse-av/issues/2))
- **Blocker:** Requires 3–5 real human annotators (~15 min each).
- **Execution Steps:**
  1. Start the blind-test Arena server: `python3 web/server.py --port 8765`
  2. Have annotators complete the GT-stripped 30-clip deck at `http://127.0.0.1:8765` (backed by `GET /api/human_deck`).
  3. Export logged responses from `outputs/arena_human_logs/` into prediction JSONL format, compute human scores + 95% Bootstrap CIs + inter-annotator agreement (Fleiss' κ / Krippendorff's α), and populate the Human Baseline row in `outputs/LEADERBOARD.md`, `site/`, and `paper/main.tex` Table 1.
- **Rule:** NEVER fabricate fake human responses.

### TODO 3 (Optional) — Additional Cross-Vendor Native Omni-AV Models
- If the user provides an OpenAI / OpenRouter API key (for `GPT-4o-Audio` / `gpt-audio`) or a GPU server (for `MiniCPM-o 2.6`, `Gemma-3n-E4B-it`, `Qwen3-Omni-30B-A3B-Thinking`), evaluate with:
  ```bash
  python3 scripts/evaluate_submission.py \
      --base-url https://api.openai.com/v1 \
      --api-key "$OPENAI_API_KEY" \
      --model gpt-4o-audio-preview \
      --display-name "GPT-4o-Audio [Native AV]" \
      --send-audio \
      --out-file outputs/predictions/openai_gpt4o_audio_raw.jsonl
  ```
  Then judge, recompute metrics, rebuild the leaderboard & website, and run 6-Gate CI (see Section 6).

### TODO 4 — ICML Paper Final Polish & PDF Compilation
- Compile `paper/main.tex` with `pdflatex` / `latexmk` (verify zero overfull hboxes, check `paper/figures/` SVGs/PDFs, insert Human Baseline & Real-Camera Transfer results once TODOs 1 & 2 finish).

---

## 5. Repository Map (Key Files & Directories)

```text
.
├── AGENTS.md                           # <-- You are here (agent continuation guide)
├── README.md                           # Main repository overview & quickstart
├── REGISTRY.json                       # Canonical index of all 354 modular TaskPacks
├── tasks/<TASK_ID>/                    # 354 self-contained TaskPacks (task.json, oracle_proof.json, media_manifest.json, rollouts/)
├── data/mp4_eval/                      # Official manifests (.jsonl tracked in Git; .mp4 binaries synced via HF download_from_hf.py)
├── outputs/
│   ├── predictions/vertex_*_judged.jsonl   # All evaluated models (588 rows each) -> auto-picked up by eval_metrics & portal
│   ├── predictions_scaleup/                # 438-clip scale-up runs + scaleup_summary.json
│   ├── ablation_agentic/                   # Guided, Zero-Hint & A6-NoLookup agentic sandbox traces
│   ├── ablation_naive/                     # Naive vs. Calibrated prompt Pareto runs
│   ├── ablation_pale/pale_experiments_summary.json  # Aggregated ablation JSON consumed by portal & paper
│   ├── reports/metrics.json                # Master computed metrics with 95% Bootstrap CIs
│   └── LEADERBOARD.md                      # Generated 3-Track + 4-Domain Markdown Leaderboard
├── scripts/
│   ├── download_from_hf.py             # Pull & SHA-256 verify all 1,146 MP4s (`--tier core|real|full`) from Hugging Face
│   ├── build_real_camera_suite.py      # Reproducible HTTP-Range builder for the 120-clip Real-Camera Split (R1-R5)
│   ├── judge_hallucination.py          # Deterministic L3 pseudo-physics hallucination auditor
│   ├── eval_metrics.py                 # Core metrics engine (4-Domain Composite, Vision Track, Bootstrap CIs)
│   ├── build_leaderboard.py            # Generates outputs/LEADERBOARD.md from outputs/reports/metrics.json
│   ├── build_public_site.py            # Builds site/data/{portal_data,matrix_index,docs_bundle}.json + 15 trace shards
│   ├── eval_agentic_sandbox.py         # Zero-Hint / Guided Python+ffmpeg active perception sandbox runner
│   ├── eval_qwen_omni_gpu.py           # PyTorch/transformers native Omni-AV GPU runner (Qwen2.5-Omni)
│   ├── eval_qwen3_omni_vllm.py         # vLLM fused-MoE native Omni-AV GPU runner (Qwen3-Omni-30B-A3B)
│   ├── evaluate_submission.py          # Universal 1-command OpenAI-compatible / vLLM submission runner
│   ├── ingest_real_camera.py           # Privacy-scrubbing real-camera TaskPack ingestion CLI
│   ├── build_hf_dataset.py & push_to_huggingface.py  # Package & push Two-Tier dataset to Hugging Face
│   └── validate_all.sh                 # Master 6-Gate CI script (MUST PASS before every commit!)
├── site/                               # Static public portal & Terminal-Bench 4 Trajectory Viewer (GitHub Pages ready)
├── web/server.py                       # Interactive 4D Blind-Test Arena & /api/human_deck server
├── docs/guides/                        # 9-part open-benchmark engineering handbook
└── paper/main.tex                      # ICML 2027 Benchmark Track LaTeX paper draft
```

---

## 6. Standard Rebuild & Verification Pipeline (Run After Adding Any New Model or Task)

Whenever you add a new model prediction file (name it `outputs/predictions/vertex_<slug>_judged.jsonl` so `build_public_site.py` auto-discovers it for the Trajectory Matrix!) or add new tasks:

```bash
# Works identically in both bash and zsh:
MANIFESTS=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_mp4_interventions.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
  data/mp4_eval/manifest_dice_spectrum.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_base.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_base.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl
  data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl
  data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl
  data/mp4_eval/veo_v20/manifest_veo_v20.jsonl
)

# 1. Judge L3 pseudo-physics hallucination on any newly added raw prediction JSONL:
python3 scripts/judge_hallucination.py \
  --manifests "${MANIFESTS[@]}" \
  --predictions outputs/predictions/my_new_model_raw.jsonl \
  --out-file outputs/predictions/vertex_my_new_model_judged.jsonl

# 2. Recompute master metrics.json across ALL judged predictions:
python3 scripts/eval_metrics.py \
  --manifests "${MANIFESTS[@]}" \
  --predictions outputs/predictions/*_judged.jsonl \
  --out-dir outputs/reports

# 3. Rebuild Markdown leaderboard, static website bundle & trajectory shards:
python3 scripts/build_leaderboard.py
python3 scripts/build_public_site.py

# 4. Run ALL 6 CI Verification Gates (MUST exit 0 with 0 errors and 0 red-team/release leaks):
bash scripts/validate_all.sh
```

---

## 7. Non-Negotiable Engineering & Scientific Guardrails

1. **Zero Secret / Internal Info Leaks:** NEVER commit API keys, GitHub/HF tokens, internal hostnames, private GCP project IDs, or local absolute user paths. Gate 6 (`scripts/redteam_audit.py`) automatically enforces this.
2. **Zero Reward-Hacking Regressions:** Keep the 4-Domain Balanced Anti-Hack Composite (`(1 - L3_Halluc) * (DomA + DomB + DomC + DomD_dir) / 4`), Youden's `J` for Sleight (`Always-Abstain = 0.000`, `Always-Sleight=True = 0.000`), and deterministic `judge_trace` high-confidence L3 blocking.
3. **Fair Modality Attribution:** Classify every model accurately in `scripts/build_leaderboard.py::classify_model()` (`Omni-AV` vs `Vision`, `Closed` vs `Open-Weights`). Vision-Only models belong in Track B (and Overall with transparent modality badges); never score a Vision-Only model as Omni-AV.
4. **vLLM Counterfactual Split-Track Rule:** When running `Qwen3-Omni-30B-A3B` via `vLLM`, clips whose audio/video durations diverge (`__desync_300ms`, `__audio_only`, `__fps_2`, `__static_single_frame`) MUST use separate `video` + `audio` blocks with `use_audio_in_video=False` (already implemented in `scripts/eval_qwen3_omni_vllm.py`) to avoid vLLM `EngineCore` audio placeholder mismatches.
5. **100% Scientific Honesty:** Report real measured numbers only; keep provenance tags (`synthetic_controlled`, `synthetic_generative_video`, `real`) strictly accurate; never fabricate human ratings or real-camera clips.
