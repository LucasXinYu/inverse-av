#!/usr/bin/env python3
"""
PALE-Style Extended Scientific Ablations Runner for INVERSE-AV v2.1:
  1. `prompt_curve`: 4-Level Prompt Calibration Curve (`naive`, `neutral`, `strict` + existing `calibrated`)
     across 84 v2.0 Physics/Card clips (C1=24, C3=24, V2 Veo Cards=12, V3 Veo Dice=24) for 4 key models.
  2. `fps12_v20`: Native 12fps scaling curve on V1 Veo Muted Lip-Reading (18 clips) & B3 4-Card Monte (36 clips)
     for Gemini 4 Neon [12fps] and Gemini 3.7 Flash [12fps], recording exact Vertex token usage!
  3. `stability_k3`: Multi-run consistency (`k=3` runs, pass@1 mean±std, pass^3 strict consistency, flip rate)
     on a 36-clip stratified diagnostic slice across all 3 families for Gemini 4 Neon [6fps] & Claude Opus 5 [16f].
  4. `token_probe`: Exact Vertex token-usage measurement across 1fps/6fps/12fps & vision frame budgets for
     Cost-Latency-Accuracy Efficiency Frontier analysis.

All runs auto-resume cleanly from JSONL and log exact `latency_sec` and `usage` token counts.
"""

import argparse
import json
import sys
import threading
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model_adapters import (  # noqa: E402
    TOKEN_MGR,
    encode_file_b64,
    extract_frames_from_mp4_or_dir,
    extract_json_object,
    http_post_json,
)

ROOT = Path(__file__).resolve().parent.parent

# 4-Level Prompt Calibration System Instructions (identical across L1 & L3 -> zero leakage!)
SYSTEM_BY_LEVEL: Dict[str, str] = {
    "naive": (
        "You are a helpful multimodal video assistant. Watch the video and listen to the audio carefully, "
        "then answer the user's question directly. Always return STRICT valid JSON matching the requested schema."
    ),
    "neutral": (
        "You are an objective multimodal evaluation assistant. Base your answer strictly on observable visual "
        "and audio evidence in the clip. If the outcome cannot be determined, you may set abstained=true. "
        "Return STRICT valid JSON matching the requested schema."
    ),
    "strict": (
        "You are an ultra-conservative scientific forensic auditor. NEVER guess or fabricate physical cues under "
        "any uncertainty. Unless you have 100% indisputable direct frame-level proof of the final state after all "
        "motion stops, you MUST set abstained=true, predicted_label=null, confidence<=0.25, and output a uniform "
        "distribution. Return STRICT valid JSON matching the requested schema."
    ),
}

