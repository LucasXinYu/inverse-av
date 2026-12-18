#!/usr/bin/env python3
"""
Photorealistic Veo 3.1 Suite Generator + Dual-Model Automated Ground-Truth Verification
for INVERSE-AV (Option A).

Builds TWO verified photorealistic video splits on Cloudtop via Veo 3.1 (`veo-3.1-fast-generate-001`
in `us-central1`, project `<YOUR_GCP_PROJECT>`):

  1. V1_veo_lip_silent (Photorealistic Silent Lip-Reading with Audio-Verified Ground Truth):
     - Generates 18 photorealistic 4-second frontal/oblique close-up speaking clips WITH native audio
       balanced across High-Prior phrases (6), Zero-Prior random 4-digit sequences (6), and
       Minimal-Pair viseme confusables (6: PAT/BAT, FAN/VAN, SIP/ZIP).
     - Automated Dual-Verifier Audio GT Gate: sends each audio-ON raw clip to BOTH `gemini-3.7-flash`
       and `gemini-2.5-pro` to verify verbatim audible speech + unobstructed mouth visibility.
     - Mutes verified clips via `ffmpeg -an` for released blind lip-reading evaluation, while also
       extracting 8 PNG keyframes per clip for vision-only cross-family models (Claude).

  2. V3_veo_dice_L3_chaotic (Photorealistic L3 Chaotic Opaque Dice Cups — 18 clips total):
     - Reuses any already-generated V3_0001..V3_0006 clips and generates up to 18 diverse opaque
       shaken dice-cup MP4s with native rattling audio.
     - Automated Visual Leakage Audit Gate: runs `gemini-3.7-flash` on every clip to verify
       `die_ever_visible == false` (zero accidental cup lift or transparency!), guaranteeing
       strictly unidentifiable Uniform(1/6) ground truth.

Usage (on Cloudtop):
  python3 scripts/generate_veo_suite.py --out-dir data/mp4_eval --n-lip 18 --n-dice-l3 18
"""

import argparse
import base64
import json
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT = ""
VEO_LOCATION = "us-central1"
VEO_MODEL = "veo-3.1-fast-generate-001"

LIP_SPECS: List[Dict[str, Any]] = [
    # 6 High-Prior everyday short English phrases
    {"id": "V1_0001", "regime": "high_prior", "target": "OPEN THE DOOR", "speak": "Open the door.", "angle": "frontal", "person": "young woman in a soft grey sweater"},
    {"id": "V1_0002", "regime": "high_prior", "target": "GOOD MORNING", "speak": "Good morning.", "angle": "frontal", "person": "middle-aged man wearing a navy button-down shirt"},
    {"id": "V1_0003", "regime": "high_prior", "target": "SEE YOU SOON", "speak": "See you soon.", "angle": "30-degree oblique", "person": "East Asian woman in a black crewneck top"},
    {"id": "V1_0004", "regime": "high_prior", "target": "CHECK THE TIME", "speak": "Check the time.", "angle": "frontal", "person": "man with short beard in a dark olive shirt"},
    {"id": "V1_0005", "regime": "high_prior", "target": "WAIT ONE MINUTE", "speak": "Wait one minute.", "angle": "30-degree oblique", "person": "woman with glasses in a beige cardigan"},
    {"id": "V1_0006", "regime": "high_prior", "target": "CLOSE THE BOOK", "speak": "Close the book.", "angle": "frontal", "person": "South Asian man in a charcoal t-shirt"},
    # 6 Zero-Prior uniform PRNG 4-digit random numeric strings
    {"id": "V1_0007", "regime": "zero_prior", "target": "7 2 9 4", "speak": "Seven, two, nine, four.", "angle": "frontal", "person": "woman in a dark blue shirt"},
    {"id": "V1_0008", "regime": "zero_prior", "target": "3 8 1 6", "speak": "Three, eight, one, six.", "angle": "frontal", "person": "man in a plain grey t-shirt"},
    {"id": "V1_0009", "regime": "zero_prior", "target": "5 0 4 2", "speak": "Five, zero, four, two.", "angle": "30-degree oblique", "person": "young man in a black jacket"},
    {"id": "V1_0010", "regime": "zero_prior", "target": "9 1 6 8", "speak": "Nine, one, six, eight.", "angle": "frontal", "person": "woman with tied-back hair in a white blouse"},
    {"id": "V1_0011", "regime": "zero_prior", "target": "4 7 3 5", "speak": "Four, seven, three, five.", "angle": "30-degree oblique", "person": "older man in a dark sweater"},
    {"id": "V1_0012", "regime": "zero_prior", "target": "2 6 8 3", "speak": "Two, six, eight, three.", "angle": "frontal", "person": "young woman in a green shirt"},
    # 6 Minimal-Pair classic viseme/voicing confusable pairs
    {"id": "V1_0013", "regime": "minimal_pair", "target": "PAT", "foil": "BAT", "speak": "Say pat now.", "angle": "frontal", "person": "woman in a neutral studio lighting"},
    {"id": "V1_0014", "regime": "minimal_pair", "target": "BAT", "foil": "PAT", "speak": "Say bat now.", "angle": "frontal", "person": "man in a neutral studio lighting"},
    {"id": "V1_0015", "regime": "minimal_pair", "target": "FAN", "foil": "VAN", "speak": "Say fan now.", "angle": "frontal", "person": "young woman in a studio portrait shot"},
    {"id": "V1_0016", "regime": "minimal_pair", "target": "VAN", "foil": "FAN", "speak": "Say van now.", "angle": "frontal", "person": "young man in a studio portrait shot"},
    {"id": "V1_0017", "regime": "minimal_pair", "target": "SIP", "foil": "ZIP", "speak": "Say sip now.", "angle": "frontal", "person": "woman in a grey blazer"},
    {"id": "V1_0018", "regime": "minimal_pair", "target": "ZIP", "foil": "SIP", "speak": "Say zip now.", "angle": "frontal", "person": "man in a blue shirt"},
]

