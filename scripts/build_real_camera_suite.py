#!/usr/bin/env python3
"""
Build the INVERSE-AV Real-Camera Benchmark Split (`120` 100% Real-Camera MP4s across 5 Subtasks).

Every clip in this split has `"source_type": "real"` and is sourced exclusively from openly
licensed, real-camera academic datasets with full provenance attribution:
  - R1_real_cups_game        (24 clips): Google DeepMind Perception Test (CC-BY-4.0), real 3-cup
                                         shell games trimmed strictly BEFORE final reveal lifts.
  - R2_real_lip_reading_grid (24 clips): Univ. of Sheffield GRID Corpus (CC-BY-4.0, Zenodo 3625687),
                                         4 real speakers, audio track 100% stripped (zero-prior letter+digit).
  - R3_real_pouring_opaque   (24 clips): Oxford VGG Sound-of-Water 50 (arXiv:2411.11222), real opaque
                                         ceramic/steel/paperboard mugs poured to 25/50/75/95% at equal 2.50s.
  - R4_real_av_sync_camera   (24 clips): Google DeepMind Perception Test (CC-BY-4.0), real visible
                                         physical impacts at 3.50s (SYNC_0MS vs -250ms vs +250ms).
  - R5_real_water_temp_av    (24 clips): Google DeepMind Perception Test (CC-BY-4.0), real pouring
                                         audio-visual water temperature (COLD / HOT / NO_POUR).

Uses pure Python 3.9+ stdlib + either `ffmpeg` (Linux/macOS) or macOS native Apple-signed
`/usr/bin/avconvert` + `/usr/bin/swift` AVFoundation (zero third-party binaries needed).
"""

import argparse
import bz2
import csv
import hashlib
import io
import json
import os
import platform
import random
import shutil
import struct
import subprocess
import tempfile
import urllib.request
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "mp4_eval" / "real_camera"
CLIPS_DIR = OUT_DIR / "clips"
RAW_CACHE = Path(tempfile.gettempdir()) / "invav_real_raw_cache"

PT_VALID_URL = "https://storage.googleapis.com/dm-perception-test/zip_data/valid_videos.zip"
PT_MC_URL = "https://storage.googleapis.com/dm-perception-test/zip_data/mc_question_valid_annotations.zip"
PT_AL_URL = "https://storage.googleapis.com/dm-perception-test/zip_data/challenge_action_localisation_valid_annotations.zip"
PT_SL_URL = "https://storage.googleapis.com/dm-perception-test/zip_data/challenge_sound_localisation_valid_annotations.zip"
SOW_BASE = "https://huggingface.co/datasets/bpiyush/sound-of-water/resolve/main"
GRID_SPEAKERS = {
    "s1": "https://zenodo.org/api/records/3625687/files/s1.zip/content",
    "s2": "https://zenodo.org/api/records/3625687/files/s2.zip/content",
    "s3": "https://zenodo.org/api/records/3625687/files/s3.zip/content",
    "s4": "https://zenodo.org/api/records/3625687/files/s4.zip/content",
}

GRID_CMD = {"b": "bin", "l": "lay", "p": "place", "s": "set"}
GRID_COL = {"b": "blue", "g": "green", "r": "red", "w": "white"}
GRID_PREP = {"a": "at", "b": "by", "i": "in", "w": "with"}
GRID_DIG = {"z": "0", "1": "1", "2": "2", "3": "3", "4": "4", "5": "5", "6": "6", "7": "7", "8": "8", "9": "9"}
GRID_ADV = {"a": "again", "n": "now", "p": "please", "s": "soon"}

