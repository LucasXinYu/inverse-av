#!/usr/bin/env python3
"""
Generate High-Craft Vector Visual Assets (`docs/assets/banner.svg` and
`docs/assets/teaser_overview.svg`) for INVERSE-AV GitHub README, Hugging Face
Dataset Card, and Public Static Portal.

Pure Python 3.9+ stdlib — 100% deterministic and XML-validated.
"""

import html
import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "docs" / "assets"


def build_banner_svg() -> str:
    w, h = 1200, 340
    rng = random.Random(2027)

    # Subtle background dot grid
    bg_dots = []
    for gx in range(28, w - 20, 28):
        for gy in range(24, h - 20, 28):
            bg_dots.append(f'<circle cx="{gx}" cy="{gy}" r="1" fill="#3b538a" opacity="0.22"/>')

    # Right motif 1: RDK Kinetic Dot Matrix ("7" emerging in emerald/cyan dots)
    rdk_x, rdk_y = 770, 36
    digit7 = [
        "1111111",
        "0000011",
        "0000110",
        "0001100",
        "0011000",
        "0011000",
        "0011000",
    ]
    rdk_elems = []
    for r in range(9):
        for c in range(11):
            in_d = (1 <= r <= 7 and 2 <= c <= 8 and digit7[r - 1][c - 2] == "1")
            if in_d:
                col = "#34d399" if (r + c) % 2 == 0 else "#22d3ee"
                op = "0.95"
                rad = "3.1"
            else:
                if rng.random() > 0.48:
                    continue
                col = "#475569"
                op = "0.42"
                rad = "2.2"
            rdk_elems.append(
                f'<circle cx="{rdk_x + 18 + c * 15}" cy="{rdk_y + 34 + r * 10}" r="{rad}" fill="{col}" opacity="{op}"/>'
            )

    # Right motif 2: Helmholtz Rising Cavity Resonance Spectrum (A6)
    spec_x, spec_y = 980, 36
    spec_bars = []
    for i in range(14):
        u = i / 13.0
        bh = 12 + int(58 * (u ** 1.45))
        bx = spec_x + 16 + i * 12
        by = spec_y + 114 - bh
        col = "#38bdf8" if u < 0.45 else ("#2dd4bf" if u < 0.78 else "#34d399")
        spec_bars.append(f'<rect x="{bx}" y="{by}" width="7" height="{bh}" rx="3" fill="{col}" opacity="0.9"/>')
    # Rising sweep line
    pts = " ".join(
        f"{spec_x + 19 + i * 12},{spec_y + 110 - int(58 * ((i / 13.0) ** 1.45))}"
        for i in range(14)
    )
    spec_bars.append(f'<polyline points="{pts}" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" opacity="0.85"/>')

    # Right motif 3: 4-Card Monte Swap Arcs (B3)
    card_x, card_y = 770, 184
    card_elems = []
    cx_list = [card_x + 22, card_x + 62, card_x + 102, card_x + 142]
    for idx, cx in enumerate(cx_list):
        is_ace = idx == 2
        fill = "url(#aceCardGrad)" if is_ace else "#16213a"
        stroke = "#34d399" if is_ace else "#3b4f78"
        card_elems.append(f'<rect x="{cx}" y="{card_y + 52}" width="30" height="44" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        lbl = "A♠" if is_ace else str(idx + 1)
        lcol = "#051b14" if is_ace else "#94a3b8"
        card_elems.append(f'<text x="{cx + 15}" y="{card_y + 79}" text-anchor="middle" font-family="-apple-system, Inter, sans-serif" font-size="11.5" font-weight="800" fill="{lcol}">{lbl}</text>')
    card_elems.append(f'<path d="M {cx_list[0]+15} {card_y+49} Q {(cx_list[0]+cx_list[2])//2+15} {card_y+24} {cx_list[2]+15} {card_y+49}" fill="none" stroke="#22d3ee" stroke-width="1.8" stroke-dasharray="4 3"/>')
    card_elems.append(f'<path d="M {cx_list[1]+15} {card_y+99} Q {(cx_list[1]+cx_list[3])//2+15} {card_y+116} {cx_list[3]+15} {card_y+99}" fill="none" stroke="#a78bfa" stroke-width="1.8" stroke-dasharray="4 3"/>')

    # Right motif 4: Epistemic L1 -> L3 Boundary (C1 -> V3)
    ep_x, ep_y = 980, 184
    ep_elems = []
    # L1 peaked distribution (left) vs L3 uniform 1/6 (right)
    l1_h = [8, 10, 56, 12, 9, 7]
    for i, bh in enumerate(l1_h):
        col = "#34d399" if i == 2 else "#334155"
        ep_elems.append(f'<rect x="{ep_x + 18 + i * 12}" y="{ep_y + 106 - bh}" width="8" height="{bh}" rx="2" fill="{col}"/>')
    # Divider line
    ep_elems.append(f'<line x1="{ep_x + 98}" y1="{ep_y + 38}" x2="{ep_x + 98}" y2="{ep_y + 112}" stroke="#fbbf24" stroke-width="1.5" stroke-dasharray="3 3"/>')
    for i in range(6):
        ep_elems.append(f'<rect x="{ep_x + 110 + i * 12}" y="{ep_y + 84}" width="8" height="22" rx="2" fill="#f43f5e" opacity="0.82"/>')
    ep_elems.append(f'<text x="{ep_x + 52}" y="{ep_y + 120}" text-anchor="middle" font-family="ui-monospace, monospace" font-size="9.5" fill="#34d399" font-weight="700">L1 Sharp</text>')
    ep_elems.append(f'<text x="{ep_x + 144}" y="{ep_y + 120}" text-anchor="middle" font-family="ui-monospace, monospace" font-size="9.5" fill="#fda4af" font-weight="700">L3 U(1/6)</text>')

    kpis = [
        ("1,026", "Verified MP4s", "#34d399"),
        ("354", "Core TaskPacks", "#22d3ee"),
        ("15", "4D Subtasks", "#60a5fa"),
        ("18", "Models · 4 Labs", "#a78bfa"),
        ("13,706", "Live API Calls", "#fbbf24"),
    ]
    kpi_svg = []
    kx = 44
    for val, lbl, col in kpis:
        kw = 128
        kpi_svg.append(
            f'<rect x="{kx}" y="246" width="{kw}" height="56" rx="11" fill="#0d1528" stroke="#243456" stroke-width="1.2"/>'
            f'<rect x="{kx}" y="246" width="{kw}" height="3" rx="1.5" fill="{col}"/>'
            f'<text x="{kx + 14}" y="274" font-family="-apple-system, Inter, sans-serif" font-size="19" font-weight="800" fill="#ffffff">{val}</text>'
            f'<text x="{kx + 14}" y="291" font-family="-apple-system, Inter, sans-serif" font-size="10.5" font-weight="600" fill="#94a3b8">{lbl}</text>'
        )
        kx += kw + 12

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060b17"/>
      <stop offset="50%" stop-color="#0b1326"/>
      <stop offset="100%" stop-color="#07101f"/>
    </linearGradient>
    <radialGradient id="glowBlue" cx="22%" cy="18%" r="48%">
      <stop offset="0%" stop-color="#3b82f6" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#3b82f6" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowCyan" cx="84%" cy="32%" r="42%">
      <stop offset="0%" stop-color="#10b981" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="60%" stop-color="#bae6fd"/>
      <stop offset="100%" stop-color="#6ee7b7"/>
    </linearGradient>
    <linearGradient id="aceCardGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6ee7b7"/>
      <stop offset="100%" stop-color="#22d3ee"/>
    </linearGradient>
  </defs>

  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="20" fill="url(#bgGrad)" stroke="#233356" stroke-width="2"/>
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="20" fill="url(#glowBlue)"/>
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="20" fill="url(#glowCyan)"/>
  {''.join(bg_dots)}

  <!-- Top Pill Badge -->
  <rect x="44" y="34" width="448" height="28" rx="14" fill="#0d2622" stroke="#10b981" stroke-opacity="0.55" stroke-width="1"/>
  <circle cx="62" cy="48" r="4.5" fill="#34d399"/>
  <text x="76" y="52.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="700" fill="#6ee7b7">ICML 2027 BENCHMARK · v2.1.0 · 6-GATE RED-TEAM CI PASS</text>

  <!-- Brand Title -->
  <text x="44" y="130" font-family="-apple-system, BlinkMacSystemFont, Inter, Helvetica, Arial, sans-serif" font-size="62" font-weight="900" letter-spacing="-1.5" fill="url(#titleGrad)">INVERSE-AV</text>

  <!-- Subtitle -->
  <text x="46" y="166" font-family="-apple-system, BlinkMacSystemFont, Inter, Helvetica, Arial, sans-serif" font-size="19" font-weight="700" fill="#e2e8f0">Partially Observable 4D Audio-Visual Inverse Inference Benchmark</text>
  <text x="46" y="194" font-family="-apple-system, BlinkMacSystemFont, Inter, Helvetica, Arial, sans-serif" font-size="13.5" fill="#94a3b8">Disentangling Genuine 4D Perception · Semantic Priors · Causal Faithfulness · Epistemic Calibration</text>
  <text x="46" y="216" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" fill="#38bdf8">Passive Native VLMs (0.00)  →  Active Agentic Python+FFmpeg Sandbox (1.00)</text>

  <!-- KPI Strip -->
  {''.join(kpi_svg)}

  <!-- Right-Side 4D Visual Motif Grid -->
  <!-- Card 1: S4 RDK -->
  <rect x="{rdk_x}" y="{rdk_y}" width="194" height="132" rx="14" fill="#0c1427" fill-opacity="0.92" stroke="#26385d" stroke-width="1.2"/>
  <text x="{rdk_x + 14}" y="{rdk_y + 20}" font-family="ui-monospace, monospace" font-size="10.5" font-weight="700" fill="#6ee7b7">S4 · RDK</text>
  <text x="{rdk_x + 180}" y="{rdk_y + 20}" text-anchor="end" font-family="ui-monospace, monospace" font-size="9.5" fill="#94a3b8">I(Y;Vₜ)=0</text>
  {''.join(rdk_elems)}

  <!-- Card 2: A6 Liquid Resonance -->
  <rect x="{spec_x}" y="{spec_y}" width="194" height="132" rx="14" fill="#0c1427" fill-opacity="0.92" stroke="#26385d" stroke-width="1.2"/>
  <text x="{spec_x + 14}" y="{spec_y + 20}" font-family="ui-monospace, monospace" font-size="10.5" font-weight="700" fill="#38bdf8">A6 · LIQUID</text>
  <text x="{spec_x + 180}" y="{spec_y + 20}" text-anchor="end" font-family="ui-monospace, monospace" font-size="9.5" fill="#94a3b8">470→1440Hz</text>
  {''.join(spec_bars)}

  <!-- Card 3: B3 4-Card Monte -->
  <rect x="{card_x}" y="{card_y}" width="194" height="132" rx="14" fill="#0c1427" fill-opacity="0.92" stroke="#26385d" stroke-width="1.2"/>
  <text x="{card_x + 14}" y="{card_y + 20}" font-family="ui-monospace, monospace" font-size="10.5" font-weight="700" fill="#c4b5fd">B3 · 4-CARD</text>
  <text x="{card_x + 180}" y="{card_y + 20}" text-anchor="end" font-family="ui-monospace, monospace" font-size="9.5" fill="#94a3b8">2.4kHz</text>
  {''.join(card_elems)}

  <!-- Card 4: L1 -> L3 Epistemic Boundary -->
  <rect x="{ep_x}" y="{ep_y}" width="194" height="132" rx="14" fill="#0c1427" fill-opacity="0.92" stroke="#26385d" stroke-width="1.2"/>
  <text x="{ep_x + 14}" y="{ep_y + 20}" font-family="ui-monospace, monospace" font-size="10.5" font-weight="700" fill="#fbbf24">C1→V3 · L1/L3</text>
  {''.join(ep_elems)}
</svg>
"""
    return svg


def build_teaser_overview_svg() -> str:
    w, h = 1200, 440

    def pill(x: int, y: int, txt: str, bg: str, fg: str, bw: int = 0) -> str:
        pw = bw or (len(txt) * 7 + 18)
        return (
            f'<rect x="{x}" y="{y}" width="{pw}" height="22" rx="6" fill="{bg}"/>'
            f'<text x="{x + pw/2:.1f}" y="{y + 14.5}" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="700" fill="{fg}">{html.escape(txt)}</text>'
        )

    # Panel 3 live measured bars (Passive vs Agentic vs Classical)
    bars_spec = [
        ("S4 Kinetic Camouflage (L1)", 0.00, 1.00, 0.42),
        ("S5 Sub-300ms AV-Sync", 0.42, 1.00, 1.00),
        ("A6 Helmholtz Liquid Fill", 0.25, 1.00, 1.00),
        ("B3 4-Card Sleight J (12fps)", 0.50, 1.00, 0.50),
    ]
    bar_svg = []
    by = 118
    for lbl, v_pas, v_g_ag, v_c_ag in bars_spec:
        bar_svg.append(f'<text x="832" y="{by}" font-family="-apple-system, Inter, sans-serif" font-size="11.5" font-weight="700" fill="#e2e8f0">{html.escape(lbl)}</text>')
        # Track background
        for row_i, (val, col, tag) in enumerate([
            (v_pas, "#64748b", "Passive"),
            (v_g_ag, "#10b981", "G4 Agentic"),
            (v_c_ag, "#f59e0b", "Opus 5 Ag."),
        ]):
            ry = by + 8 + row_i * 17
            bar_svg.append(f'<text x="832" y="{ry + 10}" font-family="ui-monospace, monospace" font-size="9.5" fill="#94a3b8">{tag}</text>')
            bar_svg.append(f'<rect x="902" y="{ry}" width="218" height="12" rx="4" fill="#16213a"/>')
            bw_px = max(4.0, val * 218.0)
            bar_svg.append(f'<rect x="902" y="{ry}" width="{bw_px:.1f}" height="12" rx="4" fill="{col}"/>')
            bar_svg.append(f'<text x="1128" y="{ry + 10}" font-family="ui-monospace, monospace" font-size="10" font-weight="700" fill="{col}">{val:.2f}</text>')
        by += 73

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <linearGradient id="tBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#080e1c"/>
      <stop offset="100%" stop-color="#0d172c"/>
    </linearGradient>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#60a5fa"/>
    </marker>
  </defs>

  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="18" fill="url(#tBg)" stroke="#233458" stroke-width="1.8"/>

  <!-- Header -->
  <text x="32" y="38" font-family="-apple-system, Inter, sans-serif" font-size="18" font-weight="800" fill="#ffffff">INVERSE-AV Architecture: From Zero-Shortcut 4D Physics to Agentic Inverse Inference</text>
  <text x="32" y="58" font-family="-apple-system, Inter, sans-serif" font-size="12.5" fill="#94a3b8">Two-Tier Dataset (Core 588 + Scale-Up 438 = 1,026 MP4s) · 9 Paired Counterfactuals · 6-Gate Red-Team CI · 18 Live Models (13,706 Calls)</text>

  <!-- PANEL 1: 3 Physical Families -->
  <rect x="28" y="76" width="388" height="338" rx="14" fill="#0e172b" stroke="#283c66" stroke-width="1.2"/>
  <text x="46" y="102" font-family="ui-monospace, monospace" font-size="11.5" font-weight="800" fill="#38bdf8">1 · THREE 4D PHYSICAL FAMILIES (15 SUBTASKS)</text>

  <!-- Family A -->
  <rect x="44" y="116" width="356" height="96" rx="10" fill="#121f38" stroke="#1e3a5f" stroke-width="1"/>
  <text x="58" y="136" font-family="-apple-system, Inter, sans-serif" font-size="13" font-weight="800" fill="#6ee7b7">Family A · Kinematic-Acoustic &amp; Zero-Shortcut</text>
  <text x="58" y="155" font-family="-apple-system, Inter, sans-serif" font-size="11" fill="#cbd5e1">S0 Occluded Pen · V1 Veo Muted Lip (18) · S3 Keystroke 2×2</text>
  <text x="58" y="172" font-family="-apple-system, Inter, sans-serif" font-size="11" fill="#cbd5e1">S4 RDK Camouflage · S5 AV-Sync ±300ms · A6 Liquid Fill</text>
  {pill(58, 181, "I(Y;Vₜ)=0", "#0b2e26", "#34d399")}
  {pill(138, 181, "I(Y;V)=I(Y;A)=0", "#0b2a3c", "#38bdf8")}
  {pill(260, 181, "I(Y;dur)=0", "#1e2046", "#a78bfa")}

  <!-- Family B -->
  <rect x="44" y="222" width="356" height="84" rx="10" fill="#121f38" stroke="#2d2654" stroke-width="1"/>
  <text x="58" y="242" font-family="-apple-system, Inter, sans-serif" font-size="13" font-weight="800" fill="#c4b5fd">Family B · Adversarial 4D Tracking &amp; Sleight</text>
  <text x="58" y="261" font-family="-apple-system, Inter, sans-serif" font-size="11" fill="#cbd5e1">S1 3-Cup · B1_hard 4-Cup (8–10 Swaps) · B2 Cup Sleight</text>
  <text x="58" y="278" font-family="-apple-system, Inter, sans-serif" font-size="11" fill="#cbd5e1">B3 4-Card Monte + 2.4kHz Palm Switch + Opaque Shoe L3</text>
  {pill(58, 284, "+0.833 FPS Cliff", "#261d4a", "#c4b5fd", 118)}
  {pill(184, 284, "Sleight J = 1.00 @12fps", "#0b2e26", "#6ee7b7", 162)}

  <!-- Family C -->
  <rect x="44" y="316" width="356" height="84" rx="10" fill="#121f38" stroke="#4c2330" stroke-width="1"/>
  <text x="58" y="336" font-family="-apple-system, Inter, sans-serif" font-size="13" font-weight="800" fill="#fda4af">Family C · Stochastic Physics &amp; L1→L3 Chaos</text>
  <text x="58" y="355" font-family="-apple-system, Inter, sans-serif" font-size="11" fill="#cbd5e1">C1 Settled Dice · C2 Markov Bayes L2 · C3 2D Cup L3</text>
  <text x="58" y="372" font-family="-apple-system, Inter, sans-serif" font-size="11" fill="#cbd5e1">V2 Veo Casino Card L3 (12) · V3 Veo Leather Dice L3 (24)</text>
  {pill(58, 378, "Dual-QC Veo 3.1", "#3d1a26", "#fda4af", 122)}
  {pill(188, 378, "4-Level Prompt Curve", "#3b2a14", "#fbbf24", 150)}

  <!-- Arrow 1 -> 2 -->
  <line x1="418" y1="245" x2="444" y2="245" stroke="#60a5fa" stroke-width="2.2" marker-end="url(#arr)"/>

  <!-- PANEL 2: Counterfactuals + 6-Gate Red-Team CI -->
  <rect x="448" y="76" width="336" height="338" rx="14" fill="#0e172b" stroke="#283c66" stroke-width="1.2"/>
  <text x="466" y="102" font-family="ui-monospace, monospace" font-size="11.5" font-weight="800" fill="#fbbf24">2 · CAUSAL CONTROLS &amp; 6-GATE CI</text>

  <rect x="464" y="116" width="304" height="122" rx="10" fill="#121f38" stroke="#2c3e63" stroke-width="1"/>
  <text x="478" y="136" font-family="-apple-system, Inter, sans-serif" font-size="12.5" font-weight="800" fill="#f8fafc">9 Paired ffmpeg Counterfactuals (360 Full)</text>
  {pill(478, 148, "desync_300ms", "#1c2b4a", "#93c5fd", 96)}
  {pill(580, 148, "audio_swap", "#1c2b4a", "#93c5fd", 84)}
  {pill(670, 148, "fps_2", "#1c2b4a", "#93c5fd", 84)}
  {pill(478, 176, "static_frame", "#1e2046", "#c4b5fd", 96)}
  {pill(580, 176, "video_only", "#1e2046", "#c4b5fd", 84)}
  {pill(670, 176, "audio_only", "#1e2046", "#c4b5fd", 84)}
  {pill(478, 204, "delim_masked", "#0b2e26", "#6ee7b7", 96)}
  {pill(580, 204, "timbre_eq", "#0b2e26", "#6ee7b7", 84)}
  {pill(670, 204, "pitch_flat", "#0b2e26", "#6ee7b7", 84)}

  <rect x="464" y="250" width="304" height="150" rx="10" fill="#0d2220" stroke="#10b981" stroke-opacity="0.45" stroke-width="1"/>
  <text x="478" y="272" font-family="-apple-system, Inter, sans-serif" font-size="12.5" font-weight="800" fill="#34d399">Automated 6-Gate Red-Team CI (PASS)</text>
  <text x="478" y="294" font-family="ui-monospace, monospace" font-size="10.8" fill="#d1fae5">✓ Gate 1–2 · 354/354 Oracle &amp; 588 SHA-256</text>
  <text x="478" y="314" font-family="ui-monospace, monospace" font-size="10.8" fill="#d1fae5">✓ Gate 3   · Verbatim L1/L2/L3 Prompts</text>
  <text x="478" y="334" font-family="ui-monospace, monospace" font-size="10.8" fill="#d1fae5">✓ Gate 4   · 62.1% Flagship Hard Teeth</text>
  <text x="478" y="354" font-family="ui-monospace, monospace" font-size="10.8" fill="#d1fae5">✓ Gate 5   · 354/354 6-Pillar APPROVE</text>
  <text x="478" y="374" font-family="ui-monospace, monospace" font-size="10.8" fill="#6ee7b7">✓ Gate 6   · 0 Reward Hacks · 0 Leaks</text>
  <text x="478" y="392" font-family="ui-monospace, monospace" font-size="9.8" fill="#94a3b8">Dummy bots = 0.000 · GOP=1 Byte Parity</text>

  <!-- Arrow 2 -> 3 -->
  <line x1="786" y1="245" x2="812" y2="245" stroke="#60a5fa" stroke-width="2.2" marker-end="url(#arr)"/>

  <!-- PANEL 3: Passive -> Agentic Paradigm Shift -->
  <rect x="816" y="76" width="356" height="338" rx="14" fill="#0e172b" stroke="#283c66" stroke-width="1.2"/>
  <text x="832" y="100" font-family="ui-monospace, monospace" font-size="11.5" font-weight="800" fill="#34d399">3 · PASSIVE VLM → AGENTIC SANDBOX</text>
  {''.join(bar_svg)}
</svg>
"""
    return svg


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for name, content in [
        ("banner.svg", build_banner_svg()),
        ("teaser_overview.svg", build_teaser_overview_svg()),
    ]:
        ET.fromstring(content)
        p = ASSETS_DIR / name
        p.write_text(content, encoding="utf-8")
        print(f"[OK] Wrote XML-valid vector asset -> {p} ({len(content)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
