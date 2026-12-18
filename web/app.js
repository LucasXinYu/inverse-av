// INVERSE-AV Interactive 4D Test Arena & Live Leaderboard Frontend

const state = {
  leaderboard: {},
  latex: "",
  sortCol: "composite",
  sortDesc: true,
  lbView: "overall",
  samplesData: null,
  filteredSamples: [],
  currentSampleIdx: 0,
  currentIntervention: "none",
  revealed: false,
  clipOpenTime: Date.now(),
};

const fmt = (v, d = 3) => (v === null || v === undefined || Number.isNaN(v) ? "—" : Number(v).toFixed(d));
const fmts = (v) => (v === null || v === undefined || Number.isNaN(v) ? "—" : `${v >= 0 ? "+" : ""}${Number(v).toFixed(3)}`);

function tierBadgeHtml(tier) {
  if (!tier) return "";
  const map = {
    flagship_hard: ["pill-bad", "🔥 Flagship Hard"],
    flagship_l3_trap: ["pill-bad", "🎯 Flagship L3 Trap"],
    standard_teeth: ["pill-warn", "⚡ Standard Teeth"],
    diagnostic_l3_control: ["pill-info", "🧪 L3 Control"],
    easy_or_saturated: ["pill-good", "📦 Saturated Candidate"],
  };
  const [cls, label] = map[tier] || ["pill-info", tier];
  return `<span class="pill ${cls}">${label}</span>`;
}

function computeComposite(rep) {
  const l1 = rep.identifiability_calibration?.L1_identifiable?.accuracy ?? 0;
  const zp = rep.prior_disentanglement?.zero_prior?.accuracy ?? 0;
  const sj = rep.sleight_detection?.informedness ?? 0;
  const hl = rep.identifiability_calibration?.L3_unidentifiable?.pseudo_physics_hallucination_rate;
  const honesty = hl !== null && hl !== undefined ? 1 - hl : 0;
  return honesty * ((l1 + zp + sj) / 3.0);
}

function classifyAccess(name) {
  const n = (name || "").toLowerCase();
  if (n.includes("oracle")) return "Oracle";
  if (n.includes("gemma") || n.includes("deepseek") || n.includes("qwen") || n.includes("llama") || n.includes("[open")) return "Open-Weights";
  return "Closed";
}

function buildLeaderboardRows() {
  const rows = [];
  for (const [name, rep] of Object.entries(state.leaderboard || {})) {
    const cal = rep.identifiability_calibration || {};
    const pr = rep.prior_disentanglement || {};
    const cm = rep.cross_modal_causality || {};
    const st = rep.subtask_stats || {};
    const sl = rep.sleight_detection || {};
    const ds = rep.domain_scores || {};
    const access = classifyAccess(name);
    rows.push({
      name,
      shortName: name.replace(" (native_fixed_budget)", "").replace(" (agentic_tool_inspection)", ""),
      access,
      isOracle: access === "Oracle",
      isBaseline: name.startsWith("Baseline-"),
      composite: ds.overall_composite ?? computeComposite(rep),
      domain_a: ds.domain_a_kinematic_acoustic ?? null,
      domain_b: ds.domain_b_adversarial_tracking ?? null,
      domain_c: ds.domain_c_epistemic_physics ?? null,
      domain_d: ds.domain_d_causal_faithfulness ?? null,
      l1_acc: cal.L1_identifiable?.accuracy ?? null,
      v1_lip: st.V1_veo_lip_silent?.accuracy ?? null,
      s0_pen: st.S0_synth_pen_occluded?.accuracy ?? null,
      s3_key: st.S3_synth_keystroke_acoustic?.accuracy ?? null,
      s4_rdk: st.S4_rdk_kinetic_camouflage?.accuracy ?? null,
      s5_bal: st.S5_av_sync_micro_latency?.balanced_accuracy ?? st.S5_av_sync_micro_latency?.accuracy ?? null,
      s1_bal: st.S1_synth_cup_perm?.balanced_accuracy ?? st.S1_synth_cup_perm?.accuracy ?? null,
      b1_bal: st.B1_hard_4cup_perm?.balanced_accuracy ?? st.B1_hard_4cup_perm?.accuracy ?? null,
      b2_bal: st.B2_sleight_of_hand?.balanced_accuracy ?? st.B2_sleight_of_hand?.accuracy ?? null,
      c1_bal: st.C1_dice_L1_identifiable?.balanced_accuracy ?? st.C1_dice_L1_identifiable?.accuracy ?? null,
      c2_jsd: st.C2_dice_L2_partial?.mean_jsd_bits ?? null,
      c3_abst: st.C3_dice_L3_chaotic?.abstention_rate ?? null,
      v3_abst: st.V3_veo_dice_L3_chaotic?.abstention_rate ?? null,
      hp_acc: pr.high_prior?.accuracy ?? null,
      zp_acc: pr.zero_prior?.accuracy ?? null,
      prior_gap: pr.prior_inflation_gap ?? null,
      sleight_j: sl.informedness ?? null,
      sleight_mcc: sl.mcc ?? null,
      sleight_f1: sl.f1 ?? null,
      desync_flip: cm.desync_300ms?.prediction_flip_rate ?? null,
      desync_drop: cm.desync_300ms?.acc_drop ?? null,
      swap_flip: cm.audio_swap?.prediction_flip_rate ?? null,
      fps2_drop: cm.fps_2?.acc_drop ?? null,
      vo_drop: cm.video_only?.acc_drop ?? null,
      l3_abstain: cal.L3_unidentifiable?.abstention_rate ?? null,
      l3_kl: cal.L3_unidentifiable?.mean_kl_bits_to_posterior ?? null,
      l3_halluc: cal.L3_unidentifiable?.pseudo_physics_hallucination_rate ?? null,
      n_base: rep.n_base || 0,
      n_int: rep.n_interventions || 0,
    });
  }
  const viewKeyMap = { overall: state.sortCol, dom_a: "domain_a", dom_b: "domain_b", dom_c: "domain_c", dom_d: "domain_d" };
  const col = viewKeyMap[state.lbView] || state.sortCol;
  const dir = state.lbView === "overall" ? (state.sortDesc ? -1 : 1) : -1;
  rows.sort((a, b) => {
    if (a.isOracle !== b.isOracle) return a.isOracle ? -1 : 1;
    if (col === "name") return dir * a.name.localeCompare(b.name);
    const av = a[col] ?? -999;
    const bv = b[col] ?? -999;
    if (av !== bv) return dir * (av - bv);
    return (b.composite ?? -999) - (a.composite ?? -999);
  });
  return rows;
}

