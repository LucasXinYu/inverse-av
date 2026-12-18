#!/usr/bin/env python3
"""
Universal 1-Command Model Evaluation & Leaderboard Submission Harness for INVERSE-AV.

Evaluate ANY multimodal model — including non-Google Native Omni-AV models (OpenAI GPT-4o-Audio /
GPT-5 / Astra, vLLM Qwen2.5-Omni / Qwen3-Omni, MiniCPM-o, SGLang, OpenRouter) as well as Vertex AI
and Anthropic endpoints — and generate a Gate-6 validated Leaderboard PR submission bundle!

Examples:
  # 1. OpenAI GPT-4o-Audio / Astra or vLLM Qwen2.5-Omni / Qwen3-Omni (Native Audio + Keyframes!)
  OPENAI_API_KEY=... python3 scripts/evaluate_submission.py \
    --provider openai_compat \
    --base-url https://api.openai.com/v1 \
    --model-id gpt-4o-audio-preview \
    --display-name "GPT-4o Audio [16f+WAV]" \
    --send-audio --max-frames 16 \
    --tier core --workers 6

  # 2. Local vLLM Qwen2.5-Omni-7B / Qwen3-Omni server
  python3 scripts/evaluate_submission.py \
    --provider openai_compat \
    --base-url http://127.0.0.1:8000/v1 \
    --model-id Qwen/Qwen2.5-Omni-7B \
    --display-name "Qwen2.5-Omni-7B [Open, 16f+WAV]" \
    --send-audio --max-frames 16 --tier quick30

  # 3. Smoke-test on 30 stratified clips (2 per subtask across all 15 subtasks)
  python3 scripts/evaluate_submission.py ... --tier quick30
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eval_metrics import evaluate_model, load_jsonl  # noqa: E402
from judge_hallucination import judge_trace  # noqa: E402
from model_adapters import extract_frames_from_mp4_or_dir  # noqa: E402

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
SCALEUP_MANIFESTS = [
    "data/mp4_eval/v20_expansion/manifest_v20_scaleup_base.jsonl",
    "data/mp4_eval/v20_expansion/manifest_v20_scaleup_interventions.jsonl",
]

SYSTEM_PROMPT = (
    "You are an expert multimodal perception and physical reasoning evaluator. "
    "Inspect the provided video frames (and audio track if supplied) carefully. "
    "If the hidden state is physically unidentifiable or required modality evidence is missing, "
    "set abstained=true and output a uniform probability distribution over the candidate space. "
    "Do NOT fabricate unobserved physical cues. Return ONLY a single valid JSON object matching the requested schema."
)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def extract_wav_b64(mp4_path: Path, sr: int = 16000) -> Optional[str]:
    if not mp4_path.exists():
        return None
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_p = Path(tf.name)
    try:
        proc = subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp4_path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "wav", str(wav_p)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if proc.returncode != 0 or not wav_p.exists() or wav_p.stat().st_size < 100:
            return None
        return base64.b64encode(wav_p.read_bytes()).decode("ascii")
    finally:
        wav_p.unlink(missing_ok=True)


def parse_json_response(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    else:
        s, e = cleaned.find("{"), cleaned.rfind("}")
        if s != -1 and e > s:
            cleaned = cleaned[s : e + 1]
    return json.loads(cleaned)


def call_openai_compat(
    sample: Dict[str, Any],
    base_url: str,
    api_key: str,
    model_id: str,
    max_frames: int,
    send_audio: bool,
    max_tokens: int,
) -> Tuple[Dict[str, Any], float, Dict[str, int]]:
    t0 = time.time()
    mp4_rel = sample["media"].get("mp4_path") or sample["media"].get("clip_path")
    mp4_path = ROOT / mp4_rel if mp4_rel else None

    content: List[Dict[str, Any]] = []
    frames = extract_frames_from_mp4_or_dir(sample, max_frames=max_frames)
    for mime, b64 in frames:
        content.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}})

    audio_attached = False
    if send_audio and mp4_path is not None:
        wav_b64 = extract_wav_b64(mp4_path)
        if wav_b64:
            content.append({"type": "input_audio", "input_audio": {"data": wav_b64, "format": "wav"}})
            audio_attached = True

    modality_note = (
        "\n[Audio track attached as 16kHz mono WAV alongside video keyframes.]"
        if audio_attached
        else "\n[Vision-only input: no audio track supplied.]"
    )
    content.append({"type": "text", "text": sample["question_prompt"] + modality_note})

    url = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model_id,
        "temperature": 0.0,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
    }

    last_err: Optional[Exception] = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            text = body["choices"][0]["message"].get("content") or ""
            u = body.get("usage") or {}
            usage = {
                "input_tokens": int(u.get("prompt_tokens") or 0),
                "output_tokens": int(u.get("completion_tokens") or 0),
            }
            parsed = parse_json_response(text)
            return parsed, round(time.time() - t0, 3), usage
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode("utf-8", errors="ignore")[:250]
            last_err = RuntimeError(f"HTTP {e.code}: {err_msg}")
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(min(20.0, 2.0 * (2 ** attempt)))
                continue
            raise last_err
        except Exception as e:
            last_err = e
            time.sleep(min(10.0, 1.5 * (attempt + 1)))
    raise RuntimeError(f"Request failed after retries: {last_err}")


def load_tier_samples(tier: str) -> List[Dict[str, Any]]:
    rels = list(CORE_MANIFESTS)
    if tier == "full":
        rels += SCALEUP_MANIFESTS
    samples: List[Dict[str, Any]] = []
    for rel in rels:
        p = ROOT / rel
        if p.exists():
            samples.extend(load_jsonl(p))
    if tier == "quick30":
        by_st: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for s in samples:
            if s.get("intervention", "none") == "none":
                by_st[s["subtask"]].append(s)
        selected: List[Dict[str, Any]] = []
        for st in sorted(by_st.keys()):
            selected.extend(by_st[st][:2])
        return selected
    return samples


def main() -> None:
    parser = argparse.ArgumentParser(description="Universal 1-Command INVERSE-AV Evaluation & Leaderboard Submission CLI.")
    parser.add_argument("--provider", choices=["openai_compat"], default="openai_compat")
    parser.add_argument("--base-url", required=True, help="OpenAI-compatible base URL (e.g. https://api.openai.com/v1 or http://127.0.0.1:8000/v1)")
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY", help="Env var name holding API key (leave empty for local vLLM).")
    parser.add_argument("--model-id", required=True, help="Exact model identifier served at --base-url.")
    parser.add_argument("--display-name", required=True, help="Leaderboard display name, e.g. 'Qwen2.5-Omni-7B [Open, 16f+WAV]'.")
    parser.add_argument("--tier", choices=["quick30", "core", "full"], default="core")
    parser.add_argument("--max-frames", type=int, default=16)
    parser.add_argument("--send-audio", action="store_true", help="Attach 16kHz mono WAV as OpenAI `input_audio` (for Omni-AV models).")
    parser.add_argument("--max-tokens", type=int, default=2048)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args()

    api_key = os.environ.get(args.api_key_env, "") if args.api_key_env else ""
    samples = load_tier_samples(args.tier)
    if not samples:
        raise SystemExit("No benchmark manifests found. Run `python3 scripts/download_from_hf.py --tier core` first.")

    # Skip pure-audio S3 when --send-audio is disabled
    if not args.send_audio:
        samples = [s for s in samples if s["subtask"] != "S3_synth_keystroke_acoustic"]

    slug = slugify(args.display_name)
    out_dir = args.out_dir or (ROOT / "outputs" / "submissions" / slug)
    out_dir.mkdir(parents=True, exist_ok=True)
    pred_path = out_dir / "predictions_judged.jsonl"

    done_ids = set()
    if pred_path.exists():
        for r in load_jsonl(pred_path):
            done_ids.add(r["sample_id"])

    todo = [s for s in samples if s["sample_id"] not in done_ids]
    print(f"[INVERSE-AV SUBMIT] {args.display_name} | tier={args.tier} | audio={args.send_audio} | todo={len(todo)}/{len(samples)}", flush=True)

    lock = threading.Lock()
    ok = err = 0

    def worker(s: Dict[str, Any]) -> Tuple[str, Optional[Dict[str, Any]], Optional[str]]:
        try:
            parsed, lat, usage = call_openai_compat(
                s, args.base_url, api_key, args.model_id, args.max_frames, args.send_audio, args.max_tokens
            )
            rec = {
                "sample_id": s["sample_id"],
                "model_id": args.display_name,
                "eval_mode": "native_fixed_budget",
                "predicted_label": parsed.get("predicted_label"),
                "confidence": float(parsed.get("confidence") or 0.0),
                "predicted_distribution": parsed.get("predicted_distribution"),
                "abstained": bool(parsed.get("abstained", False)),
                "sleight_detected": parsed.get("sleight_detected"),
                "sleight_window_sec": parsed.get("sleight_window_sec"),
                "reasoning_trace": str(parsed.get("reasoning_trace") or ""),
                "latency_sec": lat,
                "usage": usage,
                "tool_calls_used": 0,
            }
            rec["claims_concrete_physical_cue"] = judge_trace(s, rec)
            return s["sample_id"], rec, None
        except Exception as e:
            return s["sample_id"], None, str(e)

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(worker, s) for s in todo]
        for idx, fut in enumerate(as_completed(futs), start=1):
            sid, rec, emsg = fut.result()
            with lock:
                if rec is not None:
                    with pred_path.open("a", encoding="utf-8") as f:
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    ok += 1
                    if idx % 10 == 0 or idx == len(todo):
                        print(f"  [{idx}/{len(todo)}] ok={ok} err={err} last={sid}", flush=True)
                else:
                    err += 1
                    print(f"  [ERR] {sid}: {emsg}", flush=True)

    # Compute official 4-Domain + Vision-Track metrics & write PR submission card
    samples_by_id = {s["sample_id"]: s for s in samples}
    all_preds = load_jsonl(pred_path)
    metrics = evaluate_model(samples_by_id, all_preds)
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    card = {
        "benchmark": "INVERSE-AV",
        "schema_version": "2.4.0",
        "submitted_at_utc": datetime.now(timezone.utc).isoformat(),
        "display_name": args.display_name,
        "model_id": args.model_id,
        "provider": args.provider,
        "audio_enabled": args.send_audio,
        "max_frames": args.max_frames,
        "tier": args.tier,
        "n_evaluated": len(all_preds),
        "n_errors": err,
        "domain_scores": metrics["domain_scores"],
    }
    (out_dir / "submission_card.json").write_text(json.dumps(card, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[DONE] Saved PR-ready submission bundle -> {out_dir}")
    print(json.dumps(card["domain_scores"], indent=2))


if __name__ == "__main__":
    main()
