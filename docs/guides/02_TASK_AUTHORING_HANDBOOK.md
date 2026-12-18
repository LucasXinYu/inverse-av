# 02 · Task Authoring & Anti-Shortcut Cookbook

This handbook provides **concrete, task-by-task construction instructions** for contributing new verified real-world clips, synthetic physics generators, or counterfactual interventions to **INVERSE-AV**.

---

## 1. Golden Principles Before You Record or Generate

Every contributed task MUST satisfy four non-negotiable scientific standards:

1. **No Static or Single-Modality Shortcuts (Unless Intentional Control):**
   - Ask yourself: *"Can a blind text LLM or a single frozen frame beat chance?"*
   - If targeting `zero_prior`, sample targets strictly from a seeded PRNG (e.g., `random.Random(seed)`), **never** human-invented "random" strings or dictionary words.
   - Pair every `high_prior` task family with matched `zero_prior` and `minimal_pair` counterparts.
2. **Zero Answer Leakage in Prompts, Filenames, Metadata, or Pixels:**
   - **Real Case Study (Gate-3 Catch on `V1_0007`):** During v1.0 construction, our muted 4-digit lip-reading prompt included a format hint `(e.g. '7 2 9 4')` — which accidentally matched `V1_0007`'s true spoken digits! Gate 3 (`scripts/lint_tasks.py`) caught it automatically. Always use neutral dummy format examples (`1 2 3 4`, `ABCD`) that NEVER appear in your ground-truth pool.
   - Strip EXIF/metadata tags containing target labels (`ffmpeg -map_metadata -1`), check tabletop reflections, glass glare, backlit paper translucency, and rim lifts before accepting any real-camera recording.
3. **Non-Aliasing Temporal Design:**
   - Standard video APIs default to `1 fps` (often landing on exact integer seconds). If an event lasts `0.5s` or `1.0s`, `1 fps` sampling can suffer stroboscopic aliasing (making moving objects appear stationary).
   - Design motions with deliberate sub-second kinematics (e.g., `0.75s`–`1.25s` arcs at `12–24 fps`) and pair with an explicit `fps_2` counterfactual so frame-rate dependence is measured scientifically rather than accidentally.
4. **Mathematically Airtight Encoding for Pixel-Sensitive Tasks:**
   - For random-dot kinematograms (`S4` RDK), **never** use 1×1 pixel noise with default H.264 (`crf=23`), because `yuv420p` chroma subsampling and DCT quantization blur moving regions into gray luminance edges visible on a single paused frame!
   - Always use aligned `4×4` (or `8×8`) monochrome blocks moving by integer multiples of block size (`±4px/frame`) encoded at `-crf 10` near-lossless H.264, and empirically assert `abs(mean_inside - mean_outside) <= 0.06` on mid-frames.

---

## 2. Step-by-Step Guide to Creating a New TaskPack PR

### Step A — Open a Proposal Issue
Use [`.github/ISSUE_TEMPLATE/task_proposal.yml`](../../.github/ISSUE_TEMPLATE/task_proposal.yml) to propose your new task(s) or task family before bulk recording/generation.

### Step B — Capture or Generate Verified Media (`H.264 + AAC MP4`)
Standardize every video to browser- and API-compatible H.264/AAC MP4 with `+faststart`:
```bash
ffmpeg -y -i raw_input.mov \
  -map_metadata -1 \
  -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a aac -ar 16000 -ac 1 -b:a 96k \
  -movflags +faststart \
  data/mp4_eval/community/REAL_0001.mp4
```
For **muted lip-reading** (`V1`/`A2`), archive the unmuted original for dual-model/human audit and strip audio cleanly:
```bash
ffmpeg -y -i raw_unmuted.mp4 -an -map_metadata -1 -c:v copy -movflags +faststart data/mp4_eval/community/REAL_LIP_0001.mp4
```

### Step C — Materialize Paired Counterfactual Variants
Every new non-L3 subtask family MUST include at least **2 paired counterfactual perturbations** on a stratified subset (minimum 20% of clips or $\ge 5$ clips):
```bash
# 1. Video-only (mute audio)
ffmpeg -y -i base.mp4 -an -c:v copy -movflags +faststart base__video_only.mp4

# 2. Desync +300ms (delay audio by 300ms)
ffmpeg -y -i base.mp4 -itsoffset 0.300 -i base.mp4 -map 0:v -map 1:a \
  -c:v copy -c:a aac -shortest -movflags +faststart base__desync_300ms.mp4

# 3. FPS-2 temporal decimation
ffmpeg -y -i base.mp4 -vf "fps=2,fps=12" -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a copy -movflags +faststart base__fps_2.mp4

# 4. Static single-frame freeze (for kinetic / 4D motion tasks)
ffmpeg -y -i base.mp4 -vf "select='eq(n,18)',tpad=stop_mode=clone:stop_duration=3.0" \
  -c:v libx264 -crf 10 -pix_fmt yuv420p -an -movflags +faststart base__static_single_frame.mp4
```