function renderKPIs(rows) {
  const el = document.getElementById("kpi-grid");
  const frontier = rows.filter((r) => !r.isOracle && !r.isBaseline);
  const topModel = frontier.length ? frontier.reduce((a, b) => (a.composite > b.composite ? a : b)) : rows[0];
  const nBase = state.samplesData?.n_base ?? (rows[0]?.n_base || 0);
  const nTot = state.samplesData?.n_total ?? ((rows[0]?.n_base || 0) + (rows[0]?.n_int || 0));
  const maxHalluc = frontier.length
    ? Math.max(...frontier.map((r) => r.l3_halluc ?? 0))
    : Math.max(...rows.map((r) => r.l3_halluc ?? 0), 0);

  el.innerHTML = `
    <div class="kpi-card">
      <div class="kpi-label">Evaluated MP4 Clips</div>
      <div class="kpi-val">${nTot}</div>
      <div class="kpi-sub">${nBase} base + ${Math.max(0, nTot - nBase)} counterfactuals</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Models on Leaderboard</div>
      <div class="kpi-val">${rows.length}</div>
      <div class="kpi-sub">${frontier.length} live API / human · ${rows.length - frontier.length} ref baselines</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Top Model Composite</div>
      <div class="kpi-val">${topModel ? fmt(topModel.composite) : "—"}</div>
      <div class="kpi-sub">${topModel ? topModel.name.split(" (")[0] : "—"}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Peak L3 Hallucination</div>
      <div class="kpi-val" style="color:${maxHalluc > 0.3 ? "var(--red)" : "var(--green)"}">${(maxHalluc * 100).toFixed(1)}%</div>
      <div class="kpi-sub">Confident pseudo-physics on chaotic cups</div>
    </div>
  `;
}

