#!/usr/bin/env python3
"""
Generate Publication-Grade Vector Figure 7 (`paper/figures/fig7_real_camera_transfer.svg`)
from `outputs/predictions_real/real_camera_summary.json`.
"""

import html
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_PATH = ROOT / "outputs/predictions_real/real_camera_summary.json"
OUT_SVG = ROOT / "paper/figures/fig7_real_camera_transfer.svg"

MODEL_PALETTE = [
    ("Gemini 4 Neon [6fps]", "G4 Neon 6fps", "#2563eb"),
    ("Gemini 4 Neon [1fps]", "G4 Neon 1fps", "#93c5fd"),
    ("Gemini 3.7 Flash [6fps]", "G3.7 Flash 6fps", "#06b6d4"),
    ("Gemini 2.5 Pro [4fps]", "G2.5 Pro 4fps", "#0d9488"),
    ("Qwen3-Omni-30B-A3B [Native AV]", "Qwen3-Omni 30B", "#7c3aed"),
    ("Claude Opus 5 [16f]", "Claude Opus 5*", "#d97706"),
    ("Claude Sonnet 5.5 [16f]", "Sonnet 5.5*", "#f59e0b"),
    ("DeepSeek V4.1 Flash [Open, 8f]", "DeepSeek V4.1*", "#64748b"),
]

GROUPS = [
    ("r1_acc", "R1 · Real Cups", "Perception Test", 0.333),
    ("r2_acc", "R2 · Muted Lip", "GRID (0.4% ch.)", 0.004),
    ("r3_acc", "R3 · Opaque Pour", "Sound-of-Water", 0.250),
    ("r4_acc", "R4 · AV-Sync", "±250ms Real", 0.333),
    ("r5_acc", "R5 · Water Temp", "Hot/Cold/NoPour", 0.333),
    ("overall_acc", "Overall (120)", "5 Real Subtasks", 0.251),
]


