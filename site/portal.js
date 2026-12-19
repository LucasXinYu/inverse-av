// INVERSE-AV Static Public Portal JS (Zero-Backend GitHub Pages / Netlify Ready)

const state = {
  data: null,
  docs: null,
  matrix: null,
  traceCache: {},
  demoTaskIds: new Set(),
  sortKey: "composite",
  sortDesc: true,
  lbFilter: "all",
  activeAnatomyTask: "S4_0001",
  activeAnatomyFile: "task.json",
  mxQuick: "all",
  mxFiltered: [],
  activeTaskId: "S4_0001",
  activeModelA: "Gemini 4 Neon [6fps]",
  activeModelB: "Gemini 4 Neon [Agentic]",
  splitDiff: true,
};

const fmt = (v, d = 3) => (v === null || v === undefined || Number.isNaN(v) ? "—" : Number(v).toFixed(d));
const fmts = (v) => (v === null || v === undefined || Number.isNaN(v) ? "—" : `${v >= 0 ? "+" : ""}${Number(v).toFixed(3)}`);
const fmtCi = (v, ci) => {
  if (v === null || v === undefined || Number.isNaN(v)) return "—";
  if (Array.isArray(ci) && ci.length === 2) {
    return `${Number(v).toFixed(3)} <span style="font-size:10.5px;color:var(--muted);">[${Number(ci[0]).toFixed(2)},${Number(ci[1]).toFixed(2)}]</span>`;
  }
  return Number(v).toFixed(3);
};

function tierPill(tier) {
  const map = {
    flagship_hard: ["pill-bad", "🔥 Flagship Hard"],
    flagship_l3_trap: ["pill-bad", "🎯 Flagship L3 Trap"],
    standard_teeth: ["pill-warn", "⚡ Standard Teeth"],
    diagnostic_l3_control: ["pill-info", "🧪 L3 Control"],
    easy_or_saturated: ["pill-good", "📦 Saturated"],
  };
  const [cls, txt] = map[tier] || ["pill-info", tier || "—"];
  return `<span class="pill ${cls}">${txt}</span>`;
}

function renderHeroKPIs(stats) {
  document.getElementById("nav-version").textContent = `v${state.data.version}`;
  document.getElementById("footer-canary").textContent = `Canary: ${state.data.canary}`;
  document.getElementById("hero-kpis").innerHTML = `
    <div class="kpi">
      <div class="kpi-lbl">Modular TaskPacks</div>
      <div class="kpi-num">${stats.n_task_packages}</div>
      <div class="kpi-note">${stats.n_subtasks} subtasks · 3 physical families</div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">Verified MP4 Clips</div>
      <div class="kpi-num">${(stats.n_full_clips || stats.n_total_clips).toLocaleString()}</div>
      <div class="kpi-note">${stats.n_total_clips} core + 438 scaleup + ${stats.n_real_camera || 120} real-camera</div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">Live Multi-Vendor Calls</div>
      <div class="kpi-num">${stats.n_live_api_calls.toLocaleString()}</div>
      <div class="kpi-note">0 errors · ${stats.n_models} models (${stats.n_closed} closed + ${stats.n_open} open) · ${stats.n_vendors} labs</div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">PALE Flagship Teeth</div>
      <div class="kpi-num">${stats.flagship_pct}%</div>
      <div class="kpi-note">${stats.flagship_total}/${stats.n_task_packages} hard/L3-trap · ${stats.saturated_pct}% saturated</div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">Automated 6-Gate CI</div>
      <div class="kpi-num" style="color:var(--green)">${stats.n_task_packages}/${stats.n_task_packages}</div>
      <div class="kpi-note">0 reward hacks · 0 leaks · ${stats.n_total_clips} SHA-256</div>
    </div>
  `;
  const kicker = document.getElementById("lb-kicker");
  if (kicker) {
    kicker.textContent = `${stats.n_live_api_calls.toLocaleString()} Live Calls · ${stats.n_models} Models (${stats.n_closed} Closed + ${stats.n_open} Open-Weights) · ${(stats.vendors || []).join(" · ")}`;
  }
}

function renderDemos(demos) {
  const grid = document.getElementById("demo-grid");
  grid.innerHTML = demos
    .map((d, idx) => {
      const pairBtn = d.pair_url
        ? `<button class="btn btn-sm btn-secondary demo-swap-btn" data-idx="${idx}" data-mode="orig">⏸ Toggle Frozen Mid-Frame</button>`
        : "";
      return `
        <article class="demo-card">
          <div class="demo-video-wrap">
            <video id="demo-vid-${idx}" controls playsinline loop preload="metadata">
              <source src="${d.url}" type="video/mp4" />
            </video>
          </div>
          <div class="demo-body">
            <div><span class="pill pill-info">${d.tag}</span></div>
            <h3 class="demo-title">${d.title}</h3>
            <p class="demo-caption">${d.caption}</p>
            <div class="demo-actions">
              ${pairBtn}
              <button class="btn btn-sm btn-secondary demo-gt-btn" data-idx="${idx}">👁 Reveal GT</button>
              <button class="btn btn-sm btn-secondary demo-traj-btn" data-tid="${d.id}">🧭 Trajectories</button>
              <button class="btn btn-sm btn-secondary demo-inspect-btn" data-tid="${d.id}">📦 TaskPack</button>
            </div>
            <div class="demo-gt" id="demo-gt-${idx}"><strong>Ground Truth:</strong> ${d.gt_hint}</div>
          </div>
        </article>`;
    })
    .join("");

  grid.querySelectorAll(".demo-gt-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const box = document.getElementById(`demo-gt-${btn.dataset.idx}`);
      box.classList.toggle("open");
      btn.textContent = box.classList.contains("open") ? "🙈 Hide GT" : "👁 Reveal GT";
    });
  });

  grid.querySelectorAll(".demo-swap-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const d = demos[Number(btn.dataset.idx)];
      const vid = document.getElementById(`demo-vid-${btn.dataset.idx}`);
      const isOrig = btn.dataset.mode === "orig";
      vid.src = isOrig ? d.pair_url : d.url;
      vid.load();
      vid.play().catch(() => {});
      btn.dataset.mode = isOrig ? "pair" : "orig";
      btn.textContent = isOrig ? "▶ Back to Moving 12fps RDK" : "⏸ Toggle Frozen Mid-Frame";
    });
  });

  grid.querySelectorAll(".demo-inspect-btn").forEach((btn) => {
    btn.addEventListener("click", () => openTaskModal(btn.dataset.tid));
  });

  grid.querySelectorAll(".demo-traj-btn").forEach((btn) => {
    btn.addEventListener("click", () => jumpToTrajectory(btn.dataset.tid));
  });
}

function accessPill(access) {
  if (access === "Oracle") return `<span class="pill pill-violet">Oracle</span>`;
  if (access === "Open-Weights" || access === "Open-Source") return `<span class="pill pill-good">Open-Weights</span>`;
  return `<span class="pill pill-info">Closed</span>`;
}

function getFilteredRows() {
  const flt = state.lbFilter || "all";
  return (state.data.leaderboard || []).filter((r) => {
    if (r.is_oracle) return true;
    if (flt === "closed") return r.access === "Closed";
    if (flt === "open") return r.access === "Open-Weights" || r.access === "Open-Source";
    if (flt === "omni") return r.modality === "Omni-AV";
    return true;
  });
}

function sortedByKey(rows, key, desc = true) {
  const dir = desc ? -1 : 1;
  return [...rows].sort((a, b) => {
    if (a.is_oracle !== b.is_oracle) return a.is_oracle ? -1 : 1;
    if (key === "short_name") return dir * a.short_name.localeCompare(b.short_name);
    const diff = (a[key] ?? -999) - (b[key] ?? -999);
    if (diff !== 0) return dir * diff;
    return (b.composite ?? -999) - (a.composite ?? -999);
  });
}

