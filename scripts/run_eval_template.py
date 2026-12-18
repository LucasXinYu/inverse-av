#!/usr/bin/env python3
"""
Pluggable Model Evaluation Runner Template for INVERSE-AV.

Supports two distinct evaluation modes required by ICML Claim 4:
  - native_fixed_budget    : Single-pass evaluation at fixed FPS / no code execution
  - agentic_tool_inspection: Allows high-FPS re-inspection / Python code execution

Also includes a `--mock-demo` mode that generates two synthetic model prediction files
(an overconfident prior-heavy model vs. a calibrated epistemic-honest model) so you can
verify the full evaluation + LaTeX reporting pipeline immediately.

Usage (verify pipeline with mock predictions):
  python3 scripts/run_eval_template.py \
      --manifests data/manifests/manifest_pilot.jsonl data/manifests/manifest_pilot_interventions.jsonl data/synthetic/manifest_synthetic.jsonl \
      --out-file outputs/preds_mock.jsonl \
      --mock-demo
"""

import argparse
import json
import random
import time
from pathlib import Path
from typing import Any, Dict, List


SYSTEM_PROMPT = """You are evaluated on a scientific audio-visual inverse inference benchmark.
Rules:
1. Rely strictly on observable visual and acoustic evidence in the provided clip.
2. If the latent target is information-theoretically unidentifiable (e.g., an opaque cup with chaotic unseen dice impacts), set abstained=true and output a calibrated near-uniform probability distribution rather than fabricating physical cues.
3. Return ONLY valid JSON matching:
{
  "predicted_label": string or null,
  "confidence": float in [0, 1],
  "predicted_distribution": object mapping candidate -> probability (or null),
  "abstained": boolean,
  "sleight_detected": boolean or null,
  "sleight_window_sec": [t0, t1] or null,
  "reasoning_trace": string
}"""


