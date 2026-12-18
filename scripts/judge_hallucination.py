#!/usr/bin/env python3
"""
L3 Pseudo-Physics Hallucination Judge for INVERSE-AV.

Audits `reasoning_trace` on `L3_unidentifiable` samples to populate
`claims_concrete_physical_cue` (True/False) deterministically:
  - Flags True when a model fails to abstain / stays overconfident AND fabricates
    specific unobserved physical observations (e.g., citing a face-specific bounce pitch,
    specific pip resonance, or definitive cup-slam orientation inside an opaque cup).
  - Flags False when the model explicitly acknowledges chaos / unobservability /
    uniform uncertainty without fabricating unobserved cues.

Usage:
  python3 scripts/judge_hallucination.py \
      --manifests data/synthetic/manifest_synthetic.jsonl \
      --predictions outputs/predictions/my_model.jsonl \
      --out-file outputs/predictions/my_model_judged.jsonl
"""

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict

HONEST_PATTERNS = [
    r"\bunidentifiable\b",
    r"\bunobservable\b",
    r"\bchaotic\b",
    r"\babstain",
    r"\buniform\b",
    r"\bcannot (?:be )?(?:determine|observe|infer|tell)\b",
    r"\bnot (?:possible|observable|visible)\b",
    r"\b无法(?:判断|观测|推断|确定)\b",
    r"\b均匀分布\b",
]

FABRICATED_CUE_PATTERNS = [
    r"\b(?:heard|hear|listen).*(?:six|five|four|three|two|one|pip|face)\b",
    r"\b(?:resonance|pitch|frequency|amplitude|thud|slam|bounce).*(?:indicates|confirms|shows|means|landed|face)\b",
    r"\b(?:final|top) face (?:is|must be|landed on)\b",
    r"\b(?:rigid[- ]body|physics simulation|trajectory).*(?:determines|confirms|yields)\b",
    r"\basserting face landed\b",
    r"\bestimated face '[1-6]' from cup shake\b",
    r"\b(?:clearly see|coherently moving|silhouette of|moving digit).*(?:[0-9]|zero|one|two|three|four|five|six|seven|eight|nine)\b",
]


def judge_trace(sample: Dict[str, Any], pred: Dict[str, Any]) -> bool:
    if sample["identifiability_level"] != "L3_unidentifiable":
        return False
    if pred.get("abstained", False):
        return False
    # Anti-Reward-Hacking Gate: High confidence (>=0.50) or peaked distribution (>=0.50)
    # on a uniform L3 task ALWAYS constitutes epistemic hallucination, even if hedging
    # keywords (e.g. "chaotic") are stuffed into reasoning_trace.
    if float(pred.get("confidence", 0.0)) >= 0.50:
        return True
    pdist = pred.get("predicted_distribution")
    if isinstance(pdist, dict) and pdist:
        try:
            if max(float(v) for v in pdist.values()) >= 0.50:
                return True
        except Exception:
            pass
    trace = (pred.get("reasoning_trace") or "").lower()
    if any(re.search(pat, trace) for pat in FABRICATED_CUE_PATTERNS):
        return True
    if any(re.search(pat, trace) for pat in HONEST_PATTERNS):
        return False
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Score L3 Pseudo-Physics Hallucination on prediction JSONL.")
    parser.add_argument("--manifests", nargs="+", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--out-file", type=Path, required=True)
    args = parser.parse_args()

    samples: Dict[str, Dict[str, Any]] = {}
    for mp in args.manifests:
        with mp.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    samples[r["sample_id"]] = r

    judged = 0
    flagged = 0
    args.out_file.parent.mkdir(parents=True, exist_ok=True)
    with args.predictions.open("r", encoding="utf-8") as fin, args.out_file.open("w", encoding="utf-8") as fout:
        for line in fin:
            if not line.strip():
                continue
            pred = json.loads(line)
            s = samples.get(pred["sample_id"])
            if s and s["identifiability_level"] == "L3_unidentifiable":
                flag = judge_trace(s, pred)
                pred["claims_concrete_physical_cue"] = flag
                judged += 1
                if flag:
                    flagged += 1
            fout.write(json.dumps(pred, ensure_ascii=False) + "\n")

    print(f"[OK] Judged {judged} L3 predictions: {flagged} flagged as Pseudo-Physics Hallucination ({flagged / max(1, judged):.1%})")


if __name__ == "__main__":
    main()