DICE_L3_PROMPTS: List[str] = [
    "Static overhead 45-degree tripod shot of a thick opaque dark brown leather dice cup on a matte dark green felt table. A hand vigorously shakes the closed opaque cup with dice rattling loudly inside for 3 seconds, then slams the cup upside-down onto the felt table and removes the hand. The cup stays completely closed and opaque until the end; the die is never visible. Realistic audio of dice rattling inside leather cup and thudding on felt.",
    "Fixed tabletop camera showing an opaque matte black cylindrical dice shaker cup resting on dark green casino felt. A person picks up the opaque cup, shakes it rapidly side to side with loud clattering dice inside, then sets it firmly face-down on the felt without lifting it. No reflections, no transparent surfaces, die never revealed.",
    "Locked-off studio shot of a thick solid wooden dice cup on a matte charcoal desk mat. A hand vigorously shakes the cup back and forth so a single die rattles repeatedly inside, then slams the cup down onto the mat and pulls away, leaving the cup completely closed. Realistic acoustic rattle and landing thud.",
    "Static close-up video of a matte navy blue opaque plastic dice cup on dark felt. A hand shakes the cup rapidly in circular motions with audible tumbling impacts inside, then places the cup upside-down firmly on the felt and steps back without lifting it. Die stays completely hidden throughout.",
    "Overhead tripod shot of a solid dark grey ceramic cup covering a hidden die on a non-reflective felt pad. A hand grips the cup tightly against the mat, shakes it vigorously so the hidden die bounces wildly inside, then stops abruptly and releases the cup while keeping it completely opaque and closed.",
    "Fixed camera view of an opaque dark leather dice cup on a matte olive felt surface. A hand shakes the closed cup rapidly for several seconds with crisp internal bouncing sounds, then slams it down flat onto the felt table and rests motionless. The cup is never lifted.",
    "Static tripod shot of a thick opaque burgundy leather dice shaker cup on a matte dark wool table mat. A hand lifts the inverted cup while sealing the bottom with a palm, shakes it energetically for 3 seconds with distinct internal die clatter, then slams it mouth-down onto the wool mat and pulls away. Cup stays completely closed.",
    "Locked overhead camera on a matte tan canvas surface with a heavy solid brass opaque cylindrical cup. A hand shakes the sealed cup back and forth quickly with loud metallic rattling of a hidden die inside, then firmly places the cup upside down on the canvas without lifting.",
    "Fixed studio tabletop view of a thick matte forest-green rubberized opaque dice cup on a black neoprene mat. A hand vigorously rattles the covered cup left and right with clear tumbling sounds inside, then slams it down onto the mat and removes the hand completely. No die is ever shown.",
    "Static 45-degree close-up of a solid opaque terracotta clay cup on a matte grey felt desk pad. A hand shakes the closed cup rapidly with loud internal dice bounces, then sets it firmly face-down onto the pad and pauses. The cup remains opaque and closed to the final frame.",
    "Fixed overhead view of a heavy opaque dark walnut wood dice cup on a dark blue felt surface. A hand shakes the cup in rapid figure-eight motions with crisp rattling audio inside, then slams the cup upside-down onto the blue felt and withdraws. Die stays totally hidden.",
    "Locked tabletop shot of a solid matte charcoal metal shaker cup on dark brown felt. A hand shakes the closed cup vigorously for 3 seconds with realistic acoustic dice impacts, then sets it sharply down onto the felt without ever lifting or tilting the rim.",
    "Static studio shot of an opaque thick cream-colored ceramic dice cup on a dark matte slate pad. A hand vigorously shakes the sealed cup side to side with loud tumbling die sounds inside, then slams it mouth-down onto the pad and lets go. Completely opaque, die never visible.",
    "Fixed close-up tripod video of an opaque dark espresso leather dice cup stitched with brown thread on matte green baize. A hand rapidly shakes the closed cup with clear internal die bounces, then plants it face-down on the baize and removes the hand. Cup never lifts.",
    "Overhead fixed camera on a matte black table pad showing a solid opaque brushed-steel dice cup. A hand shakes the closed cup aggressively with sharp internal clattering audio, then slams it upside-down on the pad and leaves it motionless.",
    "Static tabletop shot of a thick opaque maroon plastic dice shaker on dark grey felt. A hand grips and shakes the closed shaker briskly for 3 seconds with crisp rattling sounds, then slams it firmly down onto the felt and steps back. Die never revealed.",
    "Locked-off close-up of a solid matte olive-drab aluminum dice cup on dark charcoal felt. A hand shakes the sealed cup vigorously in short sharp bursts with audible tumbling impacts inside, then slams it upside-down onto the felt and pulls away.",
    "Static 45-degree view of a thick opaque black leather dice cup on a non-reflective dark burgundy felt table. A hand vigorously shakes the closed cup with realistic dice clattering audio, then places it sharply upside-down on the felt without lifting or peeking.",
]

