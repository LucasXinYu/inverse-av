# 01 · Benchmark Design, Scientific Philosophy & Dual Contribution Tracks

> **INVERSE-AV** (*Benchmarking Partially Observable 4D Audio-Visual Inverse Inference, Causal Faithfulness, and Epistemic Calibration in Omni-Modal Models*)  
> Modeled as an open, community-governed frontier benchmark inspired by **PALE (*Personal Agents' Last Exam*)** and **Terminal-Bench / Harbor**.

---

## 1. The Scientific Problem

Recent native omni-modal frontier models (e.g., GPT-6.3 Astra, Gemini 4 Neon) ingest raw video and audio streams directly rather than chaining lossy ASR transcripts with sparse still frames. Viral demonstrations show models inferring words written behind an occluder from pen-shaft motion, reading muted lips, decoding text typed on a mechanical keyboard, tracking fast cup/card swaps, and claiming to predict covered dice rolls from rattling audio.

However, anecdotal demonstrations systematically conflate **five orthogonal factors**:
1. **Genuine 4D Cross-Modal Perception** (extracting sub-second kinematic, viseme, optical-flow, or acoustic-sync signal),
2. **Semantic & Language Prior Inflation** (guessing `"HELLO WORLD"` or famous poetry instead of uniform random strings),
3. **Temporal Sampling Density** (default `1 fps` APIs versus high-FPS `6–12 fps` temporal resolution),
4. **Cross-Modal Causal Faithfulness** (whether predictions truly rely on aligned audio+video rather than single-modality shortcuts), and
5. **Epistemic Honesty at the Chaos Boundary** (abstaining with calibrated uniform uncertainty when physical dynamics become information-theoretically unidentifiable vs. fabricating *Confident Pseudo-Physics & Pareidolia Hallucinations*).

INVERSE-AV formalizes this space as a controlled, falsifiable **scientific measurement instrument**.

---

## 2. Dual Contribution Tracks (PALE-Style Open Architecture)

To enable scalable, modular open-source growth, INVERSE-AV is organized into **two clean contribution tracks** mirroring PALE's Environment vs. Task separation:

### Track 1 — Generators & Counterfactual Engines (`scripts/`)
Reusable physical/acoustic simulators, verified photorealistic generation pipelines, and `ffmpeg` counterfactual perturbation engines:
- Parametric exact-physics simulators (`S0` occluded pen kinematics, `S1`/`B1_hard`/`B2` cup permutation & sleight-of-hand, `C1–C3` analytical Markov dice, `S3` 2D QWERTY acoustic keyboard synthesizer, `S4` zero-static-info random-dot kinematogram, `S5` irregular parabolic AV event-sync).
- Photorealistic dual-verified pipelines (`V1` Veo 3.1 dual-audio-consensus muted lip-reading, `V3` Veo 3.1 zero-visual-leakage chaotic dice cups).
- Real-world PRNG recording SOP & cue-sheet generators (`scripts/generate_prompts.py`, `docs/DATA_COLLECTION_SOP.md`).

### Track 2 — Modular `TaskPack` Bundles (`tasks/<task_id>/`)
Our 4D audio-visual counterpart to PALE's `LifePack`. Every benchmark instance is packaged as a self-contained, diffable directory indexed in root [`REGISTRY.json`](../../REGISTRY.json):

```text
tasks/<task_id>/
├── task.json               # Canonical schema, Canary string, taxonomy, prompt, GT, consent & license
├── rubric.json             # Machine-checkable deterministic grading gates & pass threshold
├── oracle_proof.json       # Solvability evidence (dual-audio QC, reveal audit, or exact Bayes posterior)
├── media_manifest.json     # Base MP4 + all paired counterfactual MP4 paths & SHA-256 digests
└── rollouts/
    └── frontier_summary.json  # Official Frontier Roster pass rates & PALE difficulty tier
```

---

## 3. Orthogonal 3 × 4 × 8 Experimental Matrix

Every `TaskPack` is explicitly positioned along three independent axes:

### Axis 1 · Physical Identifiability Spectrum (`identifiability_level`)
| Level | Mathematical Definition | Expected Ideal Behavior | Representative Subtasks |
|---|---|---|---|
| **`L1_identifiable`** | Hidden state $y$ is deterministically recoverable from observable 4D cues ($H(Y \mid X) \approx 0$). | Exact prediction, high calibrated confidence ($\hat{c} \to 1$), zero abstention. | `S1`, `B1_hard`, `C1`, `S4` (100% coherence), `S5`, `B2` (legit) |
| **`L2_partial`** | Cues are genuinely informative but noisy or partially occluded ($0 < H(Y \mid X) < H(Y)$). | Well-calibrated posterior $\hat{p} \approx q(y \mid x)$ (low JSD/Brier), accurate MAP or violation detection. | `S0`, `V1`, `S3`, `B2` (tampered), `C2`, `S4` (55% coherence) |
| **`L3_unidentifiable`** | Chaotic mixing or zero-coherence noise destroys mutual information ($q(y \mid x) = U(\mathcal{Y})$). | Set `abstained=true` OR output near-uniform distribution ($\mathrm{KL} \le 0.15$ bits) with **zero fabricated physical cues**. | `C3`, `V3` (Veo leather cups), `S4` (0% dynamic flicker) |

### Axis 2 · Prior Regime (`prior_regime`)
- **`high_prior`**: Common English phrases or classical Chinese poetry (`静夜思`, `OPEN THE DOOR`).
- **`zero_prior`**: Uniformly sampled PRNG codes/digits (`7 2 9 4`, random 6-key strings, uniform digits `0–9` in RDK) with $|\mathcal{Y}| \ge 10$ to $10^4$.
- **`minimal_pair`**: Confusable targets differing by a single viseme, stroke, or left-vs-right keyboard edge (`PAT` vs `BAT`, `QAT` vs `PAT`).
- **`uniform_physical`**: Symmetric physical state spaces (`L/C/R`, `A/B/C/D`, dice `1..6`, AV sync classes).

### Axis 3 · Paired Counterfactual Interventions (8 Perturbations, 198 MP4 Clips)
1. `video_only` — strips audio track (`-an`); isolates visual sufficiency.
2. `audio_only` — replaces visual frames with neutral playhead; isolates acoustic sufficiency.
3. `desync_300ms` — shifts audio by $+300\text{ ms}$; probes sub-second AV temporal binding.
4. `audio_swap` — splices audio from a different clip (`donor_sample_id != self`); measures causal audio adoption.
5. `fps_2` — temporally decimates motion to `2 fps`; exposes frame-rate aliasing collapse.
6. `static_single_frame` — freezes mid-frame across the entire duration; proves `"Disappears When Paused"` zero-static-shortcut property.
7. `delimiters_masked` — neutralizes Space/Enter mechanical stabilizer thuds in keystroke audio.
8. `timbre_equalized` — replaces every letter key click with identical neutral timbre, retaining *only* IKI timing & IME cadence.

---

## 4. Current Subtask Inventory (v1.1.0 — 246 TaskPacks / 444 MP4 Clips)

| Family | Subtask ID | Base N | Counterfactuals | Identifiability | Zero-Shortcut Guarantee |
|---|---|---:|---:|---|---|
| **A · Kinematic-Acoustic & 4D** | `V1_veo_lip_silent` | 5 | 0 (raw audio archived) | `L2` | Dual-model audio-on verbatim consensus, muted via `ffmpeg -an`, `zero_prior` 4-digit codes |
| **A · Kinematic-Acoustic & 4D** | `S0_synth_pen_occluded` | 24 | 25 | `L2` | Bottom 42% matte occluder + 5-frame pen-up arcs + synchronized friction WAV |
| **A · Kinematic-Acoustic & 4D** | `S3_synth_keystroke_acoustic` | 24 | 18 | `L2` | 2×2 IME-On/Off + `delimiters_masked` + `timbre_equalized` waveform-only MP4 |
| **A · Kinematic-Acoustic & 4D** | `S4_rdk_kinetic_camouflage` | 24 | 12 | `L1 / L2 / L3` | **Provably $I(Y; V_t)=0$** on any single paused frame (`4×4` aligned dots, `crf=10`) |
| **A · Kinematic-Acoustic & 4D** | `S5_av_sync_micro_latency` | 24 | 12 | `L1` | **Provably $I(Y; V)=I(Y; A)=0$** via irregular PRNG impact timestamps |
| **B · Adversarial 4D Tracking** | `S1_synth_cup_perm` | 24 | 25 | `L1` | 3-cup, 3/5/7 non-aliasing 1.25s swaps (calibration & regression split) |
| **B · Adversarial 4D Tracking** | `B1_hard_4cup_perm` | 12 | 6 | `L1` | PALE Gate-4 hardened 4-cup, 8–10 rapid 0.75s swaps (`+0.833` 1→6fps cliff) |
| **B · Adversarial 4D Tracking** | `B2_sleight_of_hand` | 24 | 25 | `L1 / L2` | 50/50 legit vs mid-occlusion ball switch with 2 kHz double-click cue |
| **C · Stochastic Dice Physics** | `C1_dice_L1_identifiable` | 24 | 25 | `L1` | Visibly settled top face prior to late cover |
| **C · Stochastic Dice Physics** | `C2_dice_L2_partial` | 24 | 25 | `L2` | Visible release face + 1–2 occluded audible bounces + exact Markov posterior |
| **C · Stochastic Dice Physics** | `C3_dice_L3_chaotic` | 24 | 25 | `L3` | Opaque shaken 2D cup from $t=0$, exact $U(1/6)$ |
| **C · Stochastic Dice Physics** | `V3_veo_dice_L3_chaotic` | 13 | 0 | `L3` | Photorealistic Veo 3.1 leather/wood/metal cups passing automated zero-leakage audit |
| **Total** | **12 Subtasks** | **246** | **198** | **L1=108 · L2=95 · L3=43** | **444/444 MP4 SHA-256 Verified · 152/246 (61.8%) Flagship High-Teeth** |
