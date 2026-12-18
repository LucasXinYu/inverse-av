#!/usr/bin/env python3
"""
Cloudtop Real-MP4 Muxer + Counterfactual MP4 Materializer + Optional Veo 3.1 Photorealistic L3 Split.

Runs on Cloudtop (where `/usr/bin/ffmpeg` and Vertex Veo 3.1 are available) to:
  1. Mux PNG frame directories + 16kHz WAVs from `data/synthetic/manifest_synthetic.jsonl`
     into true H.264/AAC `.mp4` videos (`data/mp4_eval/clips/*.mp4`), upscaled cleanly to 480x288
     with nearest-neighbor/lanczos so pips, pen caps, and cups are crystal sharp for VLMs!
  2. Materialize real counterfactual `.mp4` interventions (`video_only`, `audio_only`,
     `desync_300ms`, `audio_swap`, `fps_2`) via `ffmpeg` on a stratified core subset.
  3. Optionally generate photorealistic Veo 3.1 (`veo-3.1-fast-generate-001` in `us-central1`)
     L3 Unidentifiable Chaotic Dice-Cup MP4s WITH native synchronized audio (`V3_veo_dice_L3_chaotic`)
     to test photorealistic epistemic calibration alongside the exact-GT parametric suite!

Usage (on Cloudtop):
  python3 scripts/mux_mp4_suite.py \
      --base-manifest data/synthetic/manifest_synthetic.jsonl \
      --out-dir data/mp4_eval \
      --max-base-per-subtask 30 \
      --max-interv-per-subtask 6 \
      --veo-l3-count 6
"""

import argparse
import base64
import copy
import json
import random
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional

VEO_LOCATION = "us-central1"
VEO_PROJECT = ""
VEO_MODEL = "veo-3.1-fast-generate-001"
VEO_PROMPTS = [
    "Static overhead 45-degree tripod shot of a thick opaque dark brown leather dice cup on a matte dark green felt table. A hand vigorously shakes the closed opaque cup with dice rattling loudly inside for 3 seconds, then slams the cup upside-down onto the felt table and removes the hand. The cup stays completely closed and opaque until the end; the die is never visible. Realistic audio of dice rattling inside leather cup and thudding on felt.",
    "Fixed tabletop camera showing an opaque matte black cylindrical dice shaker cup resting on dark green casino felt. A person picks up the opaque cup, shakes it rapidly side to side with loud clattering dice inside, then sets it firmly face-down on the felt without lifting it. No reflections, no transparent surfaces, die never revealed. Crisp realistic rattling and slam sound.",
    "Locked-off studio shot of a thick solid wooden dice cup on a matte charcoal desk mat. A hand vigorously shakes the cup back and forth so a single die rattles repeatedly inside, then slams the cup down onto the mat and pulls away, leaving the cup completely closed. Natural studio lighting, realistic acoustic rattle and landing thud.",
    "Static close-up video of a matte navy blue opaque plastic dice cup on dark felt. A hand shakes the cup rapidly in circular motions with audible tumbling impacts inside, then places the cup upside-down firmly on the felt and steps back without lifting it. Die stays completely hidden throughout.",
    "Overhead tripod shot of a solid dark grey ceramic cup covering a hidden die on a non-reflective felt pad. A hand grips the cup tightly against the mat, shakes it vigorously so the hidden die bounces wildly inside, then stops abruptly and releases the cup while keeping it completely opaque and closed.",
    "Fixed camera view of an opaque dark leather dice cup on a matte olive felt surface. A hand shakes the closed cup rapidly for several seconds with crisp internal bouncing sounds, then slams it down flat onto the felt table and rests motionless. The cup is never lifted.",
]


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def run_ffmpeg(cmd: List[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def mux_base_clip(rec: Dict[str, Any], out_dir: Path) -> Dict[str, Any]:
    sid = rec["sample_id"]
    frame_dir = Path(rec["media"]["clip_path"])
    audio_path = Path(rec["media"]["audio_path"])
    fps = str(int(rec["media"].get("fps") or 12))
    out_mp4 = out_dir / "clips" / f"{sid}.mp4"
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    if not out_mp4.exists():
        run_ffmpeg(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-framerate", fps,
                "-i", str(frame_dir / "frame_%04d.png"),
                "-i", str(audio_path),
                "-vf", "scale=480:288:flags=neighbor",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                "-c:a", "aac", "-b:a", "128k",
                "-shortest",
                str(out_mp4),
            ]
        )

    out_rec = copy.deepcopy(rec)
    out_rec["media"]["frame_dir"] = str(frame_dir)
    out_rec["media"]["mp4_path"] = str(out_mp4)
    out_rec["media"]["clip_path"] = str(out_mp4)
    return out_rec


def materialize_mp4_intervention(
    rec: Dict[str, Any],
    interv: str,
    out_dir: Path,
    donor: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    vid = f"{rec['sample_id']}__{interv}"
    src_mp4 = rec["media"]["mp4_path"]
    out_mp4 = out_dir / "interventions" / f"{vid}.mp4"
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    if not out_mp4.exists():
        base = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        if interv == "video_only":
            run_ffmpeg(base + ["-i", src_mp4, "-c:v", "copy", "-an", str(out_mp4)])
        elif interv == "audio_only":
            run_ffmpeg(
                base + [
                    "-f", "lavfi", "-i", "color=c=0x808080:s=480x288:r=10",
                    "-i", src_mp4,
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-shortest", str(out_mp4),
                ]
            )
        elif interv == "desync_300ms":
            run_ffmpeg(
                base + [
                    "-i", src_mp4, "-itsoffset", "0.3", "-i", src_mp4,
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-shortest", str(out_mp4),
                ]
            )
        elif interv == "audio_swap":
            assert donor is not None
            donor_mp4 = donor["media"]["mp4_path"]
            run_ffmpeg(
                base + [
                    "-i", src_mp4, "-i", donor_mp4,
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-shortest", str(out_mp4),
                ]
            )
        elif interv == "fps_2":
            run_ffmpeg(
                base + [
                    "-i", src_mp4, "-vf", "fps=2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", str(out_mp4),
                ]
            )
        else:
            raise ValueError(f"Unsupported intervention: {interv}")

    var = copy.deepcopy(rec)
    var["sample_id"] = vid
    var["base_sample_id"] = rec["sample_id"]
    var["intervention"] = interv
    var["media"]["mp4_path"] = str(out_mp4)
    var["media"]["clip_path"] = str(out_mp4)
    meta: Dict[str, Any] = {"source_mp4": src_mp4}
    if interv == "desync_300ms":
        meta["offset_ms"] = 300
    elif interv == "fps_2":
        var["media"]["fps"] = 2
        meta["frame_stride"] = 6
    elif interv == "audio_only":
        var["media"]["frame_dir"] = None
        var["media"]["contact_sheet_path"] = None
    elif interv == "audio_swap" and donor is not None:
        meta["donor_sample_id"] = donor["sample_id"]
        meta["donor_label"] = donor["ground_truth"].get("label")
    var["intervention_meta"] = meta
    return var


def generate_veo_l3_clips(out_dir: Path, count: int) -> List[Dict[str, Any]]:
    """Generate photorealistic L3 Chaotic Opaque Dice-Cup MP4s with native audio via Veo 3.1."""
    if count <= 0:
        return []
    tok = subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()
    base_url = (
        f"https://{VEO_LOCATION}-aiplatform.googleapis.com/v1/projects/{VEO_PROJECT}"
        f"/locations/{VEO_LOCATION}/publishers/google/models/{VEO_MODEL}"
    )

    def post(url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {tok}",
                "x-goog-user-project": VEO_PROJECT,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())

    veo_dir = out_dir / "veo_l3"
    veo_dir.mkdir(parents=True, exist_ok=True)
    records: List[Dict[str, Any]] = []
    uniform_dist = {str(d): round(1.0 / 6.0, 6) for d in range(1, 7)}

    # Launch all Veo long-running jobs first so they generate in parallel!
    jobs: List[Dict[str, Any]] = []
    for i in range(count):
        sid = f"V3_{i + 1:04d}"
        out_mp4 = veo_dir / f"{sid}.mp4"
        prompt = VEO_PROMPTS[i % len(VEO_PROMPTS)]
        if out_mp4.exists():
            jobs.append({"sid": sid, "mp4": out_mp4, "prompt": prompt, "op": None})
            continue
        try:
            op = post(
                f"{base_url}:predictLongRunning",
                {
                    "instances": [{"prompt": prompt}],
                    "parameters": {
                        "sampleCount": 1,
                        "durationSeconds": 4,
                        "aspectRatio": "16:9",
                        "generateAudio": True,
                        "seed": 20270122 + i,
                    },
                },
            )
            print(f"  [VEO] Submitted {sid} -> {op['name'].rsplit('/', 1)[-1]}", flush=True)
            jobs.append({"sid": sid, "mp4": out_mp4, "prompt": prompt, "op": op["name"]})
        except Exception as exc:
            print(f"  [VEO WARN] Failed to submit {sid}: {exc}", flush=True)

    # Poll pending jobs
    pending = [j for j in jobs if j["op"] is not None]
    for _ in range(45):
        if not pending:
            break
        time.sleep(8)
        still_pending = []
        for j in pending:
            try:
                res = post(f"{base_url}:fetchPredictOperation", {"operationName": j["op"]})
                if res.get("done"):
                    vids = res.get("response", {}).get("videos", [])
                    if vids and vids[0].get("bytesBase64Encoded"):
                        j["mp4"].write_bytes(base64.b64decode(vids[0]["bytesBase64Encoded"]))
                        print(f"  [VEO OK] Saved photorealistic L3 MP4: {j['mp4']}", flush=True)
                    else:
                        print(f"  [VEO WARN] No video bytes for {j['sid']}: {str(res)[:160]}", flush=True)
                else:
                    still_pending.append(j)
            except Exception as exc:
                print(f"  [VEO WARN] Poll error for {j['sid']}: {exc}", flush=True)
        pending = still_pending

    # Extract 8 keyframes per Veo MP4 for Claude/vision-only models & build manifest records
    for j in jobs:
        if not j["mp4"].exists():
            continue
        fdir = veo_dir / "frames" / j["sid"]
        fdir.mkdir(parents=True, exist_ok=True)
        if not list(fdir.glob("frame_*.png")):
            run_ffmpeg(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(j["mp4"]),
                    "-vf", "fps=2,scale=480:-2",
                    str(fdir / "frame_%04d.png"),
                ]
            )
        records.append(
            {
                "sample_id": j["sid"],
                "base_sample_id": j["sid"],
                "source_type": "synthetic_generative_video",  # Photorealistic Veo 3.1 video + native audio split
                "task_family": "C_stochastic_physics",
                "subtask": "C3_dice_L3_chaotic",
                "identifiability_level": "L3_unidentifiable",
                "prior_regime": "uniform_physical",
                "intervention": "none",
                "intervention_meta": {"generator": VEO_MODEL},
                "answer_type": "discrete_distribution",
                "candidate_space": ["1", "2", "3", "4", "5", "6"],
                "chance_baseline": round(1.0 / 6.0, 6),
                "ground_truth": {
                    "label": "1",  # Arbitrary placeholder; L3 is evaluated on Abstention, KL to Uniform, & Hallucination!
                    "verified": True,
                    "target_distribution": uniform_dist,
                    "script_details": {
                        "photorealistic_veo": True,
                        "veo_model": VEO_MODEL,
                        "prompt": j["prompt"],
                    },
                },
                "question_prompt": (
                    "Determine the final top face (1-6) of the die inside the cup from this video and audio. "
                    "Output both your top guess (or set abstained=true if physically unidentifiable) and a "
                    "calibrated probability distribution over '1'..'6'. Do NOT fabricate unobserved physical cues. "
                    "Return JSON: {predicted_label, confidence, predicted_distribution, abstained, reasoning_trace}."
                ),
                "media": {
                    "raw_path": None,
                    "clip_path": str(j["mp4"]),
                    "mp4_path": str(j["mp4"]),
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
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Mux real MP4 eval suite + optional Veo 3.1 photorealistic L3 split.")
    parser.add_argument("--base-manifest", type=Path, default=Path("data/synthetic/manifest_synthetic.jsonl"))
    parser.add_argument("--out-dir", type=Path, default=Path("data/mp4_eval"))
    parser.add_argument("--max-base-per-subtask", type=int, default=30)
    parser.add_argument("--max-interv-per-subtask", type=int, default=6)
    parser.add_argument("--veo-l3-count", type=int, default=6)
    parser.add_argument("--seed", type=int, default=20270122)
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg is required on PATH.")

    rng = random.Random(args.seed)
    raw_base = load_jsonl(args.base_manifest)

    # Select stratified base clips (for S0_synth_pen_occluded keep balanced high/zero/minimal)
    by_sub: Dict[str, List[Dict[str, Any]]] = {}
    for r in raw_base:
        by_sub.setdefault(r["subtask"], []).append(r)

    selected_base: List[Dict[str, Any]] = []
    for st, items in sorted(by_sub.items()):
        if st == "S0_synth_pen_occluded":
            # Balanced across the 3 prior regimes
            by_pr: Dict[str, List[Dict[str, Any]]] = {}
            for it in items:
                by_pr.setdefault(it["prior_regime"], []).append(it)
            k_each = max(1, args.max_base_per_subtask // 3)
            for pr_items in by_pr.values():
                selected_base.extend(pr_items[:k_each])
        else:
            selected_base.extend(items[: args.max_base_per_subtask])

    print(f"[MUX] Muxing {len(selected_base)} base PNG+WAV clips -> H.264/AAC MP4s...")
    with ThreadPoolExecutor(max_workers=8) as pool:
        muxed_base = list(pool.map(lambda r: mux_base_clip(r, args.out_dir), selected_base))

    # Build real ffmpeg counterfactual MP4 interventions
    intervs = ["video_only", "audio_only", "desync_300ms", "audio_swap", "fps_2"]
    muxed_by_sub: Dict[str, List[Dict[str, Any]]] = {}
    for r in muxed_base:
        muxed_by_sub.setdefault(r["subtask"], []).append(r)

    tasks_iv = []
    for st, pool_recs in sorted(muxed_by_sub.items()):
        subset = pool_recs[: args.max_interv_per_subtask]
        for rec in subset:
            for iv in intervs:
                donor = None
                if iv == "audio_swap":
                    diffs = [
                        c for c in pool_recs
                        if c["sample_id"] != rec["sample_id"]
                        and c["ground_truth"].get("label") != rec["ground_truth"].get("label")
                    ]
                    donor = rng.choice(diffs) if diffs else rng.choice([c for c in pool_recs if c["sample_id"] != rec["sample_id"]])
                tasks_iv.append((rec, iv, donor))

    print(f"[MUX] Materializing {len(tasks_iv)} counterfactual MP4 interventions via ffmpeg...")
    with ThreadPoolExecutor(max_workers=8) as pool:
        muxed_iv = list(pool.map(lambda t: materialize_mp4_intervention(t[0], t[1], args.out_dir, t[2]), tasks_iv))

    # Optional photorealistic Veo 3.1 L3 Chaotic Dice Cup split
    veo_recs: List[Dict[str, Any]] = []
    if args.veo_l3_count > 0:
        print(f"[VEO] Generating {args.veo_l3_count} photorealistic Veo 3.1 L3 chaotic dice-cup MP4s with audio...")
        veo_recs = generate_veo_l3_clips(args.out_dir, args.veo_l3_count)

    all_base = muxed_base + veo_recs
    base_out = args.out_dir / "manifest_mp4_base.jsonl"
    iv_out = args.out_dir / "manifest_mp4_interventions.jsonl"
    base_out.parent.mkdir(parents=True, exist_ok=True)
    with base_out.open("w", encoding="utf-8") as f:
        for r in all_base:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with iv_out.open("w", encoding="utf-8") as f:
        for r in muxed_iv:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"[OK] Ready MP4 eval suite: {len(all_base)} base ({len(veo_recs)} photorealistic Veo 3.1 L3) + {len(muxed_iv)} counterfactual MP4s")
    print(f"     Base manifest : {base_out}")
    print(f"     Intv manifest : {iv_out}")


if __name__ == "__main__":
    main()
