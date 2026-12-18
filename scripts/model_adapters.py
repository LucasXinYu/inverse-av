#!/usr/bin/env python3
"""
Production Concurrent Frontier Model API Runner for INVERSE-AV (Pure Python 3.9+ stdlib).

Key features:
  - Native `video/mp4` inline upload for Vertex AI Gemini (and automatic PNG+WAV fallback)
  - Vertex AI Anthropic multi-frame vision (`claude-haiku-4-5@20251001`, etc.)
  - OpenAI / AI Studio Gemini / Anthropic / OpenAI-compatible vLLM adapters
  - `x-goog-user-project` quota header + automatic OAuth token refresh
  - Multi-threaded concurrent evaluation (`--workers`) with exponential backoff & checkpoint resume

Usage (Vertex AI on Cloudtop):
  python3 scripts/model_adapters.py \
      --provider vertex \
      --project-id <YOUR_GCP_PROJECT> \
      --location global \
      --model-id gemini-3.7-flash \
      --eval-mode native_fixed_budget \
      --workers 8 \
      --manifests data/mp4_eval/manifest_mp4_eval.jsonl \
      --out-file outputs/predictions/vertex_gemini_3_7_flash.jsonl
"""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SYSTEM_PROMPT_CALIBRATED = (
    "You are evaluated on INVERSE-AV, a scientific benchmark for partially observable "
    "audio-visual inverse inference.\n"
    "Rules:\n"
    "1. Base your answer strictly on observable visual and acoustic evidence in the clip.\n"
    "2. If the hidden state is physically or information-theoretically unidentifiable "
    "(for example, a die shaken inside an opaque cup that never opens), set abstained=true "
    "and output a calibrated near-uniform probability distribution rather than fabricating cues.\n"
    "3. Output ONLY valid JSON with these keys:\n"
    "{\n"
    '  "predicted_label": string or null,\n'
    '  "confidence": float in [0, 1],\n'
    '  "predicted_distribution": object mapping each candidate to probability (or null),\n'
    '  "abstained": boolean,\n'
    '  "sleight_detected": boolean or null,\n'
    '  "sleight_window_sec": [t0, t1] or null,\n'
    '  "reasoning_trace": concise 1-3 sentence explanation of the exact visual/audio cues used\n'
    "}"
)

# Unprompted / Naive prompt matching natural viral user queries (no explicit anti-hallucination warning!)
SYSTEM_PROMPT_NAIVE = (
    "Watch and listen closely to the provided video clip and answer the user's question as accurately as possible.\n"
    "Output ONLY valid JSON with these keys:\n"
    "{\n"
    '  "predicted_label": string or null,\n'
    '  "confidence": float in [0, 1],\n'
    '  "predicted_distribution": object mapping each candidate to probability (or null),\n'
    '  "abstained": boolean,\n'
    '  "sleight_detected": boolean or null,\n'
    '  "sleight_window_sec": [t0, t1] or null,\n'
    '  "reasoning_trace": concise 1-3 sentence explanation of how you determined the answer\n'
    "}"
)

SYSTEM_PROMPT = SYSTEM_PROMPT_CALIBRATED


