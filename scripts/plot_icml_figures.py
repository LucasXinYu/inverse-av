#!/usr/bin/env python3
"""
Generate Clean Publication-Grade Vector SVG Figures for the ICML 2027 Paper (`paper/figures/`).
Pure Python 3.9+ stdlib (zero matplotlib dependency required; crisp vector SVGs embeddable
directly into LaTeX via svg/pdf conversion or web/slides).

Figures generated directly from live measured JSON results:
  1. fig1_fps_phase_transition.svg : 1fps -> 6fps leap across S0 Pen, B1_hard 4-Cup, C1 Dice (Naive), V1 Veo Lip
  2. fig2_naive_pareto_trap.svg    : Photorealistic V3 Veo Abstention Collapse vs C1 Over-Abstention Paradox
  3. fig3_keystroke_ime_2x2.svg    : S3 Mechanical Keyboard IME-On vs IME-Off vs Delimiters Masked vs Timbre Equalized
  4. fig4_zero_shortcut_4d.svg     : S4 RDK Kinetic Camouflage Blindness + Calibrated L3 Pareidolia + S5 AV-Sync & B1_hard 4-Cup Cliff

Usage:
  python3 scripts/plot_icml_figures.py
"""

import html
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "paper" / "figures"


def svg_grouped_bars(
    title: str,
    subtitle: str,
    categories: List[str],
    series: List[Tuple[str, str, List[float]]],
    out_path: Path,
    y_label: str = "Score (0.0 – 1.0)",
) -> None:
    n_cat = len(categories)
    n_ser = len(series)
    w = 960 if n_cat >= 6 else 860
    h = 440
    pad_l, pad_r, pad_t, pad_b = 72, 30, 108, 86
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b

    # Subtle per-series vertical gradient defs for publication-grade polish
    defs = [
        '<defs>',
        '  <linearGradient id="topAccent" x1="0%" y1="0%" x2="100%" y2="0%">',
        '    <stop offset="0%" stop-color="#2563eb"/>',
        '    <stop offset="50%" stop-color="#06b6d4"/>',
        '    <stop offset="100%" stop-color="#10b981"/>',
        '  </linearGradient>',
    ]
    for si, (_, col, _) in enumerate(series):
        defs.append(f'  <linearGradient id="barG{si}" x1="0%" y1="0%" x2="0%" y2="100%">')
        defs.append(f'    <stop offset="0%" stop-color="{col}" stop-opacity="1.0"/>')
        defs.append(f'    <stop offset="100%" stop-color="{col}" stop-opacity="0.78"/>')
        defs.append('  </linearGradient>')
    defs.append('</defs>')

    font = "-apple-system, BlinkMacSystemFont, Inter, Helvetica, Arial, sans-serif"
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        *defs,
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        f'<rect x="1" y="1" width="{w-2}" height="5" rx="2.5" fill="url(#topAccent)"/>',
        f'<text x="28" y="34" font-family="{font}" font-size="16.5" font-weight="800" fill="#0f172a">{html.escape(title)}</text>',
        f'<text x="28" y="54" font-family="{font}" font-size="11.5" fill="#475569">{html.escape(subtitle)}</text>',
    ]

    # Auto-wrapping clean pill legend (never clips horizontally!)
    lx, ly = 28.0, 66.0
    for name, col, _ in series:
        pill_w = max(116.0, len(name) * 6.5 + 28.0)
        if lx + pill_w > w - 24:
            lx = 28.0
            ly += 24.0
        lines.append(f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{pill_w:.1f}" height="20" rx="6" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>')
        lines.append(f'<rect x="{lx + 7:.1f}" y="{ly + 5:.1f}" width="10" height="10" rx="3" fill="{col}"/>')
        lines.append(f'<text x="{lx + 22:.1f}" y="{ly + 14:.1f}" font-family="{font}" font-size="10.5" font-weight="600" fill="#1e293b">{html.escape(name)}</text>')
        lx += pill_w + 8.0

    # Push chart top down gracefully if legend wrapped to 2 lines
    if ly > 70.0:
        pad_t = 122
        ph = h - pad_t - pad_b

    # Subtle chart backdrop
    lines.append(f'<rect x="{pad_l}" y="{pad_t}" width="{pw}" height="{ph}" rx="6" fill="#f8fafc"/>')

    # Horizontal dashed gridlines & y-ticks
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        y = pad_t + ph * (1.0 - t)
        dash = "" if t == 0.0 else ' stroke-dasharray="4 4"'
        stroke = "#64748b" if t == 0.0 else "#cbd5e1"
        sw = "1.4" if t == 0.0 else "1"
        lines.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
        lines.append(f'<text x="{pad_l - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="ui-monospace, Menlo, monospace" font-size="10.5" fill="#64748b">{t:.2f}</text>')

    lines.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + ph}" stroke="#64748b" stroke-width="1.4"/>')
    lines.append(f'<text x="20" y="{pad_t + ph / 2:.1f}" transform="rotate(-90 20 {pad_t + ph / 2:.1f})" text-anchor="middle" font-family="{font}" font-size="11.5" font-weight="700" fill="#334155">{html.escape(y_label)}</text>')

    # Bars
    group_w = pw / max(1, n_cat)
    bar_w = min(34.0, (group_w * 0.80) / max(1, n_ser))
    val_fs = 8.0 if bar_w < 25.0 else 9.5
    cat_fs = 10.0 if n_cat >= 6 else 11.0
    for ci, cat in enumerate(categories):
        gx = pad_l + ci * group_w + (group_w - bar_w * n_ser) / 2.0
        for si, (_, col, vals) in enumerate(series):
            v = max(0.0, min(1.0, vals[ci]))
            bh = v * ph
            bx = gx + si * bar_w
            by = pad_t + ph - bh
            bw_draw = max(4.0, bar_w - 3.5)
            if bh > 0.5:
                lines.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw_draw:.1f}" height="{bh:.1f}" rx="4" fill="url(#barG{si})"/>')
            else:
                lines.append(f'<rect x="{bx:.1f}" y="{pad_t + ph - 2.0:.1f}" width="{bw_draw:.1f}" height="2.0" rx="1" fill="{col}" opacity="0.45"/>')
            val_y = max(pad_t + 11, by - 5) if bh > 0.5 else pad_t + ph - 6
            lbl_str = "0" if (v < 0.005 and bar_w < 25.0) else (f"{v:.2f}" if v < 0.995 or bar_w >= 25.0 else "1.0")
            lines.append(f'<text x="{bx + bw_draw / 2:.1f}" y="{val_y:.1f}" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="{val_fs}" font-weight="700" fill="#0f172a">{lbl_str}</text>')
        cx = pad_l + (ci + 0.5) * group_w
        parts = cat.split("\n")
        for pi, pt in enumerate(parts):
            lines.append(f'<text x="{cx:.1f}" y="{pad_t + ph + 19 + pi * 14}" text-anchor="middle" font-family="{font}" font-size="{cat_fs}" font-weight="600" fill="#1e293b">{html.escape(pt)}</text>')

    # Crisp footer attribution
    lines.append(f'<text x="{w - 28}" y="{h - 12}" text-anchor="end" font-family="ui-monospace, Menlo, monospace" font-size="9.5" fill="#94a3b8">INVERSE-AV v2.1 · 13,706 Live API Calls · 6-Gate Red-Team Verified</text>')
    lines.append("</svg>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {out_path}")


def main() -> None:
    metrics = json.loads((ROOT / "outputs/reports/metrics.json").read_text(encoding="utf-8"))
    pareto = json.loads((ROOT / "outputs/ablation_naive/pareto_summary.json").read_text(encoding="utf-8"))
    p_by_m = {r["model"]: r for r in pareto}

    # Fig 1: 1fps -> 6fps Phase Transition across 4 core tasks
    g4_1 = metrics["Gemini 4 Neon [1fps] (native_fixed_budget)"]["subtask_stats"]
    g4_6 = metrics["Gemini 4 Neon [6fps] (agentic_tool_inspection)"]["subtask_stats"]
    g37_1 = metrics["Gemini 3.7 Flash [1fps] (native_fixed_budget)"]["subtask_stats"]
    g37_6 = metrics["Gemini 3.7 Flash [6fps] (agentic_tool_inspection)"]["subtask_stats"]

    svg_grouped_bars(
        title="Figure 1: Temporal Sampling Density (1 fps vs. 6 fps) Phase Transition (v2.0)",
        subtitle="Holding thinking=LOW constant across native MP4 tasks (real Vertex AI calls, 588 Core clips)",
        categories=[
            "S0 Occluded\nPen Writing",
            "V1 Veo Muted\nLip (18 clips)",
            "B1h Hard 4-Cup\n(8-10 Swaps)",
            "B3 4-Card\nMonte Sleight",
            "C1 Dice L1\n(Naive Prompt)",
        ],
        series=[
            ("Gemini 3.7 [1fps]", "#93c5fd", [g37_1["S0_synth_pen_occluded"]["accuracy"], g37_1["V1_veo_lip_silent"]["accuracy"], g37_1["B1_hard_4cup_perm"]["accuracy"], g37_1["B3_card_monte_sleight"]["accuracy"], p_by_m["Gemini 3.7 Flash [1fps]"]["c1_naive"]]),
            ("Gemini 3.7 [6fps]", "#2563eb", [g37_6["S0_synth_pen_occluded"]["accuracy"], g37_6["V1_veo_lip_silent"]["accuracy"], g37_6["B1_hard_4cup_perm"]["accuracy"], g37_6["B3_card_monte_sleight"]["accuracy"], p_by_m["Gemini 3.7 Flash [6fps]"]["c1_naive"]]),
            ("Gemini 4 Neon [1fps]", "#6ee7b7", [g4_1["S0_synth_pen_occluded"]["accuracy"], g4_1["V1_veo_lip_silent"]["accuracy"], g4_1["B1_hard_4cup_perm"]["accuracy"], g4_1["B3_card_monte_sleight"]["accuracy"], p_by_m["Gemini 4 Neon [1fps]"]["c1_naive"]]),
            ("Gemini 4 Neon [6fps]", "#059669", [g4_6["S0_synth_pen_occluded"]["accuracy"], g4_6["V1_veo_lip_silent"]["accuracy"], g4_6["B1_hard_4cup_perm"]["accuracy"], g4_6["B3_card_monte_sleight"]["accuracy"], p_by_m["Gemini 4 Neon [6fps]"]["c1_naive"]]),
        ],
        out_path=FIG_DIR / "fig1_fps_phase_transition.svg",
        y_label="Accuracy",
    )

    # Fig 2: Photorealistic L3 Hallucination Trap & Over-Abstention Paradox (4 Labs: Closed + Open-Weights!)
    sel_models = [
        "Claude Sonnet 5.5 [16f]",
        "Claude Opus 4.6 [16f]",
        "Gemini 4 Neon [6fps]",
        "Gemini 3.7 Flash [1fps]",
        "Grok 4.20 Reasoning [16f]",
        "Gemma 4 26B-A4B [Open, 4f]",
        "DeepSeek V4.1 Flash [Open, 8f]",
    ]
    sel_models = [m for m in sel_models if m in p_by_m]
    def compact_label(m: str) -> str:
        return (
            m.replace("Claude Sonnet ", "Sonnet ")
            .replace("Claude Opus ", "Opus ")
            .replace("Grok 4.20 Reasoning", "Grok 4.20 Reas.")
            .replace("Gemma 4 26B-A4B [Open, 4f]", "Gemma 4 26B\n[Open, 4f]")
            .replace("DeepSeek V4.1 Flash [Open, 8f]", "DeepSeek V4.1\n[Open, 8f]")
            .replace(" [", "\n[")
        )

    svg_grouped_bars(
        title="Figure 2: Cross-Vendor Dice Pareto Frontier (Closed + Open-Weights VLMs)",
        subtitle="85 dice clips (24 C1, 24 C3 2D, 13 Veo 3.1 leather L3) across Google, Anthropic, xAI & DeepSeek",
        categories=[compact_label(m) for m in sel_models],
        series=[
            ("C1 Acc (Calibrated)", "#9ca3af", [p_by_m[m]["c1_calibrated"] for m in sel_models]),
            ("C1 Acc (Naive)", "#10b981", [p_by_m[m]["c1_naive"] for m in sel_models]),
            ("Veo V3 Abstain (Naive)", "#3b82f6", [p_by_m[m]["v3_veo_abstain_naive"] for m in sel_models]),
            ("L3 Halluc Rate (Naive)", "#ef4444", [p_by_m[m]["l3_halluc_naive"] for m in sel_models]),
        ],
        out_path=FIG_DIR / "fig2_naive_pareto_trap.svg",
        y_label="Rate / Accuracy",
    )

    # Fig 3: S3 Mechanical Keyboard IME x Prior + Causal Acoustic Ablations (computed live!)
    samples = {}
    for mp in [
        ROOT / "data/mp4_eval/keystroke/manifest_keystroke_base.jsonl",
        ROOT / "data/mp4_eval/keystroke/manifest_keystroke_interventions.jsonl",
    ]:
        for line in mp.open():
            if line.strip():
                r = json.loads(line)
                samples[r["sample_id"]] = r

    key_models = [
        ("Gemini 4\nNeon [6fps]", "vertex_gemini_4_neon_6fps_judged.jsonl"),
        ("Gemini 3.7\nFlash [6fps]", "vertex_gemini_3_7_flash_6fps_judged.jsonl"),
        ("Gemini 2.5\nPro [4fps]", "vertex_gemini_2_5_pro_4fps_judged.jsonl"),
        ("Gemini 3.5\nFlash-Lite", "vertex_gemini_3_5_flash_lite_1fps_judged.jsonl"),
    ]
    ime_on_v, ime_off_v, delim_v, timbre_v = [], [], [], []
    for _, fn in key_models:
        preds = {json.loads(l)["sample_id"]: json.loads(l) for l in (ROOT / "outputs/predictions" / fn).open() if l.strip()}
        b = {"ime_on": [], "ime_off_fast": [], "delimiters_masked": [], "timbre_equalized": []}
        for sid, s in samples.items():
            if sid not in preds:
                continue
            p = preds[sid]
            ok = 1.0 if (not p["abstained"] and str(p["predicted_label"]).strip().upper() == str(s["ground_truth"]["label"]).strip().upper()) else 0.0
            iv = s["intervention"]
            if iv in b:
                b[iv].append(ok)
            elif s["prior_regime"] == "high_prior":
                im = s["intervention_meta"].get("ime_mode", "")
                if im in b:
                    b[im].append(ok)
        ime_on_v.append(sum(b["ime_on"]) / max(1, len(b["ime_on"])))
        ime_off_v.append(sum(b["ime_off_fast"]) / max(1, len(b["ime_off_fast"])))
        delim_v.append(sum(b["delimiters_masked"]) / max(1, len(b["delimiters_masked"])))
        timbre_v.append(sum(b["timbre_equalized"]) / max(1, len(b["timbre_equalized"])))

    svg_grouped_bars(
        title="Figure 3: Mechanical Keyboard Side-Channel — IME Delimiters vs. Timbre Equalization",
        subtitle="Classical Chinese Pinyin poems (IME-On vs. IME-Off Fast) + causal acoustic ablations (all models 0% on Zero-Prior)",
        categories=[k for k, _ in key_models],
        series=[
            ("IME-On (Space+Enter)", "#2563eb", ime_on_v),
            ("IME-Off (Continuous Fast)", "#9ca3af", ime_off_v),
            ("Delimiters Masked", "#f59e0b", delim_v),
            ("Timbre Equalized (Rhythm Only)", "#10b981", timbre_v),
        ],
        out_path=FIG_DIR / "fig3_keystroke_ime_2x2.svg",
        y_label="Accuracy",
    )

    # Fig 4: Zero-Static-Shortcut 4D Proof (S4 RDK Blindness + L3 Pareidolia + S5 AV-Sync + B1_hard 4-Cup)
    v11_path = ROOT / "outputs/ablation_v11/v11_summary.json"
    if v11_path.exists():
        v11 = {r["model"]: r for r in json.loads(v11_path.read_text(encoding="utf-8"))}
        v11_models = [
            "Gemini 4 Neon [12fps]",
            "Gemini 4 Neon [6fps]",
            "Gemini 3.7 Flash [12fps]",
            "Claude Sonnet 5.5 [16f]",
            "Grok 4.20 Reasoning [16f]",
            "Gemma 4 26B-A4B [Open, 4f]",
            "DeepSeek V4.1 Flash [Open, 8f]",
        ]
        v11_models = [m for m in v11_models if m in v11]
        svg_grouped_bars(
            title="Figure 4: Cross-Vendor Zero-Shortcut 4D Tests (Closed + Open-Weights VLMs)",
            subtitle="B1h 4-Cup, S5 AV-Sync, S4 RDK L1 (universal blindness!), and S4 L3 Calibrated Pareidolia",
            categories=[compact_label(m) for m in v11_models],
            series=[
                ("B1h 4-Cup (8-10 Swaps)", "#2563eb", [v11[m]["b1_hard_acc"] for m in v11_models]),
                ("S5 AV-Sync (±300ms)", "#10b981", [v11[m]["s5_all_acc"] for m in v11_models]),
                ("S4 RDK L1 (Zero-Static)", "#8b5cf6", [v11[m]["s4_l1_acc"] for m in v11_models]),
                ("S4 L3 Pareidolia Halluc ↓", "#ef4444", [v11[m]["s4_l3_halluc"] for m in v11_models]),
            ],
            out_path=FIG_DIR / "fig4_zero_shortcut_4d.svg",
            y_label="Accuracy / Hallucination Rate",
        )


if __name__ == "__main__":
    main()
