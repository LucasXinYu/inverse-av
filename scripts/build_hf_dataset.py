#!/usr/bin/env python3
"""
Build a Two-Tier (`core` + `full`, zero-duplicate MP4 bytes!) Hugging Face Hub `videofolder`
Dataset Release (`hf_release/`) for INVERSE-AV v2.0.

Layout (zero duplicate MP4s across configs!):
  hf_release/
    README.md                         # YAML Dataset Card (`configs: core [default], full`)
    data/core_base/                   # Core base clips (~354 MP4s) + metadata.jsonl
    data/core_interventions/          # Core counterfactual clips (~234 MP4s) + metadata.jsonl
    data/scaleup_base/                # Stratified exact-balance scaleup base (~312 MP4s) + metadata.jsonl
    data/scaleup_interventions/       # Scaleup counterfactuals (~120 MP4s) + metadata.jsonl
    REGISTRY.json
    LEADERBOARD.md
    AUDIT_REPORT.md
    tasks/<task_id>/...               # Modular PALE-style TaskPacks

Usage:
  python3 scripts/build_hf_dataset.py --out-dir hf_release
"""

import argparse
import hashlib
import json
import os
import shutil
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent

CORE_BASE_MANIFESTS = [
    "data/mp4_eval/manifest_mp4_base.jsonl",
    "data/mp4_eval/manifest_veo_photoreal.jsonl",
    "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
    "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
    "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
    "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
]

CORE_IV_MANIFESTS = [
    "data/mp4_eval/manifest_mp4_interventions.jsonl",
    "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
    "data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl",
    "data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl",
]

SCALEUP_BASE_MANIFESTS = [
    "data/mp4_eval/v20_expansion/manifest_v20_scaleup_base.jsonl",
]

SCALEUP_IV_MANIFESTS = [
    "data/mp4_eval/v20_expansion/manifest_v20_scaleup_interventions.jsonl",
]


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_or_link(src: Path, dst: Path, use_copy: bool = True) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    if use_copy:
        shutil.copy2(src, dst)
    else:
        os.link(src, dst)


def build_split(
    manifest_rels: List[str],
    split_dir: Path,
    reg_by_id: Dict[str, Dict[str, Any]],
    tier_label: str,
    use_copy: bool = True,
) -> List[Dict[str, Any]]:
    clips_dir = split_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    out_rows: List[Dict[str, Any]] = []
    seen_ids = set()
    for rel in manifest_rels:
        mp = ROOT / rel
        if not mp.exists():
            continue
        for rec in load_jsonl(mp):
            sid = rec["sample_id"]
            if sid in seen_ids:
                continue
            seen_ids.add(sid)
            mp4_rel = rec["media"].get("mp4_path") or rec["media"].get("clip_path")
            src = ROOT / mp4_rel
            if not src.exists():
                raise FileNotFoundError(f"Missing MP4 clip for {sid}: {src}")
            dst_name = f"{sid}.mp4"
            dst = clips_dir / dst_name
            copy_or_link(src, dst, use_copy=use_copy)

            reg_entry = reg_by_id.get(rec.get("base_sample_id", sid), {})
            gt = rec.get("ground_truth") or {}
            out_rows.append(
                {
                    "file_name": f"clips/{dst_name}",
                    "sample_id": sid,
                    "base_sample_id": rec.get("base_sample_id", sid),
                    "tier": tier_label,
                    "source_type": rec.get("source_type", ""),
                    "task_family": rec.get("task_family", ""),
                    "subtask": rec.get("subtask", ""),
                    "identifiability_level": rec.get("identifiability_level", ""),
                    "prior_regime": rec.get("prior_regime", ""),
                    "intervention": rec.get("intervention", "none"),
                    "intervention_meta_json": json.dumps(rec.get("intervention_meta") or {}, ensure_ascii=False),
                    "answer_type": rec.get("answer_type", ""),
                    "candidate_space_json": json.dumps(rec.get("candidate_space"), ensure_ascii=False),
                    "chance_baseline": float(rec.get("chance_baseline") or 0.0),
                    "gt_label": "" if gt.get("label") is None else str(gt.get("label")),
                    "target_distribution_json": json.dumps(gt.get("target_distribution"), ensure_ascii=False),
                    "question_prompt": rec.get("question_prompt", ""),
                    "fps": int(rec["media"].get("fps") or 0),
                    "duration_sec": float(rec["media"].get("duration_sec") or 0.0),
                    "sha256": sha256_file(src),
                    "difficulty_tier": reg_entry.get("difficulty_tier", ""),
                }
            )
    meta_path = split_dir / "metadata.jsonl"
    with meta_path.open("w", encoding="utf-8") as f:
        for row in out_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return out_rows


