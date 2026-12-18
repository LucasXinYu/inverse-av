# Paper Outline — INVERSE-AV (Working Title)

**Target Venue:** ICML 2027 (Main Track — Contribution Type: *Datasets, Evaluations and Benchmarks*)  
**Key Dates:** Abstract Deadline **Jan 14, 2027 (AoE)** | Full Paper Deadline **Jan 22, 2027 (AoE)**

---

## 1. Working Title & Core Thesis

**Title Candidates:**
- *INVERSE-AV: Benchmarking Partially Observable Audio-Visual Inverse Inference, Causal Faithfulness, and Epistemic Calibration in Omni-Modal Models*
- *Beyond Seeing to Inferring: Disentangling Perceptual Evidence, Priors, and Pseudo-Physical Hallucination in Audio-Visual Inverse Reasoning*

**One-Sentence Thesis:**  
Frontier native audio-visual models (e.g., GPT-6.3 Astra and peers) appear capable of inferring hidden targets—such as occluded handwriting, muted speech, sleight-of-hand card positions, and covered dice rolls—from subtle cross-modal micro-cues; **INVERSE-AV** is the first controlled scientific benchmark that disentangles *genuine synchronized audio-visual perception* from *language/statistical priors* and measures *epistemic calibration across the physical identifiability boundary*.

---

## 2. Explicit Scientific Claims (ICML Requirement)

Every experiment in the paper maps 1-to-1 to one of four falsifiable claims:

1. **Claim 1 (Prior vs. Perception Gap):** Apparent frontier performance on viral inverse-inference tasks is heavily inflated by semantic/language priors; controlling target entropy (`High-Prior` vs. `Zero-Prior` uniform random targets & `Minimal Pairs`) exposes a sharp, quantifiable gap between statistical guessing and fine-grained perceptual extraction.
2. **Claim 2 (Cross-Modal Causal Faithfulness):** Counterfactual interventions (`Video-only`, `Audio-only`, `Temporal Desync`, `Cross-Sample Audio Swap`) reveal whether a model genuinely integrates synchronized audio-visual physics or relies on unimodal shortcuts while fabricating post-hoc cross-modal rationalizations.
3. **Claim 3 (Epistemic Collapse Past the Identifiability Boundary):** On information-theoretically unidentifiable chaotic controls (e.g., opaque-cup multi-bounce dice rolls whose posterior is uniform $U(\{1,\dots,6\})$), frontier models frequently fail to abstain or output calibrated uncertainty, instead generating *Confident Pseudo-Physics Hallucinations* (high confidence backed by fabricated acoustic/kinematic details).
4. **Claim 4 (Native Perception vs. Agentic Inspection):** Decomposing single-pass fixed-FPS inference from agentic test-time inspection (zooming, dynamic FPS re-sampling, Python trajectory/spectrogram scripts) quantifies how much of the emergent capability stems from native token-level perception versus tool-assisted physical measurement.

---

## 3. Positioning vs. Existing 2025–2026 Multimodal Benchmarks

| Benchmark | Hidden State / Occlusion | Native Synchronized AV | Prior Disentanglement (High vs. Zero-Prior) | Counterfactual AV Interventions | Unidentifiable Split & Epistemic Calibration | Parametric Physics Twin |
|---|---|---|---|---|---|---|
| Beyond the Visible (2025) | Yes (visual) | No | No | No | No | Partial |
| MMR-V (2025) | Indirect cues | Limited | No | No | No | No |
| VSTAT / Video-MME-Logical (2026) | Visual state | No | No | No | No | No |
| AVID (2026) | Conflict detection | Yes | No | Inconsistency | No | No |
| MentisOculi (2026) | Mental imagery | No | No | No | No | Yes |
| **INVERSE-AV (Ours)** | **Yes (physical + linguistic)** | **Yes (60fps + 48kHz)** | **Yes (paired)** | **Yes (5 paired ops)** | **Yes (Level 1–3)** | **Yes (exact Bayes bound)** |

---

## 4. Benchmark Taxonomy & Scale

### Real-World Core (Zero-Contamination, Recorded Post-Dec 2026)
- **Family A — Kinematic-Acoustic Reconstruction (300 clips):**
  - `A1_pen_occluded` (150 clips): Paper & nib hidden; pen shaft + hand kinematics + writing friction audio. Split evenly across `High-Prior` (50), `Zero-Prior` random alphanumeric codes (50), and `Minimal-Pair` confusables (50).
  - `A2_lip_silent` (150 clips): Muted/noise-masked frontal & 30° video speech. Split across `High-Prior` (50), `Zero-Prior` random NATO/phonetic codes (50), and `Minimal-Pair` viseme confusables (50).
- **Family B — Adversarial State & Permutation Tracking (300 clips):**
  - `B1_card_cup_perm` (180 clips): Deterministic cup/card swaps parameterized by swap count $N \in \{3, 6, 10\}$ and speed.
  - `B2_sleight_of_hand` (120 clips): Paired 50% legitimate vs. 50% hidden swap/palm (object-permanence violation detection + timestamp localization).
- **Family C — Stochastic Physical Inverse Inference across Identifiability Levels (300 clips):**
  - `C1_dice_L1_identifiable` (100 clips): Transparent cup or post-settle late occlusion (theoretically identifiable).
  - `C2_dice_L2_partial` (100 clips): Semi-occluded short drop with clear multi-bounce audio/kinematic cues (partially identifiable).
  - `C3_dice_L3_chaotic` (100 clips): Thick opaque cup vigorous shake & settle, audited for zero leakage (theoretically uniform $U(\{1..6\})$ control).

