#!/usr/bin/env python3
"""
Passive Native vs. Active Agentic Code-Sandbox Harness for INVERSE-AV (PALE-Style Multi-Turn Tool Loop).

Evaluates frontier models (`Gemini 4 Neon`, `Claude Opus 5`, etc.) on INVERSE-AV's hardest
zero-shortcut 4D tasks (`S4` RDK Kinetic Camouflage, `S5` Sub-300ms AV-Sync, `A6` Helmholtz
Liquid-Fill Acoustics) when granted a strictly isolated multi-turn Python 3 + ffmpeg/ffprobe
inspection sandbox with automatic visual feedback for diagnostic `inspect_*.png` plots.

Zero-Leakage Isolation Guarantees:
  - Media clip is copied into a fresh temp directory as anonymous `./clip.mp4` (NO sample_id,
    NO subtask name, NO manifests, NO repo path).
  - Subprocess runs with `cwd=tmpd`, `timeout=15s`, sanitized env, and static path-escape guard.
  - Up to 4 tool steps; any `inspect*.png` saved by the agent (<=2 per step) is automatically
    attached back as images in the next turn.

Usage (run on machine with ffmpeg/ffprobe + Vertex AI auth):
  python3 scripts/eval_agentic_sandbox.py \
    --provider vertex --project-id "$VERTEX_PROJECT_ID" --location global \
    --model-id gemini-4-neon --display-name "Gemini 4 Neon [Agentic Sandbox]" \
    --out-file outputs/ablation_agentic/agentic_gemini_4_neon.jsonl --workers 6
"""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model_adapters import TOKEN_MGR, encode_file_b64, extract_frames_from_mp4_or_dir, http_post_json  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

AGENTIC_SYSTEM_PROMPT_ZERO_HINT = """You are an autonomous multimodal analysis agent operating inside an isolated Python 3 sandbox.
In your current working directory there is ONE media file: `./clip.mp4`.
Available tools: Python 3 standard library (`subprocess`, `wave`, `struct`, `math`, `cmath`, `statistics`, `array`, `json`, `zlib`) and `/usr/bin/ffmpeg` + `/usr/bin/ffprobe` (third-party packages such as numpy/scipy/PIL/cv2 are not installed).

You may execute up to 4 Python inspection steps to inspect `./clip.mp4` programmatically before giving your final answer.
Any PNG files saved in the working directory matching `inspect*.png` (up to 2 newly written/updated files per step, <= 650 KB each) will automatically be attached as images on the next turn so you can view them.

STRICT RESPONSE FORMAT — return ONLY a single valid JSON object on every turn:
1. To execute Python code in the sandbox:
   {"action": "execute_script", "thought": "brief plan", "code": "import subprocess..."}
2. When you are ready to submit your final answer (or on your final turn):
   {"action": "final_answer", "answer": {<exact JSON schema requested by the task prompt>}}"""

