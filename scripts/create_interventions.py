#!/usr/bin/env python3
"""
Counterfactual Audio-Visual Intervention Pipeline for INVERSE-AV.

Supports TWO materialization backends:
  1. `ffmpeg` (default for real MP4 recordings): creates counterfactual MP4 clips
     (or writes a dry-run ffmpeg shell plan with `--dry-run`).
  2. `native-av` (pure Python stdlib, zero external deps — ideal for PNG-frame + WAV
     datasets): physically materializes real modified WAV files (silence, exact sample-level
     +300ms/+1000ms shifts, cross-sample audio grafts) and frame-index manifests
     (neutral gray audio_only, fps_2 / fps_5 temporal subsampling)!

Supported interventions:
  - video_only     : zeros/strips audio track
  - audio_only     : replaces video frames with neutral matte-gray frame(s)
  - desync_300ms   : shifts audio stream by +300 ms relative to video
  - desync_1000ms  : shifts audio stream by +1000 ms relative to video
  - audio_swap     : grafts audio from a same-subtask donor clip with a DIFFERENT GT label
  - fps_2          : temporal downsampling to 2 fps (audio preserved)
  - fps_5          : temporal downsampling to 5 fps (audio preserved)
"""

import argparse
import copy
import json
import random
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional

ALL_INTERVENTIONS = [
    "video_only",
    "audio_only",
    "desync_300ms",
    "desync_1000ms",
    "audio_swap",
    "fps_2",
    "fps_5",
]


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def pick_audio_swap_donor(
    target: Dict[str, Any],
    same_subtask_pool: List[Dict[str, Any]],
    rng: random.Random,
) -> Optional[Dict[str, Any]]:
    tid = target["sample_id"]
    t_label = target["ground_truth"].get("label")
    diff_label = [
        c
        for c in same_subtask_pool
        if c["sample_id"] != tid
        and c["ground_truth"].get("label") is not None
        and c["ground_truth"].get("label") != t_label
    ]
    if diff_label:
        return rng.choice(diff_label)
    others = [c for c in same_subtask_pool if c["sample_id"] != tid]
    return rng.choice(others) if others else None


def read_wav_bytes(path: Path):
    with wave.open(str(path), "r") as wf:
        params = wf.getparams()
        frames = wf.readframes(params.nframes)
    return params, frames


def write_wav_bytes(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as wf:
        wf.setparams(params)
        wf.writeframes(frames)


def materialize_native_wav(
    intervention: str,
    src_wav: Path,
    out_wav: Path,
    donor_wav: Optional[Path] = None,
) -> None:
    """Materialize real counterfactual WAV audio using pure Python wave stdlib."""
    params, raw = read_wav_bytes(src_wav)
    frame_bytes = params.nchannels * params.sampwidth

    if intervention == "video_only":
        write_wav_bytes(out_wav, params, b"\x00" * len(raw))
    elif intervention in ("desync_300ms", "desync_1000ms"):
        ms = 300 if intervention == "desync_300ms" else 1000
        shift_samples = int(params.framerate * ms / 1000.0)
        pad = b"\x00" * (shift_samples * frame_bytes)
        shifted = (pad + raw)[: len(raw)]
        write_wav_bytes(out_wav, params, shifted)
    elif intervention == "audio_swap":
        if donor_wav is None or not donor_wav.exists():
            raise FileNotFoundError(f"Missing donor WAV for audio_swap: {donor_wav}")
        d_params, d_raw = read_wav_bytes(donor_wav)
        if len(d_raw) >= len(raw):
            grafted = d_raw[: len(raw)]
        else:
            grafted = d_raw + b"\x00" * (len(raw) - len(d_raw))
        write_wav_bytes(out_wav, d_params, grafted)
    else:
        # audio_only, fps_2, fps_5 keep original audio unchanged
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_wav, out_wav)