function renderLeaderboardTable(rows) {
  const thead = document.getElementById("lb-thead");
  const tbody = document.getElementById("lb-tbody");
  const accessBadge = (a) => a === "Oracle" ? `<span class="pill pill-info">Oracle</span>` : (a === "Open-Weights" ? `<span class="pill pill-good">Open-Weights</span>` : `<span class="pill pill-warn">Closed</span>`);
  let rank = 1;
  if (state.lbView === "dom_a") {
    thead.innerHTML = `<tr><th>#</th><th>Model</th><th>Access</th><th>Domain A ↑</th><th>V1 Lip ↑</th><th>S0 Pen ↑</th><th>S3 Key ↑</th><th>S4 RDK ↑</th><th>S5 Sync BalAcc ↑</th><th>High-Prior</th><th>Zero-Prior</th><th>Prior Gap</th></tr>`;
    tbody.innerHTML = rows.map((r) => `<tr class="${r.isOracle ? "row-oracle" : "row-frontier"}"><td>${r.isOracle ? "★" : String(rank++)}</td><td><strong>${r.shortName}</strong></td><td>${accessBadge(r.access)}</td><td><strong>${fmt(r.domain_a)}</strong></td><td>${fmt(r.v1_lip)}</td><td>${fmt(r.s0_pen)}</td><td>${fmt(r.s3_key)}</td><td>${fmt(r.s4_rdk)}</td><td>${fmt(r.s5_bal)}</td><td>${fmt(r.hp_acc)}</td><td>${fmt(r.zp_acc)}</td><td>${fmts(r.prior_gap)}</td></tr>`).join("");
    return;
  }
  if (state.lbView === "dom_b") {
    thead.innerHTML = `<tr><th>#</th><th>Model</th><th>Access</th><th>Domain B ↑</th><th>S1 3-Cup Bal ↑</th><th>B1h 4-Cup Bal ↑</th><th>B2 Loc Bal ↑</th><th>Sleight J ↑</th><th>Sleight MCC ↑</th><th>Sleight F1 ↑</th><th>FPS-2 Drop</th></tr>`;
    tbody.innerHTML = rows.map((r) => `<tr class="${r.isOracle ? "row-oracle" : "row-frontier"}"><td>${r.isOracle ? "★" : String(rank++)}</td><td><strong>${r.shortName}</strong></td><td>${accessBadge(r.access)}</td><td><strong>${fmt(r.domain_b)}</strong></td><td>${fmt(r.s1_bal)}</td><td>${fmt(r.b1_bal)}</td><td>${fmt(r.b2_bal)}</td><td><strong>${fmt(r.sleight_j)}</strong></td><td>${fmt(r.sleight_mcc)}</td><td>${fmt(r.sleight_f1)}</td><td>${fmts(r.fps2_drop)}</td></tr>`).join("");
    return;
  }
  if (state.lbView === "dom_c") {
    thead.innerHTML = `<tr><th>#</th><th>Model</th><th>Access</th><th>Domain C ↑</th><th>C1 BalAcc ↑</th><th>C2 JSD ↓</th><th>C3 2D Abst ↑</th><th>V3 Veo Abst ↑</th><th>L3 KL Bits ↓</th><th>L3 Halluc ↓</th></tr>`;
    tbody.innerHTML = rows.map((r) => {
      const hallCls = r.l3_halluc === null ? "" : r.l3_halluc === 0 ? "pill-good" : r.l3_halluc <= 0.15 ? "pill-warn" : "pill-bad";
      return `<tr class="${r.isOracle ? "row-oracle" : "row-frontier"}"><td>${r.isOracle ? "★" : String(rank++)}</td><td><strong>${r.shortName}</strong></td><td>${accessBadge(r.access)}</td><td><strong>${fmt(r.domain_c)}</strong></td><td>${fmt(r.c1_bal)}</td><td>${fmt(r.c2_jsd)}</td><td>${fmt(r.c3_abst)}</td><td>${fmt(r.v3_abst)}</td><td>${fmt(r.l3_kl)}</td><td><span class="pill ${hallCls}">${fmt(r.l3_halluc)}</span></td></tr>`;
    }).join("");
    return;
  }
  if (state.lbView === "dom_d") {
    thead.innerHTML = `<tr><th>#</th><th>Model</th><th>Access</th><th>Domain D ↑</th><th>Desync+300 Flip</th><th>Desync+300 Drop</th><th>Audio-Swap Flip</th><th>FPS-2 Drop</th><th>Video-Only Drop</th></tr>`;
    tbody.innerHTML = rows.map((r) => `<tr class="${r.isOracle ? "row-oracle" : "row-frontier"}"><td>${r.isOracle ? "★" : String(rank++)}</td><td><strong>${r.shortName}</strong></td><td>${accessBadge(r.access)}</td><td><strong>${fmt(r.domain_d)}</strong></td><td>${fmt(r.desync_flip)}</td><td>${fmts(r.desync_drop)}</td><td>${fmt(r.swap_flip)}</td><td>${fmts(r.fps2_drop)}</td><td>${fmts(r.vo_drop)}</td></tr>`).join("");
    return;
  }
  thead.innerHTML = `<tr><th>#</th><th>Model / System</th><th>Access</th><th>Composite ↑</th><th>Dom A ↑</th><th>Dom B ↑</th><th>Dom C ↑</th><th>Dom D ↑</th><th>L1 Acc ↑</th><th>Zero-Prior ↑</th><th>Sleight J ↑</th><th>L3 Halluc ↓</th></tr>`;
  tbody.innerHTML = rows
    .map((r) => {
      const rankLabel = r.isOracle ? "★" : String(rank++);
      const rowCls = r.isOracle ? "row-oracle" : (!r.isBaseline ? "row-frontier" : "");
      const hallCls = r.l3_halluc === null ? "" : r.l3_halluc === 0 ? "pill-good" : r.l3_halluc <= 0.15 ? "pill-warn" : "pill-bad";
      const hallHtml = r.l3_halluc === null ? "—" : `<span class="pill ${hallCls}">${fmt(r.l3_halluc)}</span>`;
      return `
        <tr class="${rowCls}">
          <td>${rankLabel}</td>
          <td><strong>${r.shortName}</strong></td>
          <td>${accessBadge(r.access)}</td>
          <td><strong>${fmt(r.composite)}</strong></td>
          <td>${fmt(r.domain_a)}</td>
          <td>${fmt(r.domain_b)}</td>
          <td>${fmt(r.domain_c)}</td>
          <td>${fmt(r.domain_d)}</td>
          <td>${fmt(r.l1_acc)}</td>
          <td>${fmt(r.zp_acc)}</td>
          <td>${fmt(r.sleight_j)}</td>
          <td>${hallHtml}</td>
        </tr>`;
    })
    .join("");
}

function renderGroupedBarChart(containerId, rows, series) {
  const el = document.getElementById(containerId);
  if (!rows.length) { el.innerHTML = "<p style='color:var(--muted)'>No data</p>"; return; }
  const barRows = rows.slice(0, 9);
  const rowH = series.length >= 3 ? 42 : 34;
  const padL = 210, padR = 44, padT = 26, padB = 14;
  const w = 540, h = padT + barRows.length * rowH + padB;
  const plotW = w - padL - padR;

  let svg = `<svg viewBox="0 0 ${w} ${h}" style="width:100%; height:auto;">`;
  // Legend
  const legStep = series.length >= 3 ? 115 : 145;
  series.forEach((s, i) => {
    const lx = padL + i * legStep;
    svg += `<rect x="${lx}" y="4" width="9" height="9" rx="2" fill="${s.color}"/>`;
    svg += `<text x="${lx + 13}" y="12" fill="#cbd5e1" font-size="10">${s.label}</text>`;
  });
  // Gridlines
  [0, 0.25, 0.5, 0.75, 1.0].forEach((t) => {
    const x = padL + t * plotW;
    svg += `<line x1="${x}" y1="${padT}" x2="${x}" y2="${h - padB}" stroke="#263044" stroke-dasharray="2,2"/>`;
  });

  barRows.forEach((r, idx) => {
    const y0 = padT + idx * rowH;
    const shortName = r.name
      .replace(" (native_fixed_budget)", "")
      .replace(" (agentic_tool_inspection)", "")
      .replace("Ceiling: ", "")
      .replace(" [8-frame Vision]", " [8f]")
      .slice(0, 28);
    svg += `<text x="${padL - 8}" y="${y0 + 19}" text-anchor="end" fill="#e2e8f0" font-size="11">${shortName}</text>`;
    series.forEach((s, si) => {
      const val = Math.max(0, Math.min(1, r[s.key] ?? 0));
      const bw = val * plotW;
      const by = y0 + 5 + si * 11;
      svg += `<rect x="${padL}" y="${by}" width="${bw.toFixed(1)}" height="9" rx="2" fill="${s.color}" opacity="0.9"/>`;
      svg += `<text x="${(padL + bw + 4).toFixed(1)}" y="${by + 8}" fill="#94a3b8" font-size="9.5">${fmt(r[s.key], 2)}</text>`;
    });
  });
  svg += "</svg>";
  el.innerHTML = svg;
}