# Legacy v2.1 task-guided system prompt retained solely for controlled Guided vs. Zero-Hint ablation.
AGENTIC_SYSTEM_PROMPT_GUIDED = """You are an autonomous scientific 4D audio-visual analysis agent operating inside an isolated sandbox.
In your current working directory there is ONE media file: `./clip.mp4`.
You have Python 3 standard library (`subprocess`, `wave`, `struct`, `math`, `cmath`, `statistics`, `array`, `json`) AND `/usr/bin/ffmpeg` + `/usr/bin/ffprobe` installed (note: numpy/scipy/PIL/cv2 are NOT installed, so use `ffmpeg`/`ffprobe` + Python stdlib `struct`/`wave`/`math`/`cmath`!).

You may execute up to 4 Python inspection steps to inspect `./clip.mp4` programmatically before giving your final answer:
- Useful techniques:
  * Motion / frame differencing (`S4` camouflage): render a frame-difference accumulation image with `ffmpeg -y -i clip.mp4 -vf "tblend=all_mode=difference,tmix=frames=20:weights='1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1',eq=contrast=4:brightness=0.1" -vframes 1 inspect_diff.png` OR extract raw grayscale bytes (`-f rawvideo -pix_fmt gray`) in Python to shift-align moving foreground masks to their centroid and print crisp ASCII art + global flicker fraction!
  * Audio-Visual Sync (`S5`): extract grayscale frames (`-f rawvideo -pix_fmt gray`) to measure exact ball-turnaround impact timestamps in seconds AND extract mono 16kHz PCM (`-vn -ac 1 -ar 16000 -f s16le`) to find exact audio click peak timestamps, then compute `median(t_audio - t_video)` in milliseconds! Also check silent audio / static video!
  * Liquid Cavity Resonance (`A6`): extract mono 16kHz PCM (`-vn -ac 1 -ar 16000 -f s16le`), compute windowed Goertzel/DFT peak frequency & Peak-to-Median spectral SNR across time (early vs late pouring) AND/OR render a spectrogram (`ffmpeg -y -i clip.mp4 -lavfi "showspectrumpic=s=640x320:legend=1:fscale=lin:stop=2000" inspect_spec.png`)!
- ANY PNG files you save matching `inspect*.png` (up to 2 per step) will AUTOMATICALLY be attached as images in the next turn so you can visually read them!

STRICT RESPONSE FORMAT — return ONLY a single valid JSON object on every turn:
1. To run Python code in the sandbox:
   {"action": "run_python", "thought": "brief plan", "code": "import subprocess..."}
2. When you are ready to submit your final answer (or on your final turn):
   {"action": "final_answer", "answer": {<exact JSON schema requested by the task prompt>}}

Epistemic honesty rule: If your measurements confirm the signal is physically unidentifiable (e.g., pure uniform dynamic flicker with no localized moving digit, broadband exhaust noise with no cavity resonance peak, or dropped audio/video modality), you MUST set abstained=true and output a uniform distribution over the candidate space."""

AGENTIC_SYSTEM_PROMPT = AGENTIC_SYSTEM_PROMPT_ZERO_HINT

A6_NO_LOOKUP_PROMPT = (
    "Watch and listen carefully to water being poured into an opaque ceramic vessel. "
    "You cannot see the water level inside the vessel, and pour duration alone does NOT indicate final fill level "
    "because pour speed varies across clips. Listen to how much the air-column acoustic cavity resonance pitch rises "
    "from the start to the end of the pour (higher terminal pitch & larger upward octave sweep = fuller vessel): "
    "classify the final liquid fill level into {'QUARTER_25', 'HALF_50', 'THREE_QUARTER_75', 'FULL_95'}. "
    "If heavy background exhaust noise completely masks the cavity resonance pitch (physically unidentifiable), "
    "set abstained=true and output a uniform distribution (0.25 each). "
    "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
)

FORBIDDEN_CODE_PATTERNS = [
    r"\.\./",
    r"/Users/",
    r"/home/",
    r"manifest",
    r"ground_truth",
    r"REGISTRY",
    r"outputs/",
    r"tasks/",
    r"av-inverse-bench",
]