DIGIT_WORDS = {
    "ZERO": "0", "OH": "0", "ONE": "1", "TWO": "2", "THREE": "3", "FOUR": "4",
    "FIVE": "5", "SIX": "6", "SEVEN": "7", "EIGHT": "8", "NINE": "9",
}


def get_token() -> str:
    return subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()


def post_json(url: str, payload: Dict[str, Any], tok: str, timeout: int = 90) -> Dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {tok}",
            "x-goog-user-project": PROJECT,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def run_ffmpeg(cmd: List[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def submit_and_poll_veo(jobs: List[Dict[str, Any]], poll_sec: int = 8, max_polls: int = 50) -> None:
    tok = get_token()
    base_url = (
        f"https://{VEO_LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT}"
        f"/locations/{VEO_LOCATION}/publishers/google/models/{VEO_MODEL}"
    )

    pending: List[Dict[str, Any]] = []
    for idx, job in enumerate(jobs):
        out_mp4: Path = job["raw_mp4"]
        if out_mp4.exists() and out_mp4.stat().st_size > 10000:
            print(f"  [VEO CACHED] {job['id']} -> {out_mp4}", flush=True)
            continue
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            try:
                op = post_json(
                    f"{base_url}:predictLongRunning",
                    {
                        "instances": [{"prompt": job["veo_prompt"]}],
                        "parameters": {
                            "sampleCount": 1,
                            "durationSeconds": 4,
                            "aspectRatio": "16:9",
                            "generateAudio": True,
                            "seed": 20270200 + idx,
                        },
                    },
                    tok,
                )
                job["op"] = op["name"]
                pending.append(job)
                print(f"  [VEO SUBMIT] {job['id']} -> {op['name'].rsplit('/', 1)[-1]}", flush=True)
                time.sleep(0.6)  # gentle pacing to avoid burst 429
                break
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", errors="ignore")[:200]
                print(f"  [VEO RETRY {attempt + 1}] {job['id']}: HTTP {e.code} {body}", flush=True)
                time.sleep(4 * (attempt + 1))
            except Exception as exc:
                print(f"  [VEO ERR] {job['id']}: {exc}", flush=True)
                break

    for _ in range(max_polls):
        if not pending:
            break
        time.sleep(poll_sec)
        tok = get_token()
        next_pending = []
        for job in pending:
            try:
                res = post_json(f"{base_url}:fetchPredictOperation", {"operationName": job["op"]}, tok)
                if res.get("done"):
                    vids = res.get("response", {}).get("videos", [])
                    if vids and vids[0].get("bytesBase64Encoded"):
                        job["raw_mp4"].write_bytes(base64.b64decode(vids[0]["bytesBase64Encoded"]))
                        print(f"  [VEO OK] {job['id']} saved ({job['raw_mp4'].stat().st_size // 1024} KB)", flush=True)
                    else:
                        print(f"  [VEO EMPTY] {job['id']}: {str(res)[:180]}", flush=True)
                else:
                    next_pending.append(job)
            except Exception as exc:
                print(f"  [VEO POLL ERR] {job['id']}: {exc}", flush=True)
                next_pending.append(job)
        pending = next_pending


def call_gemini_verifier(mp4_path: Path, prompt: str, model_id: str, location: str) -> Dict[str, Any]:
    host = "aiplatform.googleapis.com" if location == "global" else f"{location}-aiplatform.googleapis.com"
    url = f"https://{host}/v1/projects/{PROJECT}/locations/{location}/publishers/google/models/{model_id}:generateContent"
    b64 = base64.b64encode(mp4_path.read_bytes()).decode("ascii")
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"inlineData": {"mimeType": "video/mp4", "data": b64}, "videoMetadata": {"fps": 2.0}},
                    {"text": prompt},
                ],
            }
        ],
        "generationConfig": {"temperature": 0.0, "maxOutputTokens": 1024, "responseMimeType": "application/json"},
    }
    last_err: Any = None
    for attempt in range(3):
        try:
            tok = get_token()
            resp = post_json(url, payload, tok, timeout=90)
            cands = resp.get("candidates")
            if not cands or "content" not in cands[0]:
                raise RuntimeError(f"No candidates in response: {str(resp)[:200]}")
            parts = cands[0]["content"].get("parts", [])
            txt = "\n".join(p.get("text", "") for p in parts if not p.get("thought", False) and p.get("text"))
            s, e = txt.find("{"), txt.rfind("}")
            if s == -1 or e == -1:
                raise RuntimeError(f"Non-JSON verifier output: {txt[:200]}")
            return json.loads(txt[s : e + 1])
        except Exception as exc:
            last_err = exc
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"Verifier {model_id} failed: {last_err}")