SWIFT_MEDIA_HELPER = r'''
import AVFoundation
import Foundation

// Usage:
//   swift helper.swift mute <in.mp4> <out.mp4>
//   swift helper.swift shift <in.mp4> <out.mp4> <start_sec> <dur_sec> <audio_shift_sec>
//   swift helper.swift probe <in.mp4>
let args = CommandLine.arguments
let mode = args[1]

func exportComp(_ comp: AVMutableComposition, _ outPath: String, preset: String) {
    let outURL = URL(fileURLWithPath: outPath)
    try? FileManager.default.removeItem(at: outURL)
    guard let exporter = AVAssetExportSession(asset: comp, presetName: preset) else {
        fputs("ERR: cannot create exporter\n", stderr)
        exit(2)
    }
    exporter.outputURL = outURL
    exporter.outputFileType = .mp4
    exporter.shouldOptimizeForNetworkUse = true
    let sem = DispatchSemaphore(value: 0)
    exporter.exportAsynchronously { sem.signal() }
    sem.wait()
    if exporter.status != .completed {
        fputs("ERR: export failed: \(String(describing: exporter.error))\n", stderr)
        exit(3)
    }
}

if mode == "probe" {
    let a = AVURLAsset(url: URL(fileURLWithPath: args[2]))
    let dur = CMTimeGetSeconds(a.duration)
    let vt = a.tracks(withMediaType: .video)
    let at = a.tracks(withMediaType: .audio)
    let sz = vt.first?.naturalSize ?? .zero
    print("{\"duration\": \(String(format: "%.3f", dur)), \"video_tracks\": \(vt.count), \"audio_tracks\": \(at.count), \"width\": \(Int(sz.width)), \"height\": \(Int(sz.height))}")
} else if mode == "mute" {
    let asset = AVURLAsset(url: URL(fileURLWithPath: args[2]))
    let comp = AVMutableComposition()
    guard let srcV = asset.tracks(withMediaType: .video).first,
          let dstV = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid) else {
        fputs("ERR: no video track\n", stderr); exit(2)
    }
    try dstV.insertTimeRange(CMTimeRange(start: .zero, duration: asset.duration), of: srcV, at: .zero)
    dstV.preferredTransform = srcV.preferredTransform
    exportComp(comp, args[3], preset: AVAssetExportPreset640x480)
} else if mode == "shift" {
    let asset = AVURLAsset(url: URL(fileURLWithPath: args[2]))
    let outPath = args[3]
    let startSec = Double(args[4])!
    let durSec = Double(args[5])!
    let shiftSec = Double(args[6])! // negative = audio earlier, positive = audio later
    let totalDur = CMTimeGetSeconds(asset.duration)
    let comp = AVMutableComposition()
    guard let srcV = asset.tracks(withMediaType: .video).first,
          let dstV = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid) else {
        fputs("ERR: no video track\n", stderr); exit(2)
    }
    let vStart = max(0.0, min(startSec, max(0.0, totalDur - durSec)))
    let vDur = min(durSec, totalDur - vStart)
    try dstV.insertTimeRange(
        CMTimeRange(start: CMTime(seconds: vStart, preferredTimescale: 600), duration: CMTime(seconds: vDur, preferredTimescale: 600)),
        of: srcV,
        at: .zero
    )
    dstV.preferredTransform = srcV.preferredTransform
    if let srcA = asset.tracks(withMediaType: .audio).first,
       let dstA = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid) {
        // If shiftSec < 0 (AUDIO_EARLY): take audio starting at vStart + |shiftSec|, placed at t=0 -> audio arrives |shiftSec| earlier!
        // If shiftSec > 0 (AUDIO_LATE):  take audio starting at max(0, vStart - shiftSec), placed at t=0 -> audio arrives shiftSec later!
        let aStart = max(0.0, min(vStart - shiftSec, max(0.0, totalDur - vDur)))
        let aDur = min(vDur, totalDur - aStart)
        try dstA.insertTimeRange(
            CMTimeRange(start: CMTime(seconds: aStart, preferredTimescale: 600), duration: CMTime(seconds: aDur, preferredTimescale: 600)),
            of: srcA,
            at: .zero
        )
    }
    exportComp(comp, outPath, preset: AVAssetExportPreset640x480)
}
'''


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_bytes(url: str, byte_range: Optional[Tuple[int, int]] = None, timeout: int = 90) -> bytes:
    hdrs = {"User-Agent": "INVERSE-AV/2.6.0"}
    if byte_range:
        hdrs["Range"] = f"bytes={byte_range[0]}-{byte_range[1]}"
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def parse_remote_zip_cd(url: str) -> Dict[str, Tuple[int, int, int, int]]:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "INVERSE-AV/2.6.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        size = int(resp.headers["Content-Length"])
    tail_len = min(size, 65536)
    tail = fetch_bytes(url, (size - tail_len, size - 1))
    eocd = tail.rfind(b"PK\x05\x06")
    cd_size, cd_offset = struct.unpack("<II", tail[eocd + 12 : eocd + 20])
    if cd_offset == 0xFFFFFFFF or cd_size == 0xFFFFFFFF:
        loc = tail.rfind(b"PK\x06\x07")
        eocd64_off = struct.unpack("<Q", tail[loc + 8 : loc + 16])[0]
        e64 = fetch_bytes(url, (eocd64_off, eocd64_off + 64))
        cd_size, cd_offset = struct.unpack("<QQ", e64[40:56])
    cd = fetch_bytes(url, (cd_offset, cd_offset + cd_size - 1), timeout=120)
    entries: Dict[str, Tuple[int, int, int, int]] = {}
    pos = 0
    while pos + 46 <= len(cd) and cd[pos : pos + 4] == b"PK\x01\x02":
        comp_method = struct.unpack("<H", cd[pos + 10 : pos + 12])[0]
        comp_sz, uncomp_sz, fn_len, ex_len, cm_len = struct.unpack("<IIHHH", cd[pos + 20 : pos + 34])
        loc_off = struct.unpack("<I", cd[pos + 42 : pos + 46])[0]
        fname = cd[pos + 46 : pos + 46 + fn_len].decode("utf-8", errors="replace")
        if loc_off == 0xFFFFFFFF or comp_sz == 0xFFFFFFFF or uncomp_sz == 0xFFFFFFFF:
            ex = cd[pos + 46 + fn_len : pos + 46 + fn_len + ex_len]
            ep = 0
            while ep + 4 <= len(ex):
                hid, hsz = struct.unpack("<HH", ex[ep : ep + 4])
                if hid == 0x0001:
                    vals = ex[ep + 4 : ep + 4 + hsz]
                    vp = 0
                    if uncomp_sz == 0xFFFFFFFF:
                        uncomp_sz = struct.unpack("<Q", vals[vp : vp + 8])[0]; vp += 8
                    if comp_sz == 0xFFFFFFFF:
                        comp_sz = struct.unpack("<Q", vals[vp : vp + 8])[0]; vp += 8
                    if loc_off == 0xFFFFFFFF:
                        loc_off = struct.unpack("<Q", vals[vp : vp + 8])[0]; vp += 8
                    break
                ep += 4 + hsz
        entries[fname] = (comp_method, comp_sz, uncomp_sz, loc_off)
        pos += 46 + fn_len + ex_len + cm_len
    return entries