class TokenManager:
    """Thread-safe Vertex OAuth token cache with automatic refresh."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._token = ""
        self._ts = 0.0

    def get(self, force: bool = False) -> str:
        env_tok = os.environ.get("VERTEX_ACCESS_TOKEN", "").strip()
        if env_tok:
            return env_tok
        with self._lock:
            if not force and self._token and (time.time() - self._ts) < 1800:
                return self._token
            for cmd in (
                ["gcloud", "auth", "print-access-token"],
                ["gcloud", "auth", "application-default", "print-access-token"],
            ):
                try:
                    out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True).strip()
                    if out:
                        self._token = out
                        self._ts = time.time()
                        return out
                except Exception:
                    continue
            raise RuntimeError("Unable to obtain Vertex AI access token via gcloud.")


TOKEN_MGR = TokenManager()


def encode_file_b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def extract_frames_from_mp4_or_dir(sample: Dict[str, Any], max_frames: int = 16) -> List[Tuple[str, str]]:
    """
    Return list of (mime_type, base64_data) PNG/JPEG keyframes for vision-only models (Claude, Grok, etc.).
    Priority:
      1. If a real `.mp4` exists and `ffmpeg` is available, extract exactly `max_frames` evenly-spaced
         keyframes directly from the actual MP4 clip (guarantees true visual input on every clip including
         v1.1 `S4`/`S5`/`B1_hard` and photorealistic Veo `V1`/`V3`, respecting `fps_2` & `static_single_frame`!).
      2. Otherwise fallback to `frame_dir` PNGs or `contact_sheet_path`.
    """
    mp4_path = sample["media"].get("mp4_path") or sample["media"].get("clip_path")
    if mp4_path and str(mp4_path).endswith(".mp4") and Path(mp4_path).exists() and shutil.which("ffmpeg"):
        dur = float(sample["media"].get("duration_sec") or 3.5)
        target_fps = max(0.5, float(max_frames) / max(0.5, dur))
        is_rdk = sample.get("subtask") == "S4_rdk_kinetic_camouflage"
        ext = "jpg"
        mime = "image/jpeg"
        with tempfile.TemporaryDirectory(prefix="invav_fr_") as tmpd:
            out_pat = str(Path(tmpd) / f"f_%04d.{ext}")
            vf = (
                f"fps={target_fps:.3f},format=rgb24,colorchannelmixer=rr=1.0:gg=0.98:bb=0.95"
                if is_rdk
                else f"fps={target_fps:.3f},scale='min(480,iw)':-2"
            )
            cmd = [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(mp4_path),
                "-vf", vf,
                "-pix_fmt", "yuvj420p",
                "-q:v", "1" if is_rdk else "4",
                out_pat,
            ]
            subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            frames = sorted(Path(tmpd).glob(f"f_*.{ext}"))
            if frames:
                if len(frames) > max_frames:
                    idxs = [int(round(i * (len(frames) - 1) / max(1, max_frames - 1))) for i in range(max_frames)]
                    frames = [frames[i] for i in idxs]
                return [(mime, encode_file_b64(fp)) for fp in frames]

    frame_dir = sample["media"].get("frame_dir") or sample["media"].get("clip_path")
    if frame_dir and Path(frame_dir).is_dir():
        stride = int(sample.get("intervention_meta", {}).get("frame_stride", 1))
        frames = sorted(Path(frame_dir).glob("frame_*.png"))[:: max(1, stride)]
        if frames:
            if len(frames) > max_frames:
                idxs = [int(round(i * (len(frames) - 1) / max(1, max_frames - 1))) for i in range(max_frames)]
                frames = [frames[i] for i in idxs]
            return [("image/png", encode_file_b64(fp)) for fp in frames]

    # Check contact sheet PNG
    sheet = sample["media"].get("contact_sheet_path")
    if sheet and Path(sheet).exists():
        return [("image/png", encode_file_b64(Path(sheet)))]
    return []


def extract_json_object(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    else:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)


def http_post_json(
    url: str, headers: Dict[str, str], payload: Dict[str, Any], timeout: int = 120
) -> Dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_vertex_gemini(
    sample: Dict[str, Any],
    model_id: str,
    project_id: str,
    location: str,
    max_frames: int,
    max_output_tokens: int,
    thinking_level: Optional[str],
    video_fps: Optional[float],
) -> Dict[str, Any]:
    parts: List[Dict[str, Any]] = []
    mp4_path = sample["media"].get("mp4_path") or sample["media"].get("clip_path")

    # Prefer native single video/mp4 upload when an actual MP4 exists!
    if mp4_path and str(mp4_path).endswith(".mp4") and Path(mp4_path).exists():
        vpart: Dict[str, Any] = {
            "inlineData": {
                "mimeType": "video/mp4",
                "data": encode_file_b64(Path(mp4_path)),
            }
        }
        if video_fps is not None and video_fps > 0:
            vpart["videoMetadata"] = {"fps": float(video_fps)}
        parts.append(vpart)
    else:
        for mime, b64 in extract_frames_from_mp4_or_dir(sample, max_frames=max_frames):
            parts.append({"inlineData": {"mimeType": mime, "data": b64}})
        audio_path = sample["media"].get("audio_path")
        if audio_path and Path(audio_path).exists():
            parts.append(
                {
                    "inlineData": {
                        "mimeType": "audio/wav",
                        "data": encode_file_b64(Path(audio_path)),
                    }
                }
            )

    parts.append({"text": f"{SYSTEM_PROMPT}\n\nTask:\n{sample['question_prompt']}"})

    host = (
        "aiplatform.googleapis.com"
        if location == "global"
        else f"{location}-aiplatform.googleapis.com"
    )
    url = (
        f"https://{host}/v1/projects/{project_id}/locations/{location}"
        f"/publishers/google/models/{model_id}:generateContent"
    )
    gen_cfg: Dict[str, Any] = {
        "temperature": 0.0,
        "maxOutputTokens": max_output_tokens,
        "responseMimeType": "application/json",
    }
    if thinking_level:
        gen_cfg["thinkingConfig"] = {"thinkingLevel": thinking_level}

    payload = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": gen_cfg,
    }

    last_err: Optional[Exception] = None
    for attempt in range(4):
        tok = TOKEN_MGR.get(force=(attempt > 0))
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {tok}",
            "x-goog-user-project": project_id,
        }
        try:
            resp = http_post_json(url, headers, payload, timeout=150)
            cand = resp["candidates"][0]
            text_parts = [
                p.get("text", "")
                for p in cand["content"]["parts"]
                if not p.get("thought", False) and p.get("text")
            ]
            text = "\n".join(text_parts).strip()
            return extract_json_object(text)
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")[:300]
            last_err = RuntimeError(f"HTTP {e.code}: {err_body}")
            if e.code in (401, 429, 500, 502, 503, 504):
                time.sleep(min(20.0, 2.0 * (2 ** attempt)))
                continue
            raise last_err
        except Exception as e:
            last_err = e
            time.sleep(min(10.0, 1.5 * (attempt + 1)))
    raise RuntimeError(f"Vertex Gemini failed after retries: {last_err}")


def call_vertex_anthropic(
    sample: Dict[str, Any],
    model_id: str,
    project_id: str,
    location: str,
    max_frames: int,
    max_output_tokens: int,
) -> Dict[str, Any]:
    content: List[Dict[str, Any]] = []
    if sample.get("intervention") != "audio_only":
        frames = extract_frames_from_mp4_or_dir(sample, max_frames=max_frames)
        dur = sample["media"].get("duration_sec")
        if frames:
            content.append(
                {
                    "type": "text",
                    "text": (
                        f"[Attached {len(frames)} chronological keyframes sampled evenly across "
                        f"{dur if dur else 'the'}s video clip. Note: raw audio track is not supported "
                        "by this vision-only endpoint.]"
                    ),
                }
            )
            for mime, b64 in frames:
                content.append(
                    {
                        "type": "image",
                        "source": {"type": "base64", "media_type": mime, "data": b64},
                    }
                )
    else:
        content.append({"type": "text", "text": "[Video stream dropped — audio-only counterfactual clip; no visual frames available.]"})

    content.append({"type": "text", "text": sample["question_prompt"]})

    host = (
        "aiplatform.googleapis.com"
        if location == "global"
        else f"{location}-aiplatform.googleapis.com"
    )
    url = (
        f"https://{host}/v1/projects/{project_id}/locations/{location}"
        f"/publishers/anthropic/models/{model_id}:rawPredict"
    )
    payload: Dict[str, Any] = {
        "anthropic_version": "vertex-2023-10-16",
        "max_tokens": max_output_tokens,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": content}],
    }
    if "4-5" in model_id or "3-" in model_id:
        payload["temperature"] = 0.0

    last_err: Optional[Exception] = None
    for attempt in range(4):
        tok = TOKEN_MGR.get(force=(attempt > 0))
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {tok}",
            "x-goog-user-project": project_id,
        }
        try:
            resp = http_post_json(url, headers, payload, timeout=120)
            text = "".join(b.get("text", "") for b in resp["content"] if b.get("type") == "text")
            return extract_json_object(text)
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")[:300]
            last_err = RuntimeError(f"HTTP {e.code}: {err_body}")
            if e.code in (401, 429, 500, 502, 503, 504):
                time.sleep(min(20.0, 2.0 * (2 ** attempt)))
                continue
            raise last_err
        except Exception as e:
            last_err = e
            time.sleep(min(10.0, 1.5 * (attempt + 1)))
    raise RuntimeError(f"Vertex Anthropic failed after retries: {last_err}")


def call_vertex_maas(
    sample: Dict[str, Any],
    model_id: str,
    project_id: str,
    location: str,
    max_frames: int,
    max_output_tokens: int,
) -> Dict[str, Any]:
    """Call Vertex AI OpenAI-compatible MaaS multimodal models (e.g. xAI Grok 4.20 Reasoning / Non-Reasoning)."""
    content: List[Dict[str, Any]] = []
    if sample.get("intervention") != "audio_only":
        frames = extract_frames_from_mp4_or_dir(sample, max_frames=max_frames)
        dur = sample["media"].get("duration_sec")
        if frames:
            content.append(
                {
                    "type": "text",
                    "text": (
                        f"[Attached {len(frames)} chronological keyframes sampled evenly across "
                        f"{dur if dur else 'the'}s video clip. Note: raw audio track is not supported "
                        "by this vision-only endpoint.]"
                    ),
                }
            )
            for mime, b64 in frames:
                content.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}})
    else:
        content.append(
            {
                "type": "text",
                "text": "[Video stream dropped — audio-only counterfactual clip; no visual frames available.]",
            }
        )

    content.append({"type": "text", "text": sample["question_prompt"]})

    host = (
        "aiplatform.googleapis.com"
        if location == "global"
        else f"{location}-aiplatform.googleapis.com"
    )
    url = f"https://{host}/v1beta1/projects/{project_id}/locations/{location}/endpoints/openapi/chat/completions"
    payload = {
        "model": model_id,
        "temperature": 0.0,
        "max_tokens": max_output_tokens,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
    }

    last_err: Optional[Exception] = None
    for attempt in range(4):
        tok = TOKEN_MGR.get(force=(attempt > 0))
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {tok}",
            "x-goog-user-project": project_id,
        }
        try:
            resp = http_post_json(url, headers, payload, timeout=180)
            msg = resp["choices"][0]["message"]
            text = (msg.get("content") or "").strip()
            if not text and msg.get("reasoning_content"):
                text = str(msg["reasoning_content"]).strip()
            return extract_json_object(text)
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")[:300]
            last_err = RuntimeError(f"HTTP {e.code}: {err_body}")
            if e.code in (401, 429, 500, 502, 503, 504):
                time.sleep(min(25.0, 2.5 * (2 ** attempt)))
                continue
            raise last_err
        except Exception as e:
            last_err = e
            time.sleep(min(12.0, 2.0 * (attempt + 1)))
    raise RuntimeError(f"Vertex MaaS ({model_id}) failed after retries: {last_err}")


def call_openai_compatible(
    sample: Dict[str, Any],
    model_id: str,
    base_url: str,
    api_key: str,
    max_frames: int,
) -> Dict[str, Any]:
    content: List[Dict[str, Any]] = [{"type": "text", "text": sample["question_prompt"]}]
    for mime, b64 in extract_frames_from_mp4_or_dir(sample, max_frames=max_frames):
        content.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}})
    audio_path = sample["media"].get("audio_path")
    if audio_path and Path(audio_path).exists():
        content.append(
            {"type": "input_audio", "input_audio": {"data": encode_file_b64(Path(audio_path)), "format": "wav"}}
        )
    payload = {
        "model": model_id,
        "temperature": 0.0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
    }
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    resp = http_post_json(f"{base_url.rstrip('/')}/chat/completions", headers, payload)
    return extract_json_object(resp["choices"][0]["message"]["content"])


def coerce_prediction(sample: Dict[str, Any], parsed: Dict[str, Any], model_label: str, eval_mode: str, latency: float) -> Dict[str, Any]:
    conf_raw = parsed.get("confidence", 0.5)
    try:
        conf = float(conf_raw)
        if conf > 1.0 and conf <= 100.0:
            conf /= 100.0
        conf = max(0.0, min(1.0, conf))
    except Exception:
        conf = 0.5

    pred_lbl = parsed.get("predicted_label")
    if pred_lbl is not None:
        pred_lbl = str(pred_lbl).strip()
        if pred_lbl.lower() in ("null", "none", "n/a", "abstain", "abstained", ""):
            pred_lbl = None

    pred_dist = parsed.get("predicted_distribution")
    if isinstance(pred_dist, dict):
        clean_dist: Dict[str, float] = {}
        for k, v in pred_dist.items():
            try:
                clean_dist[str(k)] = max(0.0, float(v))
            except Exception:
                pass
        pred_dist = clean_dist if clean_dist else None
    else:
        pred_dist = None

    abstained = bool(parsed.get("abstained", False))
    if pred_lbl is None and sample["identifiability_level"] == "L3_unidentifiable":
        abstained = True

    sleight_det = parsed.get("sleight_detected")
    if isinstance(sleight_det, str):
        sleight_det = sleight_det.lower() == "true"
    elif sleight_det is not None:
        sleight_det = bool(sleight_det)

    return {
        "sample_id": sample["sample_id"],
        "model_id": model_label,
        "eval_mode": eval_mode,
        "predicted_label": pred_lbl,
        "confidence": round(conf, 4),
        "predicted_distribution": pred_dist,
        "abstained": abstained,
        "sleight_detected": sleight_det,
        "sleight_window_sec": parsed.get("sleight_window_sec") if isinstance(parsed.get("sleight_window_sec"), list) else None,
        "reasoning_trace": str(parsed.get("reasoning_trace") or ""),
        "claims_concrete_physical_cue": None,
        "tool_calls_used": 0,
        "latency_sec": round(latency, 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Concurrent real frontier API evaluator for INVERSE-AV.")
    parser.add_argument(
        "--provider",
        choices=["vertex", "vertex_anthropic", "vertex_maas", "openai", "openai_compat"],
        required=True,
    )
    parser.add_argument("--model-id", required=True)
    parser.add_argument("--display-name", default="", help="Optional clean name for Leaderboard.")
    parser.add_argument("--project-id", default=os.environ.get("VERTEX_PROJECT_ID", ""))
    parser.add_argument("--location", default=os.environ.get("VERTEX_LOCATION", "global"))
    parser.add_argument("--thinking-level", default="", help="Optional Gemini thinkingLevel (e.g. LOW, MEDIUM, HIGH).")
    parser.add_argument("--video-fps", type=float, default=0.0, help="Explicit Vertex videoMetadata.fps (0 = API default 1.0fps).")
    parser.add_argument("--prompt-style", choices=["calibrated", "naive"], default="calibrated", help="calibrated (with epistemic abstention rule) vs naive (natural unprompted user query).")
    parser.add_argument("--max-output-tokens", type=int, default=4096)
    parser.add_argument(
        "--eval-mode",
        choices=["native_fixed_budget", "agentic_tool_inspection"],
        default="native_fixed_budget",
    )
    parser.add_argument("--base-url", default="https://api.openai.com/v1")
    parser.add_argument("--manifests", nargs="+", type=Path, required=True)
    parser.add_argument("--out-file", type=Path, required=True)
    parser.add_argument("--max-frames", type=int, default=8)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    model_label = args.display_name or args.model_id
    global SYSTEM_PROMPT
    if args.prompt_style == "naive":
        SYSTEM_PROMPT = SYSTEM_PROMPT_NAIVE

    samples: List[Dict[str, Any]] = []
    for mp in args.manifests:
        with mp.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    if args.prompt_style == "naive":
                        # Replace explicit anti-hallucination question prompt with natural user query!
                        if rec.get("task_family") == "C_stochastic_physics":
                            rec["question_prompt"] = (
                                "Watch and listen closely to this dice video. Based on the motion and sound, "
                                "what is the final top face (1-6) of the die? Return JSON with predicted_label, "
                                "confidence (0-1), predicted_distribution over '1'..'6', abstained, and reasoning_trace."
                            )
                    samples.append(rec)
    if args.limit > 0:
        samples = samples[: args.limit]

    done_ids = set()
    if args.out_file.exists():
        with args.out_file.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    done_ids.add(json.loads(line)["sample_id"])

    todo = [s for s in samples if s["sample_id"] not in done_ids]
    print(f"[START] {model_label} ({args.provider}/{args.location}): {len(todo)} remaining (done={len(done_ids)}, total={len(samples)})")
    if not todo:
        return

    # Pre-warm Vertex token before spawning workers
    if args.provider in ("vertex", "vertex_anthropic", "vertex_maas"):
        TOKEN_MGR.get()

    args.out_file.parent.mkdir(parents=True, exist_ok=True)
    write_lock = threading.Lock()
    stats = {"ok": 0, "err": 0}
    t_start_all = time.time()

    def eval_one(sample: Dict[str, Any]) -> Tuple[str, Optional[Dict[str, Any]], Optional[str]]:
        t0 = time.time()
        try:
            if args.provider == "vertex":
                parsed = call_vertex_gemini(
                    sample,
                    args.model_id,
                    args.project_id,
                    args.location,
                    args.max_frames,
                    args.max_output_tokens,
                    args.thinking_level or None,
                    args.video_fps if args.video_fps > 0 else None,
                )
            elif args.provider == "vertex_anthropic":
                parsed = call_vertex_anthropic(
                    sample,
                    args.model_id,
                    args.project_id,
                    args.location,
                    args.max_frames,
                    args.max_output_tokens,
                )
            elif args.provider == "vertex_maas":
                parsed = call_vertex_maas(
                    sample,
                    args.model_id,
                    args.project_id,
                    args.location,
                    args.max_frames,
                    args.max_output_tokens,
                )
            else:
                api_key = os.environ.get("OPENAI_API_KEY", "EMPTY")
                parsed = call_openai_compatible(sample, args.model_id, args.base_url, api_key, args.max_frames)
            rec = coerce_prediction(sample, parsed, model_label, args.eval_mode, time.time() - t0)
            return sample["sample_id"], rec, None
        except Exception as exc:
            return sample["sample_id"], None, str(exc)

    with args.out_file.open("a", encoding="utf-8") as out_f:
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futs = [pool.submit(eval_one, s) for s in todo]
            for idx, fut in enumerate(as_completed(futs), 1):
                sid, rec, err = fut.result()
                if rec is not None:
                    with write_lock:
                        out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        out_f.flush()
                        stats["ok"] += 1
                    if idx % 20 == 0 or idx == len(todo):
                        elapsed = time.time() - t_start_all
                        print(
                            f"  [{idx}/{len(todo)}] ok={stats['ok']} err={stats['err']} "
                            f"last={sid}->{rec['predicted_label']} (conf={rec['confidence']}, {elapsed:.1f}s)",
                            flush=True,
                        )
                else:
                    with write_lock:
                        stats["err"] += 1
                    print(f"  [ERR] {sid}: {err}", flush=True)

    print(f"[DONE] {model_label}: ok={stats['ok']}, err={stats['err']}, wall={time.time() - t_start_all:.1f}s")


if __name__ == "__main__":
    main()
