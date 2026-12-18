#!/usr/bin/env python3
"""
Upload the validated `hf_release/` INVERSE-AV benchmark bundle to Hugging Face Hub.

Supports either `huggingface_hub` Python package (preferred, handles large LFS commits cleanly)
or pure-stdlib verification + actionable installation instructions.

Usage:
  export HF_TOKEN="hf_..."
  python3 scripts/push_to_huggingface.py --repo-id <your-hf-username>/inverse-av
"""

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Push INVERSE-AV hf_release/ dataset to Hugging Face Hub.")
    parser.add_argument("--repo-id", default="", help="Target HF dataset repo ID, e.g. 'username/inverse-av'. If omitted, uses '<whoami>/<repo-name>'.")
    parser.add_argument("--repo-name", default="inverse-av", help="Dataset slug when --repo-id is omitted (default: 'inverse-av').")
    parser.add_argument("--release-dir", type=Path, default=ROOT / "hf_release")
    parser.add_argument("--public", action="store_true", help="Publish as a public HF dataset repo (default is private).")
    parser.add_argument("--commit-message", default="Upload INVERSE-AV v2.0.0 Two-Tier benchmark (1,026 MP4s = 588 Core + 438 Scale-Up + 354 TaskPacks + 18-Model Leaderboard)")
    parser.add_argument("--prune-legacy", action="store_true", help="Remove stale v1.x data/base and data/interventions folders on remote HF repo.")
    args = parser.parse_args()

    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if not token:
        cache_tok = Path.home() / ".cache" / "huggingface" / "token"
        if cache_tok.exists():
            token = cache_tok.read_text(encoding="utf-8").strip()

    if not token:
        print(
            "ERROR: No Hugging Face token found.\n"
            "  1. Create a Write token at https://huggingface.co/settings/tokens\n"
            "  2. Run: export HF_TOKEN='hf_...'\n"
            "  3. Re-run: python3 scripts/push_to_huggingface.py --repo-id <your-username>/inverse-av",
            file=sys.stderr,
        )
        raise SystemExit(2)

    has_meta = (
        (args.release_dir / "data/core_base/metadata.jsonl").exists()
        or (args.release_dir / "data/base/metadata.jsonl").exists()
    )
    if not (args.release_dir / "README.md").exists() or not has_meta:
        print(f"ERROR: {args.release_dir} is missing README.md or metadata.jsonl. Run scripts/build_hf_dataset.py first.", file=sys.stderr)
        raise SystemExit(1)

    try:
        from huggingface_hub import HfApi
    except ImportError:
        print(
            "ERROR: `huggingface_hub` is not installed in this Python environment.\n"
            "Install it with: pip install -U huggingface_hub\n"
            f"Or upload directly via CLI: hf upload {args.repo_id or '<user>/inverse-av'} {args.release_dir} . --repo-type dataset",
            file=sys.stderr,
        )
        raise SystemExit(3)

    api = HfApi(token=token)
    who = api.whoami()
    username = who.get("name")
    repo_id = args.repo_id or f"{username}/{args.repo_name}"
    print(f"[AUTH] Signed in to Hugging Face as: {username} ({who.get('fullname', '')})")

    # Patch placeholder namespace in README.md before upload
    readme_p = args.release_dir / "README.md"
    readme_txt = readme_p.read_text(encoding="utf-8")
    if "YOUR_HF_NAMESPACE/inverse-av" in readme_txt:
        readme_p.write_text(readme_txt.replace("YOUR_HF_NAMESPACE/inverse-av", repo_id), encoding="utf-8")

    api.create_repo(
        repo_id=repo_id,
        repo_type="dataset",
        private=not args.public,
        exist_ok=True,
    )
    if not args.public and hasattr(api, "update_repo_settings"):
        api.update_repo_settings(repo_id=repo_id, repo_type="dataset", private=True)
    print(f"[REPO] Ready (private={not args.public}): https://huggingface.co/datasets/{repo_id}")

    if args.prune_legacy:
        existing = set(api.list_repo_files(repo_id=repo_id, repo_type="dataset"))
        for legacy_dir in ("data/base", "data/interventions"):
            if any(f.startswith(legacy_dir + "/") for f in existing):
                print(f"[PRUNE] Deleting legacy remote folder: {legacy_dir}/")
                api.delete_folder(
                    path_in_repo=legacy_dir,
                    repo_id=repo_id,
                    repo_type="dataset",
                    commit_message=f"Remove legacy v1.x {legacy_dir}/ prior to v2.0.0 two-tier upload",
                )

    if hasattr(api, "upload_large_folder"):
        api.upload_large_folder(
            folder_path=str(args.release_dir),
            repo_id=repo_id,
            repo_type="dataset",
            num_workers=4,
        )
    else:
        api.upload_folder(
            folder_path=str(args.release_dir),
            repo_id=repo_id,
            repo_type="dataset",
            commit_message=args.commit_message,
        )
    info = api.dataset_info(repo_id=repo_id)
    remote_files = api.list_repo_files(repo_id=repo_id, repo_type="dataset")
    mp4_count = sum(1 for f in remote_files if f.endswith(".mp4"))
    print(
        f"[OK] Successfully published INVERSE-AV to https://huggingface.co/datasets/{repo_id}\n"
        f"     Verified private={info.private} | remote files: {len(remote_files)} total ({mp4_count} MP4 clips)"
    )


if __name__ == "__main__":
    main()
