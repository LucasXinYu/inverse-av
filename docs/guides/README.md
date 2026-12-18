# INVERSE-AV Public Documentation Handbook

Welcome to the official documentation portal for **INVERSE-AV** (*Open Benchmark for Partially Observable 4D Audio-Visual Inverse Inference*).

| # | Guide | Audience | Summary |
|---:|---|---|---|
| **01** | [Benchmark Design & Dual Contribution Tracks](01_BENCHMARK_DESIGN.md) | All Researchers | Scientific motivation, PALE-style Track 1 (Generators) vs. Track 2 (`TaskPack`), 3×4×8 orthogonal matrix, and full 12-subtask inventory (`246` tasks / `444` MP4s). |
| **02** | [Task Authoring & Anti-Shortcut Cookbook](02_TASK_AUTHORING_HANDBOOK.md) | Task Contributors | Concrete step-by-step instructions to create new real-camera or synthetic tasks, `ffmpeg` counterfactual recipes, `scaffold_task.py` CLI, and Good vs. Rejected examples. |
| **03** | [Rubric Specification, Oracle Proof & 5-Gate CI](03_RUBRIC_AND_VERIFICATION_SPEC.md) | Authors & Auditors | Field-by-field JSON specs for `task.json`, `rubric.json`, `oracle_proof.json`, `media_manifest.json`, `frontier_summary.json`, deterministic grader gates, and PALE difficulty tiers. |
| **04** | [Model Evaluation & Leaderboard Submission](04_MODEL_EVALUATION_AND_SUBMISSION.md) | Model Developers | Running `model_adapters.py` across Vertex AI, OpenAI/Astra, Anthropic, and vLLM, auditing L3 hallucinations, and submitting official Leaderboard entries. |
| **05** | [Reviewer Playbook, Governance & Co-Authorship](05_REVIEWER_AND_GOVERNANCE_PLAYBOOK.md) | Maintainers & Reviewers | 5-stage PR review checklist, anti-contamination Canary policy, saturation hardening lifecycle (`S1 -> B1_hard`), privacy redlines, and co-authorship criteria. |
| **06** | [Public Hosting & One-Click Launch Guide](06_DEPLOYMENT_AND_HOSTING.md) | Maintainers / Mirrors | Publishing the GitHub repo, enabling GitHub Pages (`site/`), hosting the 444-MP4 archive on GitHub Releases / Hugging Face, and SHA-256 verification. |

### Related Core Governance Artifacts
- [Field Data Collection SOP](../DATA_COLLECTION_SOP.md) · [Datasheet (Gebru et al.)](../DATASHEET.md) · [Consent Template](../CONSENT_TEMPLATE.md)
- [6-Pillar PR Review Rubric](../prompts/task_review_rubric.md) · [Contributing Guide](../../CONTRIBUTING.md) · [Audit Report](../../outputs/AUDIT_REPORT.md)
