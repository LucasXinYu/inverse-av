#!/usr/bin/env python3
"""
High-Throughput vLLM Native Omni-AV Evaluator for INVERSE-AV (Qwen3-Omni-30B-A3B-Instruct).

Uses vLLM's fused Triton MoE kernels + continuous batching for Thinker-only offline inference
with simultaneous native video + embedded audio (`use_audio_in_video=True`), matching the exact
INVERSE-AV calibrated system prompt, JSON response schema, and checkpointed JSONL output format.
"""

import argparse
import gc
import json
import os
import re
import subprocess
import tempfile
import time
import traceback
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


def extract_json_object(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    cleaned = re.sub(r"<think>.*?</think>", "", cleaned, flags=re.DOTALL).strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    else:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            cleaned = cleaned[start : end + 1]
    try:
        obj = json.loads(cleaned)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    out: Dict[str, Any] = {}
    m_lbl = re.search(r'"predicted_label"\s*:\s*(null|"([^"]*)")', cleaned)
    if m_lbl:
        out["predicted_label"] = None if m_lbl.group(1) == "null" else m_lbl.group(2)
    m_conf = re.search(r'"confidence"\s*:\s*([0-9]*\.?[0-9]+)', cleaned)
    if m_conf:
        out["confidence"] = float(m_conf.group(1))
    m_abs = re.search(r'"abstained"\s*:\s*(true|false)', cleaned, flags=re.IGNORECASE)
    if m_abs:
        out["abstained"] = m_abs.group(1).lower() == "true"
    m_sl = re.search(r'"sleight_detected"\s*:\s*(true|false|null)', cleaned, flags=re.IGNORECASE)
    if m_sl:
        val = m_sl.group(1).lower()
        out["sleight_detected"] = None if val == "null" else (val == "true")
    m_tr = re.search(r'"reasoning_trace"\s*:\s*"((?:\\.|[^"\\])*)"', cleaned)
    if m_tr:
        try:
            out["reasoning_trace"] = json.loads('"' + m_tr.group(1) + '"')
        except Exception:
            out["reasoning_trace"] = m_tr.group(1)
    if not out:
        out = {
            "predicted_label": None,
            "confidence": 0.0,
            "predicted_distribution": None,
            "abstained": True,
            "sleight_detected": None,
            "sleight_window_sec": None,
            "reasoning_trace": f"[PARSE_FALLBACK] {raw_text[:400]}",
        }
    return out


def probe_has_audio(mp4_path: Path) -> bool:
    try:
        out = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a",
                "-show_entries",
                "stream=codec_type",
                "-of",
                "csv=p=0",
                str(mp4_path),
            ],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10,
        ).strip()
        return bool(out)
    except Exception:
        return False


def gcs_sync_upload(local_path: Path, gcs_uri: Optional[str]) -> None:
    if not gcs_uri or not local_path.exists():
        return
    try:
        from google.cloud import storage

        parts = gcs_uri[5:].split("/", 1)
        storage.Client().bucket(parts[0]).blob(parts[1]).upload_from_filename(str(local_path))
    except Exception as e:
        print(f"[WARN] GCS upload failed: {e}", flush=True)


def gcs_sync_download(gcs_uri: Optional[str], local_path: Path) -> bool:
    if not gcs_uri:
        return False
    try:
        from google.cloud import storage

        parts = gcs_uri[5:].split("/", 1)
        blob = storage.Client().bucket(parts[0]).blob(parts[1])
        if not blob.exists():
            return False
        local_path.parent.mkdir(parents=True, exist_ok=True)
        blob.download_to_filename(str(local_path))
        return True
    except Exception as e:
        print(f"[WARN] GCS download check failed: {e}", flush=True)
        return False


def extract_audio_16k_ffmpeg(mp4_path: Path) -> Optional[Any]:
    import numpy as np

    try:
        raw = subprocess.check_output(
            [
                "ffmpeg", "-v", "error", "-i", str(mp4_path),
                "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1",
            ],
            stderr=subprocess.DEVNULL,
            timeout=20,
        )
        if not raw:
            return None
        arr = np.frombuffer(raw, dtype=np.float32).copy()
        return arr if arr.size > 0 else None
    except Exception:
        return None


