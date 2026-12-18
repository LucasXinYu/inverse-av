#!/usr/bin/env python3
"""
Local / Cloud GPU Native Omni-AV Evaluator for INVERSE-AV (Qwen2.5-Omni & Qwen3-Omni).

Evaluates open-weights native Audio+Video models with simultaneous visual frames + embedded
audio track (`use_audio_in_video=True`), matching the exact INVERSE-AV calibrated system
prompt, JSON response schema, and output prediction JSONL format.

Supports:
  - `Qwen/Qwen2.5-Omni-7B` (`--arch qwen25_omni`, disables Talker via `model.disable_talker()`)
  - `Qwen/Qwen3-Omni-30B-A3B-Instruct` (`--arch qwen3_omni`, loads Thinker-only via
    `Qwen3OmniMoeThinkerForConditionalGeneration`)

Example:
  python3 scripts/eval_qwen_omni_gpu.py \
      --model-path Qwen/Qwen2.5-Omni-7B \
      --arch qwen25_omni \
      --model-display "Qwen2.5-Omni-7B [Native AV]" \
      --manifest /tmp/bundle/eval_manifest_588.jsonl \
      --clip-root /tmp/bundle \
      --out-file /tmp/out/qwen25_omni_7b.jsonl \
      --fps 4.0
"""

import argparse
import gc
import json
import os
import re
import subprocess
import sys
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
    # Strip <think>...</think> if emitted by thinking models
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
    # Regex fallback for slightly truncated JSON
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

        assert gcs_uri.startswith("gs://")
        parts = gcs_uri[5:].split("/", 1)
        bucket_name, blob_name = parts[0], parts[1]
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        bucket.blob(blob_name).upload_from_filename(str(local_path))
    except Exception as e:
        print(f"[WARN] GCS upload failed for {gcs_uri}: {e}", flush=True)


def gcs_sync_download(gcs_uri: Optional[str], local_path: Path) -> bool:
    if not gcs_uri:
        return False
    try:
        from google.cloud import storage

        assert gcs_uri.startswith("gs://")
        parts = gcs_uri[5:].split("/", 1)
        bucket_name, blob_name = parts[0], parts[1]
        client = storage.Client()
        blob = client.bucket(bucket_name).blob(blob_name)
        if not blob.exists():
            return False
        local_path.parent.mkdir(parents=True, exist_ok=True)
        blob.download_to_filename(str(local_path))
        return True
    except Exception as e:
        print(f"[WARN] GCS download check failed for {gcs_uri}: {e}", flush=True)
        return False


def load_qwen_omni(arch: str, model_path: str):
    import torch
    import transformers

    print(f"[INIT] PyTorch={torch.__version__} CUDA={torch.cuda.is_available()} transformers={transformers.__version__}", flush=True)
    if torch.cuda.is_available():
        props = torch.cuda.get_device_properties(0)
        print(f"[INIT] GPU={props.name} VRAM={props.total_memory / (1024**3):.1f} GB", flush=True)

    dtype_kw = {"dtype": torch.bfloat16} if int(transformers.__version__.split(".")[0]) >= 5 else {"torch_dtype": torch.bfloat16}
    t0 = time.time()
    if arch == "qwen25_omni":
        from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor

        processor = Qwen2_5OmniProcessor.from_pretrained(model_path)
        model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
            model_path,
            device_map="auto",
            attn_implementation="sdpa",
            low_cpu_mem_usage=True,
            **dtype_kw,
        )
        if hasattr(model, "disable_talker"):
            model.disable_talker()
        model.eval()
        print(f"[INIT] Loaded Qwen2.5-Omni (Talker disabled) in {time.time() - t0:.1f}s", flush=True)
        return model, processor
    elif arch == "qwen3_omni":
        from transformers import Qwen3OmniMoeProcessor

        processor = Qwen3OmniMoeProcessor.from_pretrained(model_path)
        try:
            from transformers import Qwen3OmniMoeThinkerForConditionalGeneration

            model = Qwen3OmniMoeThinkerForConditionalGeneration.from_pretrained(
                model_path,
                device_map="auto",
                attn_implementation="sdpa",
                low_cpu_mem_usage=True,
                **dtype_kw,
            )
            print(f"[INIT] Loaded Qwen3OmniMoeThinkerForConditionalGeneration in {time.time() - t0:.1f}s", flush=True)
        except Exception as e:
            print(f"[WARN] Thinker-only class unavailable ({e}), falling back to Qwen3OmniMoeForConditionalGeneration", flush=True)
            from transformers import Qwen3OmniMoeForConditionalGeneration

            model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
                model_path,
                device_map="auto",
                attn_implementation="sdpa",
                low_cpu_mem_usage=True,
                **dtype_kw,
            )
            if hasattr(model, "disable_talker"):
                model.disable_talker()
            print(f"[INIT] Loaded Qwen3OmniMoeForConditionalGeneration in {time.time() - t0:.1f}s", flush=True)
        model.eval()
        return model, processor
    else:
        raise ValueError(f"Unknown arch: {arch}")