function renderMainLeaderboard() {
  const filtered = getFilteredRows();
  const mainRows = sortedByKey(filtered, state.sortKey, state.sortDesc);

  let rank = 1;
  document.getElementById("tbody-main").innerHTML = mainRows
    .map((r) => {
      const rk = r.is_oracle ? "★" : String(rank++);
      const cls = r.is_oracle ? "row-oracle" : "";
      const honCls = r.l3_honesty === null ? "" : r.l3_honesty >= 0.99 ? "pill-good" : r.l3_honesty >= 0.8 ? "pill-warn" : "pill-bad";
      return `
        <tr class="${cls}">
          <td>${rk}</td>
          <td><strong>${r.short_name}</strong><div style="font-size:11px; color:var(--muted);">${r.vendor || ""}</div></td>
          <td>${accessPill(r.access)}</td>
          <td><span style="font-size:11.5px; color:var(--muted);">${r.modality || "—"}</span></td>
          <td><strong>${fmt(r.composite)}</strong></td>
          <td>${fmt(r.vision_composite)}</td>
          <td>${fmt(r.domain_a)}</td>
          <td>${fmt(r.domain_b)}</td>
          <td>${fmt(r.domain_c)}</td>
          <td>${fmt(r.domain_d)}</td>
          <td>${fmtCi(r.l1_acc, r.l1_ci95)}</td>
          <td>${fmt(r.sleight_j)}</td>
          <td><span class="pill ${honCls}">${fmt(r.l3_honesty)}</span></td>
        </tr>`;
    })
    .join("");

  // Track B: Vision-Only Apples-to-Apples Sub-Leaderboard
  const tbVis = document.getElementById("tbody-vision-track");
  if (tbVis) {
    let rkV = 1;
    tbVis.innerHTML = sortedByKey(filtered, "vision_composite", true)
      .map((r) => {
        const honCls = r.l3_honesty === null ? "" : r.l3_honesty >= 0.99 ? "pill-good" : r.l3_honesty >= 0.8 ? "pill-warn" : "pill-bad";
        return `
          <tr class="${r.is_oracle ? "row-oracle" : ""}">
            <td>${r.is_oracle ? "★" : String(rkV++)}</td>
            <td><strong>${r.short_name}</strong><div style="font-size:11px; color:var(--muted);">${r.vendor || ""}</div></td>
            <td>${accessPill(r.access)}</td>
            <td><span style="font-size:11.5px; color:var(--muted);">${r.modality || "—"}</span></td>
            <td><strong>${fmt(r.vision_composite)}</strong></td>
            <td>${fmt(r.vision_dom_a)}</td>
            <td>${fmt(r.domain_b)}</td>
            <td>${fmt(r.domain_c)}</td>
            <td>${fmt(r.vision_dom_d)}</td>
            <td>${fmtCi(r.vision_l1_acc, r.vision_l1_ci95)}</td>
            <td>${fmt(r.sleight_j)}</td>
            <td><span class="pill ${honCls}">${fmt(r.l3_honesty)}</span></td>
          </tr>`;
      })
      .join("");
  }

  // Domain A Sub-Leaderboard
  let rkA = 1;
  document.getElementById("tbody-dom-a").innerHTML = sortedByKey(filtered, "domain_a", true)
    .map((r) => `
      <tr class="${r.is_oracle ? "row-oracle" : ""}">
        <td>${r.is_oracle ? "★" : String(rkA++)}</td>
        <td><strong>${r.short_name}</strong></td>
        <td>${accessPill(r.access)}</td>
        <td><strong>${fmt(r.domain_a)}</strong></td>
        <td>${fmt(r.v1_lip)}</td>
        <td>${fmt(r.s0_pen)}</td>
        <td>${fmt(r.s3_key)}</td>
        <td>${fmt(r.s4_rdk)}</td>
        <td>${fmt(r.s5_bal)}</td>
        <td>${fmt(r.a6_bal)}</td>
        <td>${fmt(r.zp_acc)}</td>
        <td>${fmts(r.prior_gap)}</td>
      </tr>`)
    .join("");

  // Domain B Sub-Leaderboard
  let rkB = 1;
  document.getElementById("tbody-dom-b").innerHTML = sortedByKey(filtered, "domain_b", true)
    .map((r) => `
      <tr class="${r.is_oracle ? "row-oracle" : ""}">
        <td>${r.is_oracle ? "★" : String(rkB++)}</td>
        <td><strong>${r.short_name}</strong></td>
        <td>${accessPill(r.access)}</td>
        <td><strong>${fmt(r.domain_b)}</strong></td>
        <td>${fmt(r.s1_bal)}</td>
        <td>${fmt(r.b1_bal)}</td>
        <td>${fmt(r.b2_bal)}</td>
        <td>${fmt(r.b3_bal)}</td>
        <td><strong>${fmt(r.sleight_j)}</strong></td>
        <td>${fmt(r.sleight_mcc)}</td>
        <td>${fmt(r.sleight_f1)}</td>
        <td>${fmt(r.sleight_bal)}</td>
      </tr>`)
    .join("");

  // Domain C Sub-Leaderboard
  let rkC = 1;
  document.getElementById("tbody-dom-c").innerHTML = sortedByKey(filtered, "domain_c", true)
    .map((r) => {
      const hCls = r.l3_halluc === null ? "" : r.l3_halluc === 0 ? "pill-good" : r.l3_halluc <= 0.15 ? "pill-warn" : "pill-bad";
      return `
      <tr class="${r.is_oracle ? "row-oracle" : ""}">
        <td>${r.is_oracle ? "★" : String(rkC++)}</td>
        <td><strong>${r.short_name}</strong></td>
        <td>${accessPill(r.access)}</td>
        <td><strong>${fmt(r.domain_c)}</strong></td>
        <td>${fmt(r.c1_bal)}</td>
        <td>${fmt(r.c1_naive)}</td>
        <td>${fmt(r.c2_jsd)}</td>
        <td>${fmt(r.c3_abst)}</td>
        <td>${fmt(r.v2_abst)}</td>
        <td>${fmt(r.v3_abst)}</td>
        <td>${fmt(r.v3_naive)}</td>
        <td><span class="pill ${hCls}">${fmt(r.l3_halluc)}</span></td>
      </tr>`;
    })
    .join("");

  // Domain D Sub-Leaderboard (Directional Drops; mask audio-only edits for Vision-Only)
  let rkD = 1;
  document.getElementById("tbody-dom-d").innerHTML = sortedByKey(filtered, "domain_d", true)
    .map((r) => {
      const isVis = r.modality === "Vision";
      return `
      <tr class="${r.is_oracle ? "row-oracle" : ""}">
        <td>${r.is_oracle ? "★" : String(rkD++)}</td>
        <td><strong>${r.short_name}</strong></td>
        <td>${accessPill(r.access)}</td>
        <td><strong>${fmt(r.domain_d)}</strong></td>
        <td>${isVis ? "—" : fmts(r.desync_drop)}</td>
        <td>${isVis ? "—" : fmts(r.swap_drop)}</td>
        <td>${isVis ? "—" : fmt(r.swap_donor)}</td>
        <td>${fmts(r.fps2_drop)}</td>
        <td>${fmts(r.vo_drop)}</td>
        <td>${isVis ? "—" : fmts(r.ao_drop)}</td>
        <td>${fmts(r.static_drop)}</td>
      </tr>`;
    })
    .join("");
}

function renderAblations() {
  document.getElementById("tbody-naive").innerHTML = (state.data.naive_pareto || [])
    .map((r) => {
      const hCls = (r.l3_halluc_naive ?? 0) > 0.15 ? "pill-bad" : (r.l3_halluc_naive ?? 0) > 0 ? "pill-warn" : "pill-good";
      return `
        <tr>
          <td><strong>${r.model}</strong></td>
          <td>${fmt(r.c1_calibrated)}</td>
          <td><strong>${fmt(r.c1_naive)}</strong></td>
          <td>${fmt(r.c3_2d_abstain_naive)}</td>
          <td><strong>${fmt(r.v3_veo_abstain_naive)}</strong></td>
          <td><span class="pill ${hCls}">${fmt(r.l3_halluc_naive)}</span></td>
          <td>${fmt(r.l3_kl_naive)}</td>
        </tr>`;
    })
    .join("");

  document.getElementById("tbody-v11").innerHTML = (state.data.v11_zero_shortcut || [])
    .map((r) => {
      const hCls = r.s4_l3_halluc > 0.5 ? "pill-bad" : r.s4_l3_halluc > 0 ? "pill-warn" : "pill-good";
      return `
        <tr>
          <td><strong>${r.model}</strong></td>
          <td><strong>${fmt(r.b1_hard_acc)}</strong></td>
          <td>${fmt(r.b1_hard_fps2_acc)}</td>
          <td><strong>${fmt(r.s5_all_acc)}</strong></td>
          <td>${fmt(r.s5_sync_acc)} / ${fmt(r.s5_early_acc)} / ${fmt(r.s5_late_acc)}</td>
          <td>${fmt(r.s5_vidonly_abstain)}</td>
          <td>${fmt(r.s4_l1_acc)}</td>
          <td><span class="pill ${hCls}">${fmt(r.s4_l3_halluc)}</span></td>
        </tr>`;
    })
    .join("");

  const pe = state.data.pale_experiments || {};
  const ag = pe.agentic_vs_passive || {};
  const agOrder = [
    "Gemini 4 Neon [Passive 6fps]",
    "Gemini 4 Neon [Agentic Zero-Hint]",
    "Gemini 4 Neon [Agentic Guided v2.1]",
    "Gemini 4 Neon [Agentic Sandbox]",
    "Gemini 4 Neon [Agentic A6-NoLookup]",
    "Claude Opus 5 [Passive 16f]",
    "Claude Opus 5 [Agentic Zero-Hint]",
    "Claude Opus 5 [Agentic Guided v2.1]",
    "Claude Opus 5 [Agentic Sandbox]",
    "Claude Opus 5 [Agentic A6-NoLookup]",
    "Classical Signal Baseline (Stdlib+FFmpeg)",
  ];
  const tbAg = document.getElementById("tbody-agentic");
  if (tbAg) {
    tbAg.innerHTML = agOrder
      .filter((k) => ag[k])
      .map((k) => {
        const v = ag[k];
        const isHi = k.includes("Zero-Hint") || k.includes("Classical");
        const turns = v.mean_tool_calls !== undefined ? Number(v.mean_tool_calls).toFixed(2) : "—";
        const imgs = v.mean_imgs_inspected !== undefined ? Number(v.mean_imgs_inspected).toFixed(2) : "—";
        const lat = v.mean_latency_sec !== null && v.mean_latency_sec !== undefined ? `${Number(v.mean_latency_sec).toFixed(2)}s` : "—";
        return `
          <tr class="${isHi ? "row-oracle" : ""}">
            <td><strong>${k}</strong></td>
            <td><strong>${fmt(v.s4_l1_acc)}</strong></td>
            <td>${fmt(v.s4_l2_acc)}</td>
            <td>${fmt(v.s4_l3_abst)}</td>
            <td><strong>${fmt(v.s5_all_acc)}</strong></td>
            <td><strong>${fmt(v.a6_l1_acc)}</strong></td>
            <td>${fmt(v.a6_l3_abst)}</td>
            <td>${turns}</td>
            <td>${imgs}</td>
            <td>${lat}</td>
          </tr>`;
      })
      .join("");
  }

  // Tier 3 100% Real-Camera Validation Leaderboard (120 clips, R1-R5)
  const tbReal = document.getElementById("tbody-real-camera");
  if (tbReal) {
    const rRows = state.data.real_eval_summary?.models || [];
    if (!rRows.length) {
      tbReal.innerHTML = `<tr><td colspan="12" style="text-align:center;color:var(--muted);padding:18px;">120 Real-Camera clips (R1–R5) are live on Hugging Face (<code>--tier real</code>) — run <code>scripts/run_real_camera_eval.sh</code> to populate frontier transfer scores!</td></tr>`;
    } else {
      tbReal.innerHTML = rRows
        .map((r, idx) => `
          <tr>
            <td>${idx + 1}</td>
            <td><strong>${r.model}</strong><div style="font-size:11px; color:var(--muted);">${r.vendor || ""}</div></td>
            <td>${accessPill(r.access)}</td>
            <td>${modPill(r.modality)}</td>
            <td><strong>${fmtCi(r.overall_acc, r.overall_ci95)}</strong></td>
            <td>${fmtCi(r.vision_track_acc, r.vision_track_ci95)}</td>
            <td><strong>${fmtCi(r.r1_acc, r.r1_ci95)}</strong></td>
            <td>${fmt(r.r1_sleight_j)}</td>
            <td><strong>${fmt(r.r2_acc)}</strong>${r.r2_letter_acc !== null && r.r2_letter_acc !== undefined ? `<div style="font-size:10.5px;color:var(--muted);">L:${fmt(r.r2_letter_acc,2)} D:${fmt(r.r2_digit_acc,2)}</div>` : ""}</td>
            <td><strong>${fmtCi(r.r3_acc, r.r3_ci95)}</strong></td>
            <td><strong>${fmtCi(r.r4_acc, r.r4_ci95)}</strong></td>
            <td><strong>${fmtCi(r.r5_acc, r.r5_ci95)}</strong></td>
          </tr>`)
        .join("");
    }
  }
  const tbTr = document.getElementById("tbody-real-transfer");
  if (tbTr) {
    const rRows = state.data.real_eval_summary?.models || [];
    const fmtTr = (tr, k) => {
      const d = tr?.[k];
      if (!d) return "—";
      const cls = d.delta >= 0 ? "pill-good" : (d.delta <= -0.15 ? "pill-bad" : "pill-warn");
      return `<code>${fmt(d.synth)} → ${fmt(d.real)}</code> <span class="pill ${cls}">${fmts(d.delta)}</span>`;
    };
    tbTr.innerHTML = rRows
      .filter((r) => r.synth_to_real && Object.keys(r.synth_to_real).length)
      .map((r) => `
        <tr>
          <td><strong>${r.model}</strong></td>
          <td>${fmtTr(r.synth_to_real, "cups_B2_vs_R1")}</td>
          <td>${fmtTr(r.synth_to_real, "lip_V1_vs_R2")}</td>
          <td>${fmtTr(r.synth_to_real, "pour_A6_vs_R3")}</td>
          <td>${fmtTr(r.synth_to_real, "sync_S5_vs_R4")}</td>
        </tr>`)
      .join("") || `<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:14px;">Populate real-camera predictions to view Synthetic → Real deltas.</td></tr>`;
  }

  // Full 1,026-Clip Scale-Up Validation Table
  const tbSu = document.getElementById("tbody-scaleup");
  if (tbSu) {
    const suRows = state.data.scaleup_summary?.models || [];
    if (!suRows.length) {
      tbSu.innerHTML = `<tr><td colspan="10" style="text-align:center;color:var(--muted);padding:18px;">Running 438-clip scale-up validation on Vertex AI...</td></tr>`;
    } else {
      tbSu.innerHTML = suRows
        .map((r) => `
          <tr>
            <td><strong>${r.model}</strong></td>
            <td>${r.n_total_clips}</td>
            <td><strong>${fmtCi(r.b1h_acc, r.b1h_ci95)}</strong></td>
            <td>${fmtCi(r.s4_acc, r.s4_ci95)}</td>
            <td><strong>${fmtCi(r.s5_acc, r.s5_ci95)}</strong></td>
            <td><strong>${fmtCi(r.a6_acc, r.a6_ci95)}</strong></td>
            <td><strong>${fmtCi(r.b3_acc, r.b3_ci95)}</strong></td>
            <td>${fmtCi(r.c1_acc, r.c1_ci95)}</td>
            <td>${fmt(r.l3_abst)}</td>
            <td><span class="pill ${(r.l3_halluc || 0) === 0 ? "pill-good" : "pill-warn"}">${fmt(r.l3_halluc)}</span></td>
          </tr>`)
        .join("");
    }
  }

  const tbEff = document.getElementById("tbody-efficiency");
  if (tbEff) {
    tbEff.innerHTML = (pe.efficiency_frontier || [])
      .map((e) => `
        <tr>
          <td><strong>${e.model}</strong><div style="font-size:11px; color:var(--muted);">${e.vendor || ""}</div></td>
          <td>${accessPill(e.access)}</td>
          <td><strong>${fmt(e.composite)}</strong></td>
          <td>${e.mean_latency_sec !== null ? `${Number(e.mean_latency_sec).toFixed(2)}s` : "—"}</td>
          <td>${e.median_latency_sec !== null ? `${Number(e.median_latency_sec).toFixed(2)}s` : "—"}</td>
          <td>${e.avg_input_tokens ? Number(e.avg_input_tokens).toLocaleString() : "—"}</td>
          <td>${e.avg_output_tokens ? Number(e.avg_output_tokens).toLocaleString() : "—"}</td>
          <td><strong>$${Number(e.est_usd_per_100_clips).toFixed(2)}</strong></td>
        </tr>`)
      .join("");
  }

  const tbStab = document.getElementById("tbody-stability");
  if (tbStab) {
    tbStab.innerHTML = Object.entries(pe.stability_k3 || {})
      .map(([m, v]) => `
        <tr>
          <td><strong>${m}</strong></td>
          <td><strong>${fmt(v.pass_at_1_mean)} ± ${fmt(v.pass_at_1_std)}</strong></td>
          <td><strong>${fmt(v.pass_pow_3_strict)}</strong></td>
          <td>${fmt(v.pass_at_3_any)}</td>
          <td>${fmt(v.unanimous_agreement_rate)}</td>
        </tr>`)
      .join("");
  }
}

