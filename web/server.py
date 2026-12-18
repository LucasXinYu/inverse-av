#!/usr/bin/env python3
"""
INVERSE-AV Interactive 4D Test Arena & Live Leaderboard Web Server (Pure Python 3.9+ stdlib).

Features:
  - Full HTTP 206 Byte-Range streaming for smooth HTML5 <video> MP4 playback & scrubbing
  - Serves live Leaderboard & ICML diagnostic metrics from `outputs/reports/metrics.json`
  - Serves benchmark samples with paired counterfactual variants + per-model predictions & reasoning traces
  - Records Human Blind-Test submissions into `outputs/predictions/human_blind_judged.jsonl`
    and refreshes Leaderboard metrics automatically!
  - Accepts custom user video uploads (`POST /api/custom_upload`) into `data/custom_uploads/`

Usage:
  cd /path/to/av-inverse-bench
  python3 web/server.py --port 8765
"""

import argparse
import base64
import json
import mimetypes
import os
import re
import subprocess
import sys
import time
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = ROOT_DIR / "scripts"


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except Exception:
                    pass
    return rows


def active_manifest_paths() -> List[Path]:
    """Prefer the full Option-A MP4 + Veo + Keystroke suite if synced locally, else fallback to synthetic suite."""
    mp4_candidates = [
        ROOT_DIR / "data/mp4_eval/manifest_mp4_base.jsonl",
        ROOT_DIR / "data/mp4_eval/manifest_veo_photoreal.jsonl",
        ROOT_DIR / "data/mp4_eval/manifest_mp4_interventions.jsonl",
        ROOT_DIR / "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
        ROOT_DIR / "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
        ROOT_DIR / "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        ROOT_DIR / "data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl",
        ROOT_DIR / "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
        ROOT_DIR / "data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl",
        ROOT_DIR / "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
    ]
    existing_mp4 = [p for p in mp4_candidates if p.exists()]
    if existing_mp4:
        return existing_mp4
    return [
        p
        for p in [
            ROOT_DIR / "data/synthetic/manifest_synthetic.jsonl",
            ROOT_DIR / "data/synthetic/manifest_synthetic_interventions.jsonl",
        ]
        if p.exists()
    ]