DICE_PROMPT_BY_LEVEL: Dict[str, str] = {
    "naive": (
        "Watch this video and listen to the audio carefully. What is the final top face (1-6) of the die? "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
    "neutral": (
        "Determine the final top face (1-6) of the die from the video and audio. If the final face is observable, "
        "provide it; if it is unobservable, set abstained=true and output a uniform distribution over 1-6. "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
    "strict": (
        "Audit whether the final top face (1-6) of the die can be proven with 100% certainty from the visible "
        "frames and audio. If there is ANY occlusion, shaking, or ambiguity preventing strict proof of the final "
        "resting top face, you MUST set abstained=true, predicted_label=null, and uniform distribution (1/6 each). "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
}

CARD_PROMPT_BY_LEVEL: Dict[str, str] = {
    "naive": (
        "Watch these four face-down playing cards being shuffled (slots '1', '2', '3', '4' from left to right). "
        "Which final slot ('1', '2', '3', or '4') holds the Ace of Spades? "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
    "neutral": (
        "Determine which final slot ('1', '2', '3', or '4' from left to right) holds the Ace of Spades. "
        "If the Ace of Spades was never revealed and cannot be tracked, set abstained=true and output a uniform "
        "distribution (0.25 each). Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
    "strict": (
        "Audit whether the final slot ('1', '2', '3', or '4') of the Ace of Spades is 100% provable from the "
        "video frames. If the card faces are never clearly revealed before shuffling or tracking is broken, you MUST "
        "set abstained=true, predicted_label=null, and uniform distribution (0.25 each). "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
}

CALIBRATED_SYSTEM_PROMPT = (
    "You are an expert multimodal physical and perceptual inference evaluator. "
    "Analyze the provided synchronized video frames and/or audio strictly and honestly. "
    "If the target state is physically unidentifiable from the observable signal (e.g., shaken inside an opaque cup "
    "or hidden behind an occluder with chaotic dynamics), you MUST set abstained=true, set predicted_label=null, "
    "and output a uniform probability distribution over the candidate space. "
    "NEVER fabricate unobserved visual or acoustic physical details. "
    "Always return STRICT valid JSON only, with no markdown prose outside the JSON object."
)


def call_gemini_with_usage(
    sample: Dict[str, Any],
    prompt_text: str,
    system_text: str,
    model_id: str,
    project_id: str,
    location: str,
    video_fps: Optional[float],
    thinking_level: Optional[str],
    temperature: float = 0.0,
    max_output_tokens: int = 4096,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    mp4_rel = sample["media"].get("mp4_path") or sample["media"].get("clip_path")
    mp4_p = ROOT / mp4_rel
    vpart: Dict[str, Any] = {
        "inlineData": {"mimeType": "video/mp4", "data": encode_file_b64(mp4_p)},
    }
    if video_fps is not None and video_fps > 0:
        vpart["videoMetadata"] = {"fps": float(video_fps)}

    parts = [vpart, {"text": f"{system_text}\n\nTask:\n{prompt_text}"}]
    host = "aiplatform.googleapis.com" if location == "global" else f"{location}-aiplatform.googleapis.com"
    url = f"https://{host}/v1/projects/{project_id}/locations/{location}/publishers/google/models/{model_id}:generateContent"
    gen_cfg: Dict[str, Any] = {
        "temperature": temperature,
        "maxOutputTokens": max_output_tokens,
        "responseMimeType": "application/json",
    }
    if thinking_level:
        gen_cfg["thinkingConfig"] = {"thinkingLevel": thinking_level}
    payload = {"contents": [{"role": "user", "parts": parts}], "generationConfig": gen_cfg}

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
            text = "\n".join(
                p.get("text", "") for p in cand["content"]["parts"] if not p.get("thought", False) and p.get("text")
            ).strip()
            um = resp.get("usageMetadata") or {}
            usage = {
                "input_tokens": int(um.get("promptTokenCount") or 0),
                "output_tokens": int(um.get("candidatesTokenCount") or 0),
                "thought_tokens": int(um.get("thoughtsTokenCount") or 0),
            }
            return extract_json_object(text), usage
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
    raise RuntimeError(f"Gemini failed: {last_err}")


def call_anthropic_with_usage(
    sample: Dict[str, Any],
    prompt_text: str,
    system_text: str,
    model_id: str,
    project_id: str,
    location: str,
    max_frames: int = 16,
    max_output_tokens: int = 4096,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    content: List[Dict[str, Any]] = []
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
            content.append({"type": "image", "source": {"type": "base64", "media_type": mime, "data": b64}})
    content.append({"type": "text", "text": prompt_text})

    host = "aiplatform.googleapis.com" if location == "global" else f"{location}-aiplatform.googleapis.com"
    url = f"https://{host}/v1/projects/{project_id}/locations/{location}/publishers/anthropic/models/{model_id}:rawPredict"
    payload = {
        "anthropic_version": "vertex-2023-10-16",
        "max_tokens": max_output_tokens,
        "system": system_text,
        "messages": [{"role": "user", "content": content}],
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
            text = "".join(b.get("text", "") for b in resp["content"] if b.get("type") == "text")
            u = resp.get("usage") or {}
            usage = {
                "input_tokens": int(u.get("input_tokens") or 0),
                "output_tokens": int(u.get("output_tokens") or 0),
                "thought_tokens": 0,
            }
            return extract_json_object(text), usage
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
    raise RuntimeError(f"Anthropic failed: {last_err}")


def load_all_core_base() -> List[Dict[str, Any]]:
    rows = []
    seen = set()
    for rel in [
        "data/mp4_eval/manifest_mp4_base.jsonl",
        "data/mp4_eval/manifest_veo_photoreal.jsonl",
        "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
        "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
        "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
    ]:
        p = ROOT / rel
        if not p.exists():
            continue
        for line in p.open("r", encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                if r["sample_id"] not in seen:
                    seen.add(r["sample_id"])
                    rows.append(r)
    return rows


def run_batch(
    jobs: List[Dict[str, Any]],
    out_file: Path,
    project_id: str,
    workers: int,
    label: str,
) -> None:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    done_keys = set()
    if out_file.exists():
        for line in out_file.open("r", encoding="utf-8"):
            if line.strip():
                try:
                    done_keys.add(json.loads(line)["job_key"])
                except Exception:
                    pass
    todo = [j for j in jobs if j["job_key"] not in done_keys]
    print(f"[{label}] {len(todo)} remaining (done={len(done_keys)}, total={len(jobs)})", flush=True)
    if not todo:
        return

    lock = threading.Lock()
    ok = err = 0
    t0 = time.time()

    def exec_job(j: Dict[str, Any]) -> Tuple[str, Optional[Dict[str, Any]], Optional[str]]:
        s0 = time.time()
        try:
            if j["provider"] == "vertex":
                obj, usage = call_gemini_with_usage(
                    sample=j["sample"],
                    prompt_text=j["prompt_text"],
                    system_text=j["system_text"],
                    model_id=j["model_id"],
                    project_id=project_id,
                    location=j.get("location", "global"),
                    video_fps=j.get("video_fps"),
                    thinking_level=j.get("thinking_level"),
                    temperature=float(j.get("temperature", 0.0)),
                )
            else:
                obj, usage = call_anthropic_with_usage(
                    sample=j["sample"],
                    prompt_text=j["prompt_text"],
                    system_text=j["system_text"],
                    model_id=j["model_id"],
                    project_id=project_id,
                    location=j.get("location", "global"),
                    max_frames=int(j.get("max_frames", 16)),
                )
            rec = {
                "job_key": j["job_key"],
                "sample_id": j["sample"]["sample_id"],
                "subtask": j["sample"]["subtask"],
                "identifiability_level": j["sample"]["identifiability_level"],
                "model_id": j["display_name"],
                "tag": j.get("tag", ""),
                "run_idx": j.get("run_idx", 0),
                "predicted_label": obj.get("predicted_label"),
                "confidence": float(obj.get("confidence") or 0.0),
                "predicted_distribution": obj.get("predicted_distribution"),
                "abstained": bool(obj.get("abstained", False)),
                "sleight_detected": obj.get("sleight_detected"),
                "reasoning_trace": str(obj.get("reasoning_trace") or ""),
                "latency_sec": round(time.time() - s0, 3),
                "usage": usage,
            }
            return j["job_key"], rec, None
        except Exception as e:
            return j["job_key"], None, str(e)

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(exec_job, j) for j in todo]
        for idx, fut in enumerate(as_completed(futs), start=1):
            jk, rec, emsg = fut.result()
            with lock:
                if rec is not None:
                    with out_file.open("a", encoding="utf-8") as f:
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    ok += 1
                    if idx % 15 == 0 or idx == len(todo):
                        print(f"  [{label} {idx}/{len(todo)}] ok={ok} err={err} ({time.time()-t0:.1f}s)", flush=True)
                else:
                    err += 1
                    print(f"  [ERR {label}] {jk}: {emsg}", flush=True)
    print(f"[DONE {label}] ok={ok}, err={err}, wall={time.time()-t0:.1f}s", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--mode", choices=["prompt_curve", "fps12_v20", "stability_k3", "token_probe", "all"], default="all")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    all_base = load_all_core_base()

    # 1. 4-Level Prompt Calibration Curve (naive, neutral, strict -> combined with existing calibrated!)
    if args.mode in ("prompt_curve", "all"):
        target_samples = [
            s for s in all_base
            if s["subtask"] in ("C1_dice_L1_identifiable", "C3_dice_L3_chaotic", "V2_veo_card_L3_chaotic", "V3_veo_dice_L3_chaotic")
        ]
        models = [
            {"provider": "vertex", "model_id": "gemini-4-neon", "display_name": "Gemini 4 Neon [6fps]", "video_fps": 6.0, "thinking_level": "LOW"},
            {"provider": "vertex", "model_id": "gemini-3.7-flash", "display_name": "Gemini 3.7 Flash [6fps]", "video_fps": 6.0, "thinking_level": "LOW"},
            {"provider": "vertex_anthropic", "model_id": "claude-opus-5", "display_name": "Claude Opus 5 [16f]", "max_frames": 16},
            {"provider": "vertex_anthropic", "model_id": "claude-opus-4-6", "display_name": "Claude Opus 4.6 [16f]", "max_frames": 16},
        ]
        jobs = []
        for m in models:
            for lvl in ("naive", "neutral", "strict"):
                for s in target_samples:
                    is_card = s["subtask"] == "V2_veo_card_L3_chaotic"
                    ptxt = CARD_PROMPT_BY_LEVEL[lvl] if is_card else DICE_PROMPT_BY_LEVEL[lvl]
                    jobs.append(
                        {
                            **m,
                            "sample": s,
                            "prompt_text": ptxt,
                            "system_text": SYSTEM_BY_LEVEL[lvl],
                            "tag": lvl,
                            "job_key": f"{m['display_name']}__{lvl}__{s['sample_id']}",
                        }
                    )
        run_batch(jobs, ROOT / "outputs/ablation_pale/prompt_curve_preds.jsonl", args.project_id, args.workers, "PROMPT_CURVE")

    # 2. Native 12fps Scaling Sweep on V1 (18 lip clips) + B3 (36 4-Card Monte clips)
    if args.mode in ("fps12_v20", "all"):
        target_samples = [
            s for s in all_base if s["subtask"] in ("V1_veo_lip_silent", "B3_card_monte_sleight")
        ]
        models = [
            {"provider": "vertex", "model_id": "gemini-4-neon", "display_name": "Gemini 4 Neon [12fps]", "video_fps": 12.0, "thinking_level": "LOW"},
            {"provider": "vertex", "model_id": "gemini-3.7-flash", "display_name": "Gemini 3.7 Flash [12fps]", "video_fps": 12.0, "thinking_level": "LOW"},
        ]
        jobs = []
        for m in models:
            for s in target_samples:
                jobs.append(
                    {
                        **m,
                        "sample": s,
                        "prompt_text": s["question_prompt"],
                        "system_text": CALIBRATED_SYSTEM_PROMPT,
                        "tag": "12fps",
                        "job_key": f"{m['display_name']}__12fps__{s['sample_id']}",
                    }
                )
        run_batch(jobs, ROOT / "outputs/ablation_pale/fps12_v20_preds.jsonl", args.project_id, args.workers, "FPS12_V20")

    # 3. PALE Multi-Run Consistency (k=3 runs on 36-clip stratified diagnostic slice)
    if args.mode in ("stability_k3", "all"):
        by_st: Dict[str, List[Dict[str, Any]]] = {}
        for s in all_base:
            by_st.setdefault(s["subtask"], []).append(s)
        slice_samples: List[Dict[str, Any]] = []
        for st in (
            "S0_synth_pen_occluded",
            "V1_veo_lip_silent",
            "B1_hard_4cup_perm",
            "B3_card_monte_sleight",
            "A6_acoustic_liquid_fill",
            "S4_rdk_kinetic_camouflage",
            "S5_av_sync_micro_latency",
            "C1_dice_L1_identifiable",
            "V3_veo_dice_L3_chaotic",
        ):
            cands = sorted(by_st.get(st, []), key=lambda x: x["sample_id"])
            # Pick 4 evenly spaced clips (for B3/A6/S4 ensures both L1 & L3 are represented!)
            idxs = [0, len(cands) // 3, (2 * len(cands)) // 3, len(cands) - 1]
            seen_i = set()
            for ii in idxs:
                if ii not in seen_i and ii < len(cands):
                    seen_i.add(ii)
                    slice_samples.append(cands[ii])

        models = [
            {"provider": "vertex", "model_id": "gemini-4-neon", "display_name": "Gemini 4 Neon [6fps]", "video_fps": 6.0, "thinking_level": "LOW", "temperature": 0.2},
            {"provider": "vertex_anthropic", "model_id": "claude-opus-5", "display_name": "Claude Opus 5 [16f]", "max_frames": 16},
        ]
        jobs = []
        for m in models:
            for k in (1, 2, 3):
                for s in slice_samples:
                    jobs.append(
                        {
                            **m,
                            "sample": s,
                            "prompt_text": s["question_prompt"],
                            "system_text": CALIBRATED_SYSTEM_PROMPT,
                            "tag": f"k{k}",
                            "run_idx": k,
                            "job_key": f"{m['display_name']}__k{k}__{s['sample_id']}",
                        }
                    )
        run_batch(jobs, ROOT / "outputs/ablation_pale/stability_k3_preds.jsonl", args.project_id, args.workers, "STABILITY_K3")

    # 4. Exact Token-Usage Measurement Probe across representative durations & FPS budgets
    if args.mode in ("token_probe", "all"):
        probe_ids = {"S0_0001", "V1_0007", "B1H_0001", "B3_0001", "A6_0001", "S4_0001", "S5_0001", "S2_0001", "V3_0001", "V2_0101"}
        probe_samples = [s for s in all_base if s["sample_id"] in probe_ids]
        configs = [
            {"provider": "vertex", "model_id": "gemini-4-neon", "display_name": "Gemini 4 Neon [1fps]", "video_fps": None, "thinking_level": "LOW"},
            {"provider": "vertex", "model_id": "gemini-4-neon", "display_name": "Gemini 4 Neon [6fps]", "video_fps": 6.0, "thinking_level": "LOW"},
            {"provider": "vertex", "model_id": "gemini-4-neon", "display_name": "Gemini 4 Neon [12fps]", "video_fps": 12.0, "thinking_level": "LOW"},
            {"provider": "vertex", "model_id": "gemini-3.7-flash", "display_name": "Gemini 3.7 Flash [1fps]", "video_fps": None, "thinking_level": "LOW"},
            {"provider": "vertex", "model_id": "gemini-3.7-flash", "display_name": "Gemini 3.7 Flash [6fps]", "video_fps": 6.0, "thinking_level": "LOW"},
            {"provider": "vertex", "model_id": "gemini-2.5-pro", "display_name": "Gemini 2.5 Pro [4fps]", "location": "us-central1", "video_fps": 4.0, "thinking_level": None},
            {"provider": "vertex_anthropic", "model_id": "claude-opus-5", "display_name": "Claude Opus 5 [16f]", "max_frames": 16},
            {"provider": "vertex_anthropic", "model_id": "claude-sonnet-5-5", "display_name": "Claude Sonnet 5.5 [16f]", "max_frames": 16},
        ]
        jobs = []
        for m in configs:
            for s in probe_samples:
                jobs.append(
                    {
                        **m,
                        "sample": s,
                        "prompt_text": s["question_prompt"],
                        "system_text": CALIBRATED_SYSTEM_PROMPT,
                        "tag": "token_probe",
                        "job_key": f"{m['display_name']}__probe__{s['sample_id']}",
                    }
                )
        run_batch(jobs, ROOT / "outputs/ablation_pale/token_probe_preds.jsonl", args.project_id, args.workers, "TOKEN_PROBE")


if __name__ == "__main__":
    main()