def build_svg(summary: Dict[str, Any]) -> str:
    by_name = {r["model"]: r for r in summary.get("models", [])}
    active = [(m, lbl, col) for (m, lbl, col) in MODEL_PALETTE if m in by_name]
    if not active:
        raise RuntimeError("No evaluated real-camera models found in summary!")

    w, h = 920, 470
    plot_x0, plot_x1 = 62, 892
    plot_y0, plot_y1 = 108, 372
    plot_w = plot_x1 - plot_x0
    plot_h = plot_y1 - plot_y0

    parts: List[str] = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">')
    parts.append("""<defs>
  <linearGradient id="topAccent7" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#2563eb"/>
    <stop offset="50%" stop-color="#7c3aed"/>
    <stop offset="100%" stop-color="#dc2626"/>
  </linearGradient>
</defs>""")
    parts.append(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>')
    parts.append(f'<rect x="1" y="1" width="{w-2}" height="5" rx="2.5" fill="url(#topAccent7)"/>')

    n_m = len(summary.get("models", []))
    parts.append(
        f'<text x="26" y="34" font-family="-apple-system, Inter, sans-serif" font-size="16.5" font-weight="800" fill="#0f172a">'
        f'Figure 7 · Tier 3 100% Real-Camera Validation Across 5 Labs (120 Clips, R1–R5)</text>'
    )
    parts.append(
        f'<text x="26" y="54" font-family="-apple-system, Inter, sans-serif" font-size="11.5" fill="#475569">'
        f'Open-licensed real indoor cameras (Perception Test, Sheffield GRID, Oxford Sound-of-Water 50) · {n_m} live models evaluated · *Vision-Only models lack audio on R3–R5</text>'
    )

    # Legend row
    lx = 26
    ly = 72
    for idx, (_, lbl, col) in enumerate(active):
        parts.append(f'<rect x="{lx}" y="{ly}" width="11" height="11" rx="2.5" fill="{col}"/>')
        parts.append(f'<text x="{lx + 15}" y="{ly + 9.5}" font-family="-apple-system, Inter, sans-serif" font-size="10.5" font-weight="600" fill="#334155">{html.escape(lbl)}</text>')
        lx += max(88, len(lbl) * 6.5 + 24)

    # Horizontal gridlines (0.0 to 1.0)
    for tick in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        y = plot_y1 - tick * plot_h
        stroke = "#cbd5e1" if tick == 0.0 else "#e2e8f0"
        dash = "" if tick == 0.0 else ' stroke-dasharray="3,3"'
        parts.append(f'<line x1="{plot_x0}" y1="{y:.1f}" x2="{plot_x1}" y2="{y:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>')
        parts.append(f'<text x="{plot_x0 - 8}" y="{y + 4:.1f}" text-anchor="end" font-family="ui-monospace, monospace" font-size="10" fill="#64748b">{tick:.1f}</text>')

    # Grouped bars
    n_g = len(GROUPS)
    grp_w = plot_w / n_g
    inner_pad = 12.0
    usable_w = grp_w - 2 * inner_pad
    bar_gap = 2.0
    bar_w = max(8.0, (usable_w - bar_gap * (len(active) - 1)) / len(active))

    for gi, (key, title, sub, chance) in enumerate(GROUPS):
        gx0 = plot_x0 + gi * grp_w
        if gi == n_g - 1:
            parts.append(f'<rect x="{gx0 + 3:.1f}" y="{plot_y0 - 4}" width="{grp_w - 6:.1f}" height="{plot_h + 8}" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="4,3"/>')

        # Chance line inside group
        cy = plot_y1 - chance * plot_h
        parts.append(f'<line x1="{gx0 + inner_pad - 2:.1f}" y1="{cy:.1f}" x2="{gx0 + grp_w - inner_pad + 2:.1f}" y2="{cy:.1f}" stroke="#ef4444" stroke-width="1.3" stroke-dasharray="4,2"/>')

        for mi, (mname, _, col) in enumerate(active):
            val = float(by_name[mname].get(key) or 0.0)
            bx = gx0 + inner_pad + mi * (bar_w + bar_gap)
            bh = max(2.0, val * plot_h)
            by = plot_y1 - bh
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2.5" fill="{col}" fill-opacity="0.92"/>')
            if val >= 0.04 or mi == 0:
                vtxt = f"{val:.2f}".lstrip("0") if val < 1.0 else "1.0"
                parts.append(
                    f'<text x="{bx + bar_w / 2:.1f}" y="{by - 4:.1f}" text-anchor="middle" '
                    f'font-family="ui-monospace, monospace" font-size="8.2" font-weight="700" fill="{col}">{vtxt}</text>'
                )

        # Group label
        cx = gx0 + grp_w / 2
        parts.append(f'<text x="{cx:.1f}" y="{plot_y1 + 19}" text-anchor="middle" font-family="-apple-system, Inter, sans-serif" font-size="11.5" font-weight="700" fill="#0f172a">{html.escape(title)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{plot_y1 + 34}" text-anchor="middle" font-family="-apple-system, Inter, sans-serif" font-size="9.8" fill="#64748b">{html.escape(sub)}</text>')

    # Footer caption bar
    parts.append(
        f'<line x1="26" y1="422" x2="894" y2="422" stroke="#e2e8f0" stroke-width="1"/>'
    )
    parts.append(
        '<line x1="26" y1="440" x2="46" y2="440" stroke="#ef4444" stroke-width="1.5" stroke-dasharray="4,2"/>'
        '<text x="52" y="444" font-family="-apple-system, Inter, sans-serif" font-size="10.5" fill="#475569">'
        'Red dashed lines = Uniform random chance baseline per subtask (R1/R4/R5: 0.333 · R3: 0.250 · R2: 0.004).</text>'
    )
    parts.append("</svg>")
    svg = "\n".join(parts)
    ET.fromstring(svg)
    return svg


def main() -> None:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    svg = build_svg(summary)
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(svg, encoding="utf-8")
    print(f"[OK] Wrote XML-valid Figure 7 -> {OUT_SVG} ({len(svg)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
