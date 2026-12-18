# 04 · Model Evaluation & Public Leaderboard Submission Guide

All evaluation scripts use **pure Python 3.9+ standard library** (zero heavy dependencies required) with concurrent threaded requests, exponential backoff, and automatic checkpoint resumption (`done_ids`).

---

## 1. Obtaining the Media Assets & Verifying Integrity

1. Clone the repository and sync the verified MP4 release bundle from Hugging Face (`lucas1026/inverse-av`):
   ```bash
   python3 scripts/download_from_hf.py --tier core   # 588 Core MP4s (recommended)
   # or --tier full for all 1,026 MP4s (588 Core + 438 Scale-Up)
   ```
2. Verify that all **354 Core TaskPacks & 588 Core MP4 files** match their exact SHA-256 hashes across all 6 Red-Team CI gates:
   ```bash
   bash scripts/validate_all.sh
   ```

---

## 2. Universal 1-Command Evaluation & Submission Harness (`scripts/evaluate_submission.py`)

For **any OpenAI-compatible Omni-AV or Vision-Only endpoint** — including **OpenAI GPT-4o-Audio / GPT-5 / Astra**, **local vLLM Qwen2.5-Omni / Qwen3-Omni**, **MiniCPM-o**, **SGLang**, or **OpenRouter** — use the single-command submission CLI (automatically extracts 16kHz mono WAV as `input_audio` when `--send-audio` is enabled, runs hallucination judging, computes 3-Track + 4-Domain metrics with 95% Bootstrap CIs, and outputs a PR-ready bundle in `outputs/submissions/<slug>/`):

```bash
# A. Native Omni-AV (OpenAI GPT-4o-Audio / Astra or vLLM Qwen2.5-Omni / Qwen3-Omni)
OPENAI_API_KEY="sk-..." python3 scripts/evaluate_submission.py \
  --base-url https://api.openai.com/v1 \
  --model-id gpt-4o-audio-preview \
  --display-name "GPT-4o Audio [16f+WAV]" \
  --send-audio --max-frames 16 --tier core --workers 6

# B. Local Open-Weights Omni-AV via vLLM (Qwen2.5-Omni / Qwen3-Omni / MiniCPM-o)
python3 scripts/evaluate_submission.py \
  --base-url http://127.0.0.1:8000/v1 --api-key-env "" \
  --model-id Qwen/Qwen2.5-Omni-7B \
  --display-name "Qwen2.5-Omni-7B [Open, 16f+WAV]" \
  --send-audio --max-frames 16 --tier quick30   # quick 30-clip smoke test across all 15 subtasks
```

### Track C · Zero-Hint De-Leaked Agentic Sandbox (`scripts/eval_agentic_sandbox.py`)
Evaluate autonomous Python+`ffmpeg` tool discovery with **zero task hints** and full untruncated Python code, stdout, and `inspect*.png` plot logging:
```bash
python3 scripts/eval_agentic_sandbox.py \
  --provider vertex --project-id <YOUR_GCP_PROJECT> --location global \
  --model-id gemini-4-neon --display-name "Gemini 4 Neon [Agentic Zero-Hint]" \
  --prompt-mode zero_hint --thinking-level LOW --workers 6 \
  --save-artifacts-dir outputs/ablation_agentic/plots_g4_zerohint \
  --out-file outputs/ablation_agentic/agentic_zerohint_gemini_4_neon.jsonl
```

### Real-Camera Field Recording Ingestion (`scripts/ingest_real_camera.py`)
Convert real smartphone/camera MP4/MOV recordings (automatically scrubbing GPS/EXIF metadata via `-map_metadata -1`) into 6-Gate-CI-compliant `tasks/REAL_*/` TaskPacks (`"source_type": "real_camera"`):
```bash
python3 scripts/ingest_real_camera.py \
  --input ~/Movies/my_pour.mov --task-id REAL_A6_0001 --subtask A6_real_liquid_fill \
  --family A_kinematic_acoustic --level L1_identifiable \
  --candidates "QUARTER_25,HALF_50,THREE_QUARTER_75,FULL_95" --gt-label FULL_95 \
  --author your_github_handle --consent-id SELF_CONSENT_001
```

---

## 3. Advanced Multi-Vendor Sweeps (`scripts/model_adapters.py`)

Define the full v2.4 Core manifest list (588 clips = 354 base + 234 counterfactuals):
```bash
ALL_MANIFESTS=(
  data/mp4_eval/manifest_mp4_base.jsonl
  data/mp4_eval/manifest_veo_photoreal.jsonl
  data/mp4_eval/manifest_mp4_interventions.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_base.jsonl
  data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_base.jsonl
  data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl
  data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl
  data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl
  data/mp4_eval/veo_v20/manifest_veo_v20.jsonl
)
```