### Step D — Scaffold the Compliant TaskPack Directory
Use our built-in contributor CLI (`scripts/scaffold_task.py`) — zero boilerplate errors:
```bash
python3 scripts/scaffold_task.py \
  --task-id REAL_KEY_0001 \
  --family A_kinematic_acoustic \
  --subtask A3_real_keystroke_acoustic \
  --level L2_partial \
  --prior zero_prior \
  --answer-type exact_string \
  --gt-label "K7M2P9" \
  --mp4 data/mp4_eval/community/REAL_KEY_0001.mp4 \
  --author your_github_handle \
  --consent-id CONSENT_2026_042
```
This creates `tasks/REAL_KEY_0001/` pre-populated with:
- Mandatory Canary string (`INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:...`)
- Computed SHA-256 digest of the base MP4
- Structured JSON prompt template (passing Gate 5 Pillar 2)
- Deterministic `rubric.json` and `oracle_proof.json`

### Step E — Document Objective Oracle Proof & Run Frontier Roster Rollouts
1. Update `tasks/REAL_KEY_0001/oracle_proof.json` with your exact verification method (e.g., `dual_camera_reveal_audit`, `dual_model_audio_on_consensus`, `prng_exact_keylogger_sync`, or `analytical_markov_posterior`).
2. Add your counterfactual variant entries (with SHA-256 hashes) into `media_manifest.json`.
3. Run unhinted rollouts across **at least 3 official Frontier Roster models** (see [`04_MODEL_EVALUATION_AND_SUBMISSION.md`](04_MODEL_EVALUATION_AND_SUBMISSION.md)) and record outcomes in `rollouts/frontier_summary.json`.

### Step F — Pass All 5 Automated CI Gates Locally
```bash
bash scripts/validate_all.sh --task-id REAL_KEY_0001
python3 scripts/review_pr_rubric.py --task-ids REAL_KEY_0001
```
Do not open a PR until every gate prints `PASS` / `APPROVE` with `0` hard errors.

---

## 3. Per-Family Quality Checklists (Good vs. Rejected Tasks)

| Family | ✅ What Gets Approved (Flagship Track) | ❌ Common Rejection Reasons |
|---|---|---|
| **A · Handwriting / Lip / Keystroke** | Paired `high_prior` vs `zero_prior` PRNG targets; dual-verified audio-on GT for lips; real mechanical keyboard recordings with both `IME-On` and `IME-Off` + delimiter/timbre ablations. | Famous quotes only (100% prior solvable); subtitles or faint bleed-through audio; real passwords/PII; unverified synthetic speech lip-sync drift. |
| **A · Kinetic Camouflage / AV-Sync** | Empirically verified single-frame balance ($\Delta \le 0.06$) or irregular PRNG event timing; paired `static_single_frame` / `video_only` / `audio_only` controls; paired L3 pure-noise control. | Regular metronomic bouncing (audio alone reveals cadence); lossy low-bitrate encoding creating ghost edges on paused frames. |
| **B · Cups / Cards / Sleight-of-Hand** | 4+ cups or 8–12 fast swaps (`B1_hard` difficulty); balanced 50/50 legitimate vs. tampered sleight clips with subtle physical/acoustic cues and exact tamper timestamps. | Slow 2–3 swap clips where frontier models already exceed 80% accuracy at `1 fps`; obvious visual teleportation artifacts. |
| **C · Stochastic Physics (L1–L3)** | Clean matched L1 (settled) + L2 (exact analytical posterior) + L3 (verified opaque chaotic container with zero accidental rim lift or reflection leakage). | Claiming an L3 chaotic cup has an "identifiable" face; accidental reflection showing the die pips in a tabletop or glossy cup rim. |

---

## 4. Real-World Recording Field SOP
For physical camera/microphone filming (phone tripod + external lav/condenser mic), follow the full recording checklist, camera angles, lighting specs, and signed participant release forms in:
- [`docs/DATA_COLLECTION_SOP.md`](../DATA_COLLECTION_SOP.md)
- [`docs/CONSENT_TEMPLATE.md`](../CONSENT_TEMPLATE.md)
- [`docs/DATASHEET.md`](../DATASHEET.md)