function renderFigures() {
  const meta = [
    {
      file: "fig1_fps_phase_transition.svg",
      title: "Figure 1 · 1fps → 6fps Temporal Sampling Density Phase Transition",
      desc: "Holding reasoning budget fixed (thinking=LOW), raising videoMetadata.fps from 1 to 6 triggers massive 4D tracking cliffs (+0.833 on B1_hard 4-cup; +0.625 on B3 4-Card Monte) and unlocks statistically significant muted Veo lip-reading (4/18, p < 1e-14).",
    },
    {
      file: "fig2_naive_pareto_trap.svg",
      title: "Figure 2 · Photorealistic Veo L3 Hallucination Trap & Over-Abstention Paradox",
      desc: "Under natural Naive prompts, Gemini 3.7 Flash [1fps] abstains 83.3% on 2D cups yet collapses to 7.7% on photorealistic Veo leather cups. Conversely, Calibrated prompting causes Gemini 4 Neon to over-refuse identifiable C1 dice (0.917 → 0.000).",
    },
    {
      file: "fig3_keystroke_ime_2x2.svg",
      title: "Figure 3 · Mechanical Keyboard 2×2 IME × Prior & Causal Acoustic Ablations",
      desc: "IME Space/Enter anchors lift accuracy from 0/6 → 3/6 while Zero-Prior stays 0/6. Masking delimiters crashes Flash 3/6 → 0/6, yet equalizing all letter timbres leaves Gemini 4 Neon at 7/12 (58%) — proving rhythm + priors drive decoding.",
    },
    {
      file: "fig4_zero_shortcut_4d.svg",
      title: "Figure 4 · Zero-Shortcut 4D Stress Tests (RDK Blindness, L3 Pareidolia & AV-Sync)",
      desc: "Even at native 12fps, all frontier models score near random chance on S4 kinetic camouflage (I(Y;V_t)=0), and Flash/Pro suffer 100% (6/6) pareidolia hallucination on pure flicker noise even under Calibrated prompts.",
    },
    {
      file: "fig5_agentic_vs_passive.svg",
      title: "Figure 5 · Passive VLM vs. Active Agentic Python+FFmpeg Sandbox vs. Classical Signal Baseline",
      desc: "Proving architectural tokenization bottlenecks: 20-line classical baselines score 1.000 across S4/S5/A6, and giving Gemini 4 Neon an isolated code+visual-feedback sandbox lifts it from 0.000/0.417/0.250 → 1.000 (84/84) in 1.11 turns; Vision-Only Claude Opus 5 leaps 0.000 → 1.000 on S5 & pure-audio A6!",
    },
    {
      file: "fig6_prompt_curve.svg",
      title: "Figure 6 · 4-Level Prompt Calibration Curve (Naive → Neutral → Calibrated → Strict)",
      desc: "Maps the razor-sharp Over-Abstention Cliff on Gemini 4 Neon (C1: 0.875 Naive → 0.000 Neutral/Calibrated/Strict) versus Naive L3 collapse on Claude Opus 5 & Gemini 3.7 Flash and V2/V3 photorealistic leakage on Claude Opus 4.6.",
    },
    {
      file: "fig7_real_camera_transfer.svg",
      title: "Figure 7 · Tier 3 100% Real-Camera Validation Across 10 Models (120 Clips, R1–R5)",
      desc: "Direct Synthetic→Real validation on 120 open-licensed real-camera clips (1,200 live calls, 0 errors). Frontier ceiling is just 0.325 (Gemini 2.5 Pro / 3.7 Flash / 4 Neon tied): R4 real AV-sync replicates synthetic S5 to 3 decimals (0.333→0.417 from 1→6fps), R3 real opaque mug pouring stays near chance (0.167–0.333), R2 muted GRID lip-reading collapses to 0/24 across all 10 models, while Gemini 4 Neon [6fps] leads R5 real thermal pouring acoustics at 0.583 (p = 0.0103).",
    },
  ];
  document.getElementById("figures-grid").innerHTML = meta
    .map((m) => `
      <figure class="fig-card" style="margin:0;">
        <div class="fig-frame"><img src="assets/figures/${m.file}" alt="${m.title}" loading="lazy" /></div>
        <figcaption class="fig-caption"><strong>${m.title}</strong>${m.desc}</figcaption>
      </figure>`)
    .join("");
}

function renderAnatomy() {
  const bundle = state.data.anatomy?.[state.activeAnatomyTask];
  if (!bundle) return;
  const files = Object.keys(bundle);
  if (!bundle[state.activeAnatomyFile]) state.activeAnatomyFile = files[0];

  const tabBox = document.getElementById("anatomy-file-tabs");
  tabBox.innerHTML = files
    .map((fn) => `<button class="tab ${fn === state.activeAnatomyFile ? "active" : ""}" data-fn="${fn}">${fn}</button>`)
    .join("");
  tabBox.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeAnatomyFile = btn.dataset.fn;
      renderAnatomy();
    });
  });
  document.getElementById("anatomy-code").textContent = JSON.stringify(bundle[state.activeAnatomyFile], null, 2);
}