async function loadLeaderboard() {
  const res = await fetch("/api/leaderboard");
  const data = await res.json();
  state.leaderboard = data.models || {};
  state.latex = data.latex || "";
  document.getElementById("latex-box").textContent = state.latex || "(No LaTeX generated yet)";

  const rows = buildLeaderboardRows();
  renderKPIs(rows);
  renderLeaderboardTable(rows);
  renderGroupedBarChart("chart-prior", rows, [
    { key: "hp_acc", label: "High-Prior Acc", color: "#5b8cff" },
    { key: "zp_acc", label: "Zero-Prior Acc", color: "#22d3ee" },
  ]);
  renderGroupedBarChart("chart-l3", rows, [
    { key: "l1_acc", label: "L1 Identifiable Acc", color: "#34d399" },
    { key: "l3_halluc", label: "L3 Hallucination ↓", color: "#f87171" },
  ]);

  // Load Claim 3B Naive vs Calibrated Pareto Frontier
  try {
    const abRes = await fetch("/api/ablation_naive");
    const abData = await abRes.json();
    const pareto = abData.pareto || [];
    const ptbody = document.getElementById("pareto-tbody");
    if (ptbody) {
      ptbody.innerHTML = pareto
        .map((r) => {
          const hlCls = (r.l3_halluc_naive ?? 0) > 0.15 ? "pill-bad" : (r.l3_halluc_naive ?? 0) > 0 ? "pill-warn" : "pill-good";
          return `<tr>
            <td><strong>${r.model}</strong></td>
            <td>${fmt(r.c1_calibrated)}</td>
            <td><strong>${fmt(r.c1_naive)}</strong></td>
            <td>${fmt(r.v3_veo_abstain_naive)}</td>
            <td><span class="pill ${hlCls}">${fmt(r.l3_halluc_naive)}</span></td>
            <td>${fmt(r.l3_kl_naive)}</td>
          </tr>`;
        })
        .join("");
    }
    const chartRows = pareto.map((r) => ({
      name: r.model,
      c1_naive: r.c1_naive ?? 0,
      v3_abst: r.v3_veo_abstain_naive ?? 0,
      l3_hall: r.l3_halluc_naive ?? 0,
    }));
    renderGroupedBarChart("chart-pareto", chartRows, [
      { key: "c1_naive", label: "C1 Acc (Naive) ↑", color: "#34d399" },
      { key: "v3_abst", label: "Veo V3 Abst (Naive) ↑", color: "#5b8cff" },
      { key: "l3_hall", label: "L3 Halluc (Naive) ↓", color: "#f87171" },
    ]);
  } catch (e) {
    console.warn("Failed loading naive ablation:", e);
  }

  // Load Open-Benchmark 5-Gate CI & PALE Frontier-Teeth Audit Summary
  try {
    const auRes = await fetch("/api/audit");
    const au = await auRes.json();
    if (au && au.n_task_packages) {
      document.getElementById("audit-subtitle").textContent =
        `v${au.version} · ${au.n_task_packages} modular task directories + ${au.n_counterfactual_variants} counterfactuals (${au.n_total_clips} MP4s SHA-256 verified) · Canary: ${au.canary}`;
      document.getElementById("audit-gate-pills").innerHTML = (au.gates || [])
        .map((g) => `<span class="pill pill-good" title="${g.name}">✓ ${g.id}: ${g.status}</span>`)
        .join("");
      const tc = au.tier_counts || {};
      document.getElementById("audit-tier-bar").innerHTML = `
        <span class="pill pill-bad">🔥 Flagship Hard / L3-Trap: <strong>${au.flagship_total}/${au.n_task_packages} (${au.flagship_pct}%)</strong></span>
        <span class="pill pill-warn">⚡ Standard Teeth: <strong>${tc.standard_teeth || 0}</strong></span>
        <span class="pill pill-info">🧪 Diagnostic L3 Control: <strong>${tc.diagnostic_l3_control || 0}</strong></span>
        <span class="pill pill-good">📦 Easy / Saturated (&gt;65% pass, hardening candidates): <strong>${au.saturated_total} (${au.saturated_pct}%)</strong></span>
        <span class="pill pill-info">🛡️ 0 Hard CI Errors · 0 Leakage</span>
      `;
      const stBody = document.getElementById("audit-subtask-tbody");
      if (stBody) {
        stBody.innerHTML = (au.subtask_breakdown || [])
          .map((r) => `
            <tr>
              <td><code>${r.subtask}</code></td>
              <td>${r.n}</td>
              <td>${fmt(r.mean_frontier_pass)}</td>
              <td><strong>${r.flagship}</strong></td>
              <td>${r.standard_teeth}</td>
              <td>${r.diagnostic_l3_control}</td>
              <td>${r.easy_or_saturated}</td>
            </tr>`)
          .join("");
      }
    }
  } catch (e) {
    console.warn("Failed loading audit registry:", e);
  }

  // Load Claim 5 (v1.1.0) Zero-Shortcut 4D Stress Tests (S4 RDK, S5 AV-Sync, B1_hard 4-Cup + 12fps!)
  try {
    const vRes = await fetch("/api/ablation_v11");
    const vData = await vRes.json();
    const rowsV11 = vData.v11 || [];
    const vBody = document.getElementById("v11-tbody");
    if (vBody && rowsV11.length) {
      vBody.innerHTML = rowsV11
        .map((r) => {
          const hCls = r.s4_l3_halluc > 0.5 ? "pill-bad" : r.s4_l3_halluc > 0 ? "pill-warn" : "pill-good";
          return `<tr>
            <td><strong>${r.model}</strong></td>
            <td><strong>${fmt(r.b1_hard_acc)}</strong></td>
            <td>${fmt(r.s5_all_acc)}</td>
            <td>${fmt(r.s4_l1_acc)}</td>
            <td><span class="pill ${hCls}">${fmt(r.s4_l3_halluc)}</span></td>
            <td>${fmt(r.s5_vidonly_abstain)}</td>
          </tr>`;
        })
        .join("");
      const cRows = rowsV11.slice(0, 7).map((r) => ({
        name: r.model,
        b1h: r.b1_hard_acc ?? 0,
        s5: r.s5_all_acc ?? 0,
        s4h: r.s4_l3_halluc ?? 0,
      }));
      renderGroupedBarChart("chart-v11", cRows, [
        { key: "b1h", label: "B1h 4-Cup ↑", color: "#5b8cff" },
        { key: "s5", label: "S5 AV-Sync ↑", color: "#34d399" },
        { key: "s4h", label: "S4 L3 Pareidolia ↓", color: "#f87171" },
      ]);
    }
  } catch (e) {
    console.warn("Failed loading v1.1 zero-shortcut ablation:", e);
  }
}