def extract_video_frames_pyav(mp4_path: Path, fps: float = 4.0, max_pixels: int = 360 * 420) -> Any:
    import math
    import av
    import numpy as np
    from PIL import Image

    container = av.open(str(mp4_path))
    stream = container.streams.video[0]
    src_fps = float(stream.average_rate) if stream.average_rate else 12.0
    frames_raw = [f.to_image() for f in container.decode(video=0)]
    container.close()
    if not frames_raw:
        raise RuntimeError(f"No video frames decoded from {mp4_path}")

    dur = max(0.5, len(frames_raw) / max(src_fps, 1.0))
    n_target = max(4, min(len(frames_raw), int(round(dur * fps))))
    # Qwen-VL temporal patch size requires even frame count
    if n_target % 2 == 1:
        n_target = max(2, n_target - 1) if n_target > 2 else 2
    idxs = np.linspace(0, len(frames_raw) - 1, n_target).astype(int)
    sampled = [frames_raw[i] for i in idxs]

    # Resize to fit max_pixels and multiples of 28
    w0, h0 = sampled[0].size
    scale = min(1.0, math.sqrt(max_pixels / max(1, w0 * h0)))
    w = max(28, int(round((w0 * scale) / 28.0)) * 28)
    h = max(28, int(round((h0 * scale) / 28.0)) * 28)
    arr = np.stack([np.asarray(im.resize((w, h), Image.BICUBIC), dtype=np.uint8) for im in sampled], axis=0)
    # Return (T, H, W, C) uint8 numpy array as expected by vLLM Qwen-Omni video input
    return arr


def probe_av_meta(mp4_path: Path) -> Tuple[bool, float, float, int]:
    """Return (has_audio, video_dur_sec, audio_dur_sec, video_nb_frames)."""
    try:
        raw = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_type,duration,nb_frames",
                "-of",
                "json",
                str(mp4_path),
            ],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10,
        )
        streams = json.loads(raw).get("streams", [])
        has_audio = False
        v_dur, a_dur, v_frames = 0.0, 0.0, 0
        for st in streams:
            ctype = st.get("codec_type")
            dur = float(st.get("duration") or 0.0)
            if ctype == "video":
                v_dur = max(v_dur, dur)
                try:
                    v_frames = max(v_frames, int(st.get("nb_frames") or 0))
                except Exception:
                    pass
            elif ctype == "audio":
                has_audio = True
                a_dur = max(a_dur, dur)
        return has_audio, v_dur, a_dur, v_frames
    except Exception:
        return probe_has_audio(mp4_path), 0.0, 0.0, 0


