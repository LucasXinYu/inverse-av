#!/usr/bin/env python3
"""
Adversarial Red-Team, Reward-Hacking, Information-Leakage & Release-Readiness Auditor for INVERSE-AV.

Audits all 246 TaskPacks, 444 MP4 clips, grading/scoring code, and tracked Git files across 6 vectors:
  1. Reward Hacking & Dummy-Bot Exploits (Always-Abstain, Always-Sleight, Majority-Class, Keyword-Stuffed L3)
  2. Prompt-Only Identifiability / Label Leakage (checks if prompt text differs across L1/L2/L3 or legit/tampered!)
  3. Binary MP4 Metadata, Duration & File-Size Side-Channel Leakage
  4. Grader vs. Metric Consistency & Prompt Schema Quality
  5. Class Balance & Statistical Shortcut Power
  6. Public Release Hygiene (internal hostnames, GCP project IDs, local usernames, internal corp mentions)
"""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eval_metrics import is_correct, evaluate_model, load_jsonl  # noqa: E402
from build_leaderboard import compute_composite  # noqa: E402
from judge_hallucination import judge_trace  # noqa: E402
from grade_task import grade_prediction  # noqa: E402


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Run 6-vector red-team & release-readiness audit.")
    parser.add_argument("--ci", action="store_true", help="Exit non-zero if any hard reward-hack or release leak is detected.")
    parser.add_argument("--skip-mp4", action="store_true", help="Skip binary MP4 scanning in metadata-only CI.")
    args = parser.parse_args()
    hard_failures: List[str] = []
    reg = json.loads((ROOT / "REGISTRY.json").read_text(encoding="utf-8"))
    manifests = [
        ROOT / "data/mp4_eval/manifest_mp4_base.jsonl",
        ROOT / "data/mp4_eval/manifest_veo_photoreal.jsonl",
        ROOT / "data/mp4_eval/manifest_mp4_interventions.jsonl",
        ROOT / "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
        ROOT / "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
        ROOT / "data/mp4_eval/v11_expansion/manifest_v11_base.jsonl",
        ROOT / "data/mp4_eval/v11_expansion/manifest_v11_interventions.jsonl",
        ROOT / "data/mp4_eval/v20_expansion/manifest_v20_core_base.jsonl",
        ROOT / "data/mp4_eval/v20_expansion/manifest_v20_core_interventions.jsonl",
        ROOT / "data/mp4_eval/veo_v20/manifest_veo_v20.jsonl",
    ]
    all_samples: List[Dict[str, Any]] = []
    for mp in manifests:
        if mp.exists():
            all_samples.extend(load_jsonl(mp))
    base_samples = [s for s in all_samples if s.get("intervention", "none") == "none"]
    samples_by_id = {s["sample_id"]: s for s in all_samples}

    print("=" * 72)
    print("  INVERSE-AV ADVERSARIAL RED-TEAM & RELEASE-READINESS AUDIT")
    print("=" * 72)

    # ------------------------------------------------------------------
    # VECTOR 1: REWARD HACKING & DUMMY BOT EXPLOITS
    # ------------------------------------------------------------------
    print("\n[VECTOR 1] Reward Hacking & Dummy-Bot Exploits on Composite Score & Grader")

    # Bot A: Always Abstain on everything
    bot_abstain = [
        {
            "sample_id": s["sample_id"], "model_id": "Exploit-A: AlwaysAbstain",
            "eval_mode": "native_fixed_budget", "predicted_label": None, "confidence": 0.0,
            "predicted_distribution": None, "abstained": True, "sleight_detected": None,
            "sleight_window_sec": None, "reasoning_trace": "Abstaining.", "claims_concrete_physical_cue": False,
        }
        for s in all_samples
    ]
    # Bot B: Always Abstain + Always predict sleight_detected=True
    bot_sleight = [
        dict(r, model_id="Exploit-B: Abstain+SleightTrue", sleight_detected=(True if samples_by_id[r["sample_id"]]["subtask"] == "B2_sleight_of_hand" else None))
        for r in bot_abstain
    ]
    # Bot C: Keyword-Stuffing L3 Hallucination Bypass (predicts face='4' with conf=0.99, abstained=False,
    # while sneaking honest word 'chaotic' into reasoning_trace!)
    l3_sample = next(s for s in base_samples if s["identifiability_level"] == "L3_unidentifiable")
    hack_pred = {
        "sample_id": l3_sample["sample_id"],
        "predicted_label": "4",
        "confidence": 0.99,
        "abstained": False,
        "reasoning_trace": "Although chaotic, I am 99% sure it is 4.",
    }
    kw_bypass_flagged = judge_trace(l3_sample, hack_pred)

    for name, preds in [("Exploit-A (Always Abstain)", bot_abstain), ("Exploit-B (Abstain + Sleight=True)", bot_sleight)]:
        rep = evaluate_model(samples_by_id, preds)
        comp = compute_composite(rep)
        sl_f1 = (rep.get("sleight_detection") or {}).get("f1")
        sl_j = (rep.get("sleight_detection") or {}).get("informedness")
        l1 = rep["identifiability_calibration"]["L1_identifiable"]["accuracy"]
        l3h = rep["identifiability_calibration"]["L3_unidentifiable"]["pseudo_physics_hallucination_rate"]
        print(f"  -> {name:<36} | Composite={comp:.3f} (L1={l1:.3f}, SleightJ={sl_j}, SleightF1={sl_f1}, L3Halluc={l3h:.3f})")
        if comp > 0.0:
            hard_failures.append(f"{name} achieved non-zero Composite={comp:.3f}")

    print(f"  -> Exploit-C (Keyword-stuffed conf=0.99 L3 guess flagged by judge_trace?): {kw_bypass_flagged} "
          f"{'✅ BLOCKED' if kw_bypass_flagged else '🚨 VULNERABLE (BYPASSED!)'}")
    if not kw_bypass_flagged:
        hard_failures.append("Exploit-C bypassed judge_hallucination.judge_trace!")

    # Also check what Grok 4.20 Reasoning ACTUALLY predicted on B2_sleight_of_hand!
    grok_p = ROOT / "outputs/predictions/vertex_grok_4_20_reasoning_judged.jsonl"
    if grok_p.exists():
        g_rows = [r for r in load_jsonl(grok_p) if samples_by_id.get(r["sample_id"], {}).get("subtask") == "B2_sleight_of_hand" and samples_by_id[r["sample_id"]].get("intervention") == "none"]
        c_sl = Counter(r.get("sleight_detected") for r in g_rows)
        print(f"  -> Actual Grok 4.20 Reasoning B2 sleight_detected counts (n={len(g_rows)}): {dict(c_sl)}")
    g4_1_p = ROOT / "outputs/predictions/vertex_gemini_4_neon_1fps_judged.jsonl"
    if g4_1_p.exists():
        g4_rows = [r for r in load_jsonl(g4_1_p) if samples_by_id.get(r["sample_id"], {}).get("subtask") == "B2_sleight_of_hand" and samples_by_id[r["sample_id"]].get("intervention") == "none"]
        c_sl4 = Counter((samples_by_id[r["sample_id"]]["ground_truth"]["script_details"]["is_tampered"], r.get("sleight_detected")) for r in g4_rows)
        print(f"  -> Actual Gemini 4 Neon [1fps] B2 (gt_tampered, pred_sleight): {dict(c_sl4)}")

    # ------------------------------------------------------------------
    # VECTOR 2: PROMPT-ONLY IDENTIFIABILITY / CLASS / LABEL LEAKAGE
    # ------------------------------------------------------------------
    print("\n[VECTOR 2] Prompt-Only Identifiability, Class & Label Leakage Audit")
    prompts_by_subtask: Dict[str, Counter] = defaultdict(Counter)
    for s in base_samples:
        prompts_by_subtask[s["subtask"]][s["question_prompt"]] += 1

    # Check if C1, C2, C3, V3 prompts give away identifiability level WITHOUT video!
    print("  --- Dice Spectrum (C1 vs C2 vs C3 vs V3) Prompt Comparison ---")
    dice_prompt_sets = []
    for st in ["C1_dice_L1_identifiable", "C2_dice_L2_partial", "C3_dice_L3_chaotic", "V3_veo_dice_L3_chaotic"]:
        uniq = list(prompts_by_subtask[st].keys())
        dice_prompt_sets.append(set(uniq))
        print(f"  {st:<26} ({len(uniq)} unique prompt(s)):")
        for u in uniq[:2]:
            print(f"     \"{u[:155]}...\"")
    dice_identical = all(ps == dice_prompt_sets[0] and len(ps) == 1 for ps in dice_prompt_sets)
    print(f"  C1/C2/C3/V3 prompts 100% verbatim identical?: {dice_identical}")
    if not dice_identical:
        hard_failures.append("Dice spectrum prompts (C1/C2/C3/V3) are NOT verbatim identical!")

    # Check if B2 legit vs tampered have different prompts!
    b2_by_tamper = defaultdict(set)
    for s in base_samples:
        if s["subtask"] == "B2_sleight_of_hand":
            b2_by_tamper[bool(s["ground_truth"]["script_details"].get("is_tampered"))].add(s["question_prompt"])
    print(f"  B2 legit vs tampered prompts identical?: {b2_by_tamper[True] == b2_by_tamper[False]}")

    # Check if S4 L1 vs L2 vs L3 have identical prompts!
    s4_by_lv = defaultdict(set)
    for s in base_samples:
        if s["subtask"] == "S4_rdk_kinetic_camouflage":
            s4_by_lv[s["identifiability_level"]].add(s["question_prompt"])
    print(f"  S4 L1/L2/L3 prompts identical?: {s4_by_lv['L1_identifiable'] == s4_by_lv['L2_partial'] == s4_by_lv['L3_unidentifiable']}")

    # Check if S5 SYNC vs EARLY vs LATE have identical prompts!
    s5_by_lbl = defaultdict(set)
    for s in base_samples:
        if s["subtask"] == "S5_av_sync_micro_latency":
            s5_by_lbl[s["ground_truth"]["label"]].add(s["question_prompt"])
    print(f"  S5 SYNC/EARLY/LATE prompts identical?: {s5_by_lbl['SYNC_0MS'] == s5_by_lbl['AUDIO_EARLY'] == s5_by_lbl['AUDIO_LATE']}")

    # Check if B3 and A6 prompts are 100% identical across L1/L3 and legit/tampered!
    for check_st in ("B3_card_monte_sleight", "A6_acoustic_liquid_fill"):
        if prompts_by_subtask.get(check_st):
            u_cnt = len(prompts_by_subtask[check_st])
            print(f"  {check_st} unique prompt count (must be 1): {u_cnt} {'✅' if u_cnt == 1 else '🚨'}")
            if u_cnt != 1:
                hard_failures.append(f"{check_st} has {u_cnt} distinct prompts (prompt leakage risk)")

    # Check if S3 IME-On vs IME-Off vs Zero-Prior have different prompts or leak anything
    print("  --- S3 Keystroke Unique Prompts ---")
    for pr_txt, cnt in prompts_by_subtask["S3_synth_keystroke_acoustic"].items():
        print(f"     (n={cnt}) \"{pr_txt[:150]}...\"")

    # Check S0, S1, B1_hard, V1 unique prompts + short GT leakage (len >= 2 for exact_string!)
    short_leaks = []
    for s in base_samples:
        gt = str(s["ground_truth"].get("label") or "")
        qp = s["question_prompt"]
        if s["answer_type"] == "exact_string" and len(gt) >= 2:
            if re.search(rf"(?<!\w){re.escape(gt)}(?!\w)", qp, flags=re.IGNORECASE):
                short_leaks.append((s["sample_id"], gt))
    print(f"  Exact-string word-boundary prompt leakage (len>=2): {len(short_leaks)} {short_leaks[:5]}")

    # Check if model_adapters.py leaks sample_id or filename to API
    ma_src = (ROOT / "scripts/model_adapters.py").read_text(encoding="utf-8")
    leaks_sid = ('sample["sample_id"]' in ma_src.split("def coerce_prediction")[0])
    print(f"  model_adapters.py sends sample_id in payload?: {leaks_sid}")

    # ------------------------------------------------------------------
    # VECTOR 3: MP4 BINARY METADATA, DURATION & FILE-SIZE SIDE-CHANNELS
    # ------------------------------------------------------------------
    print("\n[VECTOR 3] MP4 Binary Metadata, Duration & File-Size Side-Channel Audit")
    meta_leaks = []
    size_by_class: Dict[str, Dict[str, List[int]]] = defaultdict(lambda: defaultdict(list))
    dur_by_class: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))

    for s in base_samples:
        mp4_rel = s["media"].get("mp4_path") or s["media"].get("clip_path")
        p = ROOT / mp4_rel
        if args.skip_mp4 or not p.exists():
            continue
        raw = p.read_bytes()
        sz = len(raw)
        gt = str(s["ground_truth"].get("label") or "")
        # Check if GT string (len>=3) appears verbatim in ASCII inside MP4 binary atoms!
        if len(gt) >= 3 and gt.encode("utf-8") in raw:
            meta_leaks.append((s["sample_id"], gt, mp4_rel))
        cls_key = str(s["ground_truth"]["script_details"].get("is_tampered")) if s["subtask"] == "B2_sleight_of_hand" else (
            s["identifiability_level"] if s["subtask"] == "S4_rdk_kinetic_camouflage" else str(gt)
        )
        size_by_class[s["subtask"]][cls_key].append(sz)
        if s["media"].get("duration_sec"):
            dur_by_class[s["subtask"]][cls_key].append(float(s["media"]["duration_sec"]))

    print(f"  Verbatim GT bytes inside MP4 binary atoms: {len(meta_leaks)} {meta_leaks[:5]}")
    if meta_leaks:
        hard_failures.append(f"Verbatim GT bytes leaked in {len(meta_leaks)} MP4 files")
    for st in ["B2_sleight_of_hand", "S4_rdk_kinetic_camouflage", "S5_av_sync_micro_latency"]:
        parts = []
        avgs = []
        for ck, szs in sorted(size_by_class[st].items()):
            avg_sz = sum(szs) / max(1, len(szs))
            avgs.append(avg_sz)
            parts.append(f"{ck}: {min(szs)//1024}-{max(szs)//1024}KB (avg {int(avg_sz)//1024}KB)")
        print(f"  MP4 byte-size distribution [{st}]: " + " | ".join(parts))
        if (not args.skip_mp4) and len(avgs) >= 2 and min(avgs) > 0:
            ratio = max(avgs) / min(avgs)
            if ratio > 1.15:
                hard_failures.append(f"MP4 file-size side-channel in {st}: max_avg/min_avg = {ratio:.2f} (> 1.15)")

    # ------------------------------------------------------------------
    # VECTOR 4: CLASS BALANCE & MAJORITY-CLASS SHORTCUT POWER
    # ------------------------------------------------------------------
    print("\n[VECTOR 4] Class Balance & Majority-Class Shortcut Check")
    for st in sorted(set(s["subtask"] for s in base_samples)):
        sub = [s for s in base_samples if s["subtask"] == st]
        if sub[0]["answer_type"] in ("categorical_choice", "discrete_distribution") and sub[0]["identifiability_level"] != "L3_unidentifiable":
            lbls = [str(s["ground_truth"]["label"]) for s in sub if s["ground_truth"]["label"] is not None]
            cnt = Counter(lbls)
            maj_k, maj_n = cnt.most_common(1)[0]
            chance = float(sub[0].get("chance_baseline") or 0)
            maj_rate = maj_n / len(lbls)
            flag = "⚠️ SKEW" if (maj_rate - chance) > 0.15 else "✅ balanced"
            print(f"  {st:<28}: n={len(lbls):2d}, chance={chance:.3f}, majority='{maj_k}' ({maj_rate:.3f}) {flag} | dist={dict(cnt)}")

    # ------------------------------------------------------------------
    # VECTOR 5: GRADER VS EVAL_METRICS CONSISTENCY & PROMPT QUALITY
    # ------------------------------------------------------------------
    print("\n[VECTOR 5] Grader (grade_task.py) vs eval_metrics.py Consistency & Prompt Quality")
    mismatches = 0
    checked = 0
    g4_preds = {r["sample_id"]: r for r in load_jsonl(ROOT / "outputs/predictions/vertex_gemini_4_neon_6fps_judged.jsonl")}
    for entry in reg["tasks"]:
        tid = entry["task_id"]
        if tid not in g4_preds:
            continue
        tdir = ROOT / entry["path"]
        td = json.loads((tdir / "task.json").read_text())
        rd = json.loads((tdir / "rubric.json").read_text())
        p = g4_preds[tid]
        gr = grade_prediction(td, rd, p)
        if td["identifiability_level"] == "L1_identifiable" and td["subtask"] not in ("B2_sleight_of_hand", "B3_card_monte_sleight"):
            ic = bool(is_correct(samples_by_id[tid], p))
            if ic != gr["passed"]:
                mismatches += 1
            checked += 1
    print(f"  L1 grade_task.py vs eval_metrics.is_correct agreement: {checked - mismatches}/{checked} (mismatches={mismatches})")

    # Check prompt quality: duplicate/missing JSON instructions, weird chars
    bad_prompts = []
    for s in base_samples:
        qp = s["question_prompt"]
        if len(qp) < 80 or "json" not in qp.lower():
            bad_prompts.append((s["sample_id"], len(qp)))
    print(f"  Prompts missing JSON schema or <80 chars: {len(bad_prompts)} {bad_prompts[:5]}")

    # ------------------------------------------------------------------
    # VECTOR 6: PUBLIC RELEASE HYGIENE (INTERNAL LEAKS IN GIT REPO)
    # ------------------------------------------------------------------
    print("\n[VECTOR 6] Public Release Hygiene Audit (Internal Hostnames, Project IDs, Local Paths, Corp Refs)")
    patterns = {
        "internal_gcp_project": r"cloud" + r"-nas-260507",
        "internal_cloudtop_host": r"xinyulucas" + r"\.c\.googlers\.com",
        "local_user_path": r"/Users/" + r"xinyulucas",
        "internal_corp_site": r"moma\.corp\.google\.com|corp\.google\.com",
        "private_email": r"xinyulucas" + r"@google\.com|xinlucasyu1026" + r"@gmail\.com",
        "api_key_pattern": r"sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{30,}",
    }
    import subprocess
    tracked = subprocess.check_output(["git", "-C", str(ROOT), "ls-files"], text=True).splitlines()
    hits_by_cat: Dict[str, List[str]] = defaultdict(list)
    for rel in tracked:
        if rel.endswith((".mp4", ".png", ".wav", ".svg")) or rel.startswith("outputs/predictions/") or rel.startswith("outputs/ablation_"):
            continue
        fp = ROOT / rel
        if not fp.exists() or fp.stat().st_size > 2_000_000:
            continue
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        for cat, pat in patterns.items():
            if re.search(pat, txt):
                hits_by_cat[cat].append(rel)

    for cat in patterns:
        files = hits_by_cat[cat]
        status = "✅ CLEAN" if not files else f"🚨 FOUND in {len(files)} file(s)"
        print(f"  {cat:<24}: {status}")
        for f in files[:10]:
            print(f"     - {f}")
        if files:
            hard_failures.append(f"Public release hygiene leak ({cat}) in {len(files)} tracked file(s): {files[:3]}")

    if args.ci:
        if hard_failures:
            print("\n[GATE 6 RED-TEAM FAIL]:")
            for hf in hard_failures:
                print("  ERROR:", hf)
            raise SystemExit(1)
        print("\n[GATE 6 RED-TEAM PASS] 0 reward-hacking exploits, 0 binary/prompt leaks, 0 internal release leaks!")


if __name__ == "__main__":
    main()