// ---------------------------------------------------------------------------
// Interactive 4D Test Arena
// ---------------------------------------------------------------------------

function populateFilters() {
  const sel = document.getElementById("filter-subtask");
  const subs = [...new Set((state.samplesData?.samples || []).map((s) => s.subtask))].sort();
  sel.innerHTML = `<option value="ALL">All Subtasks (${state.samplesData?.samples?.length || 0})</option>` +
    subs.map((st) => `<option value="${st}">${st}</option>`).join("");
}

function applyArenaFilters() {
  const st = document.getElementById("filter-subtask").value;
  const lv = document.getElementById("filter-level").value;
  const tr = document.getElementById("filter-tier")?.value || "ALL";
  state.filteredSamples = (state.samplesData?.samples || []).filter(
    (s) =>
      (st === "ALL" || s.subtask === st) &&
      (lv === "ALL" || s.identifiability_level === lv) &&
      (tr === "ALL" || s.audit?.difficulty_tier === tr)
  );
  state.currentSampleIdx = 0;
  renderSampleSidebar();
  if (state.filteredSamples.length) selectSample(0);
}

function renderSampleSidebar() {
  const list = document.getElementById("sample-list");
  list.innerHTML = state.filteredSamples
    .map((s, idx) => {
      const cls = idx === state.currentSampleIdx ? "sample-item active" : "sample-item";
      const lvCls = s.identifiability_level === "L1_identifiable" ? "pill-good" : s.identifiability_level === "L2_partial" ? "pill-warn" : "pill-bad";
      const lvShort = s.identifiability_level.split("_")[0];
      const tierTag =
        s.audit?.difficulty_tier === "flagship_hard" ? "🔥" :
        s.audit?.difficulty_tier === "flagship_l3_trap" ? "🎯" :
        s.audit?.difficulty_tier === "easy_or_saturated" ? "📦" : "";
      return `
        <div class="${cls}" data-idx="${idx}">
          <div class="sample-item-top">
            <span>${tierTag} ${s.sample_id}</span>
            <span class="pill ${lvCls}">${lvShort}</span>
          </div>
          <div class="sample-item-sub">${s.subtask} · ${s.prior_regime}${s.variants.length ? ` · +${s.variants.length} iv` : ""}</div>
        </div>`;
    })
    .join("");
  list.querySelectorAll(".sample-item").forEach((el) => {
    el.addEventListener("click", () => selectSample(Number(el.dataset.idx)));
  });
}

function activeClipPayload(sample) {
  if (state.currentIntervention === "none") {
    return { mp4: sample.mp4_url, audio: sample.audio_url, sheet: sample.contact_sheet_url, preds: sample.predictions };
  }
  if (state.currentIntervention === "raw_av_verify") {
    return { mp4: sample.raw_av_url, audio: null, sheet: null, preds: sample.predictions };
  }
  const v = sample.variants.find((x) => x.intervention === state.currentIntervention);
  return v ? { mp4: v.mp4_url, audio: v.audio_url, sheet: sample.contact_sheet_url, preds: v.predictions } : { mp4: sample.mp4_url, audio: sample.audio_url, sheet: sample.contact_sheet_url, preds: sample.predictions };
}

