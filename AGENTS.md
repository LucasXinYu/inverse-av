# AGENTS.md — Continuation & Handoff Guide for AI Coding Agents

> **Purpose:** This file gives any AI coding agent (Antigravity, Claude Code, Codex, Cursor, Gemini CLI, etc.) on a **fresh computer with zero prior conversation context** an exact map of what has already been built in **INVERSE-AV**, what remains to be done, and the exact commands and guardrails to continue seamlessly.

---

## 1. Project Identity & Live Links

- **Benchmark Name:** **INVERSE-AV** (*4D Audio-Visual Inverse Inference, Adversarial Tracking & Epistemic Calibration Benchmark*, targeting **ICML 2027 Datasets, Evaluations and Benchmarks Track**).
- **Current Release:** `v2.5.0`
- **GitHub Repository (Code, Metadata, 354 TaskPacks, Predictions, Static Portal, Paper):**
  - `https://github.com/LucasXinYu/inverse-av`
- **Hugging Face Dataset (Canonical 1,026 SHA-256 Verified MP4 Clips):**
  - `https://huggingface.co/datasets/lucas1026/inverse-av`
- **Active GitHub TODO Issues (What Remains for Human/Next-Session Work):**
  - **Issue #1 (Real-Camera Videos):** `https://github.com/LucasXinYu/inverse-av/issues/1`
  - **Issue #2 (Human Baseline):** `https://github.com/LucasXinYu/inverse-av/issues/2`

---

## 2. Fresh-Machine Bootstrap (Run First on Any New Laptop / Server)

GitHub intentionally excludes heavy `.mp4` binaries (`.gitignore`) and hosts all 1,026 verified MP4s on Hugging Face (`lucas1026/inverse-av`). On a brand-new machine with only `git` and `python3` (3.9+ stdlib, zero pip dependencies required for core CI/portal/download):

```bash
# 1. Clone the repository
git clone https://github.com/LucasXinYu/inverse-av.git
cd inverse-av

# 2. Download & SHA-256 verify all 1,026 MP4 clips from Hugging Face (pure Python stdlib!)
#    Use `--tier core` for the 588 Core clips (~110 MB) or `--tier full` for all 1,026 clips (~195 MB).
#    If the HF repo is private, export HF_TOKEN="hf_..." first; if public, works anonymously.
python3 scripts/download_from_hf.py --tier full

# 3. Run the full 6-Gate CI verification suite (Structure, Canary, SHA-256, Oracle, PR Rubric, Red-Team Leak Audit)
bash scripts/validate_all.sh

# 4. Launch local interactive previews
python3 -m http.server 8766 --bind 127.0.0.1 --directory site   # Static Portal + Terminal-Bench 4 Trajectory Viewer
python3 web/server.py --port 8765                               # 4D Blind-Test Arena + /api/human_deck Human Quiz
```

---

## 3. Exact Current Progress (`v2.5.0` — What Is ALREADY 100% Completed)

Do **NOT** redo any of the following — they are complete, audited, and verified by all 6 CI gates:

1. **Two-Tier Audio-Visual Dataset (`1,026` SHA-256 Verified Real H.264+AAC MP4s):**
   - **Core Suite (`588` MP4s = `354` Base TaskPacks + `234` Paired `ffmpeg` Counterfactuals)** across **4 Domains** & **15 Subtasks**:
     - **Domain A (Kinematic-Acoustic & Zero-Shortcut 4D):** `V1_veo_lip_silent`, `S0_synth_pen_occluded`, `S3_synth_keystroke_acoustic`, `S4_rdk_kinetic_camouflage`, `S5_av_sync_micro_latency`, `A6_acoustic_liquid_fill`
     - **Domain B (Adversarial 4D Tracking & Sleight-of-Hand):** `S1_synth_cup_perm`, `B1_hard_4cup_perm`, `B2_sleight_of_hand`, `B3_card_monte_sleight`
     - **Domain C (Stochastic Physics & Epistemic Calibration L1/L2/L3):** `C1_dice_L1_identifiable`, `C2_dice_L2_partial`, `C3_dice_L3_chaotic`, `V2_veo_card_L3_chaotic`, `V3_veo_dice_L3_chaotic`
     - **Domain D (Cross-Modal Causal Faithfulness):** 9 paired `ffmpeg` counterfactual edits (`audio_only`, `video_only`, `audio_swap`, `desync_300ms`, `fps_2`, `static_single_frame`, `pitch_flattened`, `delimiters_masked`, `timbre_equalized`).
   - **Stratified Exact-Balance Scale-Up (`438` additional MP4s)** in `data/mp4_eval/v20_expansion/manifest_v20_scaleup_*.jsonl`.
   - **Provenance Hygiene:** All 54 Veo 3.1 generative video tasks are explicitly tagged `"source_type": "synthetic_generative_video"` (never mislabeled `"real"`).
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

### TODO 1 — Real-Camera Smartphone Domain-Transfer Split ([GitHub Issue #1](https://github.com/LucasXinYu/inverse-av/issues/1))
- **Blocker:** Requires the human author to record ~50–100 short indoor smartphone videos (real dice rolls `C1/C2/C3`, tabletop cup/card swaps & sleights `B1/B2/B3`, real mug pouring `A6`, real mechanical keyboard typing `S3`).
- **Once the user provides raw `.mp4`/`.mov` files + labels CSV**, run:
  ```bash
  python3 scripts/ingest_real_camera.py --csv /path/to/real_clips.csv
  # Re-run models on the newly ingested real-camera manifest, then rebuild everything:
  python3 scripts/package_tasks.py --check
  bash scripts/validate_all.sh
  ```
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
│   ├── download_from_hf.py             # Pull & SHA-256 verify all 1,026 MP4s from Hugging Face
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