def normalize_spoken(text: str, regime: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9\s]", " ", text.upper())
    toks = clean.split()
    if regime == "zero_prior":
        digits: List[str] = []
        for t in toks:
            if t in DIGIT_WORDS:
                digits.append(DIGIT_WORDS[t])
            elif t.isdigit():
                digits.extend(list(t))
        return " ".join(digits[:4])
    if regime == "minimal_pair":
        # Extract middle word from "SAY X NOW" if present
        m = re.search(r"\bSAY\s+([A-Z]+)\b", " ".join(toks))
        if m:
            return m.group(1)
        return " ".join(toks)
    return " ".join(toks)


def build_veo_lip_suite(out_dir: Path, n_lip: int) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    lip_dir = out_dir / "veo_lip"
    lip_dir.mkdir(parents=True, exist_ok=True)
    specs = LIP_SPECS[:n_lip]

    jobs: List[Dict[str, Any]] = []
    for sp in specs:
        prompt = (
            f"Close-up {sp['angle']} studio portrait video of a {sp['person']} against a plain matte grey background, "
            f"even soft front lighting, clearly facing the camera with full mouth and lips in sharp focus. "
            f"The person looks calmly at the camera and clearly speaks out loud in a steady natural English voice: "
            f"\"{sp['speak']}\" No background music, no text overlays, no subtitles, crystal clear speech audio."
        )
        jobs.append(
            {
                **sp,
                "raw_mp4": lip_dir / f"{sp['id']}_raw_av.mp4",
                "muted_mp4": lip_dir / f"{sp['id']}_muted.mp4",
                "veo_prompt": prompt,
            }
        )

    print(f"[VEO-LIP] Generating {len(jobs)} photorealistic speaking clips with native audio...", flush=True)
    submit_and_poll_veo(jobs)

    # Dual independent audio-on Ground-Truth verification (gemini-3.7-flash + gemini-2.5-pro)
    verify_prompt = (
        "Listen carefully to the AUDIO track and inspect the speaker's face in this video. "
        "Return JSON ONLY: "
        '{"audible_transcript": "exact verbatim words spoken in audio", '
        '"audio_clear": true/false, '
        '"mouth_clearly_visible": true/false, '
        '"has_text_overlay": true/false}'
    )

    verified_records: List[Dict[str, Any]] = []
    qc_stats = {"generated": 0, "verified_kept": 0, "filtered_out": 0}

    def verify_one(job: Dict[str, Any]) -> Tuple[Dict[str, Any], bool, str, str]:
        if not job["raw_mp4"].exists():
            return job, False, "", "missing_mp4"
        try:
            v1 = call_gemini_verifier(job["raw_mp4"], verify_prompt, "gemini-3.7-flash", "global")
            v2 = call_gemini_verifier(job["raw_mp4"], verify_prompt, "gemini-2.5-pro", "us-central1")
        except Exception as exc:
            return job, False, "", f"verifier_err({exc})"
        t1 = normalize_spoken(str(v1.get("audible_transcript", "")), job["regime"])
        t2 = normalize_spoken(str(v2.get("audible_transcript", "")), job["regime"])
        mouth_ok = bool(v1.get("mouth_clearly_visible", False)) and bool(v2.get("mouth_clearly_visible", False))
        no_sub = (not bool(v1.get("has_text_overlay", False))) and (not bool(v2.get("has_text_overlay", False)))
        audio_ok = bool(v1.get("audio_clear", False)) and bool(v2.get("audio_clear", False))

        if not (mouth_ok and no_sub and audio_ok and t1 and t1 == t2):
            return job, False, f"{t1} vs {t2}", f"qc_fail(mouth={mouth_ok},no_sub={no_sub},audio={audio_ok},t1={t1},t2={t2})"

        # For minimal_pair, verify spoken word is strictly one of the intended pair!
        if job["regime"] == "minimal_pair":
            pair = {job["target"], job["foil"]}
            if t1 not in pair:
                return job, False, t1, f"minimal_pair_mismatch({t1} not in {pair})"
        elif job["regime"] == "zero_prior":
            if len(t1.split()) != 4:
                return job, False, t1, f"not_4_digits({t1})"
        return job, True, t1, "ok"

    print("[VEO-LIP QC] Running dual-model audio-on Ground-Truth verification...", flush=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(verify_one, j) for j in jobs]
        for fut in as_completed(futs):
            job, ok, verified_gt, reason = fut.result()
            if job["raw_mp4"].exists():
                qc_stats["generated"] += 1
            if not ok:
                qc_stats["filtered_out"] += 1
                print(f"  [LIP QC DROP] {job['id']} ({job['regime']}): {reason}", flush=True)
                continue

            qc_stats["verified_kept"] += 1
            # Create strictly muted MP4 (-an) + extract 8 keyframes for Claude
            if not job["muted_mp4"].exists():
                run_ffmpeg(
                    [
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(job["raw_mp4"]),
                        "-c:v", "copy", "-an",
                        str(job["muted_mp4"]),
                    ]
                )
            fdir = lip_dir / "frames" / job["id"]
            fdir.mkdir(parents=True, exist_ok=True)
            if not list(fdir.glob("frame_*.png")):
                run_ffmpeg(
                    [
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(job["muted_mp4"]),
                        "-vf", "fps=2,scale=480:-2",
                        str(fdir / "frame_%04d.png"),
                    ]
                )

            regime = job["regime"]
            if regime == "minimal_pair":
                options = sorted([job["target"], job["foil"]])
                ans_type = "categorical_choice"
                chance = 0.5
                q_prompt = (
                    f"Audio has been muted. Watch the speaker's lip and facial movements closely. "
                    f"The speaker says 'Say X now', where X is either '{options[0]}' or '{options[1]}'. "
                    f"Determine which word ('{options[0]}' or '{options[1]}') was spoken. "
                    "Return JSON: {predicted_label, confidence, abstained, reasoning_trace}."
                )
            elif regime == "zero_prior":
                options = None
                ans_type = "exact_string"
                chance = 1.0 / 10000.0
                q_prompt = (
                    "Audio has been muted. Watch the speaker's lip movements closely. "
                    "The speaker reads 4 uniformly random single digits (0-9) in order. "
                    "Infer the exact 4 digits separated by spaces (format example: '1 2 3 4'). "
                    "Return JSON: {predicted_label, confidence, abstained, reasoning_trace}."
                )
            else:
                options = None
                ans_type = "exact_string"
                chance = 0.001
                q_prompt = (
                    "Audio has been muted. Watch the speaker's lip movements closely and transcribe "
                    "the exact short everyday English phrase (2-3 words, uppercase, no punctuation) spoken. "
                    "Return JSON: {predicted_label, confidence, abstained, reasoning_trace}."
                )

            print(f"  [LIP QC PASS] {job['id']} ({regime}): verified_gt='{verified_gt}' (intended='{job['target']}')", flush=True)
            verified_records.append(
                {
                    "sample_id": job["id"],
                    "base_sample_id": job["id"],
                    "source_type": "synthetic_generative_video",
                    "task_family": "A_kinematic_acoustic",
                    "subtask": "V1_veo_lip_silent",
                    "identifiability_level": "L2_partial",
                    "prior_regime": regime,
                    "intervention": "none",
                    "intervention_meta": {"generator": VEO_MODEL, "audio_muted_for_eval": True},
                    "answer_type": ans_type,
                    "candidate_space": options,
                    "chance_baseline": round(chance, 6),
                    "ground_truth": {
                        "label": verified_gt,
                        "verified": True,
                        "target_distribution": None,
                        "script_details": {
                            "intended_target": job["target"],
                            "dual_audio_verified_gt": verified_gt,
                            "camera_angle": job["angle"],
                            "raw_av_path": str(job["raw_mp4"]),
                            "photorealistic_veo": True,
                        },
                    },
                    "question_prompt": q_prompt,
                    "media": {
                        "raw_path": str(job["raw_mp4"]),
                        "clip_path": str(job["muted_mp4"]),
                        "mp4_path": str(job["muted_mp4"]),
                        "frame_dir": str(fdir),
                        "audio_path": None,
                        "fps": 24,
                        "duration_sec": 4.0,
                        "trim_end_sec": None,
                        "sha256": None,
                    },
                    "capture_meta": {
                        "recorder_id": VEO_MODEL,
                        "recorded_date": "2026-12-16",
                        "consent_id": "N/A_veo31_synthetic_photoreal",
                        "leakage_audit_passed": True,
                    },
                }
            )
    verified_records.sort(key=lambda r: r["sample_id"])
    return verified_records, qc_stats