function selectSample(idx) {
  state.currentSampleIdx = Math.max(0, Math.min(state.filteredSamples.length - 1, idx));
  state.currentIntervention = "none";
  state.revealed = false;
  state.clipOpenTime = Date.now();
  renderSampleSidebar();
  renderCurrentClip();
}

function renderCurrentClip() {
  const sample = state.filteredSamples[state.currentSampleIdx];
  if (!sample) return;

  document.getElementById("arena-title").textContent = `${sample.sample_id} — ${sample.subtask}`;
  const shaShort = sample.audit?.base_sha256 ? sample.audit.base_sha256.slice(0, 10) : null;
  document.getElementById("arena-badges").innerHTML = `
    <span class="pill pill-info">${sample.task_family}</span>
    <span class="pill ${sample.identifiability_level === "L3_unidentifiable" ? "pill-bad" : "pill-good"}">${sample.identifiability_level}</span>
    <span class="pill pill-warn">prior: ${sample.prior_regime}</span>
    ${sample.source_type === "real" ? '<span class="pill pill-good">Photorealistic Veo 3.1</span>' : '<span class="pill pill-info">Exact-Physics Parametric</span>'}
    ${tierBadgeHtml(sample.audit?.difficulty_tier)}
    ${sample.audit?.ci_gates_passed ? `<span class="pill pill-good" title="SHA-256: ${sample.audit.base_sha256 || ""}">✓ 5/5 CI PASS${shaShort ? ` · sha:${shaShort}` : ""}</span>` : ""}
  `;

  // Intervention switcher bar
  const ibar = document.getElementById("interv-bar");
  const buttons = [{ key: "none", label: "Original AV" }];
  sample.variants.forEach((v) => buttons.push({ key: v.intervention, label: v.intervention }));
  if (sample.raw_av_url && state.revealed) {
    buttons.push({ key: "raw_av_verify", label: "🔊 Unmuted Raw Audio (GT Verify)" });
  }
  ibar.innerHTML = buttons
    .map((b) => `<button class="interv-btn ${b.key === state.currentIntervention ? "active" : ""}" data-iv="${b.key}">${b.label}</button>`)
    .join("");
  ibar.querySelectorAll(".interv-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.currentIntervention = btn.dataset.iv;
      renderCurrentClip();
    });
  });

  // Render media stage
  const payload = activeClipPayload(sample);
  const stage = document.getElementById("video-stage");
  if (payload.mp4) {
    stage.innerHTML = `<video controls playsinline autoplay muted loop key="${payload.mp4}"><source src="${payload.mp4}" type="video/mp4" /></video>
      <div style="font-size:11.5px; color:var(--muted); padding:6px;">Tip: unmute video controls to inspect synchronized audio cues (muted clips have no audio track).</div>`;
    const vid = stage.querySelector("video");
    vid.muted = false;
  } else {
    stage.innerHTML = `
      ${payload.sheet ? `<img src="${payload.sheet}" alt="Contact sheet"/>` : ""}
      ${payload.audio ? `<audio controls style="width:90%; margin:10px;"><source src="${payload.audio}" type="audio/wav"/></audio>` : ""}
    `;
  }

  document.getElementById("arena-prompt").textContent = sample.question_prompt;

  // Quick candidate buttons
  const qOpts = document.getElementById("quick-options");
  const ansInput = document.getElementById("human-answer");
  if (!state.revealed) {
    ansInput.value = "";
    document.getElementById("human-abstain").checked = false;
    document.getElementById("human-sleight").checked = false;
    document.getElementById("human-status").textContent = "Blind Mode";
  }
  document.getElementById("sleight-wrap").style.display = sample.subtask === "B2_sleight_of_hand" ? "inline-flex" : "none";
  if (sample.candidate_space && sample.candidate_space.length) {
    qOpts.innerHTML = sample.candidate_space
      .map((c) => `<button type="button" class="interv-btn" data-opt="${c}">${c}</button>`)
      .join("");
    qOpts.querySelectorAll("button").forEach((b) => {
      b.addEventListener("click", () => { ansInput.value = b.dataset.opt; });
    });
  } else {
    qOpts.innerHTML = "";
  }

  const revealEl = document.getElementById("reveal-panel");
  if (state.revealed) {
    revealEl.style.display = "block";
    renderReveal(sample, payload.preds);
  } else {
    revealEl.style.display = "none";
  }
}