def infer_one_clip(
    arch: str,
    model: Any,
    processor: Any,
    mp4_path: Path,
    prompt_text: str,
    fps: float,
    max_new_tokens: int,
    verbose_diag: bool = False,
) -> Tuple[str, Dict[str, Any]]:
    import torch
    from qwen_omni_utils import process_mm_info

    has_audio = probe_has_audio(mp4_path)
    conversation = [
        {"role": "system", "content": [{"type": "text", "text": SYSTEM_PROMPT_CALIBRATED}]},
        {
            "role": "user",
            "content": [
                {"type": "video", "video": str(mp4_path), "fps": fps, "max_pixels": 360 * 420},
                {"type": "text", "text": prompt_text},
            ],
        },
    ]

    text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
    use_av = has_audio
    try:
        audios, images, videos = process_mm_info(conversation, use_audio_in_video=use_av)
    except Exception as mm_err:
        if use_av:
            # Fallback: extract explicit 16kHz mono WAV via ffmpeg and pass as separate audio + silent video
            print(f"[WARN] process_mm_info(use_audio_in_video=True) failed ({mm_err}); retrying with explicit WAV", flush=True)
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                wav_tmp = Path(tf.name)
            try:
                subprocess.run(
                    ["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4_path), "-ac", "1", "-ar", "16000", "-vn", str(wav_tmp)],
                    check=True,
                )
                conv_fb = [
                    {"role": "system", "content": [{"type": "text", "text": SYSTEM_PROMPT_CALIBRATED}]},
                    {
                        "role": "user",
                        "content": [
                            {"type": "video", "video": str(mp4_path), "fps": fps, "max_pixels": 360 * 420},
                            {"type": "audio", "audio": str(wav_tmp)},
                            {"type": "text", "text": prompt_text},
                        ],
                    },
                ]
                text = processor.apply_chat_template(conv_fb, add_generation_prompt=True, tokenize=False)
                use_av = False
                audios, images, videos = process_mm_info(conv_fb, use_audio_in_video=False)
            finally:
                wav_tmp.unlink(missing_ok=True)
        else:
            raise

    if not audios:
        use_av = False
    proc_kwargs: Dict[str, Any] = {
        "text": text,
        "audio": audios if audios else None,
        "images": images if images else None,
        "videos": videos if videos else None,
        "return_tensors": "pt",
        "padding": True,
        "use_audio_in_video": use_av,
    }
    inputs = processor(**proc_kwargs)
    device = next(model.parameters()).device
    dtype = next(model.parameters()).dtype
    moved: Dict[str, Any] = {}
    for k, v in inputs.items():
        if torch.is_tensor(v):
            if v.is_floating_point():
                moved[k] = v.to(device=device, dtype=dtype)
            else:
                moved[k] = v.to(device=device)
        else:
            moved[k] = v

    diag = {
        "has_audio_stream": has_audio,
        "use_audio_in_video": use_av,
        "audio_chunks": len(audios) if audios else 0,
        "input_keys": sorted(list(moved.keys())),
        "input_len": int(moved["input_ids"].shape[1]) if "input_ids" in moved else 0,
    }
    if verbose_diag:
        print(f"  [DIAG] {mp4_path.name}: {diag}", flush=True)

    gen_kwargs: Dict[str, Any] = {
        "max_new_tokens": max_new_tokens,
        "use_audio_in_video": use_av,
    }
    if arch == "qwen25_omni":
        gen_kwargs["return_audio"] = False
        gen_kwargs["thinker_do_sample"] = False
    else:
        # Qwen3OmniMoeThinkerForConditionalGeneration takes standard do_sample=False
        cls_name = model.__class__.__name__
        if "Thinker" in cls_name:
            gen_kwargs["do_sample"] = False
        else:
            gen_kwargs["return_audio"] = False
            gen_kwargs["thinker_do_sample"] = False

    with torch.inference_mode():
        out = model.generate(**moved, **gen_kwargs)

    text_ids = out[0] if isinstance(out, tuple) else out
    in_len = moved["input_ids"].shape[1]
    if text_ids.shape[1] > in_len:
        gen_ids = text_ids[:, in_len:]
    else:
        gen_ids = text_ids
    raw_text = processor.batch_decode(gen_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0].strip()
    return raw_text, diag


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Qwen2.5-Omni / Qwen3-Omni natively on INVERSE-AV.")
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--arch", choices=["qwen25_omni", "qwen3_omni"], required=True)
    parser.add_argument("--model-display", required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--clip-root", type=Path, required=True)
    parser.add_argument("--out-file", type=Path, required=True)
    parser.add_argument("--gcs-out-uri", default=None, help="Optional gs://.../preds.jsonl for periodic checkpointing")
    parser.add_argument("--fps", type=float, default=4.0)
    parser.add_argument("--max-new-tokens", type=int, default=512)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--checkpoint-every", type=int, default=20)
    args = parser.parse_args()

    args.out_file.parent.mkdir(parents=True, exist_ok=True)

    # Attempt resume from GCS if local file does not exist
    if not args.out_file.exists() and args.gcs_out_uri:
        if gcs_sync_download(args.gcs_out_uri, args.out_file):
            print(f"[RESUME] Downloaded existing checkpoint from {args.gcs_out_uri}", flush=True)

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
    if args.limit > 0:
        samples = samples[: args.limit]
    todo = [s for s in samples if s["sample_id"] not in done_ids]
    print(f"[START] {args.model_display} | total={len(samples)} done={len(done_ids)} remaining={len(todo)}", flush=True)
    if not todo:
        print("[DONE] All samples already completed!", flush=True)
        return

    model, processor = load_qwen_omni(args.arch, args.model_path)

    status_path = args.out_file.with_suffix(".status.json")
    gcs_status_uri = args.gcs_out_uri.replace(".jsonl", ".status.json") if args.gcs_out_uri else None

    ok_cnt = len(done_ids)
    err_cnt = 0
    t_start = time.time()

    with args.out_file.open("a", encoding="utf-8") as fout:
        for idx, sample in enumerate(todo, 1):
            sid = sample["sample_id"]
            mp4_path = args.clip_root / sample["mp4_rel"]
            t0 = time.time()
            try:
                raw_text, diag = infer_one_clip(
                    arch=args.arch,
                    model=model,
                    processor=processor,
                    mp4_path=mp4_path,
                    prompt_text=sample["prompt"],
                    fps=args.fps,
                    max_new_tokens=args.max_new_tokens,
                    verbose_diag=(idx <= 6),
                )
                parsed = extract_json_object(raw_text)
                lat = round(time.time() - t0, 3)
                pred_rec = {
                    "sample_id": sid,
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
                    "latency_sec": lat,
                }
                fout.write(json.dumps(pred_rec, ensure_ascii=False) + "\n")
                fout.flush()
                ok_cnt += 1
                if idx <= 6 or idx % 10 == 0 or idx == len(todo):
                    elapsed = time.time() - t_start
                    rate = idx / max(elapsed, 1e-3)
                    eta_min = (len(todo) - idx) / max(rate, 1e-6) / 60.0
                    print(
                        f"  [{ok_cnt}/{len(samples)}] {sid} -> label={pred_rec['predicted_label']} "
                        f"abs={pred_rec['abstained']} conf={pred_rec['confidence']:.2f} "
                        f"({lat:.1f}s | {rate*60:.1f} clips/min | ETA {eta_min:.1f}m)",
                        flush=True,
                    )
            except Exception as exc:
                err_cnt += 1
                lat = round(time.time() - t0, 3)
                tb = traceback.format_exc()[-800:]
                print(f"  [ERR] {sid} after {lat:.1f}s: {exc}\n{tb}", flush=True)
                if err_cnt >= 3 and ok_cnt == len(done_ids):
                    raise RuntimeError(f"Fail-fast abort: first {err_cnt} clips all failed (last error: {exc})")
                continue

            if idx % 20 == 0:
                import torch

                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

            if idx in (3, 6) or idx % args.checkpoint_every == 0 or idx == len(todo):
                status = {
                    "model_display": args.model_display,
                    "model_path": args.model_path,
                    "arch": args.arch,
                    "completed": ok_cnt,
                    "errors": err_cnt,
                    "total": len(samples),
                    "elapsed_sec": round(time.time() - t_start, 1),
                    "last_sample_id": sid,
                }
                status_path.write_text(json.dumps(status, indent=2), encoding="utf-8")
                gcs_sync_upload(args.out_file, args.gcs_out_uri)
                gcs_sync_upload(status_path, gcs_status_uri)

    print(f"[COMPLETE] {args.model_display}: ok={ok_cnt}/{len(samples)}, err={err_cnt}, wall={time.time()-t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