### A. Google Vertex AI Gemini (Native Video + Audio Tokens, Custom `videoMetadata.fps`)
```bash
python3 scripts/model_adapters.py \
  --provider vertex \
  --project-id <YOUR_GCP_PROJECT> \
  --location global \
  --model-id gemini-4-neon \
  --display-name "Gemini 4 Neon [6fps]" \
  --video-fps 6 \
  --thinking-level LOW \
  --max-output-tokens 8192 \
  --eval-mode agentic_tool_inspection \
  --workers 8 \
  --manifests "${ALL_MANIFESTS[@]}" \
  --out-file outputs/predictions/my_gemini4_6fps.jsonl
```
> **Recommended FPS Sweep:** To measure Claim 4 (Temporal Sampling Density Phase Transition), evaluate your model at BOTH `--video-fps 1` (`native_fixed_budget`) and `--video-fps 6` (and `--video-fps 12` on `data/mp4_eval/v11_expansion/*`) while holding `--thinking-level` constant.

### B. OpenAI / GPT-6.3 Astra / OpenAI-Compatible Local vLLM (Qwen-Omni, InternVL, etc.)
```bash
export OPENAI_API_KEY="sk-..."
python3 scripts/model_adapters.py \
  --provider openai \
  --base-url https://api.openai.com/v1 \
  --model-id gpt-6.3-astra \
  --display-name "GPT-6.3 Astra [6fps]" \
  --eval-mode native_fixed_budget \
  --workers 6 \
  --manifests "${ALL_MANIFESTS[@]}" \
  --out-file outputs/predictions/gpt63_astra.jsonl
```

### C. Vertex AI Anthropic Claude (Multi-Frame Vision Baseline)
```bash
python3 scripts/model_adapters.py \
  --provider vertex_anthropic \
  --project-id <YOUR_GCP_PROJECT> \
  --location global \
  --model-id claude-haiku-4-5@20251001 \
  --display-name "Claude Haiku 4.5 [8-frame Vision]" \
  --max-frames 8 \
  --eval-mode native_fixed_budget \
  --workers 6 \
  --manifests "${ALL_MANIFESTS[@]}" \
  --out-file outputs/predictions/claude_haiku_4_5.jsonl
```

### D. Optional Claim 3B Unprompted (Naive Prompt) Dice Ablation
To measure the *Photorealistic L3 Hallucination Trap* vs. *Over-Abstention Paradox* (85 dice clips):
```bash
python3 scripts/model_adapters.py \
  --provider vertex --project-id <YOUR_GCP_PROJECT> --location global \
  --model-id <MODEL_ID> --video-fps 6 --prompt-style naive \
  --manifests data/mp4_eval/manifest_dice_spectrum.jsonl \
  --out-file outputs/ablation_naive/naive_my_model.jsonl
```

---

## 3. Auditing L3 Hallucinations & Computing Official Metrics

```bash
# 1. Run deterministic L3 Pseudo-Physics & Pareidolia Hallucination judge
python3 scripts/judge_hallucination.py \
  --manifests "${ALL_MANIFESTS[@]}" \
  --predictions outputs/predictions/my_model.jsonl \
  --out-file outputs/predictions/my_model_judged.jsonl

# 2. Recompute Bootstrap CIs, Binomial p-values, ECE, JSD, KL, Flip Rates & LaTeX table
python3 scripts/eval_metrics.py \
  --manifests "${ALL_MANIFESTS[@]}" \
  --predictions outputs/predictions/*_judged.jsonl \
  --out-dir outputs/reports

# 3. Rebuild Markdown Leaderboard & static Public Website JSON
python3 scripts/build_leaderboard.py \
  --metrics outputs/reports/metrics.json \
  --out-file outputs/LEADERBOARD.md
python3 scripts/build_public_site.py
```

---

## 4. Submitting Your Model to the Public INVERSE-AV Leaderboard

External research labs and open-source model authors can submit official results via:
1. Opening a **Model Evaluation Submission Issue** using [`.github/ISSUE_TEMPLATE/model_submission.yml`](../../.github/ISSUE_TEMPLATE/model_submission.yml), OR
2. Opening a Pull Request adding `outputs/predictions/<model_slug>_judged.jsonl` + a concise Model Card documenting:
   - Exact model checkpoint / API version & date evaluated
   - Video FPS (`--video-fps`), audio sampling configuration, thinking budget, and prompt style (`calibrated` vs. `naive`)
   - Whether any external tools/code execution were enabled (`native_fixed_budget` vs. `agentic_tool_inspection`)
   - Confirmation that **no INVERSE-AV Canary strings or clips** were present in training data.

Maintainers verify schema completeness (`444/444` clips or documented modality exclusions), re-run `judge_hallucination.py` + `eval_metrics.py`, and publish the updated leaderboard automatically to the public website upon merge.