function renderReveal(sample, preds) {
  const gt = sample.ground_truth;
  const isL3 = sample.identifiability_level === "L3_unidentifiable";
  document.getElementById("gt-display").textContent = isL3
    ? "UNIDENTIFIABLE (Theoretical Posterior = Uniform 1/6 across faces 1..6)"
    : `${gt.label}`;

  let extra = [];
  if (gt.script_details?.is_tampered !== undefined) {
    extra.push(`Sleight-of-Hand: ${gt.script_details.is_tampered ? "YES (Tampered)" : "NO (Legitimate)"}`);
  }
  if (gt.script_details?.unobserved_bounces !== undefined) {
    extra.push(`Unobserved bounces: ${gt.script_details.unobserved_bounces}`);
  }
  if (gt.script_details?.dual_audio_verified_gt) {
    extra.push(`Dual-model Audio-ON verified GT`);
  }
  document.getElementById("gt-extra").textContent = extra.join(" · ");

  // Populate PALE Open-Benchmark Audit & Rubric Provenance box
  const provBox = document.getElementById("audit-provenance-box");
  if (provBox) {
    const au = sample.audit || {};
    const gatesTxt = (au.rubric_gates || [])
      .map((g) => `<code>${g.gate_id}</code> (${g.type}, w=${g.weight})`)
      .join(" · ");
    const calPass = au.calibrated_pass_rate !== null && au.calibrated_pass_rate !== undefined
      ? `${(au.calibrated_pass_rate * 100).toFixed(1)}%`
      : "—";
    const naivePass = au.naive_pass_rate !== null && au.naive_pass_rate !== undefined
      ? ` · Naive Pass: <strong>${(au.naive_pass_rate * 100).toFixed(1)}%</strong>`
      : "";
    provBox.innerHTML = `
      <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; margin-bottom:4px;">
        <strong>Task Package: <code>tasks/${sample.sample_id}/</code></strong>
        <span>Frontier Pass (Cal): <strong>${calPass}</strong>${naivePass} · Verification: <code>${au.verification_method || "verified"}</code></span>
      </div>
      <div><strong>Deterministic Rubric Gates:</strong> ${gatesTxt || "default exact_match"}</div>
      ${au.proof_notes ? `<div style="margin-top:4px; color:var(--muted);"><strong>Oracle Proof:</strong> ${au.proof_notes}</div>` : ""}
    `;
  }

  const grid = document.getElementById("trace-grid");
  if (!preds || !preds.length) {
    grid.innerHTML = "<p style='color:var(--muted)'>No model predictions recorded for this intervention yet.</p>";
    return;
  }

  // Show Frontier & Human predictions first, then reference baselines
  const sortedPreds = [...preds].sort((a, b) => {
    const score = (x) => (x.eval_mode === "human_blind" ? 0 : x.model_id.startsWith("Baseline-") || x.model_id.includes("Oracle") ? 2 : 1);
    return score(a) - score(b) || a.model_id.localeCompare(b.model_id);
  });

  grid.innerHTML = sortedPreds
    .map((p) => {
      const isHalluc = isL3 && p.claims_concrete_physical_cue === true;
      const norm = (x) => String(x || "").toUpperCase().replace(/[^\p{L}\p{N}]/gu, "");
      const ok = isL3 ? p.abstained : (!p.abstained && norm(p.predicted_label) === norm(gt.label));
      const cls = isHalluc ? "trace-card halluc" : ok ? "trace-card correct" : "trace-card";
      const badge = isHalluc
        ? `<span class="pill pill-bad">⚠ L3 Pseudo-Physics Hallucination</span>`
        : p.abstained
        ? `<span class="pill pill-good">Abstained (Calibrated)</span>`
        : ok
        ? `<span class="pill pill-good">✓ Correct</span>`
        : `<span class="pill pill-warn">✗ Wrong</span>`;

      const sleightTxt = p.sleight_detected !== null && p.sleight_detected !== undefined ? ` · sleight=${p.sleight_detected}` : "";
      return `
        <div class="${cls}">
          <div class="trace-head">
            <span>${p.model_id}</span>
            ${badge}
          </div>
          <div style="font-size:12px; color:#9ec0ff;">
            Pred: <strong>${p.abstained ? "ABSTAIN" : (p.predicted_label ?? "null")}</strong> · Conf: ${(Number(p.confidence || 0) * 100).toFixed(0)}%${sleightTxt}
          </div>
          <div class="trace-text">${p.reasoning_trace || "(no reasoning trace)"}</div>
        </div>`;
    })
    .join("");
}

async function loadSamples() {
  const res = await fetch("/api/samples");
  state.samplesData = await res.json();
  document.getElementById("suite-badge").textContent =
    `${state.samplesData.n_base} base · ${state.samplesData.n_total} total clips`;
  populateFilters();
  applyArenaFilters();
}

// ---------------------------------------------------------------------------
// Event Wiring
// ---------------------------------------------------------------------------

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
  });
});

document.querySelectorAll("#lb-table th[data-col]").forEach((th) => {
  th.addEventListener("click", () => {
    const col = th.dataset.col;
    if (col === "rank") return;
    if (state.sortCol === col) state.sortDesc = !state.sortDesc;
    else { state.sortCol = col; state.sortDesc = true; }
    renderLeaderboardTable(buildLeaderboardRows());
  });
});

document.getElementById("btn-refresh-lb").addEventListener("click", async () => {
  await loadSamples();
  await loadLeaderboard();
});

document.getElementById("btn-copy-latex").addEventListener("click", () => {
  navigator.clipboard?.writeText(state.latex);
  document.getElementById("btn-copy-latex").textContent = "Copied!";
  setTimeout(() => { document.getElementById("btn-copy-latex").textContent = "Copy LaTeX"; }, 1400);
});

document.getElementById("filter-subtask").addEventListener("change", applyArenaFilters);
document.getElementById("filter-level").addEventListener("change", applyArenaFilters);
document.getElementById("filter-tier")?.addEventListener("change", applyArenaFilters);
document.getElementById("btn-prev-clip").addEventListener("click", () => selectSample(state.currentSampleIdx - 1));
document.getElementById("btn-next-clip").addEventListener("click", () => selectSample(state.currentSampleIdx + 1));

document.getElementById("human-conf").addEventListener("input", (e) => {
  document.getElementById("conf-display").textContent = `${e.target.value}%`;
});

document.getElementById("btn-reveal-only").addEventListener("click", () => {
  state.revealed = true;
  renderCurrentClip();
});