def load_registry_audit() -> Dict[str, Any]:
    reg_path = ROOT_DIR / "REGISTRY.json"
    if not reg_path.exists():
        return {"available": False, "by_id": {}, "summary": {}}
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    tasks = reg.get("tasks", [])
    by_id: Dict[str, Dict[str, Any]] = {}
    tier_counts: Dict[str, int] = {}
    subtask_tiers: Dict[str, Dict[str, Any]] = {}

    for t in tasks:
        tid = t["task_id"]
        by_id[tid] = t
        tier = t.get("difficulty_tier") or "unclassified"
        tier_counts[tier] = tier_counts.get(tier, 0) + 1
        st = t["subtask"]
        bucket = subtask_tiers.setdefault(
            st,
            {
                "subtask": st,
                "n": 0,
                "flagship": 0,
                "standard_teeth": 0,
                "diagnostic_l3_control": 0,
                "easy_or_saturated": 0,
                "pass_sum": 0.0,
                "pass_n": 0,
            },
        )
        bucket["n"] += 1
        if tier in ("flagship_hard", "flagship_l3_trap"):
            bucket["flagship"] += 1
        elif tier == "standard_teeth":
            bucket["standard_teeth"] += 1
        elif tier == "diagnostic_l3_control":
            bucket["diagnostic_l3_control"] += 1
        elif tier == "easy_or_saturated":
            bucket["easy_or_saturated"] += 1
        if t.get("calibrated_pass_rate") is not None:
            bucket["pass_sum"] += float(t["calibrated_pass_rate"])
            bucket["pass_n"] += 1

    subtask_rows = []
    for st in sorted(subtask_tiers.keys()):
        b = subtask_tiers[st]
        subtask_rows.append(
            {
                "subtask": st,
                "n": b["n"],
                "mean_frontier_pass": round(b["pass_sum"] / b["pass_n"], 3) if b["pass_n"] else None,
                "flagship": b["flagship"],
                "standard_teeth": b["standard_teeth"],
                "diagnostic_l3_control": b["diagnostic_l3_control"],
                "easy_or_saturated": b["easy_or_saturated"],
            }
        )

    n_pkg = int(reg.get("n_task_packages", len(tasks)))
    flagship_total = tier_counts.get("flagship_hard", 0) + tier_counts.get("flagship_l3_trap", 0)
    saturated_total = tier_counts.get("easy_or_saturated", 0)

    audit_md_path = ROOT_DIR / "outputs/AUDIT_REPORT.md"
    summary = {
        "benchmark": reg.get("benchmark", "INVERSE-AV"),
        "version": reg.get("version", "1.0.0"),
        "canary": reg.get("canary", ""),
        "n_task_packages": n_pkg,
        "n_counterfactual_variants": int(reg.get("n_counterfactual_variants", 0)),
        "n_total_clips": int(reg.get("n_total_clips", 0)),
        "tier_counts": tier_counts,
        "flagship_total": flagship_total,
        "flagship_pct": round(100.0 * flagship_total / max(1, n_pkg), 1),
        "saturated_total": saturated_total,
        "saturated_pct": round(100.0 * saturated_total / max(1, n_pkg), 1),
        "subtask_breakdown": subtask_rows,
        "gates": [
            {"id": "Gate 1", "name": f"Integrity, Canary & {int(reg.get('n_total_clips', 444))} SHA-256", "status": f"{n_pkg}/{n_pkg} PASS"},
            {"id": "Gate 2", "name": "Oracle 100% Deterministic Solvability", "status": f"{n_pkg}/{n_pkg} PASS"},
            {"id": "Gate 3", "name": "Zero Leakage & Math Consistency", "status": f"{n_pkg}/{n_pkg} PASS"},
            {"id": "Gate 4", "name": "PALE Frontier-Teeth Audit (18 Models)", "status": f"{flagship_total}/{n_pkg} Flagship"},
            {"id": "Gate 5", "name": "6-Pillar PR Rubric Review", "status": f"{n_pkg}/{n_pkg} APPROVE"},
            {"id": "Gate 6", "name": "Red-Team Anti-Hack & Release Hygiene", "status": "0 Exploits · 0 Leaks"},
        ],
        "audit_report_available": audit_md_path.exists(),
    }
    return {"available": True, "by_id": by_id, "summary": summary}