def build_ffmpeg_cmd(
    intervention: str,
    src_clip: str,
    out_clip: str,
    donor_clip: Optional[str] = None,
) -> List[str]:
    base = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    if intervention == "video_only":
        return base + ["-i", src_clip, "-c:v", "copy", "-an", out_clip]
    if intervention == "audio_only":
        return base + [
            "-f", "lavfi", "-i", "color=c=0x808080:s=640x360:r=10",
            "-i", src_clip,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
            out_clip,
        ]
    if intervention in ("desync_300ms", "desync_1000ms"):
        offset_sec = "0.3" if intervention == "desync_300ms" else "1.0"
        return base + [
            "-i", src_clip, "-itsoffset", offset_sec, "-i", src_clip,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-shortest",
            out_clip,
        ]
    if intervention == "audio_swap":
        if not donor_clip:
            raise ValueError("audio_swap requires donor_clip")
        return base + [
            "-i", src_clip, "-i", donor_clip,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-shortest",
            out_clip,
        ]
    if intervention in ("fps_2", "fps_5"):
        fps = "2" if intervention == "fps_2" else "5"
        return base + [
            "-i", src_clip, "-vf", f"fps={fps}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "copy",
            out_clip,
        ]
    raise ValueError(f"Unknown intervention: {intervention}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate counterfactual AV interventions.")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out-manifest", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=Path("data/interventions"))
    parser.add_argument(
        "--backend",
        choices=["ffmpeg", "native-av"],
        default="ffmpeg",
        help="Use `native-av` to materialize real PNG+WAV interventions without ffmpeg.",
    )
    parser.add_argument(
        "--interventions",
        nargs="+",
        default=ALL_INTERVENTIONS,
        choices=ALL_INTERVENTIONS,
    )
    parser.add_argument("--max-per-subtask", type=int, default=30)
    parser.add_argument("--seed", type=int, default=20270122)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    base_records = [r for r in load_jsonl(args.manifest) if r.get("intervention") == "none"]

    if args.backend == "ffmpeg" and not args.dry_run and shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "ffmpeg is not installed on PATH. Use `--backend native-av` for PNG+WAV datasets, "
            "`--dry-run` for MP4 plans, or install ffmpeg (`brew install ffmpeg`)."
        )

    by_subtask: Dict[str, List[Dict[str, Any]]] = {}
    for r in base_records:
        by_subtask.setdefault(r["subtask"], []).append(r)

    new_records: List[Dict[str, Any]] = []
    shell_lines: List[str] = ["#!/usr/bin/env bash", "set -euo pipefail", ""]

    for subtask, pool in sorted(by_subtask.items()):
        selected = pool if args.max_per_subtask <= 0 else pool[: args.max_per_subtask]
        for rec in selected:
            src_clip = rec["media"].get("clip_path") or f"data/clips/{subtask}/{rec['sample_id']}.mp4"
            src_audio = rec["media"].get("audio_path")
            base_fps = float(rec["media"].get("fps") or 12)

            for interv in args.interventions:
                donor = None
                if interv == "audio_swap":
                    donor = pick_audio_swap_donor(rec, pool, rng)
                    if donor is None:
                        continue

                variant = copy.deepcopy(rec)
                vid = f"{rec['sample_id']}__{interv}"
                variant["sample_id"] = vid
                variant["base_sample_id"] = rec["sample_id"]
                variant["intervention"] = interv

                meta: Dict[str, Any] = {"source_clip": src_clip}
                if interv == "desync_300ms":
                    meta["offset_ms"] = 300
                elif interv == "desync_1000ms":
                    meta["offset_ms"] = 1000
                elif interv == "audio_swap" and donor is not None:
                    meta["donor_sample_id"] = donor["sample_id"]
                    meta["donor_label"] = donor["ground_truth"].get("label")
                    meta["donor_clip"] = donor["media"].get("clip_path")
                    meta["donor_audio"] = donor["media"].get("audio_path")

                if args.backend == "native-av":
                    # Physically materialize modified WAV audio + frame selection stride
                    out_wav = args.out_dir / "audio" / subtask / f"{vid}.wav"
                    if src_audio and not args.dry_run:
                        donor_wav = Path(donor["media"]["audio_path"]) if (donor and donor["media"].get("audio_path")) else None
                        materialize_native_wav(interv, Path(src_audio), out_wav, donor_wav)
                    variant["media"]["audio_path"] = str(out_wav)
                    if interv == "audio_only":
                        variant["media"]["clip_path"] = None
                        meta["video_dropped"] = True
                    elif interv == "fps_2":
                        stride = max(1, int(round(base_fps / 2.0)))
                        variant["media"]["fps"] = 2
                        meta["frame_stride"] = stride
                    elif interv == "fps_5":
                        stride = max(1, int(round(base_fps / 5.0)))
                        variant["media"]["fps"] = 5
                        meta["frame_stride"] = stride
                    else:
                        meta["frame_stride"] = 1
                else:
                    out_clip_path = args.out_dir / subtask / f"{vid}.mp4"
                    variant["media"]["clip_path"] = str(out_clip_path)
                    if interv == "fps_2":
                        variant["media"]["fps"] = 2
                    elif interv == "fps_5":
                        variant["media"]["fps"] = 5
                    donor_clip = donor["media"].get("clip_path") if donor else None
                    cmd = build_ffmpeg_cmd(interv, src_clip, str(out_clip_path), donor_clip)
                    shell_lines.append(f"mkdir -p {out_clip_path.parent}")
                    shell_lines.append(" ".join(f'"{c}"' if " " in c else c for c in cmd))
                    if not args.dry_run:
                        out_clip_path.parent.mkdir(parents=True, exist_ok=True)
                        subprocess.run(cmd, check=True)

                variant["intervention_meta"] = meta
                new_records.append(variant)

    args.out_manifest.parent.mkdir(parents=True, exist_ok=True)
    with args.out_manifest.open("w", encoding="utf-8") as f:
        for r in new_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    if args.backend == "ffmpeg":
        script_path = args.out_manifest.with_suffix(".sh")
        script_path.write_text("\n".join(shell_lines) + "\n", encoding="utf-8")

    mode_str = "DRY-RUN" if args.dry_run else "MATERIALIZED"
    print(f"[OK] ({args.backend} / {mode_str}) Generated {len(new_records)} counterfactual intervention records.")
    print(f"     Manifest : {args.out_manifest}")


if __name__ == "__main__":
    main()