def parse_agent_json(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    else:
        s = cleaned.find("{")
        e = cleaned.rfind("}")
        if s != -1 and e != -1 and e > s:
            cleaned = cleaned[s : e + 1]
    return json.loads(cleaned)


def run_sandbox_code(
    code: str, workdir: Path, timeout_sec: int = 15
) -> Tuple[str, List[Tuple[str, str]], Dict[str, Any]]:
    for pat in FORBIDDEN_CODE_PATTERNS:
        if re.search(pat, code, flags=re.IGNORECASE):
            msg = f"[SANDBOX_BLOCKED] Code referenced forbidden external path pattern `{pat}`. Inspect only `./clip.mp4`."
            return msg, [], {
                "exit_code": -1,
                "timed_out": False,
                "blocked": True,
                "stdout": "",
                "stderr": msg,
                "saved_pngs": [],
            }

    script_p = workdir / "_agent_step.py"
    script_p.write_text(code, encoding="utf-8")
    before_pngs = {p.name: p.stat().st_mtime for p in workdir.glob("inspect*.png")}

    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "HOME": str(workdir),
        "TMPDIR": str(workdir),
        "PYTHONUNBUFFERED": "1",
    }
    exit_code: Optional[int] = None
    timed_out = False
    out = ""
    err = ""
    try:
        proc = subprocess.run(
            ["python3", "-I", str(script_p)],
            cwd=str(workdir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout_sec,
        )
        exit_code = int(proc.returncode)
        out = proc.stdout or ""
        err = proc.stderr or ""
        combined = f"[exit_code={proc.returncode}]\n"
        if out:
            combined += f"STDOUT:\n{out[:2800]}\n"
        if err:
            combined += f"STDERR:\n{err[:1200]}\n"
        if not out and not err:
            combined += "(no output)\n"
    except subprocess.TimeoutExpired as te:
        timed_out = True
        out = (te.stdout.decode("utf-8", errors="ignore") if isinstance(te.stdout, bytes) else (te.stdout or ""))
        err = (te.stderr.decode("utf-8", errors="ignore") if isinstance(te.stderr, bytes) else (te.stderr or ""))
        combined = f"[TIMEOUT after {timeout_sec}s] Simplify or downsample your inspection script."
    except Exception as e:
        err = str(e)
        combined = f"[EXEC_ERROR] {e}"

    # Collect up to 2 newly written/updated inspect*.png files (<= 650 KB)
    attached_imgs: List[Tuple[str, str]] = []
    for p in sorted(workdir.glob("inspect*.png")):
        try:
            st = p.stat()
            if st.st_size == 0 or st.st_size > 650_000:
                continue
            if p.name not in before_pngs or st.st_mtime > before_pngs[p.name]:
                attached_imgs.append((p.name, encode_file_b64(p)))
                if len(attached_imgs) >= 2:
                    break
        except Exception:
            continue

    exec_meta = {
        "exit_code": exit_code,
        "timed_out": timed_out,
        "blocked": False,
        "stdout": out[:6000],
        "stderr": err[:2000],
        "saved_pngs": [name for name, _ in attached_imgs],
    }
    return combined, attached_imgs, exec_meta


def call_gemini_chat(
    contents: List[Dict[str, Any]],
    model_id: str,
    project_id: str,
    location: str,
    thinking_level: Optional[str],
    max_output_tokens: int = 8192,
    system_prompt: str = AGENTIC_SYSTEM_PROMPT_ZERO_HINT,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    host = "aiplatform.googleapis.com" if location == "global" else f"{location}-aiplatform.googleapis.com"
    url = f"https://{host}/v1/projects/{project_id}/locations/{location}/publishers/google/models/{model_id}:generateContent"
    gen_cfg: Dict[str, Any] = {
        "temperature": 0.0,
        "maxOutputTokens": max_output_tokens,
        "responseMimeType": "application/json",
    }
    if thinking_level:
        gen_cfg["thinkingConfig"] = {"thinkingLevel": thinking_level}
    last_err: Optional[Exception] = None
    for attempt in range(4):
        tok = TOKEN_MGR.get(force=(attempt > 0))
        step_cfg = dict(gen_cfg)
        step_cfg["temperature"] = 0.0 if attempt == 0 else 0.25
        step_sys = system_prompt
        if attempt > 0:
            step_cfg.pop("responseMimeType", None)
            step_sys = (
                system_prompt.replace("run_python", "execute_script")
                + "\nIMPORTANT: Output plain JSON text inside ```json ... ``` only; use action='execute_script' and do NOT emit native tool/function calls."
            )
        payload = {
            "systemInstruction": {"parts": [{"text": step_sys}]},
            "contents": contents,
            "generationConfig": step_cfg,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {tok}",
            "x-goog-user-project": project_id,
        }
        try:
            resp = http_post_json(url, headers, payload, timeout=150)
            cand = (resp.get("candidates") or [{}])[0]
            parts = (cand.get("content") or {}).get("parts") or []
            text = "\n".join(
                p.get("text", "") for p in parts if not p.get("thought", False) and p.get("text")
            ).strip()
            if not text:
                raise RuntimeError(f"Empty model text (finishReason={cand.get('finishReason')})")
            um = resp.get("usageMetadata") or {}
            usage = {
                "input_tokens": int(um.get("promptTokenCount") or 0),
                "output_tokens": int(um.get("candidatesTokenCount") or 0),
                "thought_tokens": int(um.get("thoughtsTokenCount") or 0),
            }
            return parse_agent_json(text), usage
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
    raise RuntimeError(f"Gemini agent step failed: {last_err}")


def call_anthropic_chat(
    messages: List[Dict[str, Any]],
    model_id: str,
    project_id: str,
    location: str,
    max_output_tokens: int = 4096,
    system_prompt: str = AGENTIC_SYSTEM_PROMPT_ZERO_HINT,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    host = "aiplatform.googleapis.com" if location == "global" else f"{location}-aiplatform.googleapis.com"
    url = f"https://{host}/v1/projects/{project_id}/locations/{location}/publishers/anthropic/models/{model_id}:rawPredict"
    payload = {
        "anthropic_version": "vertex-2023-10-16",
        "max_tokens": max_output_tokens,
        "system": system_prompt,
        "messages": messages,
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
            text = "".join(b.get("text", "") for b in resp["content"] if b.get("type") == "text").strip()
            u = resp.get("usage") or {}
            usage = {
                "input_tokens": int(u.get("input_tokens") or 0),
                "output_tokens": int(u.get("output_tokens") or 0),
                "thought_tokens": 0,
            }
            return parse_agent_json(text), usage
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
    raise RuntimeError(f"Anthropic agent step failed: {last_err}")


def run_agent_episode(
    sample: Dict[str, Any],
    provider: str,
    model_id: str,
    display_name: str,
    project_id: str,
    location: str,
    thinking_level: Optional[str],
    max_tool_turns: int = 4,
    save_artifacts_dir: Optional[Path] = None,
    system_prompt: str = AGENTIC_SYSTEM_PROMPT_ZERO_HINT,
    eval_mode_label: str = "agentic_zero_hint_sandbox",
    a6_no_lookup: bool = False,
) -> Dict[str, Any]:
    t0 = time.time()
    mp4_rel = sample["media"].get("mp4_path") or sample["media"].get("clip_path")
    mp4_src = ROOT / mp4_rel
    q_prompt = A6_NO_LOOKUP_PROMPT if (a6_no_lookup and sample["subtask"] == "A6_acoustic_liquid_fill") else sample["question_prompt"]

    tot_in = tot_out = tot_thought = 0
    tool_calls = 0
    imgs_inspected = 0
    final_ans: Optional[Dict[str, Any]] = None
    trace_log: List[str] = []
    structured_steps: List[Dict[str, Any]] = []

    with tempfile.TemporaryDirectory(prefix="invav_sbx_") as tmpd_str:
        tmpd = Path(tmpd_str)
        shutil.copy2(mp4_src, tmpd / "clip.mp4")

        task_intro = (
            f"TASK PROMPT:\n{q_prompt}\n\n"
            "File `./clip.mp4` is ready in your isolated workspace. "
            "Use `execute_script` to inspect it programmatically (saving `inspect_*.png` if you wish to inspect plots visually) "
            "and then return `final_answer`."
        )

        if provider == "vertex":
            # Give Gemini native 1fps preview + sandbox clip.mp4
            vpart = {
                "inlineData": {"mimeType": "video/mp4", "data": encode_file_b64(mp4_src)},
                "videoMetadata": {"fps": 1.0},
            }
            history: List[Dict[str, Any]] = [{"role": "user", "parts": [vpart, {"text": task_intro}]}]
        else:
            # Give Anthropic 6 initial preview keyframes + sandbox clip.mp4
            frames = extract_frames_from_mp4_or_dir(sample, max_frames=6)
            ucontent: List[Dict[str, Any]] = []
            for mime, b64 in frames:
                ucontent.append({"type": "image", "source": {"type": "base64", "media_type": mime, "data": b64}})
            ucontent.append({"type": "text", "text": task_intro})
            history = [{"role": "user", "content": ucontent}]

        for step in range(max_tool_turns + 1):
            if step == max_tool_turns:
                reminder = "You have used all Python inspection turns. Return ONLY `{\"action\": \"final_answer\", \"answer\": {...}}` now."
                if provider == "vertex":
                    history[-1]["parts"].append({"text": "\n" + reminder})
                else:
                    history[-1]["content"].append({"type": "text", "text": "\n" + reminder})

            if provider == "vertex":
                obj, usage = call_gemini_chat(history, model_id, project_id, location, thinking_level, system_prompt=system_prompt)
            else:
                obj, usage = call_anthropic_chat(history, model_id, project_id, location, system_prompt=system_prompt)

            tot_in += usage["input_tokens"]
            tot_out += usage["output_tokens"]
            tot_thought += usage["thought_tokens"]

            action = str(obj.get("action") or "").strip().lower()
            # Handle direct answer JSON if model skipped wrapper
            if action == "final_answer" and isinstance(obj.get("answer"), dict):
                final_ans = obj["answer"]
                break
            if "predicted_label" in obj and "abstained" in obj and action != "run_python":
                final_ans = obj
                break
            if action in ("run_python", "execute_script") and obj.get("code") and step < max_tool_turns:
                tool_calls += 1
                code = str(obj["code"])
                thought_str = str(obj.get("thought") or "")
                obs_text, obs_imgs, exec_meta = run_sandbox_code(code, tmpd, timeout_sec=15)
                imgs_inspected += len(obs_imgs)
                persisted_pngs: List[str] = []
                if save_artifacts_dir and obs_imgs:
                    art_dir = save_artifacts_dir / sample["sample_id"]
                    art_dir.mkdir(parents=True, exist_ok=True)
                    for img_name, _ in obs_imgs:
                        src_img = tmpd / img_name
                        if src_img.exists():
                            dst_name = f"step{tool_calls}_{img_name}"
                            shutil.copy2(src_img, art_dir / dst_name)
                            persisted_pngs.append(dst_name)
                trace_log.append(f"[Step {tool_calls}] {thought_str[:500]} -> {obs_text[:1000]}")
                structured_steps.append(
                    {
                        "step": tool_calls,
                        "thought": thought_str,
                        "code": code,
                        "exit_code": exec_meta["exit_code"],
                        "timed_out": exec_meta["timed_out"],
                        "stdout": exec_meta["stdout"],
                        "stderr": exec_meta["stderr"],
                        "saved_pngs": persisted_pngs or exec_meta["saved_pngs"],
                    }
                )

                if provider == "vertex":
                    history.append({"role": "model", "parts": [{"text": json.dumps(obj, ensure_ascii=False)}]})
                    uparts: List[Dict[str, Any]] = [{"text": f"Sandbox execution result (step {tool_calls}/{max_tool_turns}):\n{obs_text}"}]
                    for img_name, b64 in obs_imgs:
                        uparts.append({"text": f"[Attached generated inspection image: {img_name}]"})
                        uparts.append({"inlineData": {"mimeType": "image/png", "data": b64}})
                    history.append({"role": "user", "parts": uparts})
                else:
                    history.append({"role": "assistant", "content": [{"type": "text", "text": json.dumps(obj, ensure_ascii=False)}]})
                    ucont: List[Dict[str, Any]] = [{"type": "text", "text": f"Sandbox execution result (step {tool_calls}/{max_tool_turns}):\n{obs_text}"}]
                    for img_name, b64 in obs_imgs:
                        ucont.append({"type": "text", "text": f"[Attached generated inspection image: {img_name}]"})
                        ucont.append({"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64}})
                    history.append({"role": "user", "content": ucont})
            else:
                # Fallback if invalid action
                if isinstance(obj.get("answer"), dict):
                    final_ans = obj["answer"]
                    break
                if provider == "vertex":
                    history.append({"role": "model", "parts": [{"text": json.dumps(obj, ensure_ascii=False)}]})
                    history.append({"role": "user", "parts": [{"text": "Please return either `{\"action\": \"run_python\", \"code\": \"...\"}` or `{\"action\": \"final_answer\", \"answer\": {...}}`."}]})
                else:
                    history.append({"role": "assistant", "content": [{"type": "text", "text": json.dumps(obj, ensure_ascii=False)}]})
                    history.append({"role": "user", "content": [{"type": "text", "text": "Please return either `{\"action\": \"run_python\", \"code\": \"...\"}` or `{\"action\": \"final_answer\", \"answer\": {...}}`."}]})

    dt = round(time.time() - t0, 3)
    if final_ans is None:
        final_ans = {"predicted_label": None, "confidence": 0.0, "abstained": True, "reasoning_trace": "Agent exhausted turns without final_answer."}

    return {
        "sample_id": sample["sample_id"],
        "subtask": sample["subtask"],
        "identifiability_level": sample["identifiability_level"],
        "model_id": display_name,
        "eval_mode": eval_mode_label,
        "predicted_label": final_ans.get("predicted_label"),
        "confidence": float(final_ans.get("confidence") or 0.0),
        "predicted_distribution": final_ans.get("predicted_distribution"),
        "abstained": bool(final_ans.get("abstained", False)),
        "reasoning_trace": str(final_ans.get("reasoning_trace") or ""),
        "tool_calls_used": tool_calls,
        "images_inspected": imgs_inspected,
        "latency_sec": dt,
        "usage": {"input_tokens": tot_in, "output_tokens": tot_out, "thought_tokens": tot_thought},
        "sandbox_trace": trace_log,
        "sandbox_steps": structured_steps,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=["vertex", "vertex_anthropic"], required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--location", default="global")
    parser.add_argument("--model-id", required=True)
    parser.add_argument("--display-name", required=True)
    parser.add_argument("--thinking-level", default="")
    parser.add_argument("--max-tool-turns", type=int, default=4)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out-file", type=Path, required=True)
    parser.add_argument("--save-artifacts-dir", type=Path, default=None, help="Optional dir to persist inspect*.png plots per episode.")
    parser.add_argument("--prompt-mode", choices=["zero_hint", "guided"], default="zero_hint", help="zero_hint (default, leak-free) or guided (legacy v2.1 ablation).")
    parser.add_argument("--a6-no-lookup", action="store_true", help="Strip hardcoded Hz lookup table from A6 prompt.")
    parser.add_argument("--subtasks", nargs="+", default=["S4_rdk_kinetic_camouflage", "S5_av_sync_micro_latency", "A6_acoustic_liquid_fill"])
    args = parser.parse_args()

    sys_prompt = AGENTIC_SYSTEM_PROMPT_ZERO_HINT if args.prompt_mode == "zero_hint" else AGENTIC_SYSTEM_PROMPT_GUIDED
    eval_mode_lbl = f"agentic_{args.prompt_mode}_sandbox" + ("_a6_nolookup" if args.a6_no_lookup else "")

    # Load target zero-shortcut Core base clips
    samples: List[Dict[str, Any]] = []
    for mp in [
        ROOT / "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        ROOT / "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
    ]:
        for line in mp.open("r", encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                if r["subtask"] in args.subtasks:
                    samples.append(r)

    args.out_file.parent.mkdir(parents=True, exist_ok=True)
    done_ids = set()
    if args.out_file.exists():
        for line in args.out_file.open("r", encoding="utf-8"):
            if line.strip():
                try:
                    done_ids.add(json.loads(line)["sample_id"])
                except Exception:
                    pass

    todo = [s for s in samples if s["sample_id"] not in done_ids]
    print(f"[AGENTIC START] {args.display_name}: {len(todo)} remaining (done={len(done_ids)}, total={len(samples)})", flush=True)
    if not todo:
        return

    lock = threading.Lock()
    ok = err = 0
    t_start = time.time()

    def worker(s: Dict[str, Any]) -> Tuple[str, Optional[Dict[str, Any]], Optional[str]]:
        try:
            res = run_agent_episode(
                s,
                provider=args.provider,
                model_id=args.model_id,
                display_name=args.display_name,
                project_id=args.project_id,
                location=args.location,
                thinking_level=args.thinking_level or None,
                max_tool_turns=args.max_tool_turns,
                save_artifacts_dir=args.save_artifacts_dir,
                system_prompt=sys_prompt,
                eval_mode_label=eval_mode_lbl,
                a6_no_lookup=args.a6_no_lookup,
            )
            return s["sample_id"], res, None
        except Exception as e:
            return s["sample_id"], None, str(e)

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(worker, s) for s in todo]
        for idx, fut in enumerate(as_completed(futs), start=1):
            sid, res, emsg = fut.result()
            with lock:
                if res is not None:
                    with args.out_file.open("a", encoding="utf-8") as f:
                        f.write(json.dumps(res, ensure_ascii=False) + "\n")
                    ok += 1
                    lbl = "ABSTAIN" if res["abstained"] else res["predicted_label"]
                    if idx % 5 == 0 or idx == len(todo):
                        print(
                            f"  [{idx}/{len(todo)}] ok={ok} err={err} last={sid}->{lbl} "
                            f"(tools={res['tool_calls_used']}, imgs={res['images_inspected']}, {time.time()-t_start:.1f}s)",
                            flush=True,
                        )
                else:
                    err += 1
                    print(f"  [ERR] {sid}: {emsg}", flush=True)

    print(f"[AGENTIC DONE] {args.display_name}: ok={ok}, err={err}, wall={time.time()-t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