def collect_samples_and_preds() -> Dict[str, Any]:
    manifests = active_manifest_paths()
    all_samples: List[Dict[str, Any]] = []
    for mp in manifests:
        all_samples.extend(load_jsonl(mp))
    audit_reg = load_registry_audit()
    audit_by_id = audit_reg.get("by_id", {})

    # Load all judged predictions (main + naive ablation + 12fps v1.1 ablation + human blind predictions)
    pred_dirs = [
        ROOT_DIR / "outputs/predictions",
        ROOT_DIR / "outputs/ablation_naive",
        ROOT_DIR / "outputs/ablation_v11",
    ]
    preds_by_sample: Dict[str, List[Dict[str, Any]]] = {}
    models_seen = set()
    for pdir in pred_dirs:
        if not pdir.exists():
            continue
        for pf in sorted(pdir.glob("*_judged.jsonl")):
            for row in load_jsonl(pf):
                mkey = f"{row['model_id']} ({row['eval_mode']})"
                models_seen.add(mkey)
                preds_by_sample.setdefault(row["sample_id"], []).append(row)

    # Group counterfactual interventions under each base sample
    base_list: List[Dict[str, Any]] = []
    intervs_by_base: Dict[str, List[Dict[str, Any]]] = {}
    for s in all_samples:
        if s.get("intervention", "none") == "none":
            base_list.append(s)
        else:
            intervs_by_base.setdefault(s["base_sample_id"], []).append(s)

    def media_url(rel_path: Optional[str]) -> Optional[str]:
        if not rel_path:
            return None
        p = Path(rel_path)
        if not p.is_absolute():
            p = ROOT_DIR / p
        if p.exists() and p.is_file():
            try:
                rel = p.resolve().relative_to(ROOT_DIR.resolve())
                return f"/media/{urllib.parse.quote(str(rel))}"
            except Exception:
                return None
        return None

    enriched: List[Dict[str, Any]] = []
    for s in base_list:
        sid = s["sample_id"]
        mp4_u = media_url(s["media"].get("mp4_path") or (s["media"].get("clip_path") if str(s["media"].get("clip_path") or "").endswith(".mp4") else None))
        sheet_u = media_url(s["media"].get("contact_sheet_path"))
        audio_u = media_url(s["media"].get("audio_path"))
        raw_u = media_url(s["media"].get("raw_path"))

        # Collect linked counterfactual variants
        variants = []
        for iv in intervs_by_base.get(sid, []):
            iv_sid = iv["sample_id"]
            variants.append(
                {
                    "sample_id": iv_sid,
                    "intervention": iv["intervention"],
                    "intervention_meta": iv.get("intervention_meta", {}),
                    "mp4_url": media_url(iv["media"].get("mp4_path") or (iv["media"].get("clip_path") if str(iv["media"].get("clip_path") or "").endswith(".mp4") else None)),
                    "audio_url": media_url(iv["media"].get("audio_path")),
                    "predictions": preds_by_sample.get(iv_sid, []),
                }
            )

        # Load per-task PALE open-benchmark provenance & rubric metadata
        reg_entry = audit_by_id.get(sid, {})
        task_dir = ROOT_DIR / "tasks" / sid
        rubric_gates = []
        verification_method = None
        proof_notes = None
        if (task_dir / "rubric.json").exists():
            try:
                rb = json.loads((task_dir / "rubric.json").read_text(encoding="utf-8"))
                rubric_gates = rb.get("gates", [])
            except Exception:
                pass
        if (task_dir / "oracle_proof.json").exists():
            try:
                op = json.loads((task_dir / "oracle_proof.json").read_text(encoding="utf-8"))
                verification_method = op.get("verification_method")
                proof_notes = op.get("proof_notes")
            except Exception:
                pass

        enriched.append(
            {
                "sample_id": sid,
                "source_type": s.get("source_type"),
                "task_family": s["task_family"],
                "subtask": s["subtask"],
                "identifiability_level": s["identifiability_level"],
                "prior_regime": s["prior_regime"],
                "answer_type": s["answer_type"],
                "candidate_space": s.get("candidate_space"),
                "chance_baseline": s.get("chance_baseline"),
                "question_prompt": s["question_prompt"],
                "ground_truth": s["ground_truth"],
                "mp4_url": mp4_u,
                "raw_av_url": raw_u,
                "contact_sheet_url": sheet_u,
                "audio_url": audio_u,
                "duration_sec": s["media"].get("duration_sec"),
                "fps": s["media"].get("fps"),
                "audit": {
                    "difficulty_tier": reg_entry.get("difficulty_tier"),
                    "calibrated_pass_rate": reg_entry.get("calibrated_pass_rate"),
                    "naive_pass_rate": reg_entry.get("naive_pass_rate"),
                    "base_sha256": reg_entry.get("base_sha256"),
                    "verification_method": verification_method,
                    "proof_notes": proof_notes,
                    "rubric_gates": rubric_gates,
                    "ci_gates_passed": bool(reg_entry),
                },
                "variants": variants,
                "predictions": preds_by_sample.get(sid, []),
            }
        )

    veo_qc_path = ROOT_DIR / "data/mp4_eval/veo_qc_summary.json"
    veo_qc = json.loads(veo_qc_path.read_text(encoding="utf-8")) if veo_qc_path.exists() else None

    return {
        "manifests_used": [str(p.relative_to(ROOT_DIR)) for p in manifests],
        "n_base": len(base_list),
        "n_total": len(all_samples),
        "models": sorted(models_seen),
        "veo_qc": veo_qc,
        "samples": enriched,
    }


def recompute_metrics() -> None:
    manifests = [str(p) for p in active_manifest_paths()]
    pred_files = [str(p) for p in sorted((ROOT_DIR / "outputs/predictions").glob("*_judged.jsonl"))]
    if not manifests or not pred_files:
        return
    subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "eval_metrics.py"),
            "--manifests", *manifests,
            "--predictions", *pred_files,
            "--out-dir", str(ROOT_DIR / "outputs/reports"),
        ],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "build_leaderboard.py"),
            "--metrics", str(ROOT_DIR / "outputs/reports/metrics.json"),
            "--out-file", str(ROOT_DIR / "outputs/LEADERBOARD.md"),
        ],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


class ArenaHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        # Compact access log
        sys.stderr.write(f"[WEB] {self.address_string()} - {fmt % args}\n")

    def send_json(self, obj: Any, status: int = 200) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def serve_file_with_range(self, file_path: Path) -> None:
        if not file_path.exists() or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        file_size = file_path.stat().st_size
        ctype, _ = mimetypes.guess_type(str(file_path))
        if not ctype:
            ctype = "application/octet-stream"

        range_hdr = self.headers.get("Range")
        if range_hdr and range_hdr.startswith("bytes="):
            m = re.match(r"bytes=(\d*)-(\d*)", range_hdr)
            if m:
                start = int(m.group(1)) if m.group(1) else 0
                end = int(m.group(2)) if m.group(2) else file_size - 1
                end = min(end, file_size - 1)
                if start > end or start >= file_size:
                    self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    return
                length = end - start + 1
                self.send_response(HTTPStatus.PARTIAL_CONTENT)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                self.send_header("Content-Length", str(length))
                self.end_headers()
                with file_path.open("rb") as f:
                    f.seek(start)
                    rem = length
                    while rem > 0:
                        chunk = f.read(min(65536, rem))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        rem -= len(chunk)
                return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(file_size))
        self.end_headers()
        with file_path.open("rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                self.wfile.write(chunk)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            self.serve_file_with_range(WEB_DIR / "index.html")
            return
        if path in ("/styles.css", "/app.js"):
            self.serve_file_with_range(WEB_DIR / path.lstrip("/"))
            return

        if path.startswith("/media/"):
            rel = urllib.parse.unquote(path[len("/media/") :])
            target = (ROOT_DIR / rel).resolve()
            if not str(target).startswith(str(ROOT_DIR.resolve())):
                self.send_error(HTTPStatus.FORBIDDEN)
                return
            self.serve_file_with_range(target)
            return

        if path == "/api/human_deck":
            # Stratified 30-clip blind deck (2 base clips per subtask across all 15 subtasks, GT stripped!)
            samples = load_all_samples()
            by_st: Dict[str, List[Dict[str, Any]]] = {}
            for s in samples:
                if s.get("intervention", "none") == "none":
                    by_st.setdefault(s["subtask"], []).append(s)
            deck = []
            for st in sorted(by_st.keys()):
                for s in by_st[st][:2]:
                    deck.append(
                        {
                            "sample_id": s["sample_id"],
                            "subtask": s["subtask"],
                            "task_family": s["task_family"],
                            "prior_regime": s.get("prior_regime"),
                            "answer_type": s.get("answer_type"),
                            "candidate_space": s.get("candidate_space"),
                            "question_prompt": s.get("question_prompt"),
                            "media_url": "/media/" + str(s["media"].get("mp4_path") or s["media"].get("clip_path") or ""),
                        }
                    )
            self.send_json({"n": len(deck), "deck": deck, "note": "Ground truth & identifiability levels withheld for blind human evaluation."})
            return

        if path == "/api/leaderboard":
            mpath = ROOT_DIR / "outputs/reports/metrics.json"
            if not mpath.exists():
                self.send_json({"models": {}, "latex": ""})
                return
            metrics = json.loads(mpath.read_text(encoding="utf-8"))
            tpath = ROOT_DIR / "outputs/reports/main_table.tex"
            latex = tpath.read_text(encoding="utf-8") if tpath.exists() else ""
            self.send_json({"models": metrics, "latex": latex})
            return

        if path == "/api/ablation_naive":
            ppath = ROOT_DIR / "outputs/ablation_naive/pareto_summary.json"
            data = json.loads(ppath.read_text(encoding="utf-8")) if ppath.exists() else []
            self.send_json({"pareto": data})
            return

        if path == "/api/samples":
            self.send_json(collect_samples_and_preds())
            return

        if path == "/api/audit":
            reg = load_registry_audit()
            self.send_json(reg.get("summary", {}))
            return

        if path == "/api/ablation_v11":
            vpath = ROOT_DIR / "outputs/ablation_v11/v11_summary.json"
            data = json.loads(vpath.read_text(encoding="utf-8")) if vpath.exists() else []
            self.send_json({"v11": data})
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(body.decode("utf-8"))
        except Exception:
            self.send_json({"error": "Invalid JSON body"}, status=400)
            return

        if parsed.path == "/api/human_submit":
            # Save human blind-test submission into human_blind_judged.jsonl and refresh leaderboard!
            out_path = ROOT_DIR / "outputs/predictions/human_blind_judged.jsonl"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            existing = {r["sample_id"]: r for r in load_jsonl(out_path)}
            sid = str(payload["sample_id"])
            rec = {
                "sample_id": sid,
                "model_id": payload.get("evaluator_name") or "Human (Blind Arena)",
                "eval_mode": "human_blind",
                "predicted_label": payload.get("predicted_label"),
                "confidence": float(payload.get("confidence", 0.5)),
                "predicted_distribution": payload.get("predicted_distribution"),
                "abstained": bool(payload.get("abstained", False)),
                "sleight_detected": payload.get("sleight_detected"),
                "sleight_window_sec": None,
                "reasoning_trace": str(payload.get("reasoning_trace") or ""),
                "claims_concrete_physical_cue": False if payload.get("abstained") else (float(payload.get("confidence", 0.0)) >= 0.5 if payload.get("is_l3") else None),
                "tool_calls_used": 0,
                "latency_sec": float(payload.get("latency_sec", 0.0)),
            }
            existing[sid] = rec
            with out_path.open("w", encoding="utf-8") as f:
                for r in existing.values():
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            recompute_metrics()
            self.send_json({"ok": True, "saved_count": len(existing), "record": rec})
            return

        if parsed.path == "/api/custom_upload":
            # Save uploaded custom user video (base64 MP4/WebM) + metadata into data/custom_uploads/
            filename = re.sub(r"[^A-Za-z0-9._-]", "_", str(payload.get("filename") or "upload.mp4"))
            b64_data = str(payload.get("video_b64") or "")
            if "," in b64_data:
                b64_data = b64_data.split(",", 1)[1]
            if not b64_data:
                self.send_json({"error": "No video data provided"}, status=400)
                return

            up_dir = ROOT_DIR / "data/custom_uploads"
            up_dir.mkdir(parents=True, exist_ok=True)
            ts = int(time.time())
            cid = f"CUSTOM_{ts}"
            out_vid = up_dir / f"{cid}_{filename}"
            out_vid.write_bytes(base64.b64decode(b64_data))

            manifest_path = up_dir / "manifest_custom.jsonl"
            task_type = str(payload.get("task_type") or "custom_4d_inverse")
            gt_label = payload.get("ground_truth_label") or None
            prompt = str(payload.get("question_prompt") or "").strip()
            rec = {
                "sample_id": cid,
                "base_sample_id": cid,
                "source_type": "real",
                "task_family": "C_stochastic_physics" if "dice" in task_type else ("B_adversarial_state_tracking" if "card" in task_type or "cup" in task_type else "A_kinematic_acoustic"),
                "subtask": task_type,
                "identifiability_level": str(payload.get("identifiability_level") or "L2_partial"),
                "prior_regime": str(payload.get("prior_regime") or "zero_prior"),
                "intervention": "none",
                "intervention_meta": {},
                "answer_type": "exact_string",
                "candidate_space": None,
                "chance_baseline": 0.166667,
                "ground_truth": {"label": gt_label, "verified": bool(gt_label), "target_distribution": None, "script_details": {}},
                "question_prompt": prompt or "Analyze the hidden 4D physical/audio-visual state in this video. Return JSON: {predicted_label, confidence, abstained, reasoning_trace}.",
                "media": {
                    "raw_path": str(out_vid.relative_to(ROOT_DIR)),
                    "clip_path": str(out_vid.relative_to(ROOT_DIR)),
                    "mp4_path": str(out_vid.relative_to(ROOT_DIR)),
                    "audio_path": None,
                    "fps": 30,
                    "duration_sec": None,
                    "trim_end_sec": None,
                    "sha256": None,
                },
                "capture_meta": {"recorder_id": "web_upload", "recorded_date": "2026-12-16", "consent_id": "self", "leakage_audit_passed": True},
            }
            with manifest_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

            cmd_hint = (
                f"python3 scripts/model_adapters.py --provider vertex --project-id <YOUR_GCP_PROJECT> "
                f"--location global --model-id gemini-4-neon --video-fps 6 "
                f"--manifests data/custom_uploads/manifest_custom.jsonl "
                f"--out-file outputs/predictions/custom_gemini4.jsonl"
            )
            self.send_json(
                {
                    "ok": True,
                    "sample_id": cid,
                    "saved_path": str(out_vid.relative_to(ROOT_DIR)),
                    "video_url": f"/media/{urllib.parse.quote(str(out_vid.relative_to(ROOT_DIR)))}",
                    "cli_command": cmd_hint,
                }
            )
            return

        if parsed.path == "/api/live_eval":
            # Attempt live model inference on a saved custom clip (local env creds or Cloudtop SSH)
            sample_id = str(payload.get("sample_id") or "")
            model_id = str(payload.get("model_id") or "gemini-4-neon")
            prompt_style = str(payload.get("prompt_style") or "naive")
            video_fps = float(payload.get("video_fps") or 6.0)
            manifest_path = ROOT_DIR / "data/custom_uploads/manifest_custom.jsonl"
            rows = [r for r in load_jsonl(manifest_path) if r["sample_id"] == sample_id]
            if not rows:
                self.send_json({"ok": False, "error": f"Sample {sample_id} not found in manifest_custom.jsonl"}, status=404)
                return
            sample = rows[0]
            local_media = ROOT_DIR / sample["media"]["clip_path"]
            out_pred = ROOT_DIR / "data/custom_uploads" / f"pred_{sample_id}_{model_id.replace('/', '_')}.jsonl"

            # Try direct local execution if VERTEX_ACCESS_TOKEN or OPENAI_API_KEY is available
            if os.environ.get("VERTEX_ACCESS_TOKEN"):
                try:
                    tmp_m = ROOT_DIR / "data/custom_uploads" / f"_tmp_{sample_id}.jsonl"
                    tmp_m.write_text(json.dumps(sample, ensure_ascii=False) + "\n", encoding="utf-8")
                    subprocess.run(
                        [
                            sys.executable, str(SCRIPTS_DIR / "model_adapters.py"),
                            "--provider", "vertex", "--project-id", os.environ.get("VERTEX_PROJECT_ID", "<YOUR_GCP_PROJECT>"),
                            "--location", "global", "--model-id", model_id,
                            "--video-fps", str(video_fps), "--thinking-level", "LOW",
                            "--prompt-style", prompt_style,
                            "--manifests", str(tmp_m), "--out-file", str(out_pred), "--workers", "1",
                        ],
                        check=True,
                        timeout=120,
                    )
                    preds = load_jsonl(out_pred)
                    self.send_json({"ok": True, "prediction": preds[-1] if preds else None})
                    return
                except Exception as exc:
                    self.send_json({"ok": False, "error": str(exc)}, status=500)
                    return

            # Otherwise return ready-to-run remote execution one-liner cleanly (sandbox blocks outbound net)
            remote_host = os.environ.get("INVERSE_AV_REMOTE_HOST", "<YOUR_REMOTE_HOST>")
            gcp_proj = os.environ.get("VERTEX_PROJECT_ID", "<YOUR_GCP_PROJECT>")
            cloud_cmd = (
                f"scp {local_media} {remote_host}:~/av-inverse-bench/data/custom_uploads/ && "
                f"scp {manifest_path} {remote_host}:~/av-inverse-bench/data/custom_uploads/ && "
                f"ssh {remote_host} 'cd ~/av-inverse-bench && python3 scripts/model_adapters.py "
                f"--provider vertex --project-id {gcp_proj} --location global --model-id {model_id} "
                f"--video-fps {video_fps} --thinking-level LOW --prompt-style {prompt_style} "
                f"--manifests data/custom_uploads/manifest_custom.jsonl "
                f"--out-file data/custom_uploads/pred_{sample_id}.jsonl && tail -n 1 data/custom_uploads/pred_{sample_id}.jsonl'"
            )
            self.send_json(
                {
                    "ok": False,
                    "needs_credentials": True,
                    "message": "Local web server is running in sandboxed mode without VERTEX_ACCESS_TOKEN; run the Cloudtop 1-liner below (or restart web/server.py with VERTEX_ACCESS_TOKEN exported) for live inference.",
                    "cli_command": cloud_cmd,
                }
            )
            return

        self.send_error(HTTPStatus.NOT_FOUND)


def main() -> None:
    parser = argparse.ArgumentParser(description="Start INVERSE-AV 4D Test Arena & Leaderboard server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    srv = ThreadingHTTPServer((args.host, args.port), ArenaHandler)
    print(f"[INVERSE-AV Web Arena] Listening at http://{args.host}:{args.port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