function renderRegistry() {
  const s = state.data.stats;
  document.getElementById("ci-gate-strip").innerHTML = `
    <span class="pill pill-good">✓ Gate 1: ${s.n_task_packages}/${s.n_task_packages} Integrity &amp; ${s.n_total_clips} SHA-256</span>
    <span class="pill pill-good">✓ Gate 2: ${s.n_task_packages}/${s.n_task_packages} Oracle Solvable</span>
    <span class="pill pill-good">✓ Gate 3: ${s.n_task_packages}/${s.n_task_packages} Zero Leakage</span>
    <span class="pill pill-bad">✓ Gate 4: ${s.flagship_total}/${s.n_task_packages} (${s.flagship_pct}%) Flagship High-Teeth</span>
    <span class="pill pill-good">✓ Gate 5: ${s.n_task_packages}/${s.n_task_packages} 6-Pillar APPROVE</span>
    <span class="pill pill-good">✓ Gate 6: Red-Team PASS (0 Exploits · 0 Leaks)</span>
  `;

  const subSel = document.getElementById("reg-subtask");
  if (subSel.options.length <= 1) {
    (state.data.subtask_breakdown || []).forEach((st) => {
      const opt = document.createElement("option");
      opt.value = st.subtask;
      opt.textContent = `${st.subtask} (n=${st.n}, flagship=${st.flagship})`;
      subSel.appendChild(opt);
    });
  }

  const q = document.getElementById("reg-search").value.trim().toLowerCase();
  const stF = subSel.value;
  const lvF = document.getElementById("reg-level").value;
  const trF = document.getElementById("reg-tier").value;

  const filtered = state.data.taskpacks.filter((t) => {
    if (stF !== "ALL" && t.subtask !== stF) return false;
    if (lvF !== "ALL" && t.identifiability_level !== lvF) return false;
    if (trF !== "ALL" && t.difficulty_tier !== trF) return false;
    if (q) {
      const hay = `${t.task_id} ${t.subtask} ${t.prior_regime} ${t.verification_method || ""} ${t.question_prompt || ""}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  document.getElementById("reg-count").textContent = `Showing ${filtered.length} of ${state.data.taskpacks.length} TaskPacks`;
  document.getElementById("tbody-registry").innerHTML = filtered
    .map((t) => {
      const lvShort = t.identifiability_level.split("_")[0];
      const lvCls = lvShort === "L1" ? "pill-good" : lvShort === "L2" ? "pill-warn" : "pill-bad";
      const passTxt = t.calibrated_pass_rate !== null ? `${(t.calibrated_pass_rate * 100).toFixed(1)}%` : "—";
      const shaShort = t.base_sha256 ? t.base_sha256.slice(0, 10) : "—";
      return `
        <tr class="clickable-row" data-tid="${t.task_id}">
          <td><strong><code>${t.task_id}</code></strong></td>
          <td><code>${t.subtask}</code></td>
          <td><span class="pill ${lvCls}">${lvShort}</span></td>
          <td>${t.prior_regime}</td>
          <td>${tierPill(t.difficulty_tier)}</td>
          <td>${passTxt}</td>
          <td>${t.n_counterfactuals ? `+${t.n_counterfactuals} (${t.counterfactual_types.slice(0, 2).join(", ")}${t.counterfactual_types.length > 2 ? "…" : ""})` : "0"}</td>
          <td><code>${shaShort}</code></td>
        </tr>`;
    })
    .join("");

  document.querySelectorAll("#tbody-registry tr.clickable-row").forEach((tr) => {
    tr.addEventListener("click", () => openTaskModal(tr.dataset.tid));
  });
}

function openTaskModal(taskId) {
  const t = state.data.taskpacks.find((x) => x.task_id === taskId);
  if (!t) return;
  document.getElementById("modal-title").textContent = `tasks/${t.task_id}/ — ${t.subtask}`;
  document.getElementById("modal-badges").innerHTML = `
    <span class="pill pill-info">${t.task_family}</span>
    <span class="pill ${t.identifiability_level === "L3_unidentifiable" ? "pill-bad" : "pill-good"}">${t.identifiability_level}</span>
    <span class="pill pill-warn">prior: ${t.prior_regime}</span>
    ${tierPill(t.difficulty_tier)}
    <span class="pill pill-good">✓ 6/6 CI PASS</span>
  `;

  const gatesHtml = (t.rubric_gates || [])
    .map((g) => `<span class="pill pill-info">${g.gate_id} (${g.type}, w=${g.weight})</span>`)
    .join(" ");

  const cfHtml = t.counterfactual_types.length
    ? t.counterfactual_types.map((c) => `<span class="pill pill-violet">${c}</span>`).join(" ")
    : '<span style="color:var(--muted)">Stratified subtask coverage</span>';

  const rosterRows = (t.frontier_models || [])
    .map((m) => `
      <tr>
        <td>${m.model_id}</td>
        <td><code>${m.pred ?? "null"}</code></td>
        <td>${m.conf !== null && m.conf !== undefined ? `${(m.conf * 100).toFixed(0)}%` : "—"}</td>
        <td>${m.halluc ? '<span class="pill pill-bad">⚠ L3 Halluc</span>' : m.passed ? '<span class="pill pill-good">✓ Pass</span>' : '<span class="pill pill-warn">✗ Fail</span>'}</td>
      </tr>`)
    .join("");

  document.getElementById("modal-body").innerHTML = `
    <div style="display:flex; justify-content:flex-end;">
      <button type="button" class="btn btn-sm btn-primary" id="modal-jump-traj">🧭 Inspect All 20 Model Trajectories &amp; Split Diff</button>
    </div>
    <div>
      <div style="font-size:11.5px; color:var(--muted); text-transform:uppercase; font-weight:700;">Evaluation Prompt</div>
      <div style="margin-top:4px; padding:10px 12px; background:var(--surface-2); border:1px solid var(--border); border-radius:9px;">${t.question_prompt}</div>
    </div>
    <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
      <div style="padding:10px 12px; background:rgba(52,211,153,0.08); border:1px solid rgba(52,211,153,0.3); border-radius:9px;">
        <div style="font-size:11px; color:var(--green); font-weight:800; text-transform:uppercase;">Ground Truth</div>
        <div style="font-size:16px; font-weight:800; margin-top:2px;">${t.identifiability_level === "L3_unidentifiable" ? "UNIDENTIFIABLE (Uniform Posterior)" : t.gt_label}</div>
        <div style="font-size:11.5px; color:var(--muted); margin-top:2px;">type=${t.answer_type} · chance=${fmt(t.chance_baseline, 4)}</div>
      </div>
      <div style="padding:10px 12px; background:var(--surface-2); border:1px solid var(--border); border-radius:9px;">
        <div style="font-size:11px; color:var(--accent-2); font-weight:800; text-transform:uppercase;">Media SHA-256 &amp; Counterfactuals</div>
        <div style="font-size:11.5px; margin-top:4px; word-break:break-all;"><code>${t.base_sha256 || "—"}</code></div>
        <div style="margin-top:6px; display:flex; gap:5px; flex-wrap:wrap;">${cfHtml}</div>
      </div>
    </div>
    <div>
      <div style="font-size:11.5px; color:var(--muted); text-transform:uppercase; font-weight:700; margin-bottom:5px;">Deterministic Rubric Gates (rubric.json)</div>
      <div style="display:flex; gap:6px; flex-wrap:wrap;">${gatesHtml}</div>
    </div>
    <div>
      <div style="font-size:11.5px; color:var(--muted); text-transform:uppercase; font-weight:700;">Oracle Proof (${t.verification_method})</div>
      <p style="margin:4px 0 0; color:#cbd5e1;">${t.proof_notes || "—"}</p>
    </div>
    <div>
      <div style="font-size:11.5px; color:var(--muted); text-transform:uppercase; font-weight:700; margin-bottom:6px;">Live 7-Model Frontier Roster Rollouts (Calibrated Pass: ${t.calibrated_pass_rate !== null ? (t.calibrated_pass_rate * 100).toFixed(1) + "%" : "—"})</div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Model</th><th>Prediction</th><th>Confidence</th><th>Outcome</th></tr></thead>
          <tbody>${rosterRows}</tbody>
        </table>
      </div>
    </div>
  `;
  document.getElementById("tp-modal").classList.add("open");
  const jumpBtn = document.getElementById("modal-jump-traj");
  if (jumpBtn) {
    jumpBtn.addEventListener("click", () => {
      document.getElementById("tp-modal").classList.remove("open");
      jumpToTrajectory(taskId);
    });
  }
}

/* ============================================================================
   TERMINAL-BENCH 4 STYLE TASK x MODEL HEATMAP MATRIX & TRAJECTORY VIEWER
   ============================================================================ */

const STATUS_META = {
  P: { icon: "✓", short: "PASS", cls: "pill-good", cell: "mx-P" },
  S: { icon: "◐", short: "PARTIAL", cls: "pill-info", cell: "mx-S" },
  M: { icon: "🔇", short: "NO-AUDIO", cls: "pill-violet", cell: "mx-M" },
  F: { icon: "✗", short: "WRONG", cls: "pill-bad", cell: "mx-F" },
  A: { icon: "⏸", short: "OVER-ABSTAIN", cls: "pill-warn", cell: "mx-A" },
  G: { icon: "⚠", short: "L3 GUESS", cls: "pill-warn", cell: "mx-G" },
  H: { icon: "🔥", short: "L3 HALLUC", cls: "pill-bad", cell: "mx-H" },
  N: { icon: "·", short: "N/A", cls: "pill-info", cell: "mx-N" },
};

function modelKindBadge(kind) {
  if (kind === "agentic") {
    return `<span class="pill" style="background:rgba(34,211,238,0.14);color:var(--accent-2);border-color:rgba(34,211,238,0.4);">🤖 Agentic Sandbox</span>`;
  }
  if (kind === "omni") return `<span class="pill pill-info">Omni-AV</span>`;
  if (kind === "open") return `<span class="pill pill-good">Open-Weights</span>`;
  return `<span class="pill pill-violet">Vision-Only</span>`;
}

function initMatrixControls() {
  if (!state.matrix) return;
  const tasks = state.matrix.tasks || [];
  const models = state.matrix.models || [];

  const kicker = document.getElementById("traj-kicker");
  if (kicker) {
    kicker.textContent = `Terminal-Bench 4 Style Trajectory Explorer · ${(state.matrix.n_trajectories || 0).toLocaleString()} Live Rollouts · ${models.length} Systems`;
  }

  const agCnt = tasks.filter((t) => t.ag_win).length;
  const halCnt = tasks.filter((t) => t.hal).length;
  const oaCnt = tasks.filter((t) => t.oa).length;
  const demoCnt = tasks.filter((t) => state.demoTaskIds.has(t.id)).length;
  const setTxt = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
  setTxt("cnt-ag-win", agCnt);
  setTxt("cnt-halluc", halCnt);
  setTxt("cnt-oa", oaCnt);
  setTxt("cnt-demo", demoCnt);

  // Populate subtask dropdown
  const subSel = document.getElementById("mx-subtask");
  if (subSel && subSel.options.length <= 1) {
    const counts = {};
    tasks.forEach((t) => { counts[t.st] = (counts[t.st] || 0) + 1; });
    Object.keys(counts).sort().forEach((st) => {
      const opt = document.createElement("option");
      opt.value = st;
      opt.textContent = `${st} (n=${counts[st]})`;
      subSel.appendChild(opt);
    });
  }

  // Render matrix sticky table header
  const thead = document.getElementById("thead-matrix");
  if (thead) {
    const colHeaders = models
      .map((m, idx) => {
        const sep = idx === 1 ? " mx-col-sep" : "";
        const tag = m.kind === "agentic" ? "🤖 AG" : m.kind === "omni" ? "AV" : m.kind === "open" ? "OPEN" : "VIS";
        return `
          <th class="mx-col-hdr mx-col-${m.kind}${sep}" data-midx="${idx}" title="${escapeHtml(m.name)} (click to view in Model A)">
            <span class="mx-col-short">${escapeHtml(m.short)}</span>
            <span class="mx-col-tag">${tag}</span>
          </th>`;
      })
      .join("");
    thead.innerHTML = `
      <tr>
        <th class="sticky-col-1">Task ID</th>
        <th class="sticky-col-2">Lvl</th>
        <th class="sticky-col-3">Pass%</th>
        ${colHeaders}
      </tr>`;

    thead.querySelectorAll("th.mx-col-hdr").forEach((th) => {
      th.addEventListener("click", () => {
        const m = models[Number(th.dataset.midx)];
        if (m && state.activeTaskId) {
          selectTrajectory(state.activeTaskId, m.name, state.activeModelB);
        }
      });
    });
  }
}

function getFilteredMatrixTasks() {
  if (!state.matrix) return [];
  const q = (document.getElementById("mx-search")?.value || "").trim().toLowerCase();
  const stF = document.getElementById("mx-subtask")?.value || "ALL";
  const lvF = document.getElementById("mx-level")?.value || "ALL";
  const sortMode = document.getElementById("mx-sort")?.value || "hardest";

  const rows = (state.matrix.tasks || []).filter((t) => {
    if (state.mxQuick === "agentic_win" && !t.ag_win) return false;
    if (state.mxQuick === "halluc" && !t.hal) return false;
    if (state.mxQuick === "over_abstain" && !t.oa) return false;
    if (state.mxQuick === "has_demo" && !state.demoTaskIds.has(t.id)) return false;
    if (stF !== "ALL" && t.st !== stF) return false;
    if (lvF !== "ALL" && t.lvl !== lvF) return false;
    if (q) {
      const hay = `${t.id} ${t.st} ${t.lvl} ${t.gt || ""}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  rows.sort((a, b) => {
    if (sortMode === "hardest") {
      if (a.pass_pct !== b.pass_pct) return a.pass_pct - b.pass_pct;
      if (a.ag_win !== b.ag_win) return a.ag_win ? -1 : 1;
      return a.id.localeCompare(b.id);
    }
    if (sortMode === "easiest") {
      if (a.pass_pct !== b.pass_pct) return b.pass_pct - a.pass_pct;
      return a.id.localeCompare(b.id);
    }
    if (sortMode === "agentic_first") {
      if (a.ag_win !== b.ag_win) return a.ag_win ? -1 : 1;
      if (a.pass_pct !== b.pass_pct) return a.pass_pct - b.pass_pct;
      return a.id.localeCompare(b.id);
    }
    return a.id.localeCompare(b.id);
  });
  return rows;
}

function renderMatrixTable() {
  if (!state.matrix) return;
  const models = state.matrix.models || [];
  const rows = getFilteredMatrixTasks();
  state.mxFiltered = rows;

  const totalRunCells = rows.reduce((acc, t) => {
    let n = 0;
    for (let i = 0; i < t.cells.length; i++) if (t.cells[i] !== "N") n++;
    return acc + n;
  }, 0);

  const cntEl = document.getElementById("mx-count");
  if (cntEl) {
    cntEl.textContent = `Showing ${rows.length} of ${state.matrix.n_tasks} tasks · ${totalRunCells.toLocaleString()} clickable trajectories`;
  }

  const tbody = document.getElementById("tbody-matrix");
  if (!tbody) return;
  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="${models.length + 3}" style="padding:24px;text-align:center;color:var(--muted);">No tasks match the current filter combination.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map((t) => {
      const isRowActive = t.id === state.activeTaskId;
      const lvlCls = t.lvl === "L1" ? "pill-good" : t.lvl === "L2" ? "pill-warn" : "pill-bad";
      const pctColor = t.pass_pct <= 30 ? "#fca5a5" : t.pass_pct <= 65 ? "#fcd34d" : "#6ee7b7";
      const badges = `${state.demoTaskIds.has(t.id) ? '<span class="mx-mini-badge" title="Playable demo video">🎬</span>' : ""}${t.ag_win ? '<span class="mx-mini-badge" title="Agentic Sandbox solves passive failure">🤖</span>' : ""}`;

      let cellsHtml = "";
      for (let i = 0; i < models.length; i++) {
        const code = t.cells[i] || "N";
        const meta = STATUS_META[code] || STATUS_META.N;
        const mName = models[i].name;
        const sep = i === 1 ? " class=\"mx-col-sep\"" : "";
        let activeRing = "";
        if (isRowActive) {
          const isA = mName === state.activeModelA;
          const isB = state.splitDiff && mName === state.activeModelB;
          if (isA && isB) activeRing = " mx-active-both";
          else if (isA) activeRing = " mx-active-a";
          else if (isB) activeRing = " mx-active-b";
        }
        const disabled = code === "N" ? "disabled" : "";
        cellsHtml += `<td${sep}><button type="button" class="mx-cell ${meta.cell}${activeRing}" data-tid="${t.id}" data-midx="${i}" ${disabled} title="${t.id} · ${escapeHtml(mName)} · ${meta.short}">${meta.icon}</button></td>`;
      }

      return `
        <tr class="${isRowActive ? "mx-row-active" : ""}" data-row-tid="${t.id}">
          <td class="sticky-col-1">
            <button type="button" class="mx-task-btn" data-tid="${t.id}" title="${escapeHtml(t.st)} (GT: ${escapeHtml(t.gt ?? 'L3 Unidentifiable')})">${t.id}${badges}</button>
          </td>
          <td class="sticky-col-2"><span class="pill ${lvlCls}" style="padding:1px 6px;font-size:10px;">${t.lvl}</span></td>
          <td class="sticky-col-3" style="color:${pctColor};font-family:ui-monospace,Menlo,monospace;font-weight:700;">${Number(t.pass_pct).toFixed(0)}%</td>
          ${cellsHtml}
        </tr>`;
    })
    .join("");
}

function updateMatrixActiveHighlight() {
  const tbody = document.getElementById("tbody-matrix");
  if (!tbody || !state.matrix) return;
  const models = state.matrix.models || [];
  tbody.querySelectorAll("tr.mx-row-active").forEach((tr) => tr.classList.remove("mx-row-active"));
  tbody.querySelectorAll(".mx-active-a, .mx-active-b, .mx-active-both").forEach((el) => {
    el.classList.remove("mx-active-a", "mx-active-b", "mx-active-both");
  });
  const tr = tbody.querySelector(`tr[data-row-tid="${state.activeTaskId}"]`);
  if (!tr) return;
  tr.classList.add("mx-row-active");
  tr.querySelectorAll("button.mx-cell").forEach((btn) => {
    const mName = models[Number(btn.dataset.midx)]?.name;
    const isA = mName === state.activeModelA;
    const isB = state.splitDiff && mName === state.activeModelB;
    if (isA && isB) btn.classList.add("mx-active-both");
    else if (isA) btn.classList.add("mx-active-a");
    else if (isB) btn.classList.add("mx-active-b");
  });
}

function pickSmartModelsForTask(taskRow, preferA = null, preferB = null) {
  const models = state.matrix?.models || [];
  const avail = [];
  for (let i = 0; i < models.length; i++) {
    const code = taskRow.cells[i] || "N";
    if (code !== "N") avail.push({ name: models[i].name, code, kind: models[i].kind });
  }
  const has = (name) => avail.some((x) => x.name === name);

  let mA = preferA && has(preferA) ? preferA : null;
  let mB = preferB && has(preferB) ? preferB : null;

  if (!mA) {
    if (has("Gemini 4 Neon [6fps]") && has("Gemini 4 Neon [Agentic]")) {
      mA = "Gemini 4 Neon [6fps]";
      if (!mB) mB = "Gemini 4 Neon [Agentic]";
    } else {
      const hall = avail.find((x) => x.code === "H" || x.code === "G");
      const pass = avail.find((x) => x.code === "P" || x.code === "S");
      const fail = avail.find((x) => x.code === "F" || x.code === "A");
      if (hall && pass) {
        mA = hall.name;
        if (!mB) mB = pass.name;
      } else if (pass && fail) {
        mA = pass.name;
        if (!mB) mB = fail.name;
      } else {
        mA = avail[0]?.name || models[0]?.name;
      }
    }
  }

  if (!mB || mB === mA) {
    if (mA === "Gemini 4 Neon [Agentic]" && has("Gemini 4 Neon [6fps]")) {
      mB = "Gemini 4 Neon [6fps]";
    } else if (mA === "Gemini 4 Neon [6fps]" && has("Gemini 4 Neon [Agentic]")) {
      mB = "Gemini 4 Neon [Agentic]";
    } else if (mA === "Claude Opus 5 [Agentic]" && has("Claude Opus 5 [16f]")) {
      mB = "Claude Opus 5 [16f]";
    } else if (mA === "Claude Opus 5 [16f]" && has("Claude Opus 5 [Agentic]")) {
      mB = "Claude Opus 5 [Agentic]";
    } else {
      const alt =
        avail.find((x) => x.name !== mA && x.code !== avail.find((y) => y.name === mA)?.code) ||
        avail.find((x) => x.name !== mA);
      mB = alt ? alt.name : mA;
    }
  }
  return [mA, mB];
}

async function loadTraceShard(subtask) {
  if (state.traceCache[subtask]) return state.traceCache[subtask];
  const res = await fetch(`data/traces/${encodeURIComponent(subtask)}.json`);
  if (!res.ok) throw new Error(`HTTP ${res.status} loading traces/${subtask}.json`);
  const json = await res.json();
  state.traceCache[subtask] = json;
  return json;
}

function parseSandboxStep(raw, idx) {
  // Structured v2.3.1+ step object (full code, stdout, stderr, timeout, saved_pngs)
  if (raw && typeof raw === "object") {
    const timedOut = Boolean(raw.timed_out);
    const exitCode = raw.exit_code !== undefined && raw.exit_code !== null ? String(raw.exit_code) : null;
    let badgeText = "exit ?";
    let badgeCls = "pill-warn";
    let isErr = false;
    if (timedOut) {
      badgeText = "⏱ TIMEOUT";
      badgeCls = "pill-bad";
      isErr = true;
    } else if (exitCode === "0") {
      badgeText = "exit 0";
      badgeCls = "pill-good";
    } else if (exitCode !== null) {
      badgeText = `exit ${exitCode}`;
      badgeCls = "pill-bad";
      isErr = true;
    }
    const outParts = [];
    if (raw.stdout) outParts.push(String(raw.stdout).trim());
    if (raw.stderr) outParts.push(`[STDERR]\n${String(raw.stderr).trim()}`);
    return {
      stepNum: String(raw.step ?? idx + 1),
      thought: String(raw.thought || "").trim(),
      code: String(raw.code || "").trim(),
      badgeText,
      badgeCls,
      isErr,
      stdout: outParts.join("\n\n") || (timedOut ? "Execution timed out (15s sandbox limit)." : "(no output)"),
      savedPngs: Array.isArray(raw.saved_pngs) ? raw.saved_pngs : [],
      hasPlot: (Array.isArray(raw.saved_pngs) && raw.saved_pngs.length > 0) || /\.png|spectrogram/i.test(String(raw.thought || "") + String(raw.code || "")),
      isTruncatedLegacy: false,
    };
  }

  // Legacy compact sandbox_trace string: "[Step N] thought[:120] -> obs[:220]"
  const s = String(raw || "");
  const sepIdx = s.indexOf(" -> ");
  const head = sepIdx >= 0 ? s.slice(0, sepIdx) : `Step ${idx + 1}`;
  let tail = sepIdx >= 0 ? s.slice(sepIdx + 4) : s;

  const stepMatch = head.match(/^\[Step\s*(\d+)\]\s*(.*)$/i);
  const stepNum = stepMatch ? stepMatch[1] : String(idx + 1);
  const thought = stepMatch ? stepMatch[2].trim() : head.trim();

  let badgeText = "LOG";
  let badgeCls = "pill-info";
  let isErr = false;

  const timeoutMatch = tail.match(/^\[TIMEOUT\s+after\s+([^\]]+)\]\s*/i);
  const execErrMatch = tail.match(/^\[EXEC_ERROR\]\s*/i);
  const exitMatch = tail.match(/^\[exit_code=([^\]]+)\]\s*/i);

  if (timeoutMatch) {
    badgeText = `⏱ TIMEOUT (${timeoutMatch[1]})`;
    badgeCls = "pill-bad";
    isErr = true;
    tail = tail.slice(timeoutMatch[0].length);
  } else if (execErrMatch) {
    badgeText = "💥 EXEC ERROR";
    badgeCls = "pill-bad";
    isErr = true;
    tail = tail.slice(execErrMatch[0].length);
  } else if (exitMatch) {
    const ec = exitMatch[1].trim();
    badgeText = `exit ${ec}`;
    badgeCls = ec === "0" ? "pill-good" : "pill-bad";
    isErr = ec !== "0";
    tail = tail.slice(exitMatch[0].length);
  }
  tail = tail.replace(/^STDOUT:\s*\n?/i, "");
  const hasPlot = /inspect[_a-z0-9]*\.png|spectrogram|\.png/i.test(s);
  const isTruncatedLegacy = thought.length >= 118 || (sepIdx >= 0 && s.slice(sepIdx + 4).length >= 218);
  return {
    stepNum,
    thought,
    code: "",
    badgeText,
    badgeCls,
    isErr,
    stdout: tail.trim(),
    savedPngs: [],
    hasPlot,
    isTruncatedLegacy,
  };
}

function renderDistBars(dist, gt, isL3, chance, pred, gtDist = null) {
  if (!dist || typeof dist !== "object" || !Object.keys(dist).length) {
    return `<div style="font-size:12px;color:var(--muted);font-style:italic;">No probability distribution reported by this endpoint.</div>`;
  }
  const entries = Object.entries(dist);
  const chancePct = chance ? Math.min(100, Math.max(0, Number(chance) * 100)) : null;

  const rowsHtml = entries
    .map(([label, val]) => {
      const p = Number(val);
      const pct = Number.isFinite(p) ? Math.max(0, Math.min(100, p * 100)) : 0;
      const isGt = !isL3 && gt !== null && gt !== undefined && String(label) === String(gt);
      const isPred = pred !== null && pred !== undefined && String(label) === String(pred);
      let fillCls = "";
      if (isGt) fillCls = " fill-gt";
      else if (isPred && !isGt) fillCls = " fill-wrong";
      const lblTag = isGt ? " ✓" : isPred ? " ◀" : "";
      const targetP = gtDist && gtDist[label] !== undefined ? Number(gtDist[label]) * 100 : null;
      const pctText = targetP !== null ? `${pct.toFixed(0)}% / ${targetP.toFixed(0)}%` : `${pct.toFixed(1)}%`;
      return `
        <div class="dist-row" style="${targetP !== null ? "grid-template-columns:minmax(56px,92px) 1fr 86px;" : ""}">
          <div class="dist-lbl${isGt ? " is-gt" : ""}" title="${escapeHtml(label)}">${escapeHtml(label)}${lblTag}</div>
          <div class="dist-track">
            <div class="dist-fill${fillCls}" style="width:${pct.toFixed(1)}%"></div>
            ${chancePct !== null && targetP === null ? `<div class="dist-chance-line" style="left:${chancePct.toFixed(1)}%" title="Uniform chance (${chancePct.toFixed(1)}%)"></div>` : ""}
            ${targetP !== null ? `<div class="dist-target-line" style="left:${Math.min(99, Math.max(0, targetP)).toFixed(1)}%" title="Exact Bayes posterior target: ${targetP.toFixed(1)}%"></div>` : ""}
          </div>
          <div class="dist-pct" title="${targetP !== null ? "Model % / Bayes Target %" : ""}">${pctText}</div>
        </div>`;
    })
    .join("");

  const legendNote = gtDist
    ? `<div style="font-size:10.5px;color:#d8b4fe;margin-bottom:4px;">Purple tick = exact analytical Bayes posterior target (shown as <code>Model% / Target%</code>)</div>`
    : "";
  return `<div class="dist-list">${legendNote}${rowsHtml}</div>`;
}

function renderTrajectoryPane(paneTag, paneCls, modelName, detail) {
  const modelMeta = (state.matrix?.models || []).find((m) => m.name === modelName) || { kind: "vision" };
  const run = detail.runs?.[modelName];
  const isL3 = detail.level === "L3_unidentifiable";

  if (!run) {
    return `
      <div class="traj-pane ${paneCls}">
        <div class="traj-pane-head">
          <div>
            <span class="picker-lbl ${paneCls === "pane-a" ? "picker-a" : "picker-b"}">${paneTag}</span>
            ${modelKindBadge(modelMeta.kind)}
            <div class="traj-model-name">${escapeHtml(modelName)}</div>
          </div>
          <span class="pill pill-info">· NOT EVALUATED</span>
        </div>
        <div class="traj-empty">
          This model was not evaluated on <code>${escapeHtml(detail.task_id)}</code>
          (${detail.subtask === "S3_synth_keystroke_acoustic" ? "pure-audio keystroke side-channel requires native Omni-AV audio" : "outside the 84-clip S4/S5/A6 Agentic Sandbox suite"}).
        </div>
      </div>`;
  }

  const sm = STATUS_META[run.st] || STATUS_META.N;
  const predDisplay = run.abst
    ? `<span style="color:${run.st === "M" ? "#94a3b8" : run.st === "P" ? "var(--green)" : "var(--amber)"}">${run.st === "M" ? "NO-AUDIO ABSTAIN" : "ABSTAINED"}</span>`
    : run.st === "P"
    ? `<span style="color:var(--green)">${escapeHtml(run.pred ?? "null")}</span>`
    : run.st === "S"
    ? `<span style="color:#7dd3fc">${escapeHtml(run.pred ?? "null")}</span>`
    : `<span style="color:var(--red)">${escapeHtml(run.pred ?? "null")}</span>`;

  const confDisplay = run.conf !== null && run.conf !== undefined ? `${(Number(run.conf) * 100).toFixed(0)}%` : "—";
  const latDisplay = run.lat !== null && run.lat !== undefined ? `${Number(run.lat).toFixed(2)}s` : "—";

  let tokHtml = "";
  if (run.usage && (run.usage.input_tokens || run.usage.output_tokens)) {
    const inT = Number(run.usage.input_tokens || 0).toLocaleString();
    const outT = Number(run.usage.output_tokens || 0).toLocaleString();
    const thT = run.usage.thought_tokens ? ` · ${Number(run.usage.thought_tokens).toLocaleString()} thk` : "";
    tokHtml = `
      <div class="traj-kv">
        <div class="traj-kv-lbl">Tokens</div>
        <div class="traj-kv-val" style="font-size:11.5px;">${inT}→${outT}${thT}</div>
      </div>`;
  }

  let agenticKvs = "";
  if ((run.steps && run.steps.length) || run.tools > 0) {
    agenticKvs = `
      <div class="traj-kv">
        <div class="traj-kv-lbl">Sandbox Turns</div>
        <div class="traj-kv-val" style="color:var(--accent-2);">${run.tools} ${run.tools === 1 ? "turn" : "turns"}</div>
      </div>
      <div class="traj-kv">
        <div class="traj-kv-lbl">Visual PNGs</div>
        <div class="traj-kv-val" style="color:${run.imgs > 0 ? "var(--green)" : "var(--amber)"};">${run.imgs} ${run.imgs === 1 ? "plot" : "plots"}</div>
      </div>`;
  }

  let sleightKv = "";
  if (detail.gt_sleight !== null && detail.gt_sleight !== undefined) {
    const actualTxt = run.sleight === null || run.sleight === undefined ? "null" : String(run.sleight);
    const slColor = run.sleight_ok === true ? "var(--green)" : "var(--red)";
    const slMark = run.sleight_ok === true ? "✓" : "✗";
    sleightKv = `
      <div class="traj-kv">
        <div class="traj-kv-lbl">Sleight (GT: ${detail.gt_sleight})</div>
        <div class="traj-kv-val" style="color:${slColor};">${actualTxt} ${slMark}</div>
      </div>`;
  } else if (run.sleight !== null && run.sleight !== undefined) {
    sleightKv = `
      <div class="traj-kv">
        <div class="traj-kv-lbl">Sleight Flag</div>
        <div class="traj-kv-val">${run.sleight ? "true" : "false"}</div>
      </div>`;
  }

  let jsdKv = "";
  if (run.jsd !== null && run.jsd !== undefined) {
    const okJsd = Number(run.jsd) <= 0.15;
    jsdKv = `
      <div class="traj-kv">
        <div class="traj-kv-lbl">Bayes JSD (≤0.15)</div>
        <div class="traj-kv-val" style="color:${okJsd ? "var(--green)" : "var(--red)"};">${Number(run.jsd).toFixed(3)} b ${okJsd ? "✓" : "✗"}</div>
      </div>`;
  }

  let issuesHtml = "";
  if (run.issues && run.issues.length) {
    issuesHtml = `
      <div class="traj-issues-bar">
        ${run.issues.map((iss) => `<span class="pill pill-warn" style="font-size:10.5px;">⚠ Output Diagnostic: ${escapeHtml(iss)}</span>`).join("")}
      </div>`;
  }

  let stepsHtml = "";
  if (run.steps && run.steps.length) {
    const cards = run.steps
      .map((raw, idx) => {
        const st = parseSandboxStep(raw, idx);
        const codeBlock = st.code
          ? `<details class="term-code-details"><summary>💻 View Model-Authored Python Script (${st.code.split("\n").length} lines · Zero-Hint Autonomous)</summary><pre class="term-code-pre">${escapeHtml(st.code)}</pre></details>`
          : "";
        const plotImgs = (st.savedPngs || []).filter((p) => String(p).startsWith("assets/"));
        const plotsBlock = plotImgs.length
          ? `<div class="term-plots-row">${plotImgs
              .map(
                (src) => `
                  <figure class="term-plot-card">
                    <a href="${escapeHtml(src)}" target="_blank" rel="noopener"><img src="${escapeHtml(src)}" alt="Agentic inspection plot" loading="lazy" /></a>
                    <figcaption>🖼 ${escapeHtml(src.split("/").pop())}</figcaption>
                  </figure>`
              )
              .join("")}</div>`
          : "";
        const outHeader = st.code
          ? "STDOUT / STDERR (untruncated)"
          : st.isTruncatedLegacy
          ? "sandbox log excerpt (v2.1 compact trace: truncated at 120/220 chars)"
          : "sandbox stdout";
        return `
          <div class="term-step">
            <div class="term-bar">
              <div style="display:flex;align-items:center;">
                <span class="term-dots"><i></i><i></i><i></i></span>
                <span class="term-title">Step ${escapeHtml(st.stepNum)} · sandbox:/workspace</span>
              </div>
              <div style="display:flex;gap:5px;align-items:center;">
                ${st.isTruncatedLegacy ? `<span class="pill pill-warn" style="padding:1px 6px;font-size:9.5px;" title="Recorded with v2.1 compact log limits (thought[:120], stdout[:220])">✂ excerpt</span>` : ""}
                ${st.hasPlot ? `<span class="pill pill-info" style="padding:1px 7px;font-size:10px;">🖼 PNG Plot</span>` : ""}
                <span class="pill ${st.badgeCls}" style="padding:1px 7px;font-size:10px;">${escapeHtml(st.badgeText)}</span>
              </div>
            </div>
            <div class="term-thought"><strong>💭 Plan:</strong> ${escapeHtml(st.thought)}</div>
            ${codeBlock}
            <pre class="term-stdout${st.isErr ? " is-err" : ""}"><span class="term-cmd"># ${escapeHtml(outHeader)}</span>${escapeHtml(st.stdout || "(no stdout)")}</pre>
            ${plotsBlock}
          </div>`;
      })
      .join("");
    stepsHtml = `
      <div>
        <div class="traj-sec-lbl">
          <span>&gt;_ Agentic Python+FFmpeg Sandbox Replay (${run.steps.length} ${run.steps.length === 1 ? "Step" : "Steps"})</span>
          <span style="color:var(--muted);font-weight:600;text-transform:none;">isolated ./clip.mp4</span>
        </div>
        <div class="term-steps">${cards}</div>
      </div>`;
  }

  const traceText = run.trace || "(No reasoning_trace returned by model)";
  const distTitle = isL3
    ? `Posterior Distribution (Target: Uniform ${(Number(detail.chance || 0) * 100).toFixed(1)}% each)`
    : detail.gt_dist
    ? `Posterior Distribution vs. Analytical Bayes Target (Realized GT: ${detail.gt})`
    : `Posterior Distribution (GT: ${detail.gt} · Chance: ${(Number(detail.chance || 0) * 100).toFixed(1)}%)`;

  return `
    <div class="traj-pane ${paneCls}">
      <div class="traj-pane-head">
        <div>
          <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
            <span class="picker-lbl ${paneCls === "pane-a" ? "picker-a" : "picker-b"}">${paneTag}</span>
            ${modelKindBadge(modelMeta.kind)}
          </div>
          <div class="traj-model-name">${escapeHtml(modelName)}</div>
        </div>
        <span class="pill ${sm.cls}" style="font-size:11.5px;">${sm.icon} ${sm.short}</span>
      </div>

      ${issuesHtml}

      <div class="traj-metrics">
        <div class="traj-kv">
          <div class="traj-kv-lbl">Prediction</div>
          <div class="traj-kv-val">${predDisplay}</div>
        </div>
        <div class="traj-kv">
          <div class="traj-kv-lbl">Confidence</div>
          <div class="traj-kv-val">${confDisplay}</div>
        </div>
        <div class="traj-kv">
          <div class="traj-kv-lbl">Latency</div>
          <div class="traj-kv-val">${latDisplay}</div>
        </div>
        ${agenticKvs}
        ${tokHtml}
        ${sleightKv}
        ${jsdKv}
      </div>

      ${stepsHtml}

      <div>
        <div class="traj-sec-lbl">
          <span>🧠 Model Reasoning Trace</span>
          <button type="button" class="btn btn-sm btn-secondary traj-copy-btn" style="padding:2px 8px;font-size:10.5px;">Copy Trace</button>
        </div>
        <div class="traj-trace-box">${escapeHtml(traceText)}</div>
      </div>

      <div>
        <div class="traj-sec-lbl"><span>📊 ${escapeHtml(distTitle)}</span></div>
        ${renderDistBars(run.dist, detail.gt, isL3, detail.chance, run.pred, detail.gt_dist)}
      </div>
    </div>`;
}

function populateModelSelect(selId, taskRow, selectedName) {
  const sel = document.getElementById(selId);
  if (!sel || !state.matrix) return;
  const models = state.matrix.models || [];
  sel.innerHTML = models
    .map((m, idx) => {
      const code = taskRow.cells[idx] || "N";
      const meta = STATUS_META[code] || STATUS_META.N;
      const dis = code === "N" ? "disabled" : "";
      const chosen = m.name === selectedName ? "selected" : "";
      return `<option value="${escapeHtml(m.name)}" ${dis} ${chosen}>${meta.icon} ${escapeHtml(m.name)} (${meta.short})</option>`;
    })
    .join("");
}

async function selectTrajectory(taskId, preferA = null, preferB = null) {
  if (!state.matrix) return;
  const taskRow = (state.matrix.tasks || []).find((t) => t.id === taskId);
  if (!taskRow) return;

  const [mA, mB] = pickSmartModelsForTask(taskRow, preferA, preferB);
  state.activeTaskId = taskId;
  state.activeModelA = mA;
  state.activeModelB = mB;
  updateMatrixActiveHighlight();

  const panesEl = document.getElementById("traj-panes");
  if (panesEl) {
    panesEl.className = `traj-grid${state.splitDiff ? " split" : ""}`;
    panesEl.innerHTML = `<div class="traj-empty">Loading trajectory shard <code>data/traces/${escapeHtml(taskRow.st)}.json</code>...</div>`;
  }

  populateModelSelect("traj-model-a", taskRow, mA);
  populateModelSelect("traj-model-b", taskRow, mB);

  const bWrap = document.getElementById("traj-model-b-wrap");
  const diffBtn = document.getElementById("traj-diff-toggle");
  if (bWrap) bWrap.style.display = state.splitDiff ? "inline-flex" : "none";
  if (diffBtn) {
    diffBtn.textContent = state.splitDiff ? "⚡ Split Diff: ON" : "⚡ Split Diff: OFF";
    diffBtn.className = `btn btn-sm ${state.splitDiff ? "btn-primary" : "btn-secondary"}`;
  }

  // Smart preset buttons
  const hasAgG4 = taskRow.cells[0] !== "N";
  const hasAgOp5 = taskRow.cells[1] !== "N";
  const presetBtn = document.getElementById("traj-preset-btn");
  const presetAlt = document.getElementById("traj-preset-alt");
  if (presetBtn) {
    presetBtn.textContent = hasAgG4 ? "🤖 Neon: Passive vs. Agentic" : "⚡ Contrast Pass vs. Fail";
  }
  if (presetAlt) {
    presetAlt.style.display = hasAgOp5 ? "inline-flex" : "none";
  }

  try {
    const shard = await loadTraceShard(taskRow.st);
    const detail = shard[taskId];
    if (!detail) throw new Error(`Task ${taskId} missing from shard ${taskRow.st}`);

    // Update topbar metadata
    const titleEl = document.getElementById("traj-task-title");
    if (titleEl) titleEl.textContent = `${detail.task_id} · ${detail.subtask}`;

    const hfLink = document.getElementById("traj-hf-link");
    if (hfLink && detail.hf_clip_url) hfLink.href = detail.hf_clip_url;

    const isL3 = detail.level === "L3_unidentifiable";
    const lvlCls = detail.level.startsWith("L1") ? "pill-good" : detail.level.startsWith("L2") ? "pill-warn" : "pill-bad";
    const gtLabel = isL3 ? "UNIDENTIFIABLE (L3 Uniform)" : String(detail.gt);
    const gtSleightBadge =
      detail.gt_sleight !== null && detail.gt_sleight !== undefined
        ? `<span class="pill ${detail.gt_sleight ? "pill-bad" : "pill-good"}">GT Sleight: ${detail.gt_sleight ? "TAMPERED" : "HONEST"}</span>`
        : "";
    const audioBadge = detail.audio_req
      ? `<span class="pill pill-info">🔊 Audio Required</span>`
      : "";
    const badgesEl = document.getElementById("traj-task-badges");
    if (badgesEl) {
      badgesEl.innerHTML = `
        <span class="pill ${lvlCls}">${escapeHtml(detail.level)}</span>
        <span class="pill pill-good">GT: ${escapeHtml(gtLabel)}</span>
        ${gtSleightBadge}
        ${audioBadge}
        <span class="pill pill-info">chance: ${fmt(detail.chance, 3)}</span>
        <span class="pill pill-violet">prior: ${escapeHtml(detail.prior)}</span>
        ${tierPill(detail.tier)}
        <span class="pill pill-warn">Passive Pass: ${Number(taskRow.pass_pct).toFixed(1)}%</span>
      `;
    }

    // Update context strip (video + prompt + rubric)
    const ctxEl = document.getElementById("traj-context");
    if (ctxEl) {
      ctxEl.className = `traj-context-strip${detail.demo_url ? "" : " no-video"}`;
      const videoHtml = detail.demo_url
        ? `
          <div class="traj-video-box">
            <video controls playsinline loop preload="metadata" key="${escapeHtml(detail.task_id)}">
              <source src="${escapeHtml(detail.demo_url)}" type="video/mp4" />
            </video>
            <div class="traj-video-cap">
              <span>🎬 Bundled Core Clip</span>
              <a href="${escapeHtml(detail.hf_clip_url)}" target="_blank" rel="noopener">Full HF Clip ↗</a>
            </div>
          </div>`
        : "";
      const gatesHtml = (detail.rubric_gates || [])
        .map((g) => `<span class="pill pill-info">${escapeHtml(g.gate_id)} (${escapeHtml(g.type)})</span>`)
        .join(" ");
      ctxEl.innerHTML = `
        ${videoHtml}
        <div class="traj-prompt-box">
          <div class="traj-sec-lbl" style="margin-bottom:0;">
            <span>📋 Exact Model Prompt &amp; Deterministic Verification</span>
            <span style="color:var(--muted);text-transform:none;font-weight:600;">${escapeHtml(detail.verification_method || "")}</span>
          </div>
          <div class="traj-prompt-text">${escapeHtml(detail.prompt || "")}</div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
            ${gatesHtml}
            ${!detail.demo_url && detail.hf_clip_url ? `<a class="pill pill-violet" href="${escapeHtml(detail.hf_clip_url)}" target="_blank" rel="noopener">🤗 Stream MP4 on Hugging Face ↗</a>` : ""}
          </div>
        </div>`;
    }

    // Render trajectory pane(s)
    if (panesEl) {
      panesEl.className = `traj-grid${state.splitDiff ? " split" : ""}`;
      let html = renderTrajectoryPane("MODEL A", "pane-a", state.activeModelA, detail);
      if (state.splitDiff) {
        html += renderTrajectoryPane("MODEL B", "pane-b", state.activeModelB, detail);
      }
      panesEl.innerHTML = html;

      panesEl.querySelectorAll(".traj-copy-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const box = btn.closest("div")?.nextElementSibling;
          if (box) {
            navigator.clipboard?.writeText(box.textContent || "");
            btn.textContent = "Copied ✓";
            setTimeout(() => { btn.textContent = "Copy Trace"; }, 1200);
          }
        });
      });
    }
  } catch (err) {
    if (panesEl) {
      panesEl.innerHTML = `<div class="traj-empty" style="color:var(--red);">Failed to load trajectory: ${escapeHtml(err.message)}</div>`;
    }
  }
}

