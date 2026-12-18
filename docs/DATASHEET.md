# Datasheet for INVERSE-AV (Gebru et al. Template)

*Required governance appendix for ICML Main Track — Contribution Type: Datasets, Evaluations and Benchmarks.*

---

## 1. Motivation
- **For what purpose was the dataset created?** To rigorously evaluate partially observable audio-visual inverse inference in omni-modal models—specifically disentangling fine-grained cross-modal perception from language/statistical priors, measuring causal sensitivity under counterfactual AV interventions, and auditing epistemic calibration & pseudo-physics hallucinations past the physical identifiability boundary.
- **Who created the dataset?** [Author Team / Lab Name], Dec 2026–Jan 2027.

## 2. Composition
- **What do the instances represent?** Synchronized audio-visual clips (real 60fps/48kHz recordings + parametric PNG+WAV synthetic twins) where a target state (occluded handwritten text, muted speech, hidden cup/card position, sleight-of-hand tampering, or covered die face) must be inferred from indirect cross-modal physical cues.
- **How many instances are there?**
  - Real-world PRNG-controlled core: 900 base clips (`A1=150`, `A2=150`, `B1=180`, `B2=120`, `C1=100`, `C2=100`, `C3=100`) + paired counterfactual interventions.
  - Parametric synthetic twin: 210 base PNG+WAV clips (`S0_pen=60`, `S1_cup=30`, `B2_sleight=30`, `C1/C2/C3_dice=90`) + 630 materialized counterfactual AV clips (`840` total).
- **Are there labels/targets?** Yes; all targets are programmatically generated via seeded PRNG prior to capture (`scripts/generate_prompts.py`) and verified against raw unedited reveal tails, or analytically computed for synthetic twins (`target_distribution`).
- **Does the dataset contain confidential or sensitive information?** No. All written/spoken targets are synthetic English words, minimal pairs, or uniformly random alphanumeric/codebook sequences—never real passwords, PII, or confidential communications.

## 3. Collection & Preprocessing Process
- **How was the data acquired?** Following [DATA_COLLECTION_SOP.md](DATA_COLLECTION_SOP.md) on fixed-tripod matte setups with manual AE/AF lock, external mic, and automated PRNG cue sheets. Synthetic twins are generated deterministically via `scripts/generate_synthetic_twin.py` (`seed=20270122`).
- **Contamination Prevention:** All clips were recorded or generated after Dec 15, 2026 (post-cutoff of GPT-6.3 Astra and 2026 frontier models). SHA-256 hashes are logged per clip; a held-out private test split is reserved for leaderboard verification.
- **Leakage & Statistical Bias Audits:** Every batch is audited via `scripts/audit_dataset.py` (schema completeness, media existence, and $\chi^2$ goodness-of-fit tests on discrete physical targets) plus manual specular-reflection and reveal-trim verification.

## 4. Ethics, Consent & Dual-Use Governance
- **Informed Consent:** All human participants appearing in `A1_pen_occluded` or `A2_lip_silent` sign written release forms ([CONSENT_TEMPLATE.md](CONSENT_TEMPLATE.md)) explicitly permitting public academic benchmark distribution.
- **Dual-Use / Side-Channel Risk Mitigation:** Tasks like occluded handwriting and muted lip-reading relate to physical side-channel privacy. We release strictly non-sensitive synthetic targets and frame the benchmark to help the community **measure, bound, and defend against** unintended side-channel leakage in video conferencing and wearable cameras.

## 5. Distribution & Maintenance
- **License:** Code under MIT License; synthetic & real benchmark clips/metadata under CC-BY-4.0 (with anti-surveillance intended-use documentation).
- **Hosting:** Persistent archival planned on Hugging Face Datasets + Zenodo DOI upon camera-ready release.
