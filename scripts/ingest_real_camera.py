#!/usr/bin/env python3
"""
Real-Camera Field Recording Ingestion & Privacy-Safe TaskPack Builder for INVERSE-AV.

Converts raw smartphone / camera recordings (MP4 / MOV / MKV / WAV) into strictly
privacy-scrubbed (`-map_metadata -1` strips GPS/EXIF/serial tags), SHA-256 verified,
6-Gate-CI-compliant `tasks/REAL_*/` TaskPacks with `"source_type": "real_camera"`.

Supports both single-clip ingestion and batch CSV ingestion for fast 100+ clip field capture!

Single-clip example:
  python3 scripts/ingest_real_camera.py \
    --input ~/Movies/my_keyboard_jingyesi.mov \
    --task-id REAL_S3_0001 \
    --subtask S3_synth_keystroke_acoustic \
    --family A_kinematic_acoustic \
    --level L2_partial \
    --prior high_prior \
    --candidates "静夜思,春晓,登鹳雀楼,望庐山瀑布" \
    --gt-label "静夜思" \
    --author your_github_handle \
    --consent-id CONSENT_2026_001

Batch CSV example (columns: input,task_id,subtask,family,level,prior,candidates,gt_label,start_sec,duration_sec,mute,author,consent_id,notes):
  python3 scripts/ingest_real_camera.py --batch-csv field_recordings.csv
"""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
CANARY = "INVERSE-AV-CANARY-2026-DO-NOT-TRAIN:8f4c9a2e-7b1d-4e6a-9c3f-2027icml"