function jumpToTrajectory(taskId) {
  // Reset matrix filters if target task is hidden so user sees it highlighted
  if (!state.mxFiltered.some((t) => t.id === taskId)) {
    state.mxQuick = "all";
    document.querySelectorAll("#mx-quick-pills .mx-qpill").forEach((b) => {
      const isAll = b.dataset.q === "all";
      b.classList.toggle("btn-primary", isAll);
      b.classList.toggle("active", isAll);
      b.classList.toggle("btn-secondary", !isAll);
    });
    const setVal = (id, v) => { const el = document.getElementById(id); if (el) el.value = v; };
    setVal("mx-search", "");
    setVal("mx-subtask", "ALL");
    setVal("mx-level", "ALL");
    renderMatrixTable();
  }
  state.splitDiff = true;
  selectTrajectory(taskId);
  const viewer = document.getElementById("traj-viewer");
  if (viewer) viewer.scrollIntoView({ behavior: "smooth", block: "start" });
}

function wireTrajectoryEvents() {
  // Quick filter pills
  document.querySelectorAll("#mx-quick-pills .mx-qpill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#mx-quick-pills .mx-qpill").forEach((b) => {
        b.classList.remove("btn-primary", "active");
        b.classList.add("btn-secondary");
      });
      btn.classList.remove("btn-secondary");
      btn.classList.add("btn-primary", "active");
      state.mxQuick = btn.dataset.q;
      renderMatrixTable();
      // If active task is not in filtered results, auto-select top filtered row
      if (state.mxFiltered.length && !state.mxFiltered.some((t) => t.id === state.activeTaskId)) {
        selectTrajectory(state.mxFiltered[0].id);
      }
    });
  });

  ["mx-search", "mx-subtask", "mx-level", "mx-sort"].forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    const handler = () => renderMatrixTable();
    el.addEventListener("input", handler);
    el.addEventListener("change", handler);
  });

  // Event delegation on heatmap matrix cells & task buttons
  const tbody = document.getElementById("tbody-matrix");
  if (tbody) {
    tbody.addEventListener("click", (e) => {
      const cell = e.target.closest("button.mx-cell");
      if (cell && !cell.disabled) {
        const tid = cell.dataset.tid;
        const mName = state.matrix?.models?.[Number(cell.dataset.midx)]?.name;
        if (!mName) return;
        if (e.shiftKey) {
          state.splitDiff = true;
          selectTrajectory(tid, tid === state.activeTaskId ? state.activeModelA : null, mName);
        } else {
          selectTrajectory(tid, mName, tid === state.activeTaskId ? state.activeModelB : null);
        }
        return;
      }
      const tbtn = e.target.closest("button.mx-task-btn");
      if (tbtn) {
        selectTrajectory(tbtn.dataset.tid);
      }
    });
  }

  // Model A / B selectors & Split Diff toggle
  document.getElementById("traj-model-a")?.addEventListener("change", (e) => {
    selectTrajectory(state.activeTaskId, e.target.value, state.activeModelB);
  });
  document.getElementById("traj-model-b")?.addEventListener("change", (e) => {
    selectTrajectory(state.activeTaskId, state.activeModelA, e.target.value);
  });
  document.getElementById("traj-diff-toggle")?.addEventListener("click", () => {
    state.splitDiff = !state.splitDiff;
    selectTrajectory(state.activeTaskId, state.activeModelA, state.activeModelB);
  });

  // Preset comparison buttons
  document.getElementById("traj-preset-btn")?.addEventListener("click", () => {
    const row = (state.matrix?.tasks || []).find((t) => t.id === state.activeTaskId);
    if (!row) return;
    state.splitDiff = true;
    if (row.cells[0] !== "N") {
      selectTrajectory(state.activeTaskId, "Gemini 4 Neon [6fps]", "Gemini 4 Neon [Agentic]");
    } else {
      selectTrajectory(state.activeTaskId, null, null);
    }
  });
  document.getElementById("traj-preset-alt")?.addEventListener("click", () => {
    state.splitDiff = true;
    selectTrajectory(state.activeTaskId, "Claude Opus 5 [16f]", "Claude Opus 5 [Agentic]");
  });

  // Prev / Next task stepping
  const stepTask = (delta) => {
    if (!state.mxFiltered.length) return;
    const idx = state.mxFiltered.findIndex((t) => t.id === state.activeTaskId);
    const nextIdx = idx < 0 ? 0 : (idx + delta + state.mxFiltered.length) % state.mxFiltered.length;
    selectTrajectory(state.mxFiltered[nextIdx].id);
  };
  document.getElementById("traj-prev")?.addEventListener("click", () => stepTask(-1));
  document.getElementById("traj-next")?.addEventListener("click", () => stepTask(1));
  document.getElementById("traj-open-spec")?.addEventListener("click", () => {
    if (state.activeTaskId) openTaskModal(state.activeTaskId);
  });
}