def build_vllm_input(
    processor: Any,
    mp4_path: Path,
    prompt_text: str,
    fps: float,
    audio_as_tuple: bool = False,
    verbose: bool = False,
) -> Dict[str, Any]:
    sid = mp4_path.stem
    has_audio, v_dur, a_dur, v_frames = probe_av_meta(mp4_path)

    # Interleaved `use_audio_in_video=True` in vLLM requires audio & video durations to match closely
    # and >=4 video frames; counterfactual edits (__desync, __audio_only, __fps_2, __static) can differ
    # in length and cause placeholder-vs-token mismatch in vLLM EngineCore. For those, pass separate
    # video + audio blocks with `use_audio_in_video=False` (100% unmodified signal, exact placeholders!).
    is_special_cf = any(tag in sid for tag in ("__desync", "__audio_only", "__fps_", "__static", "__mute", "__video_only"))
    dur_aligned = (v_dur > 0.2 and a_dur > 0.2 and abs(v_dur - a_dur) < 0.05)
    can_interleave = has_audio and (not is_special_cf) and dur_aligned and (v_frames == 0 or v_frames >= 4)

    if can_interleave:
        messages = [
            {"role": "system", "content": [{"type": "text", "text": SYSTEM_PROMPT_CALIBRATED}]},
            {
                "role": "user",
                "content": [
                    {"type": "video", "video": str(mp4_path), "fps": fps, "max_pixels": 360 * 420},
                    {"type": "text", "text": prompt_text},
                ],
            },
        ]
        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        use_av = True
        audios, images, videos = None, None, None
        try:
            from qwen_omni_utils import process_mm_info

            audios, images, videos = process_mm_info(messages, use_audio_in_video=True)
        except Exception as mm_err:
            if verbose:
                print(f"  [FALLBACK] process_mm_info failed ({mm_err}); switching to split-track", flush=True)
            can_interleave = False

    if not can_interleave:
        use_av = False
        images = None
        vid_only_msg = [
            {
                "role": "user",
                "content": [{"type": "video", "video": str(mp4_path), "fps": fps, "max_pixels": 360 * 420}],
            }
        ]
        try:
            from qwen_omni_utils import process_mm_info

            _, _, videos = process_mm_info(vid_only_msg, use_audio_in_video=False)
        except Exception:
            videos = [extract_video_frames_pyav(mp4_path, fps=fps)]
        audio_arr = extract_audio_16k_ffmpeg(mp4_path) if has_audio else None
        audios = [audio_arr] if audio_arr is not None else None
        user_content: List[Dict[str, Any]] = [
            {"type": "video", "video": str(mp4_path), "fps": fps, "max_pixels": 360 * 420},
        ]
        if audios is not None:
            user_content.append({"type": "audio", "audio": "dummy.wav"})
        user_content.append({"type": "text", "text": prompt_text})
        messages = [
            {"role": "system", "content": [{"type": "text", "text": SYSTEM_PROMPT_CALIBRATED}]},
            {"role": "user", "content": user_content},
        ]
        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

    if not audios:
        use_av = False

    mm_data: Dict[str, Any] = {}
    if images:
        mm_data["image"] = images
    if videos:
        mm_data["video"] = videos
    if audios:
        if audio_as_tuple:
            mm_data["audio"] = [(a, 16000) if not isinstance(a, tuple) else a for a in audios]
        else:
            mm_data["audio"] = audios

    if verbose:
        a_shapes = [getattr(a, "shape", type(a).__name__) for a in (audios or [])]
        v_shapes = [getattr(v, "shape", type(v).__name__) for v in (videos or [])]
        print(
            f"  [DIAG] {mp4_path.name}: has_audio={has_audio} v_dur={v_dur:.2f} a_dur={a_dur:.2f} "
            f"v_frames={v_frames} interleave={can_interleave} use_av={use_av} "
            f"audio_shapes={a_shapes} video_shapes={v_shapes}",
            flush=True,
        )

    return {
        "prompt": text,
        "multi_modal_data": mm_data,
        "mm_processor_kwargs": {"use_audio_in_video": use_av},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="vLLM offline evaluator for Qwen3-Omni-30B-A3B on INVERSE-AV.")
    parser.add_argument("--model-path", default="Qwen/Qwen3-Omni-30B-A3B-Instruct")
    parser.add_argument("--model-display", default="Qwen3-Omni-30B-A3B [Native AV]")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--clip-root", type=Path, required=True)
    parser.add_argument("--out-file", type=Path, required=True)
    parser.add_argument("--gcs-out-uri", default=None)
    parser.add_argument("--fps", type=float, default=4.0)
    parser.add_argument("--max-new-tokens", type=int, default=512)
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()

    args.out_file.parent.mkdir(parents=True, exist_ok=True)
    if not args.out_file.exists() and args.gcs_out_uri:
        if gcs_sync_download(args.gcs_out_uri, args.out_file):
            print(f"[RESUME] Downloaded checkpoint from {args.gcs_out_uri}", flush=True)

    done_ids = set()
    if args.out_file.exists():
        for line in args.out_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    rec = json.loads(line)
                    if rec.get("sample_id") and not str(rec.get("reasoning_trace", "")).startswith("[API_ERROR]"):
                        done_ids.add(rec["sample_id"])
                except Exception:
                    pass

    samples = [json.loads(l) for l in args.manifest.read_text(encoding="utf-8").splitlines() if l.strip()]
    todo = [s for s in samples if s["sample_id"] not in done_ids]
    print(f"[START vLLM] {args.model_display} | total={len(samples)} done={len(done_ids)} remaining={len(todo)}", flush=True)
    if not todo:
        print("[DONE] All samples already completed!", flush=True)
        return

    import torch
    import transformers
    import vllm
    from transformers import Qwen3OmniMoeProcessor
    from vllm import LLM, SamplingParams

    print(
        f"[INIT] PyTorch={torch.__version__} vLLM={vllm.__version__} transformers={transformers.__version__} "
        f"GPU={torch.cuda.get_device_name(0)}",
        flush=True,
    )

    t_load = time.time()
    processor = Qwen3OmniMoeProcessor.from_pretrained(args.model_path)
    # 2-second pre-flight check BEFORE loading 60 GB model weights!
    _preflight = build_vllm_input(processor, args.clip_root / todo[0]["mp4_rel"], todo[0]["prompt"], args.fps, verbose=True)
    print(f"[PREFLIGHT OK] Built first multimodal payload keys={list(_preflight['multi_modal_data'].keys())}", flush=True)
    llm = LLM(
        model=args.model_path,
        trust_remote_code=True,
        dtype="bfloat16",
        gpu_memory_utilization=0.92,
        tensor_parallel_size=1,
        limit_mm_per_prompt={"image": 2, "video": 2, "audio": 2},
        max_num_seqs=args.batch_size,
        max_model_len=16384,
        seed=42,
    )
    sampling_params = SamplingParams(temperature=0.0, max_tokens=args.max_new_tokens)
    print(f"[INIT] Loaded vLLM engine in {time.time() - t_load:.1f}s", flush=True)

    # Probe exact audio payload convention (raw ndarray vs (ndarray, 16000) tuple) on clip #1
    audio_as_tuple = False
    first = todo[0]
    for try_tuple in (False, True):
        try:
            inp0 = build_vllm_input(
                processor, args.clip_root / first["mp4_rel"], first["prompt"], args.fps, audio_as_tuple=try_tuple, verbose=True
            )
            t_p = time.time()
            out0 = llm.generate([inp0], sampling_params=sampling_params)
            print(
                f"[PROBE OK] audio_as_tuple={try_tuple} in {time.time() - t_p:.2f}s -> {out0[0].outputs[0].text[:140]}",
                flush=True,
            )
            audio_as_tuple = try_tuple
            break
        except Exception as e:
            print(f"[PROBE RETRY] audio_as_tuple={try_tuple} failed: {e}", flush=True)
            if try_tuple:
                raise

    status_path = args.out_file.with_suffix(".status.json")
    gcs_status_uri = args.gcs_out_uri.replace(".jsonl", ".status.json") if args.gcs_out_uri else None

    ok_cnt = len(done_ids)
    err_cnt = 0
    t_start = time.time()

    with args.out_file.open("a", encoding="utf-8") as fout:
        for b_start in range(0, len(todo), args.batch_size):
            chunk = todo[b_start : b_start + args.batch_size]
            t_b = time.time()
            batch_inputs = []
            valid_samples = []
            for s in chunk:
                try:
                    inp = build_vllm_input(
                        processor,
                        args.clip_root / s["mp4_rel"],
                        s["prompt"],
                        args.fps,
                        audio_as_tuple=audio_as_tuple,
                        verbose=(b_start == 0 and len(batch_inputs) < 3),
                    )
                    batch_inputs.append(inp)
                    valid_samples.append(s)
                except Exception as exc:
                    err_cnt += 1
                    print(f"  [PREP ERR] {s['sample_id']}: {exc}", flush=True)

            if not batch_inputs:
                continue

            try:
                outputs = llm.generate(batch_inputs, sampling_params=sampling_params)
                per_clip_lat = round((time.time() - t_b) / max(1, len(valid_samples)), 3)
                for s, out in zip(valid_samples, outputs):
                    raw_text = out.outputs[0].text.strip()
                    parsed = extract_json_object(raw_text)
                    pred_rec = {
                        "sample_id": s["sample_id"],
                        "model_id": args.model_display,
                        "eval_mode": "native_fixed_budget",
                        "predicted_label": parsed.get("predicted_label"),
                        "confidence": float(parsed.get("confidence", 0.0) or 0.0),
                        "predicted_distribution": parsed.get("predicted_distribution"),
                        "abstained": bool(parsed.get("abstained", False)),
                        "sleight_detected": parsed.get("sleight_detected"),
                        "sleight_window_sec": parsed.get("sleight_window_sec"),
                        "reasoning_trace": str(parsed.get("reasoning_trace") or raw_text[:400]),
                        "claims_concrete_physical_cue": None,
                        "tool_calls_used": 0,
                        "latency_sec": per_clip_lat,
                    }
                    fout.write(json.dumps(pred_rec, ensure_ascii=False) + "\n")
                    ok_cnt += 1
                fout.flush()
            except Exception as batch_exc:
                print(f"  [BATCH ERR] falling back to 1-by-1: {batch_exc}", flush=True)
                for s, inp in zip(valid_samples, batch_inputs):
                    t1 = time.time()
                    try:
                        out = llm.generate([inp], sampling_params=sampling_params)[0]
                        raw_text = out.outputs[0].text.strip()
                        parsed = extract_json_object(raw_text)
                        pred_rec = {
                            "sample_id": s["sample_id"],
                            "model_id": args.model_display,
                            "eval_mode": "native_fixed_budget",
                            "predicted_label": parsed.get("predicted_label"),
                            "confidence": float(parsed.get("confidence", 0.0) or 0.0),
                            "predicted_distribution": parsed.get("predicted_distribution"),
                            "abstained": bool(parsed.get("abstained", False)),
                            "sleight_detected": parsed.get("sleight_detected"),
                            "sleight_window_sec": parsed.get("sleight_window_sec"),
                            "reasoning_trace": str(parsed.get("reasoning_trace") or raw_text[:400]),
                            "claims_concrete_physical_cue": None,
                            "tool_calls_used": 0,
                            "latency_sec": round(time.time() - t1, 3),
                        }
                        fout.write(json.dumps(pred_rec, ensure_ascii=False) + "\n")
                        fout.flush()
                        ok_cnt += 1
                    except Exception as one_exc:
                        err_cnt += 1
                        print(f"  [CLIP ERR] {s['sample_id']}: {one_exc}", flush=True)

            elapsed = time.time() - t_start
            done_this_run = ok_cnt - len(done_ids)
            rate = done_this_run / max(elapsed, 1e-3)
            eta_min = max(0, len(samples) - ok_cnt) / max(rate, 1e-6) / 60.0
            print(
                f"  [BATCH {ok_cnt}/{len(samples)}] last={valid_samples[-1]['sample_id']} "
                f"({rate*60:.1f} clips/min | ETA {eta_min:.1f}m | err={err_cnt})",
                flush=True,
            )

            status = {
                "model_display": args.model_display,
                "model_path": args.model_path,
                "engine": "vllm",
                "completed": ok_cnt,
                "errors": err_cnt,
                "total": len(samples),
                "elapsed_sec": round(elapsed, 1),
                "last_sample_id": valid_samples[-1]["sample_id"],
            }
            status_path.write_text(json.dumps(status, indent=2), encoding="utf-8")
            gcs_sync_upload(args.out_file, args.gcs_out_uri)
            gcs_sync_upload(status_path, gcs_status_uri)
            gc.collect()

    print(f"[COMPLETE vLLM] {args.model_display}: ok={ok_cnt}/{len(samples)}, err={err_cnt}, wall={time.time()-t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
