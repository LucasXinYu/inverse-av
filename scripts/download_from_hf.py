#!/usr/bin/env python3
"""
Download & SHA-256 Verify INVERSE-AV MP4 Media Clips Directly from Hugging Face Hub.

Connects this lightweight GitHub code/metadata repository to the canonical Three-Tier
Hugging Face Dataset (`lucas1026/inverse-av`, public or private) using pure Python 3.9+
standard library (ZERO external dependencies!).

Usage:
  python3 scripts/download_from_hf.py --tier core   # 588 Core MP4s (354 base + 234 counterfactuals)
  python3 scripts/download_from_hf.py --tier real   # 120 100% Real-Camera Validation MP4s (R1-R5)
  python3 scripts/download_from_hf.py --tier full   # All 1,146 MP4s (588 Core + 438 Scale-Up + 120 Real-Camera)

After downloading, verify all 6 CI gates & SHA-256 checksums:
  bash scripts/validate_all.sh
"""

import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent

SPLIT_MANIFESTS: Dict[str, List[str]] = {
    "core_base": [
        "data/mp4_eval/manifest_mp4_base.jsonl",
        "data/mp4_eval/manifest_veo_photoreal.jsonl",
        "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
        "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
        "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
    ],
    "core_interventions": [
        "data/mp4_eval/manifest_mp4_interventions.jsonl",
        "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
        "data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl",
        "data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl",
    ],
    "scaleup_base": [
        "data/mp4_eval/v20_expansion/manifest_v20_scaleup_base.jsonl",
    ],
    "scaleup_interventions": [
        "data/mp4_eval/v20_expansion/manifest_v20_scaleup_interventions.jsonl",
    ],
    "real_camera": [
        "data/mp4_eval/real_camera/manifest_real_camera.jsonl",
    ],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_jobs(tier: str) -> List[Tuple[str, str, Path, Optional[str]]]:
    if tier == "real":
        splits = ["real_camera"]
    elif tier == "full":
        splits = ["core_base", "core_interventions", "scaleup_base", "scaleup_interventions", "real_camera"]
    else:
        splits = ["core_base", "core_interventions"]

    jobs: List[Tuple[str, str, Path, Optional[str]]] = []
    seen = set()
    for sp in splits:
        for rel in SPLIT_MANIFESTS[sp]:
            mp = ROOT / rel
            if not mp.exists():
                continue
            for line in mp.open("r", encoding="utf-8"):
                if not line.strip():
                    continue
                rec = json.loads(line)
                sid = rec["sample_id"]
                if sid in seen:
                    continue
                seen.add(sid)
                mp4_rel = rec["media"].get("mp4_path") or rec["media"].get("clip_path")
                expected_sha = rec["media"].get("sha256")
                jobs.append((sp, sid, ROOT / mp4_rel, expected_sha))
    return jobs


def download_one(
    repo_id: str,
    revision: str,
    token: Optional[str],
    split: str,
    sid: str,
    dst: Path,
    expected_sha: Optional[str],
    verify_sha: bool,
) -> Tuple[str, str]:
    if dst.exists() and dst.stat().st_size > 0:
        if not verify_sha or not expected_sha or sha256_file(dst) == expected_sha:
            return sid, "cached"

    url = f"https://huggingface.co/datasets/{repo_id}/resolve/{revision}/data/{split}/clips/{sid}.mp4"
    headers = {"User-Agent": "INVERSE-AV/2.6.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp_dst = dst.with_suffix(".mp4.part")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        tmp_dst.write_bytes(data)
        if verify_sha and expected_sha:
            got = sha256_file(tmp_dst)
            if got != expected_sha:
                tmp_dst.unlink(missing_ok=True)
                return sid, f"ERR: sha256 mismatch (got {got[:12]}, expected {expected_sha[:12]})"
        tmp_dst.replace(dst)
        return sid, "downloaded"
    except urllib.error.HTTPError as e:
        tmp_dst.unlink(missing_ok=True)
        return sid, f"ERR: HTTP {e.code} ({url})"
    except Exception as e:
        tmp_dst.unlink(missing_ok=True)
        return sid, f"ERR: {e}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Download INVERSE-AV MP4 clips from Hugging Face Hub.")
    parser.add_argument("--repo-id", default="lucas1026/inverse-av", help="Hugging Face dataset repo ID.")
    parser.add_argument("--revision", default="main")
    parser.add_argument("--tier", choices=["core", "real", "full"], default="core", help="'core' (588 MP4s), 'real' (120 Real-Camera MP4s), or 'full' (1,146 MP4s).")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--no-verify", action="store_true", help="Skip SHA-256 checksum verification.")
    parser.add_argument("--dry-run", action="store_true", help="Check local cache status without downloading.")
    args = parser.parse_args()

    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if not token:
        tok_file = Path.home() / ".cache" / "huggingface" / "token"
        if tok_file.exists():
            token = tok_file.read_text(encoding="utf-8").strip()

    jobs = collect_jobs(args.tier)
    print(f"[INVERSE-AV HF Sync] repo={args.repo_id} | tier={args.tier} | clips={len(jobs)} | auth={'token' if token else 'anonymous'}")

    if args.dry_run:
        present = sum(1 for _, _, dst, _ in jobs if dst.exists() and dst.stat().st_size > 0)
        print(f"[DRY-RUN] Local cache: {present}/{len(jobs)} MP4s present, {len(jobs) - present} would download from HF.")
        return

    cached = downloaded = errors = 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [
            ex.submit(download_one, args.repo_id, args.revision, token, sp, sid, dst, sha, not args.no_verify)
            for sp, sid, dst, sha in jobs
        ]
        for idx, fut in enumerate(as_completed(futs), start=1):
            sid, status = fut.result()
            if status == "cached":
                cached += 1
            elif status == "downloaded":
                downloaded += 1
            else:
                errors += 1
                print(f"  [{sid}] {status}", file=sys.stderr)
            if idx % 100 == 0 or idx == len(jobs):
                print(f"  [{idx}/{len(jobs)}] downloaded={downloaded} cached={cached} err={errors}", flush=True)

    if errors:
        print(
            f"[FAIL] {errors} clips failed. If {args.repo_id} is private, set HF_TOKEN='hf_...' and re-run.",
            file=sys.stderr,
        )
        raise SystemExit(1)
    print(f"[OK] All {len(jobs)} {args.tier.upper()} MP4 clips synced & verified from https://huggingface.co/datasets/{args.repo_id}")


if __name__ == "__main__":
    main()