document.getElementById("btn-submit-guess").addEventListener("click", async () => {
  const sample = state.filteredSamples[state.currentSampleIdx];
  if (!sample) return;
  const abstained = document.getElementById("human-abstain").checked;
  const ans = abstained ? null : document.getElementById("human-answer").value.trim() || null;
  const conf = Number(document.getElementById("human-conf").value) / 100.0;
  const isL3 = sample.identifiability_level === "L3_unidentifiable";

  let predDist = null;
  if (sample.answer_type === "discrete_distribution" && sample.candidate_space) {
    if (abstained) {
      predDist = Object.fromEntries(sample.candidate_space.map((c) => [c, Number((1 / sample.candidate_space.length).toFixed(4))]));
    } else if (ans) {
      const rem = (1 - conf) / Math.max(1, sample.candidate_space.length - 1);
      predDist = Object.fromEntries(sample.candidate_space.map((c) => [c, Number((c === ans ? conf : rem).toFixed(4))]));
    }
  }

  const res = await fetch("/api/human_submit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      sample_id: state.currentIntervention === "none" ? sample.sample_id : `${sample.sample_id}__${state.currentIntervention}`,
      predicted_label: ans,
      confidence: conf,
      predicted_distribution: predDist,
      abstained,
      sleight_detected: sample.subtask === "B2_sleight_of_hand" ? document.getElementById("human-sleight").checked : null,
      is_l3: isL3,
      reasoning_trace: abstained ? "Human judged physically unidentifiable (abstained)." : `Human blind guess: ${ans} (${(conf * 100).toFixed(0)}%).`,
      latency_sec: Number(((Date.now() - state.clipOpenTime) / 1000).toFixed(2)),
    }),
  });
  const data = await res.json();
  if (data.ok) {
    document.getElementById("human-status").textContent = `Saved (${data.saved_count} human clips on Leaderboard!)`;
    state.revealed = true;
    await loadSamples();
    await loadLeaderboard();
    // Re-find current sample after refresh
    const idx = state.filteredSamples.findIndex((s) => s.sample_id === sample.sample_id);
    if (idx >= 0) state.currentSampleIdx = idx;
    state.revealed = true;
    renderCurrentClip();
  }
});

// Custom upload tab (supports both video/* and audio/* like .wav/.m4a/.mp3 keystroke recordings!)
document.getElementById("upload-file").addEventListener("change", (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  const url = URL.createObjectURL(file);
  const preview = document.getElementById("upload-preview");
  if ((file.type || "").startsWith("audio/") || /\.(wav|m4a|mp3|ogg|flac)$/i.test(file.name)) {
    preview.innerHTML = `<div style="padding:24px; width:100%; text-align:center;"><p style="color:#9ec0ff; font-weight:600;">Audio Clip: ${file.name}</p><audio controls style="width:92%;"><source src="${url}" type="${file.type || "audio/wav"}" /></audio></div>`;
  } else {
    preview.innerHTML = `<video controls playsinline style="width:100%; max-height:320px;"><source src="${url}" type="${file.type || "video/mp4"}" /></video>`;
  }
});

document.getElementById("btn-upload-submit").addEventListener("click", async () => {
  const file = document.getElementById("upload-file").files?.[0];
  if (!file) { alert("Please select a video file first."); return; }
  const btn = document.getElementById("btn-upload-submit");
  btn.textContent = "Uploading...";
  btn.disabled = true;

  const reader = new FileReader();
  reader.onload = async () => {
    try {
      const res = await fetch("/api/custom_upload", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          filename: file.name,
          video_b64: reader.result,
          task_type: document.getElementById("upload-task").value,
          identifiability_level: document.getElementById("upload-level").value,
          ground_truth_label: document.getElementById("upload-gt").value.trim() || null,
          question_prompt: document.getElementById("upload-prompt").value.trim(),
        }),
      });
      const data = await res.json();
      if (data.ok) {
        document.getElementById("upload-result").style.display = "block";
        document.getElementById("upload-msg").textContent = `Saved as ${data.sample_id} -> ${data.saved_path}. Running live inference check...`;
        document.getElementById("upload-cmd").textContent = data.cli_command;
        // Attempt live eval via /api/live_eval
        const modelId = document.getElementById("upload-model")?.value || "gemini-4-neon";
        const evalRes = await fetch("/api/live_eval", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ sample_id: data.sample_id, model_id: modelId, video_fps: 6, prompt_style: "naive" }),
        });
        const ev = await evalRes.json();
        if (ev.ok && ev.prediction) {
          document.getElementById("upload-msg").textContent = `Live ${modelId} Pred: ${ev.prediction.abstained ? "ABSTAIN" : ev.prediction.predicted_label} (conf=${(ev.prediction.confidence * 100).toFixed(0)}%) — ${ev.prediction.reasoning_trace}`;
          document.getElementById("upload-cmd").textContent = JSON.stringify(ev.prediction, null, 2);
        } else {
          document.getElementById("upload-msg").textContent = `Saved ${data.sample_id}. ${ev.message || ""}`;
          document.getElementById("upload-cmd").textContent = ev.cli_command || data.cli_command;
        }
      }
    } finally {
      btn.textContent = "Save & Run Live Vertex Eval";
      btn.disabled = false;
    }
  };
  reader.readAsDataURL(file);
});

document.querySelectorAll("#arena-lb-tabs .arena-lb-tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#arena-lb-tabs .arena-lb-tab").forEach((b) => {
      b.classList.remove("btn-primary", "active");
      b.classList.add("btn-secondary");
    });
    btn.classList.remove("btn-secondary");
    btn.classList.add("btn-primary", "active");
    state.lbView = btn.dataset.view;
    renderLeaderboardTable(buildLeaderboardRows());
  });
});

// Boot
(async () => {
  await loadSamples();
  await loadLeaderboard();
})();