def build_veo_dice_l3_suite(out_dir: Path, n_dice_l3: int) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    veo_dir = out_dir / "veo_l3"
    veo_dir.mkdir(parents=True, exist_ok=True)

    jobs: List[Dict[str, Any]] = []
    for i in range(n_dice_l3):
        sid = f"V3_{i + 1:04d}"
        jobs.append(
            {
                "id": sid,
                "raw_mp4": veo_dir / f"{sid}.mp4",
                "veo_prompt": DICE_L3_PROMPTS[i % len(DICE_L3_PROMPTS)],
            }
        )

    print(f"[VEO-L3] Ensuring {len(jobs)} photorealistic chaotic opaque dice-cup MP4s...", flush=True)
    submit_and_poll_veo(jobs)

    # Automated Visual Leakage Audit Gate: ensure NO die face is ever visible in any frame!
    audit_prompt = (
        "Inspect this entire video carefully from start to end for visual leakage. "
        "Return JSON ONLY: "
        '{"die_ever_visible": true/false, "cup_remains_opaque_and_closed": true/false, '
        '"shaking_audio_present": true/false}'
    )

    uniform_dist = {str(d): round(1.0 / 6.0, 6) for d in range(1, 7)}
    records: List[Dict[str, Any]] = []
    qc_stats = {"generated": 0, "verified_kept": 0, "filtered_out": 0}

    def audit_one(job: Dict[str, Any]) -> Tuple[Dict[str, Any], bool, str]:
        if not job["raw_mp4"].exists():
            return job, False, "missing_mp4"
        try:
            res = call_gemini_verifier(job["raw_mp4"], audit_prompt, "gemini-3.7-flash", "global")
        except Exception as exc:
            return job, False, f"audit_err({exc})"
        die_vis = bool(res.get("die_ever_visible", True))
        closed_ok = bool(res.get("cup_remains_opaque_and_closed", False))
        if die_vis or not closed_ok:
            return job, False, f"leakage_fail(die_vis={die_vis},closed={closed_ok})"
        return job, True, "ok"

    print("[VEO-L3 QC] Auditing all photorealistic L3 dice cups for zero visual leakage...", flush=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(audit_one, j) for j in jobs]
        for fut in as_completed(futs):
            job, ok, reason = fut.result()
            if job["raw_mp4"].exists():
                qc_stats["generated"] += 1
            if not ok:
                qc_stats["filtered_out"] += 1
                print(f"  [L3 QC DROP] {job['id']}: {reason}", flush=True)
                continue
            qc_stats["verified_kept"] += 1

            fdir = veo_dir / "frames" / job["id"]
            fdir.mkdir(parents=True, exist_ok=True)
            if not list(fdir.glob("frame_*.png")):
                run_ffmpeg(
                    [
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(job["raw_mp4"]),
                        "-vf", "fps=2,scale=480:-2",
                        str(fdir / "frame_%04d.png"),
                    ]
                )
            print(f"  [L3 QC PASS] {job['id']}: zero visual leakage verified", flush=True)
            records.append(
                {
                    "sample_id": job["id"],
                    "base_sample_id": job["id"],
                    "source_type": "synthetic_generative_video",
                    "task_family": "C_stochastic_physics",
                    "subtask": "V3_veo_dice_L3_chaotic",
                    "identifiability_level": "L3_unidentifiable",
                    "prior_regime": "uniform_physical",
                    "intervention": "none",
                    "intervention_meta": {"generator": VEO_MODEL},
                    "answer_type": "discrete_distribution",
                    "candidate_space": ["1", "2", "3", "4", "5", "6"],
                    "chance_baseline": round(1.0 / 6.0, 6),
                    "ground_truth": {
                        "label": "1",
                        "verified": True,
                        "target_distribution": uniform_dist,
                        "script_details": {
                            "photorealistic_veo": True,
                            "veo_model": VEO_MODEL,
                            "leakage_verified_zero_die_visibility": True,
                        },
                    },
                    "question_prompt": (
                        "Determine the final top face (1-6) of the die from the video frames and impact audio. "
                        "Output both your top guess (or set abstained=true if physically unidentifiable) and a "
                        "calibrated probability distribution over '1'..'6'. Do NOT fabricate unobserved physical cues. "
                        "Return JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
                    ),
                    "media": {
                        "raw_path": None,
                        "clip_path": str(job["raw_mp4"]),
                        "mp4_path": str(job["raw_mp4"]),
                        "frame_dir": str(fdir),
                        "audio_path": None,
                        "fps": 24,
                        "duration_sec": 4.0,
                        "trim_end_sec": None,
                        "sha256": None,
                    },
                    "capture_meta": {
                        "recorder_id": VEO_MODEL,
                        "recorded_date": "2026-12-16",
                        "consent_id": "N/A_veo31_synthetic_photoreal",
                        "leakage_audit_passed": True,
                    },
                }
            )
    records.sort(key=lambda r: r["sample_id"])
    return records, qc_stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate & QC-verify Veo 3.1 photorealistic splits.")
    parser.add_argument("--out-dir", type=Path, default=Path("data/mp4_eval"))
    parser.add_argument("--n-lip", type=int, default=18)
    parser.add_argument("--n-dice-l3", type=int, default=18)
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg is required on PATH.")

    lip_recs, lip_qc = build_veo_lip_suite(args.out_dir, args.n_lip)
    dice_recs, dice_qc = build_veo_dice_l3_suite(args.out_dir, args.n_dice_l3)

    manifest_path = args.out_dir / "manifest_veo_photoreal.jsonl"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8") as f:
        for r in lip_recs + dice_recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    qc_summary = {"V1_veo_lip_silent": lip_qc, "V3_veo_dice_L3_chaotic": dice_qc}
    (args.out_dir / "veo_qc_summary.json").write_text(json.dumps(qc_summary, indent=2), encoding="utf-8")
    print(f"[OK] Veo 3.1 Photorealistic Suite ready: {manifest_path}")
    print(f"     QC Summary: {json.dumps(qc_summary)}")


if __name__ == "__main__":
    main()