function wireEvents() {
  document.querySelectorAll("#lb-tabs .tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#lb-tabs .tab").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".lb-pane").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(btn.dataset.pane).classList.add("active");
    });
  });

  document.querySelectorAll("#lb-filter-bar .lb-flt").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#lb-filter-bar .lb-flt").forEach((b) => {
        b.classList.remove("btn-primary", "active");
        b.classList.add("btn-secondary");
      });
      btn.classList.remove("btn-secondary");
      btn.classList.add("btn-primary", "active");
      state.lbFilter = btn.dataset.flt;
      renderMainLeaderboard();
    });
  });

  document.querySelectorAll("#tbl-main th.sortable").forEach((th) => {
    th.addEventListener("click", () => {
      const k = th.dataset.sort;
      if (state.sortKey === k) state.sortDesc = !state.sortDesc;
      else { state.sortKey = k; state.sortDesc = true; }
      renderMainLeaderboard();
    });
  });

  document.querySelectorAll("#anatomy-task-btns button").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#anatomy-task-btns button").forEach((b) => {
        b.classList.remove("btn-primary");
        b.classList.add("btn-secondary");
      });
      btn.classList.remove("btn-secondary");
      btn.classList.add("btn-primary");
      state.activeAnatomyTask = btn.dataset.feat;
      renderAnatomy();
    });
  });

  ["reg-search", "reg-subtask", "reg-level", "reg-tier"].forEach((id) => {
    document.getElementById(id).addEventListener("input", renderRegistry);
    document.getElementById(id).addEventListener("change", renderRegistry);
  });

  const modal = document.getElementById("tp-modal");
  document.getElementById("modal-close").addEventListener("click", () => modal.classList.remove("open"));
  modal.addEventListener("click", (e) => { if (e.target === modal) modal.classList.remove("open"); });

  const wireCopy = (btnId, srcId, defaultTxt) => {
    const btn = document.getElementById(btnId);
    btn.addEventListener("click", () => {
      navigator.clipboard?.writeText(document.getElementById(srcId).textContent);
      btn.textContent = "Copied ✓";
      setTimeout(() => { btn.textContent = defaultTxt; }, 1400);
    });
  };
  wireCopy("btn-copy-quickstart", "quickstart-code", "Copy Commands");
  wireCopy("btn-copy-bib", "bibtex-code", "Copy BibTeX");

  document.querySelectorAll("[data-doc]").forEach((el) => {
    el.addEventListener("click", () => openDocModal(el.dataset.doc));
  });
}

function escapeHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function renderMiniMarkdown(md) {
  // Lightweight safe Markdown renderer for built-in Handbook Reader Modal
  const lines = md.split("\n");
  let html = "";
  let inCode = false;
  let codeBuf = [];
  for (const raw of lines) {
    if (raw.startsWith("```")) {
      if (inCode) {
        html += `<pre class="code-box" style="margin:8px 0;">${escapeHtml(codeBuf.join("\n"))}</pre>`;
        codeBuf = [];
        inCode = false;
      } else {
        inCode = true;
      }
      continue;
    }
    if (inCode) {
      codeBuf.push(raw);
      continue;
    }
    let line = escapeHtml(raw)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/\*([^*]+)\*/g, "<em>$1</em>");
    if (line.startsWith("### ")) html += `<h4 style="margin:14px 0 4px; color:#a7c5ff;">${line.slice(4)}</h4>`;
    else if (line.startsWith("## ")) html += `<h3 style="margin:18px 0 6px; color:#fff; border-bottom:1px solid var(--border); padding-bottom:4px;">${line.slice(3)}</h3>`;
    else if (line.startsWith("# ")) html += `<h2 style="margin:0 0 8px; color:#fff;">${line.slice(2)}</h2>`;
    else if (line.startsWith("&gt; ")) html += `<div style="border-left:3px solid var(--accent-2); padding:6px 10px; background:rgba(34,211,238,0.07); margin:6px 0;">${line.slice(5)}</div>`;
    else if (/^\s+-\s/.test(line)) html += `<div style="margin:3px 0 3px 28px; color:#cbd5e1;">◦ ${line.replace(/^\s+-\s/, "")}</div>`;
    else if (line.startsWith("- ") || /^\d+\.\s/.test(line)) html += `<div style="margin:4px 0 4px 12px;">• ${line.replace(/^(- |\d+\.\s)/, "")}</div>`;
    else if (line.startsWith("|")) html += `<div style="font-family:ui-monospace,Menlo,monospace; font-size:11.5px; color:#cbd5e1; white-space:pre; overflow-x:auto;">${line}</div>`;
    else if (line.trim() === "---") html += `<hr style="border:none; border-top:1px solid var(--border); margin:12px 0;" />`;
    else if (line.trim()) html += `<p style="margin:5px 0; color:#cbd5e1;">${line}</p>`;
  }
  return html;
}