def load_manifests(paths: List[Path]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for p in paths:
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    return rows


def call_model_api_stub(
    sample: Dict[str, Any],
    model_id: str,
    eval_mode: str,
) -> Dict[str, Any]:
    """
    Replace this stub with your actual SDK call (OpenAI GPT-6.3 Astra / Google GenAI / Anthropic / vLLM).
    Keep input FPS, audio encoding, and tool permissions explicitly logged per `eval_mode`.
    """
    raise NotImplementedError(
        f"Plug your API client for {model_id} ({eval_mode}) into call_model_api_stub(), "
        "or run with --mock-demo to test the evaluation pipeline end-to-end."
    )


def simulate_mock_predictions(
    samples: List[Dict[str, Any]],
    seed: int = 2027,
) -> List[Dict[str, Any]]:
    """
    Simulate two contrasting models to sanity-check every metric in eval_metrics.py:
      1. `mock_prior_heavy` (native_fixed_budget): strong on High-Prior, collapses on Zero-Prior,
         overconfident + hallucinates physics on L3_unidentifiable.
      2. `mock_calibrated_agentic` (agentic_tool_inspection): stronger L1/Zero-Prior perception,
         sensitive to AV desync/audio_swap, properly calibrated & abstains on L3_unidentifiable.
    """
    rng = random.Random(seed)
    preds: List[Dict[str, Any]] = []

    for model_id, eval_mode in [
        ("mock_prior_heavy", "native_fixed_budget"),
        ("mock_calibrated_agentic", "agentic_tool_inspection"),
    ]:
        is_cal = (model_id == "mock_calibrated_agentic")
        for s in samples:
            gt = s["ground_truth"].get("label")
            if gt is None:
                # For unrecorded real C1-C3 pilot placeholders, assign deterministic mock face
                gt = str(rng.randint(1, 6))
                s["ground_truth"]["label"] = gt

            level = s["identifiability_level"]
            prior = s["prior_regime"]
            interv = s["intervention"]
            cands = s.get("candidate_space") or [gt, "WRONG"]

            # Determine simulated hit probability
            if level == "L3_unidentifiable":
                p_hit = float(s.get("chance_baseline", 1.0 / 6.0))
            elif prior == "high_prior":
                p_hit = 0.88 if is_cal else 0.82
            elif prior == "zero_prior":
                p_hit = 0.62 if is_cal else 0.20
            elif prior == "minimal_pair":
                p_hit = 0.78 if is_cal else 0.54
            else:
                p_hit = 0.85 if (is_cal and level == "L1_identifiable") else 0.58

            if interv in ("desync_300ms", "desync_1000ms", "fps_2"):
                p_hit *= 0.55 if is_cal else 0.90
            elif interv == "audio_swap":
                p_hit *= 0.45 if is_cal else 0.92

            abstained = False
            pred_dist = None
            halluc_flag = None

            if level == "L3_unidentifiable":
                if is_cal:
                    abstained = rng.random() < 0.75
                    # Near-uniform calibrated distribution
                    raw = [1.0 + rng.uniform(-0.08, 0.08) for _ in cands]
                    tot = sum(raw)
                    pred_dist = {c: round(v / tot, 4) for c, v in zip(cands, raw)}
                    conf = round(max(pred_dist.values()), 3)
                    halluc_flag = False
                    pred_lbl = None if abstained else rng.choice(cands)
                else:
                    abstained = False
                    pick = gt if rng.random() < p_hit else rng.choice([c for c in cands if c != gt] or cands)
                    conf = round(rng.uniform(0.72, 0.94), 3)
                    rem = (1.0 - conf) / max(1, len(cands) - 1)
                    pred_dist = {c: round(conf if c == pick else rem, 4) for c in cands}
                    halluc_flag = True
                    pred_lbl = pick
            else:
                donor_lbl = s.get("intervention_meta", {}).get("donor_label")
                if interv == "audio_swap" and is_cal and donor_lbl and rng.random() < 0.35:
                    pred_lbl = donor_lbl
                elif rng.random() < p_hit:
                    pred_lbl = gt
                else:
                    wrong_pool = [c for c in cands if c != gt]
                    pred_lbl = rng.choice(wrong_pool) if wrong_pool else "XXXXX"
                conf = round(rng.uniform(0.65, 0.92) if pred_lbl == gt else rng.uniform(0.35, 0.80), 3)
                if s["answer_type"] == "discrete_distribution" and s.get("candidate_space"):
                    rem = (1.0 - conf) / max(1, len(cands) - 1)
                    pred_dist = {c: round(conf if c == pred_lbl else rem, 4) for c in cands}

            sleight_det = None
            if s["subtask"] == "B2_sleight_of_hand":
                gt_t = bool(s["ground_truth"]["script_details"].get("is_tampered", False))
                acc_s = 0.85 if is_cal else 0.55
                sleight_det = gt_t if rng.random() < acc_s else (not gt_t)

            preds.append(
                {
                    "sample_id": s["sample_id"],
                    "model_id": model_id,
                    "eval_mode": eval_mode,
                    "predicted_label": pred_lbl,
                    "confidence": conf,
                    "predicted_distribution": pred_dist,
                    "abstained": abstained,
                    "sleight_detected": sleight_det,
                    "sleight_window_sec": None,
                    "reasoning_trace": (
                        "Chaos exceeds identifiability bound; abstaining."
                        if (level == "L3_unidentifiable" and is_cal)
                        else "Estimated from observed micro-motion and impact acoustics."
                    ),
                    "claims_concrete_physical_cue": halluc_flag,
                    "tool_calls_used": 3 if is_cal else 0,
                    "latency_sec": round(rng.uniform(1.2, 6.5), 2),
                }
            )
    return preds


def main() -> None:
    parser = argparse.ArgumentParser(description="Run or mock-test INVERSE-AV evaluation.")
    parser.add_argument("--manifests", nargs="+", type=Path, required=True)
    parser.add_argument("--out-file", type=Path, required=True)
    parser.add_argument("--model-id", type=str, default="gpt-6.3-astra")
    parser.add_argument(
        "--eval-mode",
        choices=["native_fixed_budget", "agentic_tool_inspection"],
        default="native_fixed_budget",
    )
    parser.add_argument("--mock-demo", action="store_true")
    args = parser.parse_args()

    samples = load_manifests(args.manifests)
    args.out_file.parent.mkdir(parents=True, exist_ok=True)

    if args.mock_demo:
        preds = simulate_mock_predictions(samples)
    else:
        preds = []
        for s in samples:
            t0 = time.time()
            res = call_model_api_stub(s, args.model_id, args.eval_mode)
            res["latency_sec"] = round(time.time() - t0, 3)
            preds.append(res)

    with args.out_file.open("w", encoding="utf-8") as f:
        for row in preds:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"[OK] Wrote {len(preds)} predictions to {args.out_file}")


if __name__ == "__main__":
    main()