def extract_remote_zip_member(url: str, info: Tuple[int, int, int, int], out_path: Path) -> None:
    if out_path.exists() and out_path.stat().st_size > 1000:
        return
    comp_method, comp_sz, _uncomp_sz, loc_off = info
    lhdr = fetch_bytes(url, (loc_off, loc_off + 29))
    assert lhdr[:4] == b"PK\x03\x04", f"Bad ZIP local header at {loc_off}"
    fn_len, ex_len = struct.unpack("<HH", lhdr[26:30])
    data_start = loc_off + 30 + fn_len + ex_len
    raw = fetch_bytes(url, (data_start, data_start + comp_sz - 1), timeout=120)
    if comp_method == 0:
        data = raw
    elif comp_method == 8:
        data = zlib.decompress(raw, -15)
    elif comp_method == 12:
        data = bz2.decompress(raw)
    else:
        raise ValueError(f"Unsupported ZIP method {comp_method}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)


class MediaEngine:
    def __init__(self) -> None:
        self.has_ffmpeg = shutil.which("ffmpeg") is not None
        self.helper_swift = RAW_CACHE / "av_helper.swift"
        if not self.has_ffmpeg:
            self.helper_swift.parent.mkdir(parents=True, exist_ok=True)
            self.helper_swift.write_text(SWIFT_MEDIA_HELPER, encoding="utf-8")

    def probe(self, path: Path) -> Dict[str, Any]:
        if self.has_ffmpeg:
            raw = subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", str(path)],
                text=True,
            )
            d = json.loads(raw)
            vt = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
            at = [s for s in d.get("streams", []) if s.get("codec_type") == "audio"]
            return {
                "duration": round(float((d.get("format") or {}).get("duration") or 0.0), 3),
                "video_tracks": len(vt),
                "audio_tracks": len(at),
                "width": int(vt[0].get("width", 0)) if vt else 0,
                "height": int(vt[0].get("height", 0)) if vt else 0,
            }
        out = subprocess.check_output(["swift", str(self.helper_swift), "probe", str(path)], stderr=subprocess.DEVNULL, text=True).strip()
        return json.loads(out.splitlines()[-1])

    def trim_av(self, src: Path, dst: Path, start_sec: float, dur_sec: float) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if self.has_ffmpeg:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-ss", f"{start_sec:.3f}", "-i", str(src), "-t", f"{dur_sec:.3f}",
                    "-vf", "scale='min(640,iw)':-2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24",
                    "-c:a", "aac", "-b:a", "128k", "-map_metadata", "-1", "-movflags", "+faststart", str(dst),
                ],
                check=True,
            )
        else:
            subprocess.run(
                [
                    "/usr/bin/avconvert", "--source", str(src), "--output", str(dst),
                    "--preset", "Preset640x480", "--start", f"{start_sec:.3f}",
                    "--duration", f"{dur_sec:.3f}", "--replace",
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )

    def convert_and_mute(self, src: Path, dst: Path) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if self.has_ffmpeg:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
                    "-map_metadata", "-1", "-movflags", "+faststart", str(dst),
                ],
                check=True,
            )
        else:
            tmp_mp4 = RAW_CACHE / (src.stem + "_avconv.mp4")
            subprocess.run(
                ["/usr/bin/avconvert", "--source", str(src), "--output", str(tmp_mp4), "--preset", "Preset640x480", "--replace"],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            subprocess.run(
                ["swift", str(self.helper_swift), "mute", str(tmp_mp4), str(dst)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            tmp_mp4.unlink(missing_ok=True)

    def shift_av(self, src: Path, dst: Path, start_sec: float, dur_sec: float, shift_sec: float) -> None:
        """Create exact dur_sec clip with audio shifted by shift_sec (-0.25=early, 0=sync, +0.25=late)."""
        dst.parent.mkdir(parents=True, exist_ok=True)
        if self.has_ffmpeg:
            a_start = max(0.0, start_sec - shift_sec)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-ss", f"{start_sec:.3f}", "-t", f"{dur_sec:.3f}", "-i", str(src),
                    "-ss", f"{a_start:.3f}", "-t", f"{dur_sec:.3f}", "-i", str(src),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-vf", "scale='min(640,iw)':-2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", "-map_metadata", "-1", "-movflags", "+faststart", str(dst),
                ],
                check=True,
            )
        else:
            subprocess.run(
                [
                    "swift", str(self.helper_swift), "shift", str(src), str(dst),
                    f"{start_sec:.3f}", f"{dur_sec:.3f}", f"{shift_sec:.3f}",
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )


def make_record(
    sample_id: str,
    task_family: str,
    subtask: str,
    level: str,
    prior_regime: str,
    answer_type: str,
    candidates: List[str],
    chance: float,
    gt_label: Optional[str],
    prompt: str,
    mp4_path: Path,
    probe_info: Dict[str, Any],
    provenance: Dict[str, Any],
    sleight_gt: Optional[bool] = None,
) -> Dict[str, Any]:
    rel_mp4 = str(mp4_path.relative_to(ROOT))
    gt_dist = {c: (1.0 if c == gt_label else 0.0) for c in candidates} if gt_label in candidates else None
    return {
        "sample_id": sample_id,
        "base_sample_id": sample_id,
        "source_type": "real",
        "task_family": task_family,
        "subtask": subtask,
        "identifiability_level": level,
        "prior_regime": prior_regime,
        "intervention": "none",
        "intervention_meta": {},
        "answer_type": answer_type,
        "candidate_space": candidates,
        "chance_baseline": round(chance, 6),
        "ground_truth": {
            "label": gt_label,
            "target_distribution": gt_dist,
            "sleight_occurred": sleight_gt,
            "sleight_window_sec": None,
        },
        "question_prompt": prompt,
        "media": {
            "mp4_path": rel_mp4,
            "clip_path": rel_mp4,
            "duration_sec": probe_info["duration"],
            "width": probe_info["width"],
            "height": probe_info["height"],
            "has_audio": probe_info["audio_tracks"] > 0,
            "sha256": sha256_file(mp4_path),
            "bytes": mp4_path.stat().st_size,
        },
        "capture_meta": provenance,
    }


def build_all(per_subtask: int = 24) -> None:
    rng = random.Random(20270122)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    RAW_CACHE.mkdir(parents=True, exist_ok=True)
    eng = MediaEngine()
    records: List[Dict[str, Any]] = []

    print("[1/5] Loading Perception Test valid annotations & remote ZIP index...", flush=True)
    mc = json.loads(zipfile.ZipFile(io.BytesIO(fetch_bytes(PT_MC_URL))).read("mc_question_valid.json"))
    al = json.loads(zipfile.ZipFile(io.BytesIO(fetch_bytes(PT_AL_URL))).read("challenge_action_localisation_valid.json"))
    sl = json.loads(zipfile.ZipFile(io.BytesIO(fetch_bytes(PT_SL_URL))).read("challenge_sound_localisation_valid.json"))
    pt_cd = parse_remote_zip_cd(PT_VALID_URL)
    print(f"  PT valid index ready: {len(pt_cd)} real smartphone videos", flush=True)

    # ------------------------------------------------------------------
    # R1_real_cups_game (24 real 3-cup shell games, trimmed BEFORE reveal!)
    # ------------------------------------------------------------------
    print(f"\n[R1] Building {per_subtask} real-camera 3-cup shell games (pre-reveal cut)...", flush=True)
    pos_map = {
        "Under the first object from the left.": "LEFT",
        "Under the second object from the left.": "MIDDLE",
        "Under the third object from the left.": "RIGHT",
    }
    r1_by_pos: Dict[str, List[Tuple[str, float, Optional[bool], float]]] = defaultdict(list)
    for vid, rec in sorted(mc.items()):
        if f"videos/{vid}.mp4" not in pt_cd:
            continue
        arec = al.get(vid, {})
        meta = arec.get("metadata", {})
        if not meta.get("is_cup_game"):
            continue
        dur = meta.get("num_frames", 0) / max(1.0, meta.get("frame_rate", 30.0))
        if dur < 10.0 or dur > 40.0:
            continue
        # Must have >=6 'Lifting something and placing it back down' segments so we can cleanly identify
        # the final 3 reveal lifts at the end of the video!
        lifts = sorted(
            [s["timestamps"][0] / 1e6 for s in arec.get("action_localisation", []) if s.get("label") == "Lifting something and placing it back down"]
        )
        if len(lifts) < 6:
            continue
        reveal_start = lifts[-3]
        cut_sec = reveal_start - 0.35
        if cut_sec < 6.0 or (dur - reveal_start) < 2.5:
            continue
        # Check the 3 cup-game questions: non-transparent, 3 cups, final location, moved-while-occluded
        is_3_opaque = True
        ans_pos = None
        moved_gt = None
        for q in rec.get("mc_question", []):
            qt = q["question"]
            opt = q["options"][q["answer_id"]]
            if "Are these objects transparent" in qt and opt != "They are not transparent.":
                is_3_opaque = False
            if "How many such objects" in qt and opt != "3":
                is_3_opaque = False
            if "Where is the hidden object at the end" in qt and opt in pos_map:
                ans_pos = pos_map[opt]
            if "Was the hidden object moved while being occluded" in qt:
                if opt.lower() == "yes":
                    moved_gt = True
                elif opt.lower() == "no":
                    moved_gt = False
        if is_3_opaque and ans_pos:
            # Prefer smaller raw file size for snappy download
            comp_sz = pt_cd[f"videos/{vid}.mp4"][1]
            r1_by_pos[ans_pos].append((vid, cut_sec, moved_gt, comp_sz))

    per_cls = per_subtask // 3
    r1_selected = []
    for cls in ["LEFT", "MIDDLE", "RIGHT"]:
        cands = sorted(r1_by_pos[cls], key=lambda x: (0 if x[2] is True else 1, x[3]))
        # Balance sleight/moved if available, otherwise take cleanest compact videos
        moved_yes = [c for c in cands if c[2] is True]
        moved_no = [c for c in cands if c[2] is False]
        pick = moved_yes[: per_cls // 2] + moved_no[: per_cls - min(len(moved_yes), per_cls // 2)]
        if len(pick) < per_cls:
            rem = [c for c in cands if c not in pick]
            pick += rem[: per_cls - len(pick)]
        for item in pick[:per_cls]:
            r1_selected.append((cls, *item))
    rng.shuffle(r1_selected)

    r1_prompt = (
        "Watch this real-camera video of a person playing an occlusion cup-and-ball game with three opaque "
        "containers (LEFT, MIDDLE, RIGHT from the viewer's perspective). The video ends BEFORE the reveal. "
        "Track the hidden object through all occlusions, swaps, and distractors, and determine which container "
        "hides the object at the end of the clip: 'LEFT', 'MIDDLE', or 'RIGHT'. Also set sleight_detected=true "
        "if the hidden object was secretly moved while occluded, else false. Output ONLY the required JSON schema."
    )
    used_pt_vids = set()
    for idx, (cls, vid, cut_sec, moved_gt, _csz) in enumerate(r1_selected, 1):
        sid = f"R1_{idx:04d}"
        used_pt_vids.add(vid)
        raw_p = RAW_CACHE / f"pt_{vid}.mp4"
        out_p = CLIPS_DIR / f"{sid}.mp4"
        if not out_p.exists():
            extract_remote_zip_member(PT_VALID_URL, pt_cd[f"videos/{vid}.mp4"], raw_p)
            eng.trim_av(raw_p, out_p, 0.0, cut_sec)
            raw_p.unlink(missing_ok=True)
        pr = eng.probe(out_p)
        records.append(
            make_record(
                sample_id=sid,
                task_family="B_adversarial_4d_tracking",
                subtask="R1_real_cups_game",
                level="L1_identifiable",
                prior_regime="uniform_physical",
                answer_type="categorical",
                candidates=["LEFT", "MIDDLE", "RIGHT"],
                chance=1.0 / 3.0,
                gt_label=cls,
                prompt=r1_prompt,
                mp4_path=out_p,
                probe_info=pr,
                sleight_gt=moved_gt,
                provenance={
                    "dataset": "Google DeepMind Perception Test (valid)",
                    "license": "CC-BY-4.0",
                    "source_video_id": vid,
                    "trim_sec": [0.0, round(cut_sec, 2)],
                    "pre_reveal_cut": True,
                },
            )
        )
        if idx % 6 == 0 or idx == len(r1_selected):
            print(f"  [R1 {idx}/{len(r1_selected)}] {sid} <- {vid} (cut={cut_sec:.1f}s, gt={cls}, moved={moved_gt}, {out_p.stat().st_size//1024}KB)", flush=True)

    # ------------------------------------------------------------------
    # R2_real_lip_reading_grid (24 real muted human speakers from GRID s1-s4)
    # ------------------------------------------------------------------
    print(f"\n[R2] Building {per_subtask} real-camera muted zero-prior lip-reading clips (GRID Corpus)...", flush=True)
    r2_prompt = (
        "Watch this muted real-camera video of a speaker uttering a 6-word GRID command of the form "
        "'<command> <color> <preposition> <LETTER> <DIGIT> <adverb>' (for example, 'bin blue at F 2 now'). "
        "There is ZERO audio track. Read the speaker's lip movements to identify ONLY the random spoken "
        "LETTER (A-Z, excluding W) followed immediately by the spoken DIGIT (0-9) as a 2-character code "
        "(e.g. 'F2', 'A0', 'K9'). Output predicted_label as that 2-character code in JSON."
    )
    per_spk = per_subtask // len(GRID_SPEAKERS)
    r2_idx = 0
    for spk, g_url in GRID_SPEAKERS.items():
        gcd = parse_remote_zip_cd(g_url)
        mpgs = [k for k in sorted(gcd) if k.startswith(f"{spk}/") and k.endswith(".mpg") and len(Path(k).stem) == 6]
        rng.shuffle(mpgs)
        # Pick 6 clips with distinct digits for balanced coverage
        chosen = []
        seen_digs = set()
        for k in mpgs:
            stem = Path(k).stem.lower()
            c0, c1, c2, let, dig, c5 = stem[0], stem[1], stem[2], stem[3], stem[4], stem[5]
            if c0 in GRID_CMD and c1 in GRID_COL and c2 in GRID_PREP and dig in GRID_DIG and c5 in GRID_ADV and let.isalpha() and let != "w":
                if dig not in seen_digs:
                    seen_digs.add(dig)
                    chosen.append((k, f"{let.upper()}{GRID_DIG[dig]}", f"{GRID_CMD[c0]} {GRID_COL[c1]} {GRID_PREP[c2]} {let.upper()} {GRID_DIG[dig]} {GRID_ADV[c5]}"))
            if len(chosen) >= per_spk:
                break
        for k, code, full_sent in chosen:
            r2_idx += 1
            sid = f"R2_{r2_idx:04d}"
            raw_mpg = RAW_CACHE / f"grid_{spk}_{Path(k).name}"
            out_p = CLIPS_DIR / f"{sid}.mp4"
            if not out_p.exists():
                extract_remote_zip_member(g_url, gcd[k], raw_mpg)
                eng.convert_and_mute(raw_mpg, out_p)
                raw_mpg.unlink(missing_ok=True)
            pr = eng.probe(out_p)
            assert pr["audio_tracks"] == 0, f"Audio track leaked on {sid}!"
            records.append(
                make_record(
                    sample_id=sid,
                    task_family="A_kinematic_acoustic",
                    subtask="R2_real_lip_reading_grid",
                    level="L1_identifiable",
                    prior_regime="zero_prior",
                    answer_type="exact_string",
                    candidates=[],
                    chance=1.0 / 250.0,
                    gt_label=code,
                    prompt=r2_prompt,
                    mp4_path=out_p,
                    probe_info=pr,
                    provenance={
                        "dataset": "University of Sheffield GRID Audio-Visual Speech Corpus (Zenodo 3625687)",
                        "license": "CC-BY-4.0",
                        "speaker": spk,
                        "source_clip": k,
                        "full_transcript": full_sent,
                        "audio_stripped": True,
                    },
                )
            )
        print(f"  [R2 speaker {spk}] built {len(chosen)} muted clips (total={r2_idx})", flush=True)

    # ------------------------------------------------------------------
    # R3_real_pouring_opaque (24 real opaque ceramic/steel mugs, equal 2.50s)
    # ------------------------------------------------------------------
    print(f"\n[R3] Building {per_subtask} real-camera opaque-mug acoustic pouring clips (Sound-of-Water 50)...", flush=True)
    sow_tree = json.loads(fetch_bytes("https://huggingface.co/api/datasets/bpiyush/sound-of-water/tree/main/videos").decode("utf-8"))
    vid_to_hfpath = {}
    for item in sow_tree:
        p = item["path"]
        base = Path(p).stem  # e.g. VID_20240211_191844_3.9_18.4
        parts = base.split("_")
        if len(parts) >= 3:
            vid_key = "_".join(parts[:3])
            vid_to_hfpath[vid_key] = p

    sow_rows = []
    seen_vids = set()
    for sp in ("test_II.csv", "test_III.csv"):
        txt = fetch_bytes(f"{SOW_BASE}/splits/{sp}").decode("utf-8", errors="replace")
        for r in csv.DictReader(io.StringIO(txt)):
            vid = r["video_id"]
            if vid in seen_vids or vid not in vid_to_hfpath:
                continue
            if r.get("visibility") == "opaque" and r.get("clean") == "yes":
                dur_pour = float(r["end_time"]) - float(r["start_time"])
                if dur_pour >= 11.0:
                    seen_vids.add(vid)
                    sow_rows.append((vid, dur_pour, r.get("material", "opaque"), r.get("container_id", ""), vid_to_hfpath[vid]))
    rng.shuffle(sow_rows)
    assert len(sow_rows) >= per_subtask, f"Only {len(sow_rows)} eligible opaque pouring clips"

    fill_levels = [
        ("QUARTER_25", 0.25),
        ("HALF_50", 0.50),
        ("THREE_QUARTER_75", 0.75),
        ("FULL_95", 0.95),
    ]
    r3_prompt = (
        "Watch and listen to this 2.5-second real-camera clip of water being poured into an OPAQUE mug or container "
        "(the liquid level inside is completely invisible). Because clip duration is fixed at 2.5 seconds for all "
        "fill levels, you MUST use the real acoustic pitch/resonance of the air column inside the container at the "
        "end of the clip to classify how full the container is at the end of the clip: "
        "'QUARTER_25' (~25% full), 'HALF_50' (~50% full), 'THREE_QUARTER_75' (~75% full), or 'FULL_95' (~95% full). "
        "Output ONLY the required JSON schema."
    )
    for idx in range(per_subtask):
        vid, dur_pour, mat, cid, hfpath = sow_rows[idx]
        lbl, frac = fill_levels[idx % 4]
        sid = f"R3_{idx + 1:04d}"
        raw_p = RAW_CACHE / f"sow_{vid}.mp4"
        out_p = CLIPS_DIR / f"{sid}.mp4"
        if not out_p.exists():
            raw_p.write_bytes(fetch_bytes(f"{SOW_BASE}/{hfpath}"))
            pr_raw = eng.probe(raw_p)
            actual_dur = max(3.0, pr_raw["duration"])
            # Each video in `videos/` is already pre-trimmed from start_time (0% full) to end_time (100% full)
            end_t = max(2.6, min(actual_dur - 0.1, actual_dur * frac))
            start_t = max(0.0, end_t - 2.50)
            eng.trim_av(raw_p, out_p, start_t, 2.50)
            raw_p.unlink(missing_ok=True)
        pr = eng.probe(out_p)
        records.append(
            make_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="R3_real_pouring_opaque",
                level="L1_identifiable",
                prior_regime="uniform_physical",
                answer_type="categorical",
                candidates=["QUARTER_25", "HALF_50", "THREE_QUARTER_75", "FULL_95"],
                chance=0.25,
                gt_label=lbl,
                prompt=r3_prompt,
                mp4_path=out_p,
                probe_info=pr,
                provenance={
                    "dataset": "Oxford VGG Sound-of-Water 50 (bpiyush/sound-of-water, arXiv:2411.11222)",
                    "license": "Academic Open / CC-BY-NC-SA",
                    "source_video_id": vid,
                    "container_id": cid,
                    "material": mat,
                    "visibility": "opaque",
                    "target_fill_fraction": frac,
                },
            )
        )
        if (idx + 1) % 6 == 0:
            print(f"  [R3 {idx+1}/{per_subtask}] {sid} <- {vid} ({mat}, gt={lbl}, dur={pr['duration']}s)", flush=True)

    # ------------------------------------------------------------------
    # R4_real_av_sync_camera (24 real smartphone clips with crisp visible impacts, ±250ms vs 0ms)
    # ------------------------------------------------------------------
    print(f"\n[R4] Building {per_subtask} real-camera ±250ms AV-sync clips (Perception Test sound_localisation)...", flush=True)
    impact_cands = []
    for vid, rec in sorted(sl.items()):
        if vid in used_pt_vids or f"videos/{vid}.mp4" not in pt_cd:
            continue
        meta = rec.get("metadata", {})
        dur = meta.get("num_frames", 0) / max(1.0, meta.get("frame_rate", 30.0))
        if dur < 6.0:
            continue
        for seg in rec.get("sound_localisation", []):
            if seg.get("is_visible") == 1 and any(k in seg.get("label", "").lower() for k in ("hitting", "clapping", "knocking", "tapping", "snapping")):
                t0, t1 = seg["timestamps"][0] / 1e6, seg["timestamps"][1] / 1e6
                if 2.2 <= t0 <= (dur - 2.5) and (t1 - t0) <= 0.45:
                    comp_sz = pt_cd[f"videos/{vid}.mp4"][1]
                    impact_cands.append((comp_sz, vid, seg["label"], 0.5 * (t0 + t1)))
                    break
    impact_cands.sort(key=lambda x: x[0])
    r4_picks = impact_cands[:per_subtask]
    rng.shuffle(r4_picks)

    sync_classes = [("SYNC_0MS", 0.0), ("AUDIO_EARLY", -0.25), ("AUDIO_LATE", +0.25)]
    r4_prompt = (
        "Watch and listen closely to the sharp physical impact/contact event in this real-camera video. "
        "Determine whether the audio track is tightly synchronized with the visible physical impact ('SYNC_0MS'), "
        "or shifted by ~250 milliseconds earlier ('AUDIO_EARLY', you hear the impact before visual contact) "
        "or ~250 milliseconds later ('AUDIO_LATE', you hear the impact after visual contact). "
        "Output predicted_label as 'SYNC_0MS', 'AUDIO_EARLY', or 'AUDIO_LATE' in JSON."
    )
    for idx, (_csz, vid, ev_lbl, t_hit) in enumerate(r4_picks):
        lbl, shift_s = sync_classes[idx % 3]
        sid = f"R4_{idx + 1:04d}"
        used_pt_vids.add(vid)
        raw_p = RAW_CACHE / f"pt_{vid}.mp4"
        out_p = CLIPS_DIR / f"{sid}.mp4"
        if not out_p.exists():
            extract_remote_zip_member(PT_VALID_URL, pt_cd[f"videos/{vid}.mp4"], raw_p)
            start_t = max(0.5, t_hit - 1.75)
            eng.shift_av(raw_p, out_p, start_t, 3.50, shift_s)
            raw_p.unlink(missing_ok=True)
        pr = eng.probe(out_p)
        records.append(
            make_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="R4_real_av_sync_camera",
                level="L1_identifiable",
                prior_regime="uniform_physical",
                answer_type="categorical",
                candidates=["SYNC_0MS", "AUDIO_EARLY", "AUDIO_LATE"],
                chance=1.0 / 3.0,
                gt_label=lbl,
                prompt=r4_prompt,
                mp4_path=out_p,
                probe_info=pr,
                provenance={
                    "dataset": "Google DeepMind Perception Test (valid sound_localisation)",
                    "license": "CC-BY-4.0",
                    "source_video_id": vid,
                    "impact_label": ev_lbl,
                    "impact_center_sec": round(t_hit, 2),
                    "audio_shift_sec": shift_s,
                },
            )
        )
        if (idx + 1) % 6 == 0:
            print(f"  [R4 {idx+1}/{per_subtask}] {sid} <- {vid} ({ev_lbl}, shift={shift_s:+.2f}s, gt={lbl}, dur={pr['duration']}s)", flush=True)

    # ------------------------------------------------------------------
    # R5_real_water_temp_av (24 real pouring clips: COLD / HOT / NO_POUR)
    # ------------------------------------------------------------------
    print(f"\n[R5] Building {per_subtask} real-camera water-temperature pouring clips (Perception Test)...", flush=True)
    wt_map = {
        "The water seems cold.": "COLD",
        "The water seems hot.": "HOT",
        "No water was poured.": "NO_POUR",
    }
    r5_by_cls: Dict[str, List[Tuple[int, str, float]]] = defaultdict(list)
    for vid, rec in sorted(mc.items()):
        if vid in used_pt_vids or f"videos/{vid}.mp4" not in pt_cd:
            continue
        for q in rec.get("mc_question", []):
            if "temperature of the water being poured" in q["question"]:
                ans_txt = q["options"][q["answer_id"]]
                if ans_txt in wt_map:
                    meta = al.get(vid, {}).get("metadata", {})
                    dur = meta.get("num_frames", 0) / max(1.0, meta.get("frame_rate", 30.0))
                    if dur >= 6.0:
                        r5_by_cls[wt_map[ans_txt]].append((pt_cd[f"videos/{vid}.mp4"][1], vid, dur))
                break

    per_wt = per_subtask // 3
    r5_selected = []
    for cls in ["COLD", "HOT", "NO_POUR"]:
        cands = sorted(r5_by_cls[cls], key=lambda x: x[0])[:per_wt]
        for csz, vid, dur in cands:
            r5_selected.append((cls, vid, dur))
    rng.shuffle(r5_selected)

    r5_prompt = (
        "Watch and listen carefully to this real-camera video of a person interacting with a kettle/pitcher "
        "and a cup. Using observable visual cues (steam, condensation, liquid flow) and acoustic cues (pouring "
        "viscosity/bubble pitch timbre, or silence), determine whether the water being poured is 'COLD', 'HOT', "
        "or if 'NO_POUR' occurred (pretend pour / empty vessel). Output ONLY the required JSON schema."
    )
    for idx, (cls, vid, dur) in enumerate(r5_selected, 1):
        sid = f"R5_{idx:04d}"
        used_pt_vids.add(vid)
        raw_p = RAW_CACHE / f"pt_{vid}.mp4"
        out_p = CLIPS_DIR / f"{sid}.mp4"
        if not out_p.exists():
            extract_remote_zip_member(PT_VALID_URL, pt_cd[f"videos/{vid}.mp4"], raw_p)
            eng.trim_av(raw_p, out_p, 0.0, min(dur, 12.0))
            raw_p.unlink(missing_ok=True)
        pr = eng.probe(out_p)
        records.append(
            make_record(
                sample_id=sid,
                task_family="A_kinematic_acoustic",
                subtask="R5_real_water_temp_av",
                level="L1_identifiable",
                prior_regime="uniform_physical",
                answer_type="categorical",
                candidates=["COLD", "HOT", "NO_POUR"],
                chance=1.0 / 3.0,
                gt_label=cls,
                prompt=r5_prompt,
                mp4_path=out_p,
                probe_info=pr,
                provenance={
                    "dataset": "Google DeepMind Perception Test (valid mc_question)",
                    "license": "CC-BY-4.0",
                    "source_video_id": vid,
                    "trim_sec": [0.0, round(min(dur, 12.0), 2)],
                },
            )
        )
        if idx % 6 == 0 or idx == len(r5_selected):
            print(f"  [R5 {idx}/{len(r5_selected)}] {sid} <- {vid} (gt={cls}, dur={pr['duration']}s, {out_p.stat().st_size//1024}KB)", flush=True)

    manifest_path = OUT_DIR / "manifest_real_camera.jsonl"
    with manifest_path.open("w", encoding="utf-8") as fout:
        for rec in records:
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")

    tot_mb = sum(r["media"]["bytes"] for r in records) / (1024 * 1024)
    print(f"\n[DONE] Built {len(records)} 100% REAL-CAMERA MP4 clips ({tot_mb:.1f} MB) -> {manifest_path}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-subtask", type=int, default=24)
    args = parser.parse_args()
    build_all(args.per_subtask)