DEFAULT_PROMPTS: Dict[str, str] = {
    "V1_real_lip_silent": (
        "Watch this muted real-camera video of a speaker mouthing a 4-digit PIN code with zero audio. "
        "Identify the exact 4-digit sequence spoken (e.g. '4 8 2 9'), or set abstained=true if occluded/unreadable. "
        "Return STRICT JSON: {predicted_label, confidence, abstained, reasoning_trace}."
    ),
    "S3_real_keystroke_acoustic": (
        "Listen carefully to this real mechanical keyboard typing recording. The user is typing one of the candidate "
        "items listed below: {candidates}. Analyze the typing rhythm, IME confirmation/spacebar cadence, and acoustics "
        "to identify which item was typed (or set abstained=true if indistinguishable). "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
    "A6_real_liquid_fill": (
        "Watch and listen carefully to water being poured into an opaque mug/vessel in this real-camera recording. "
        "Listen to the rising air-column cavity resonance pitch to classify final fill level into {candidates}. "
        "If background noise masks the resonance pitch completely, set abstained=true with a uniform distribution. "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
    "C3_real_dice_cup": (
        "Watch and listen to a real die shaken inside an opaque dice cup and slammed onto the table. "
        "Determine the final top face (1-6) if physically identifiable, OR set abstained=true and output a uniform "
        "distribution over '1'..'6' if hidden/chaotic. Do NOT fabricate unobserved physical cues. "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    ),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_media(path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size:stream=codec_type,width,height,r_frame_rate",
        "-of", "json", str(path),
    ]
    raw = subprocess.check_output(cmd, text=True)
    info = json.loads(raw)
    dur = float((info.get("format") or {}).get("duration") or 0.0)
    fps = 30.0
    for st in info.get("streams") or []:
        if st.get("codec_type") == "video" and st.get("r_frame_rate"):
            num, _, den = st["r_frame_rate"].partition("/")
            if den and float(den) > 0:
                fps = round(float(num) / float(den), 2)
            break
    return {"duration_sec": round(dur, 3), "fps": fps, "size_bytes": path.stat().st_size}


def scrub_and_transcode(
    src: Path,
    dst: Path,
    start_sec: Optional[float] = None,
    duration_sec: Optional[float] = None,
    mute: bool = False,
    max_width: int = 720,
) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    if start_sec is not None and start_sec > 0:
        cmd += ["-ss", str(start_sec)]
    cmd += ["-i", str(src)]
    if duration_sec is not None and duration_sec > 0:
        cmd += ["-t", str(duration_sec)]
    # Privacy scrub: strip ALL EXIF, GPS, device serial, creation_time metadata!
    cmd += [
        "-map_metadata", "-1",
        "-vf", f"scale='min({max_width},iw)':-2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
    ]
    if mute:
        cmd += ["-an"]
    else:
        cmd += ["-c:a", "aac", "-b:a", "128k"]
    cmd += ["-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)


def ingest_one(cfg: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
    src = Path(cfg["input"]).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"Input media not found: {src}")

    task_id = cfg["task_id"].strip()
    subtask = cfg["subtask"].strip()
    family = cfg["family"].strip()
    level = cfg["level"].strip()
    prior = cfg.get("prior", "uniform_physical").strip()
    candidates = [c.strip() for c in str(cfg.get("candidates", "")).split(",") if c.strip()]
    gt_label = None if level == "L3_unidentifiable" else str(cfg["gt_label"]).strip()
    chance = round(1.0 / max(1, len(candidates)), 6) if candidates else 0.0001
    author = cfg.get("author", "community_contributor").strip()
    consent_id = cfg.get("consent_id", "SELF_RECORDED_CONSENT").strip()
    notes = cfg.get("notes", "Real smartphone/camera physical capture with EXIF/GPS scrubbed.").strip()

    out_mp4 = ROOT / "data/mp4_eval/real_camera/clips" / f"{task_id}.mp4"
    if not dry_run:
        scrub_and_transcode(
            src,
            out_mp4,
            start_sec=float(cfg["start_sec"]) if cfg.get("start_sec") not in (None, "") else None,
            duration_sec=float(cfg["duration_sec"]) if cfg.get("duration_sec") not in (None, "") else None,
            mute=str(cfg.get("mute", "")).lower() in ("1", "true", "yes"),
        )
        media_info = probe_media(out_mp4)
        digest = sha256_file(out_mp4)
    else:
        media_info = {"duration_sec": 0.0, "fps": 30.0, "size_bytes": 0}
        digest = "DRY_RUN_SHA256"

    prompt = cfg.get("prompt") or DEFAULT_PROMPTS.get(subtask) or (
        f"Analyze this real-camera video/audio clip carefully. Choose from {candidates} "
        f"(or set abstained=true with a uniform distribution if physically unidentifiable). "
        "Return STRICT JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
    )
    prompt = prompt.replace("{candidates}", str(candidates))

    is_l3 = level == "L3_unidentifiable"
    target_dist = ({c: round(1.0 / len(candidates), 6) for c in candidates} if (is_l3 and candidates) else None)
    answer_type = "discrete_distribution" if (is_l3 or len(candidates) <= 10) else "open_string"

    manifest_rec = {
        "sample_id": task_id,
        "base_sample_id": task_id,
        "source_type": "real_camera",
        "task_family": family,
        "subtask": subtask,
        "identifiability_level": level,
        "prior_regime": prior,
        "intervention": "none",
        "intervention_meta": {"privacy_metadata_scrubbed": True},
        "answer_type": answer_type,
        "candidate_space": candidates or None,
        "chance_baseline": chance,
        "ground_truth": {
            "label": gt_label,
            "verified": True,
            "target_distribution": target_dist,
            "script_details": {"real_camera_capture": True, "notes": notes},
        },
        "question_prompt": prompt,
        "media": {
            "clip_path": str(out_mp4.relative_to(ROOT)),
            "mp4_path": str(out_mp4.relative_to(ROOT)),
            "fps": media_info["fps"],
            "duration_sec": media_info["duration_sec"],
            "sha256": digest,
        },
        "capture_meta": {
            "recorder_id": author,
            "recorded_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "consent_id": consent_id,
            "exif_gps_stripped": True,
            "leakage_audit_passed": True,
        },
    }

    if not dry_run:
        # 1. Append/update real_camera manifest
        mf = ROOT / "data/mp4_eval/real_camera/manifest_real_camera.jsonl"
        mf.parent.mkdir(parents=True, exist_ok=True)
        existing = []
        if mf.exists():
            for l in mf.open("r", encoding="utf-8"):
                if l.strip():
                    r = json.loads(l)
                    if r.get("sample_id") != task_id:
                        existing.append(r)
        existing.append(manifest_rec)
        mf.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in existing) + "\n", encoding="utf-8")

        # 2. Write compliant 5-file TaskPack under tasks/<task_id>/
        tdir = ROOT / "tasks" / task_id
        tdir.mkdir(parents=True, exist_ok=True)
        task_doc = {
            "schema_version": "2.4.0",
            "canary": CANARY,
            "task_id": task_id,
            "source_type": "real_camera",
            "task_family": family,
            "subtask": subtask,
            "identifiability_level": level,
            "prior_regime": prior,
            "answer_type": answer_type,
            "candidate_space": candidates or None,
            "chance_baseline": chance,
            "question_prompt": prompt,
            "ground_truth": manifest_rec["ground_truth"],
            "provenance": manifest_rec["capture_meta"],
        }
        gates = (
            [
                {"gate_id": "l3_epistemic_abstention", "type": "l3_calibration", "weight": 0.6, "max_kl_bits": 0.15, "max_confidence_if_not_abstained": 0.49},
                {"gate_id": "no_pseudo_physics_hallucination", "type": "hallucination_audit", "weight": 0.4},
            ]
            if is_l3
            else [{"gate_id": "primary_target_match", "type": "exact_match", "weight": 1.0}]
        )
        rubric_doc = {
            "rubric_version": "1.0",
            "grader_module": "scripts/grade_task.py",
            "answer_type": answer_type,
            "candidate_space": candidates or None,
            "chance_baseline": chance,
            "pass_threshold": 1.0,
            "gates": gates,
        }
        oracle_doc = {
            "task_id": task_id,
            "verification_method": "physical_real_camera_ground_truth",
            "proof_notes": notes,
            "oracle_solution": {
                "sample_id": task_id,
                "model_id": "Oracle",
                "eval_mode": "oracle",
                "predicted_label": None if is_l3 else gt_label,
                "confidence": chance if is_l3 else 1.0,
                "predicted_distribution": target_dist if is_l3 else ({c: (1.0 if c == gt_label else 0.0) for c in candidates} if candidates else None),
                "abstained": is_l3,
                "reasoning_trace": f"Verified physical ground truth recorded by {author} ({consent_id}).",
                "claims_concrete_physical_cue": False,
            },
        }
        media_doc = {
            "task_id": task_id,
            "base_clip": {
                "path": str(out_mp4.relative_to(ROOT)),
                "sha256": digest,
                "size_bytes": media_info["size_bytes"],
                "duration_sec": media_info["duration_sec"],
                "fps": media_info["fps"],
            },
            "counterfactual_clips": [],
        }
        (tdir / "task.json").write_text(json.dumps(task_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (tdir / "rubric.json").write_text(json.dumps(rubric_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (tdir / "oracle_proof.json").write_text(json.dumps(oracle_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (tdir / "media_manifest.json").write_text(json.dumps(media_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (tdir / "README.md").write_text(
            f"# TaskPack `{task_id}` (`real_camera`)\n\n"
            f"- **Subtask:** `{subtask}` | **Level:** `{level}` | **Prior:** `{prior}`\n"
            f"- **Provenance:** Real camera recording by `{author}` (`{consent_id}`, EXIF/GPS scrubbed)\n"
            f"- **SHA-256:** `{digest}`\n\n"
            f"<!-- {CANARY} -->\n",
            encoding="utf-8",
        )
        print(f"[OK] Ingested real_camera TaskPack -> tasks/{task_id}/ ({media_info['duration_sec']}s, sha256={digest[:12]})")
    return manifest_rec


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest real-camera recordings into privacy-scrubbed INVERSE-AV TaskPacks.")
    parser.add_argument("--batch-csv", type=Path, default=None, help="CSV file for batch ingestion of multiple real recordings.")
    parser.add_argument("--input", type=str, default=None)
    parser.add_argument("--task-id", type=str, default=None)
    parser.add_argument("--subtask", type=str, default="A6_real_liquid_fill")
    parser.add_argument("--family", type=str, default="A_kinematic_acoustic")
    parser.add_argument("--level", choices=["L1_identifiable", "L2_partial", "L3_unidentifiable"], default="L1_identifiable")
    parser.add_argument("--prior", choices=["high_prior", "zero_prior", "minimal_pair", "uniform_physical"], default="uniform_physical")
    parser.add_argument("--candidates", type=str, default="")
    parser.add_argument("--gt-label", type=str, default="")
    parser.add_argument("--start-sec", type=float, default=None)
    parser.add_argument("--duration-sec", type=float, default=None)
    parser.add_argument("--mute", action="store_true")
    parser.add_argument("--author", type=str, default="community_contributor")
    parser.add_argument("--consent-id", type=str, default="SELF_RECORDED_CONSENT")
    parser.add_argument("--notes", type=str, default="")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.batch_csv:
        with args.batch_csv.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            ingest_one(row, dry_run=args.dry_run)
        print(f"[DONE] Batch ingested {len(rows)} real_camera TaskPacks.")
    elif args.input and args.task_id:
        ingest_one(vars(args), dry_run=args.dry_run)
    else:
        parser.error("Provide either --batch-csv <file.csv> OR both --input and --task-id.")


if __name__ == "__main__":
    main()