### Counterfactual Diagnostic Suite (Auto-Generated via `create_interventions.py`)
- Applied to a stratified 180-clip subset across Families A–C:
  - `video_only`, `audio_only`, `desync_300ms`, `desync_1000ms`, `audio_swap`, `fps_2`, `fps_5`.

### Parametric Synthetic Twin (`generate_synthetic_twin.py` + optional Blender/MuJoCo extension)
- 400 procedurally generated clips scanning continuous control variables: FPS, occlusion duration, swap count, bounce count, and audio SNR, with exact intermediate physical states and Bayes-optimal upper bounds.

---

## 5. Planned Figures & Tables

- **Figure 1 (Overview):** The Identifiability Spectrum (Deterministic -> Partially Observable -> Chaotic Unidentifiable) with sample frames, audio waveforms, and latent targets across Families A–C.
- **Figure 2 (Signal vs. Prior):** Paired slope/bar chart comparing `High-Prior` vs. `Zero-Prior` vs. `Minimal-Pair` accuracy & Bits Gained across frontier omni-models, open Video-LLMs, and humans.
- **Figure 3 (Cross-Modal Causality Matrix):** Accuracy & prediction-flip heatmap under `Full AV`, `Video-only`, `Audio-only`, `Desync (+300ms/+1s)`, and `Audio Swap`.
- **Figure 4 (Phase Transition & Calibration):** Accuracy vs. Stated Confidence vs. KL-to-Uniform across Identifiability Levels L1 -> L2 -> L3 (real + synthetic continuous sweep), highlighting the *Pseudo-Physics Hallucination* zone.
- **Table 1 (Main Leaderboard):** Models (GPT-6.3 Astra [Native & Agentic], Gemini Omni, Claude Multimodal, Qwen-Omni / open SOTA, Human Baseline) × 4 core metrics with 95% Bootstrap CIs.
- **Table 2 (Ablation: Native vs. Agentic Tool Use):** Accuracy, latency/token cost, and hallucination change when models are permitted to run code/high-FPS re-inspection.

---

## 6. Section-by-Section Page Budget (ICML 8-Page Main Paper)

1. **Introduction (1.25 pages):** Motivation from emergent native AV reasoning, why viral demos conflate perception/prior/hallucination, summary of INVERSE-AV and headline empirical discoveries.
2. **Formalization & Evaluation Metrics (1.25 pages):** Partially observable AV inverse inference setup, Identifiability Levels (L1–L3), exact definitions of Prior-Adjusted Perceptual Gain, Cross-Modal Causality Sensitivity, Identifiability-Aware Calibration (Brier, $D_{\text{KL}}(p\|U)$, Abstention, Pseudo-Physics Hallucination Rate).
3. **Benchmark Construction & Governance (1.5 pages):** PRNG-driven zero-bias collection SOP, leakage auditing, counterfactual intervention suite, parametric synthetic twin, human baseline protocol, privacy & consent.
4. **Experiments & Main Findings (2.75 pages):** Model matrix, Native vs. Agentic comparison, Claims 1–4 empirical evidence, error taxonomy & qualitative failure anatomy.
5. **Related Work & Discussion (1.0 page):** Distinction from VQA/occlusion benchmarks, implications for multimodal world models and physical side-channel privacy.
6. **Limitations & Impact Statement (0.25 page + required Impact Statement):** Responsible release, side-channel dual-use discussion.
7. **Appendix (Unlimited):** Full Datasheet (Gebru et al.), exact prompt templates, statistical significance tables, recording SOP, consent template, synthetic physics parameters.

---

## 7. Governance, Privacy & Ethics Checklist (ICML Mandatory)

- [ ] **Zero-Contamination Proof:** All videos recorded/generated after Dec 15, 2026; SHA-256 hashes logged; held-out private test split retained.
- [ ] **Informed Consent:** Written release forms from every participant appearing in lip-reading or hand-writing clips (explicitly covering public academic benchmark release).
- [ ] **Dual-Use / Side-Channel Mitigation:** Explain clearly that targets are synthetic/random non-sensitive strings (no real passwords or PII) and discuss defensive utility (measuring & mitigating video-call side-channel leakage).
- [ ] **Licensing & Hosting:** CC-BY-4.0 for metadata/videos (with research-use/anti-surveillance terms documented in Datasheet), MIT for code, persistent archive (Hugging Face + Zenodo DOI).

---

## 8. Execution Timeline (5-Week Sprint for ICML 2027)

- **Week 1 (Dec 15–22):** Finalize SOP, run PRNG cue generator, film Mini-Pilot (20 clips/family = 60 clips), run 2–3 models to verify non-degenerate difficulty band (`15%–80%`), lock synthetic twin generator.
- **Week 2 (Dec 23–29):** Scale real recording to full dataset (or 600-clip tight v1 if solo/small team), audit leakage, batch-generate counterfactual interventions & synthetic sweep.
- **Week 3 (Dec 30–Jan 05):** Full model evaluation sweep (Native + Agentic modes) + Human Baseline blind study (3–5 annotators) + statistical significance runs.
- **Week 4 (Jan 06–14):** Deep failure analysis, generate publication plots/tables, draft Sections 1–5, **submit Abstract by Jan 14**.
- **Week 5 (Jan 15–22):** Complete Appendix/Datasheet/Impact Statement, internal red-team review, **submit Full Paper by Jan 22**.