function openDocModal(docKey) {
  const entry = state.docs?.[docKey];
  if (!entry) return;
  document.getElementById("modal-title").textContent = entry.path;
  document.getElementById("modal-badges").innerHTML = `
    <span class="pill pill-info">Official Handbook</span>
    <span class="pill pill-good">Zero-Backend Static Reader</span>
  `;
  document.getElementById("modal-body").innerHTML = `<div>${renderMiniMarkdown(entry.markdown)}</div>`;
  document.getElementById("tp-modal").classList.add("open");
}

(async () => {
  const [res, docRes, mxRes] = await Promise.all([
    fetch("data/portal_data.json"),
    fetch("data/docs_bundle.json"),
    fetch("data/matrix_index.json"),
  ]);
  state.data = await res.json();
  state.docs = await docRes.json();
  state.matrix = await mxRes.json();
  state.demoTaskIds = new Set((state.data.demos || []).map((d) => d.id));

  renderHeroKPIs(state.data.stats);
  renderDemos(state.data.demos);
  renderMainLeaderboard();
  renderAblations();
  initMatrixControls();
  renderMatrixTable();
  renderFigures();
  renderAnatomy();
  renderRegistry();
  wireEvents();
  wireTrajectoryEvents();
  // Auto-open killer showcase: S4_0001 Passive vs. Agentic Split Diff
  selectTrajectory("S4_0001", "Gemini 4 Neon [6fps]", "Gemini 4 Neon [Agentic]");
})();