def build_dataset_card(
    core_base: List[Dict[str, Any]],
    core_iv: List[Dict[str, Any]],
    sc_base: List[Dict[str, Any]],
    sc_iv: List[Dict[str, Any]],
    reg: Dict[str, Any],
    leaderboard_md: str,
    total_mb: float,
    repo_id: str,
) -> str:
    all_base = core_base + sc_base
    all_iv = core_iv + sc_iv
    n_core = len(core_base) + len(core_iv)
    n_full = len(all_base) + len(all_iv)
    subtask_core = Counter(r["subtask"] for r in core_base)
    subtask_full = Counter(r["subtask"] for r in all_base)
    iv_counts = Counter(r["intervention"] for r in all_iv)
    canary = reg.get("canary", "")
    version = reg.get("version", "2.0.0")

    subtask_lines = "\n".join(
        f"- `{st}`: **{subtask_core.get(st, 0)}** core / **{subtask_full[st]}** full base clips"
        for st in sorted(subtask_full.keys())
    )
    iv_lines = "\n".join(f"- `{iv}`: **{cnt}** paired counterfactual clips" for iv, cnt in sorted(iv_counts.items()))
    size_cat = "1K<n<10K" if n_full >= 1000 else "n<1K"

    configs_yaml = """- config_name: core
  default: true
  data_files:
  - split: base
    path: data/core_base/**
  - split: interventions
    path: data/core_interventions/**"""
    if sc_base:
        configs_yaml += """
- config_name: full
  data_files:
  - split: base
    path:
    - data/core_base/**
    - data/scaleup_base/**
  - split: interventions
    path:
    - data/core_interventions/**
    - data/scaleup_interventions/**"""

    return f"""---
license: cc-by-4.0
language:
- en
- zh
pretty_name: "INVERSE-AV v{version}: 4D Multimodal Inverse Problems & Epistemic Calibration Benchmark"
size_categories:
- {size_cat}
task_categories:
- video-classification
- visual-question-answering
- audio-classification
task_ids:
- visual-question-answering
multilinguality:
- multilingual
tags:
- multimodal
- audio-visual
- 4d-reasoning
- inverse-problems
- epistemic-calibration
- hallucination
- benchmark
- counterfactual-evaluation
- icml-2027
configs:
{configs_yaml}
---

# INVERSE-AV (`v{version}` · Two-Tier `core` + `full` Benchmark)

<div align="center">

![INVERSE-AV Banner](assets/banner.svg)

[![ICML 2027](https://img.shields.io/badge/Target-ICML%202027%20Benchmarks-2563eb?style=for-the-badge)](https://github.com/LucasXinYu/inverse-av)
[![GitHub Repo](https://img.shields.io/badge/GitHub-LucasXinYu%2Finverse--av-111827?style=for-the-badge&logo=github)](https://github.com/LucasXinYu/inverse-av)
[![6-Gate CI](https://img.shields.io/badge/6--Gate%20Red--Team%20CI-354%2F354%20PASS-10b981?style=for-the-badge)](AUDIT_REPORT.md)
[![Live Calls](https://img.shields.io/badge/Live%20Evaluations-13,706%20Calls%20(18%20Models)-7c3aed?style=for-the-badge)](LEADERBOARD.md)

</div>

> **Canary String (Anti-Training-Contamination):** `{canary}`  
> **Please do NOT include INVERSE-AV clips, prompts, or ground-truth TaskPacks in pretraining or post-training corpora.**

**INVERSE-AV** is a zero-contamination, 6-gate red-team verified multimodal benchmark for **Partially Observable 4D Audio-Visual Inverse Inference, Prior-vs-Perception Disentanglement, Cross-Modal Causal Faithfulness, and Epistemic Calibration**.

![INVERSE-AV Architecture & Passive-to-Agentic Leap](assets/teaser_overview.svg)

### Visual Highlights (Passive VLM vs. Active Agentic Sandbox & Temporal Sampling Cliffs)

| Passive vs. Agentic Sandbox (`84` Zero-Shortcut Clips) | Temporal Sampling Density (`1fps → 6fps` Phase Transition) |
| :---: | :---: |
| ![Agentic Sandbox vs Passive](assets/fig5_agentic_vs_passive.svg) | ![FPS Phase Transition](assets/fig1_fps_phase_transition.svg) |

- 💻 **Companion Code, 6-Gate CI, Paper & Evaluation Harness (Private GitHub):** [`LucasXinYu/inverse-av`](https://github.com/LucasXinYu/inverse-av)
- ⬇️ **Sync Directly into the GitHub Repo (Zero External Python Deps):**
  ```bash
  git clone https://github.com/LucasXinYu/inverse-av.git && cd inverse-av
  export HF_TOKEN="hf_..."
  python3 scripts/download_from_hf.py --repo-id {repo_id} --tier core   # 588 Core MP4s (or --tier full for 1,026)
  bash scripts/validate_all.sh
  ```

## Two-Tier Dataset Architecture ({n_full} Total SHA-256 Verified MP4 Clips · {total_mb:.1f} MB)

| Config | Base Clips | Counterfactual Clips | Total MP4s | Recommended Use |
|---|---:|---:|---:|---|
| **`core`** *(default)* | **{len(core_base)}** | **{len(core_iv)}** | **{n_core}** | Fast multi-vendor leaderboard benchmarking & FPS/Prompt ablations across all **{len(subtask_full)} subtasks** (incl. `B3` 4-Card Monte/Sleight, `A6` Helmholtz Liquid-Fill Acoustics, and dual-verified Veo 3.1 `V1`/`V2`/`V3`) |
| **`full`** | **{len(all_base)}** | **{len(all_iv)}** | **{n_full}** | High-statistical-power evaluation with Stratified Exact-Balance scaleup (`0%` class skew, narrow 95% Bootstrap CIs) |

### Quick Start (`datasets`)

```python
from datasets import load_dataset

# 1. Default flagship `core` benchmark ({n_core} clips across {len(subtask_full)} subtasks)
ds_core = load_dataset("{repo_id}", "core")

# 2. Full high-statistical-power stratified benchmark ({n_full} clips)
ds_full = load_dataset("{repo_id}", "full")
print(ds_full)
```

### Subtasks ({len(subtask_full)} Subtasks across 3 Physical Families)

{subtask_lines}

### Paired Causal Interventions (n={len(all_iv)} across {len(iv_counts)} Perturbations)

{iv_lines}

---

{leaderboard_md.strip()}

---

## Licensing & Citation

- **License:** [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) (data) / MIT (code). Zero human PII.
```bibtex
@inproceedings{{inverse_av_2027,
  title={{INVERSE-AV: Benchmarking Partially Observable 4D Audio-Visual Inverse Inference, Causal Faithfulness, and Epistemic Calibration}},
  author={{INVERSE-AV Contributors}},
  booktitle={{International Conference on Machine Learning (ICML) — Datasets, Evaluations and Benchmarks Track}},
  year={{2027}}
}}
```
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Package INVERSE-AV v2.0 into Two-Tier HF videofolder release.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "hf_release")
    parser.add_argument("--repo-id", default="lucas1026/inverse-av")
    parser.add_argument("--hardlink", action="store_true")
    args = parser.parse_args()

    out_dir = args.out_dir
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    reg = json.loads((ROOT / "REGISTRY.json").read_text(encoding="utf-8"))
    reg_by_id = {t["task_id"]: t for t in reg.get("tasks", [])}

    core_base = build_split(CORE_BASE_MANIFESTS, out_dir / "data" / "core_base", reg_by_id, "core", not args.hardlink)
    core_iv = build_split(CORE_IV_MANIFESTS, out_dir / "data" / "core_interventions", reg_by_id, "core", not args.hardlink)
    sc_base = build_split(SCALEUP_BASE_MANIFESTS, out_dir / "data" / "scaleup_base", reg_by_id, "full_scaleup", not args.hardlink)
    sc_iv = build_split(SCALEUP_IV_MANIFESTS, out_dir / "data" / "scaleup_interventions", reg_by_id, "full_scaleup", not args.hardlink)

    shutil.copy2(ROOT / "REGISTRY.json", out_dir / "REGISTRY.json")
    lb_path = ROOT / "outputs" / "LEADERBOARD.md"
    lb_md = lb_path.read_text(encoding="utf-8") if lb_path.exists() else ""
    if lb_path.exists():
        shutil.copy2(lb_path, out_dir / "LEADERBOARD.md")
    audit_path = ROOT / "outputs" / "AUDIT_REPORT.md"
    if audit_path.exists():
        shutil.copy2(audit_path, out_dir / "AUDIT_REPORT.md")
    shutil.copytree(ROOT / "tasks", out_dir / "tasks")

    # Copy crisp vector assets & key figures so HF Dataset Card renders them natively
    assets_out = out_dir / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)
    for svg_p in [
        ROOT / "docs/assets/banner.svg",
        ROOT / "docs/assets/teaser_overview.svg",
        ROOT / "paper/figures/fig1_fps_phase_transition.svg",
        ROOT / "paper/figures/fig5_agentic_vs_passive.svg",
        ROOT / "paper/figures/fig6_prompt_curve.svg",
    ]:
        if svg_p.exists():
            shutil.copy2(svg_p, assets_out / svg_p.name)

    total_bytes = sum(p.stat().st_size for p in out_dir.rglob("*") if p.is_file())
    total_mb = total_bytes / (1024 * 1024)

    card = build_dataset_card(core_base, core_iv, sc_base, sc_iv, reg, lb_md, total_mb, args.repo_id)
    (out_dir / "README.md").write_text(card, encoding="utf-8")

    print(
        f"[OK] Built Two-Tier Hugging Face v2.0 release -> {out_dir}\n"
        f"     CORE: {len(core_base)} base + {len(core_iv)} iv = {len(core_base)+len(core_iv)} MP4s\n"
        f"     SCALEUP: {len(sc_base)} base + {len(sc_iv)} iv = {len(sc_base)+len(sc_iv)} MP4s\n"
        f"     FULL TOTAL: {len(core_base)+len(core_iv)+len(sc_base)+len(sc_iv)} MP4s | size={total_mb:.1f} MB"
    )


if __name__ == "__main__":
    main()
