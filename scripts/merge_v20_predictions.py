#!/usr/bin/env python3
"""
Merge new v2.0 Core predictions (`outputs/predictions_v20/*.jsonl`) into each model's canonical
`outputs/predictions/*_judged.jsonl`, re-run `judge_hallucination.py` across ALL 588 Core clips,
and regenerate the analytical `ceiling_bayes_oracle_judged.jsonl` across all 588 Core clips.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from reference_baselines import run_bayes_oracle  # noqa: E402

CORE_MANIFESTS = [
    "data/mp4_eval/manifest_mp4_base.jsonl",
    "data/mp4_eval/manifest_veo_photoreal.jsonl",
    "data/mp4_eval/manifest_mp4_interventions.jsonl",
    "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
    "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
    "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
    "data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl",
    "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
    "data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl",
    "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
]


def load_jsonl(p: Path) -> List[Dict[str, Any]]:
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main() -> None:
    manifest_paths = [ROOT / m for m in CORE_MANIFESTS if (ROOT / m).exists()]
    all_samples = [r for mp in manifest_paths for r in load_jsonl(mp)]
    print(f"[INFO] Loaded {len(all_samples)} CORE samples across {len(manifest_paths)} manifests.")

    # 1. Regenerate exact Bayes-Optimal Oracle across ALL CORE clips (incl. B3/A6/V2!)
    oracle_rows = []
    for s in all_samples:
        row = run_bayes_oracle(s)
        if s["subtask"] == "B3_card_monte_sleight" and s["identifiability_level"] != "L3_unidentifiable":
            row["sleight_detected"] = bool(s["ground_truth"]["script_details"].get("is_tampered", False))
            row["sleight_window_sec"] = s["ground_truth"]["script_details"].get("tamper_window_sec")
        oracle_rows.append(row)
    oracle_p = ROOT / "outputs/predictions/ceiling_bayes_oracle_judged.jsonl"
    oracle_p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in oracle_rows) + "\n", encoding="utf-8")
    print(f"[OK] Updated Bayes-Optimal Oracle ({len(oracle_rows)} clips) -> {oracle_p.name}")

    # 2. Merge each model's v2.0 predictions into outputs/predictions/<slug>_judged.jsonl and re-judge
    v20_dir = ROOT / "outputs/predictions_v20"
    merged_count = 0
    for v20_file in sorted(v20_dir.glob("*.jsonl")):
        slug = v20_file.stem
        target = ROOT / "outputs/predictions" / f"{slug}_judged.jsonl"
        by_sid: Dict[str, Dict[str, Any]] = {}
        for r in load_jsonl(target):
            by_sid[r["sample_id"]] = r
        new_rows = load_jsonl(v20_file)
        for r in new_rows:
            by_sid[r["sample_id"]] = r

        tmp_merged = v20_dir / f"__merged_{slug}.jsonl"
        tmp_merged.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in by_sid.values()) + "\n",
            encoding="utf-8",
        )
        cmd = [
            sys.executable,
            str(ROOT / "scripts/judge_hallucination.py"),
            "--manifests",
            *[str(p) for p in manifest_paths],
            "--predictions",
            str(tmp_merged),
            "--out-file",
            str(target),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        tmp_merged.unlink(missing_ok=True)
        merged_count += 1
        print(f"  [MERGED & JUDGED] {target.name}: total={len(by_sid)} (+{len(new_rows)} v2.0)")

    print(f"[DONE] Merged and re-judged {merged_count} models across {len(all_samples)} CORE clips!")


if __name__ == "__main__":
    main()
