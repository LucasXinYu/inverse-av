# 05 · Reviewer Playbook, Governance & Co-Authorship Policy

Modeled after open community-maintained benchmarks (**PALE** and **Terminal-Bench**), INVERSE-AV separates **automated objective verification** from **transparent maintainer peer review**.

---

## 1. The 5-Stage Pull Request Review Workflow

Every contributed TaskPack PR progresses through five auditable stages:

1. **Stage 1 · Proposal Triage (GitHub Issue):** Maintainer checks novelty, scientific alignment with Claims 1–5, privacy compliance, and non-overlap with existing subtasks.
2. **Stage 2 · Automated 5-Gate CI (`.github/workflows/benchmark-ci.yml`):** Must turn green before human review begins (`Gate 1` Integrity/Canary/SHA-256 → `Gate 2` 100% Oracle → `Gate 3` Anti-Shortcut/Zero-Leakage → `Gate 4` Frontier Teeth → `Gate 5` 6-Pillar Rubric).
3. **Stage 3 · Media & Physical Audit (Human Maintainer):** Maintainer watches a random spot-check (minimum 20% of clips, or 100% for $\le 10$ clips) in the local 4D Arena (`python3 web/server.py --port 8765`), checking:
   - Any unintended reflection, translucency, caption artifact, or audio bleed-through;
   - Genuine physical solvability for `L1`/`L2` (human blind spot-check) and genuine unidentifiability for `L3`;
   - Counterfactual integrity (`static_single_frame` really removes motion; `audio_swap` donor is distinct and audible; `video_only` has zero audio track).
4. **Stage 4 · Frontier Teeth & Saturation Check:** Maintainer verifies the PR's Frontier Roster rollout outcomes in `rollouts/frontier_summary.json` ($\ge 3$ frontier models).
   - Purely saturated tasks ($>65\%$ frontier pass) are NOT merged into the Flagship Track unless explicitly justified as paired calibration controls.
5. **Stage 5 · Merge, Registry Sync & Public Portal Rebuild:**
   ```bash
   python3 scripts/package_tasks.py
   bash scripts/validate_all.sh
   python3 scripts/build_public_site.py
   ```
   Pushing to `main` triggers `.github/workflows/deploy-pages.yml`, refreshing the public leaderboard and 246+ TaskPack browser automatically.

---

## 2. Anti-Contamination & Saturation Lifecycle Policy

- **Canary Enforcement:** Every `task.json`, `REGISTRY.json`, `README.md`, and public webpage embeds:
  `INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:8f4c9a2e-7b1d-4e6a-9c3f-2027icml`
- **Living Hardening Policy:** Whenever a subtask exceeds **70% mean Frontier Roster pass rate** across two consecutive model generations (as happened with 3-swap `S1_synth_cup_perm` in v1.0.0), maintainers retain the original split in the **Regression Tier** for longitudinal comparability and introduce a **Hardened Challenge Split** (e.g., `B1_hard_4cup_perm` in v1.1.0, pushing to 4 cups & 8–10 rapid swaps).
- **Versioned Releases (`CHANGELOG.md`):** Leaderboard scores are always tagged with the exact benchmark version (`v1.0.0` = 354 clips; `v1.1.0` = 444 clips) so cross-version numbers are never mixed silently.

---

## 3. Privacy, Ethics & Side-Channel Responsibility

Evaluating muted lip-reading, occluded handwriting, and mechanical keyboard acoustics touches real-world physical side-channel privacy. INVERSE-AV enforces strict safeguards:
- **Strictly Synthetic / Non-Sensitive Targets:** Never record real passwords, PINs, private messages, or personal identifiers. All targets must be seeded PRNG codes or public-domain phrases/poems.
- **Explicit Informed Consent:** Every recording containing an identifiable human face, voice, or hand MUST carry a verifiable `consent_id` matching [`docs/CONSENT_TEMPLATE.md`](../CONSENT_TEMPLATE.md).
- **Defensive Scientific Framing:** Benchmark findings are published to measure, bound, and motivate lightweight defensive countermeasures (e.g., audio noise masking, randomized IME pacing, anti-side-channel conference codecs).

---

## 4. Transparent Credit & Co-Authorship Policy

Inspired by collaborative frontier benchmarks like PALE:
- **1+ Accepted TaskPack PR:** Permanently listed in [`CONTRIBUTORS.md`](../../CONTRIBUTORS.md), release notes, and public website acknowledgments.
- **10+ Accepted Flagship-Tier Real-World TaskPacks** (or **1 Complete Verified New Task Family + Paired Counterfactuals + Frontier Roster Analysis**): Eligible for **co-authorship** on upcoming INVERSE-AV technical reports and conference papers (ICML / NeurIPS / ICLR), contingent on participating in quality auditing and manuscript verification.
