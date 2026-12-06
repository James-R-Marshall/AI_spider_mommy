"""Sleek Control Center Web UI for AI_spider_mommy (`ui_html.py`)."""
from __future__ import annotations


def render_hub_html() -> str:
    return r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Spider Mommy — Orchestrator & AI Spine</title>
<style>
  :root {
    --bg: #08090d;
    --bg-elev: #0e1118;
    --surface: #131722;
    --surface-hover: #191f2e;
    --surface-soft: rgba(255, 255, 255, 0.03);
    --border: rgba(255, 255, 255, 0.075);
    --border-strong: rgba(255, 255, 255, 0.14);
    --accent: #ff5a36;
    --accent-hover: #ff7052;
    --accent-soft: rgba(255, 90, 54, 0.13);
    --emerald: #10b981;
    --emerald-soft: rgba(16, 185, 129, 0.13);
    --sky: #38bdf8;
    --sky-soft: rgba(56, 189, 248, 0.12);
    --danger: #ef4444;
    --danger-soft: rgba(239, 68, 68, 0.12);
    --txt: #f1f5f9;
    --txt-sec: #cbd5e1;
    --muted: #7e8ba3;
    --mono: 'Cascadia Code', 'JetBrains Mono', Consolas, monospace;
    --sans: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
    --radius: 14px;
    --radius-sm: 9px;
  }

  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; height: 100%; background: var(--bg); color: var(--txt); font-family: var(--sans); -webkit-font-smoothing: antialiased; }

  body {
    background-image:
      radial-gradient(ellipse 70% 45% at 15% -10%, rgba(255, 90, 54, 0.09), transparent),
      radial-gradient(ellipse 60% 40% at 88% 0%, rgba(56, 189, 248, 0.06), transparent);
    background-attachment: fixed;
  }

  /* App Shell */
  .shell {
    display: grid;
    grid-template-columns: 256px 1fr;
    min-height: 100vh;
  }

  /* Sidebar */
  aside {
    background: rgba(14, 17, 24, 0.88);
    backdrop-filter: blur(18px);
    border-right: 1px solid var(--border);
    padding: 24px 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: sticky;
    top: 0;
    height: 100vh;
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 4px 10px 22px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 18px;
  }
  .brand-mark {
    width: 38px; height: 38px;
    border-radius: 11px;
    background: linear-gradient(135deg, rgba(255,90,54,0.22), rgba(255,90,54,0.05));
    border: 1px solid rgba(255,90,54,0.35);
    display: grid; place-items: center;
    flex-shrink: 0;
  }
  .brand-title { font-weight: 700; font-size: 1.02rem; letter-spacing: -0.01em; line-height: 1.2; }
  .brand-sub { font-size: 0.75rem; color: var(--muted); margin-top: 2px; }

  .nav-group-label {
    font-size: 0.69rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--muted);
    font-weight: 600;
    padding: 0 12px;
    margin: 0 0 8px;
  }

  .nav-list { display: flex; flex-direction: column; gap: 4px; }
  .nav-btn {
    width: 100%;
    background: transparent;
    border: 1px solid transparent;
    color: var(--txt-sec);
    padding: 10px 12px;
    border-radius: 10px;
    font-size: 0.89rem;
    font-weight: 500;
    display: flex;
    align-items: center;
    justify-content: space-between;
    cursor: pointer;
    transition: all 0.15s ease;
    text-align: left;
  }
  .nav-btn:hover { background: var(--surface-soft); color: var(--txt); }
  .nav-btn.active {
    background: var(--accent-soft);
    border-color: rgba(255, 90, 54, 0.28);
    color: #fff;
    font-weight: 600;
  }
  .nav-btn .nav-left { display: flex; align-items: center; gap: 10px; }
  .nav-btn svg { width: 17px; height: 17px; opacity: 0.85; flex-shrink: 0; }
  .nav-btn.active svg { color: var(--accent); opacity: 1; }
  .nav-pill {
    font-size: 0.72rem;
    font-family: var(--mono);
    background: rgba(255,255,255,0.07);
    color: var(--txt-sec);
    padding: 2px 7px;
    border-radius: 999px;
  }
  .nav-btn.active .nav-pill { background: rgba(255,90,54,0.25); color: #fff; }

  .sidebar-footer {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 13px;
    font-size: 0.79rem;
  }
  .sf-row { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .sf-endpoint {
    margin-top: 8px;
    padding: 7px 9px;
    border-radius: 8px;
    background: var(--bg);
    border: 1px solid var(--border);
    font-family: var(--mono);
    font-size: 0.75rem;
    color: var(--txt-sec);
    display: flex;
    align-items: center;
    justify-content: space-between;
    cursor: pointer;
    transition: border-color 0.15s;
  }
  .sf-endpoint:hover { border-color: var(--border-strong); color: #fff; }

  /* Main Stage */
  main {
    padding: 32px 40px 60px;
    max-width: 1180px;
    width: 100%;
    margin: 0 auto;
  }

  .page-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 26px;
    flex-wrap: wrap;
  }
  .page-head h1 { margin: 0; font-size: 1.55rem; font-weight: 700; letter-spacing: -0.02em; }
  .page-head p { margin: 5px 0 0; color: var(--muted); font-size: 0.92rem; max-width: 640px; line-height: 1.45; }

  .view { display: none; animation: fadeIn 0.16s ease; }
  .view.active { display: block; }
  @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }

  /* KPI Strip */
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 26px;
  }
  .kpi {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 18px;
  }
  .kpi-label { font-size: 0.76rem; color: var(--muted); font-weight: 500; display: flex; align-items: center; justify-content: space-between; }
  .kpi-val { font-size: 1.38rem; font-weight: 700; margin-top: 8px; letter-spacing: -0.02em; }
  .kpi-sub { font-size: 0.76rem; color: var(--muted); margin-top: 4px; font-family: var(--mono); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

  /* Cards & Sections */
  .section-bar {
    display: flex; align-items: center; justify-content: space-between;
    margin: 6px 0 14px; gap: 12px; flex-wrap: wrap;
  }
  .section-title { font-size: 0.98rem; font-weight: 600; color: var(--txt); letter-spacing: -0.01em; }

  .panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 22px;
  }

  .cols-2 {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
    align-items: start;
  }

  /* Fleet Service Card */
  .svc-list { display: flex; flex-direction: column; gap: 14px; margin-bottom: 28px; }
  .svc-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    transition: border-color 0.16s ease;
  }
  .svc-card:hover { border-color: var(--border-strong); }
  .svc-body { padding: 20px 22px; }
  .svc-top {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .svc-name-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .svc-name { font-size: 1.06rem; font-weight: 650; color: #fff; }
  .svc-desc { color: var(--muted); font-size: 0.88rem; margin: 8px 0 14px; line-height: 1.48; }

  .svc-meta-row {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    padding-top: 14px; border-top: 1px solid var(--border);
  }
  .url-chip {
    display: inline-flex; align-items: center; gap: 7px;
    background: var(--bg); border: 1px solid var(--border);
    padding: 6px 11px; border-radius: 8px;
    font-family: var(--mono); font-size: 0.78rem; color: var(--txt-sec);
    cursor: pointer; transition: border-color 0.15s;
  }
  .url-chip:hover { border-color: var(--sky); color: #fff; }

  .svc-companion-bar {
    background: rgba(8, 9, 13, 0.55);
    border-top: 1px solid var(--border);
    padding: 11px 22px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .svc-companion-label { font-size: 0.77rem; color: var(--muted); font-weight: 500; }

  /* Store Grid */
  .store-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 16px;
  }
  .store-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 22px;
    display: flex; flex-direction: column; justify-content: space-between;
    gap: 16px;
    transition: border-color 0.16s, transform 0.16s;
  }
  .store-card:hover { border-color: var(--border-strong); transform: translateY(-1px); }

  /* Status Dots & Pills */
  .status-pill {
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 0.74rem; font-weight: 600;
    padding: 3px 10px; border-radius: 999px;
  }
  .status-pill.ok { background: var(--emerald-soft); color: #34d399; border: 1px solid rgba(16,185,129,0.28); }
  .status-pill.off { background: rgba(148,163,184,0.1); color: var(--muted); border: 1px solid var(--border); }
  .dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
  .dot.ok { background: var(--emerald); box-shadow: 0 0 8px var(--emerald); }
  .dot.off { background: var(--muted); }

  .chip {
    display: inline-flex; align-items: center;
    font-size: 0.73rem; font-weight: 500;
    padding: 3px 8px; border-radius: 6px;
    background: rgba(255,255,255,0.055);
    color: var(--txt-sec);
    border: 1px solid var(--border);
  }
  .chip.mono { font-family: var(--mono); font-size: 0.72rem; }
  .chip.sky { background: var(--sky-soft); color: #7dd3fc; border-color: rgba(56,189,248,0.22); }

  /* Buttons */
  .btn-group { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  button, a.btn {
    font-family: var(--sans);
    font-size: 0.83rem; font-weight: 600;
    padding: 8px 14px; border-radius: var(--radius-sm);
    border: 1px solid transparent;
    cursor: pointer; text-decoration: none;
    display: inline-flex; align-items: center; gap: 6px;
    transition: all 0.14s ease;
    line-height: 1.2;
  }
  .btn-primary { background: var(--accent); color: #fff; }
  .btn-primary:hover { background: var(--accent-hover); }
  .btn-ghost { background: rgba(255,255,255,0.045); color: var(--txt-sec); border-color: var(--border); }
  .btn-ghost:hover { background: var(--surface-hover); color: #fff; border-color: var(--border-strong); }
  .btn-sky { background: var(--sky-soft); color: #7dd3fc; border-color: rgba(56,189,248,0.28); }
  .btn-sky:hover { background: rgba(56,189,248,0.2); color: #fff; }
  .btn-danger-ghost { background: transparent; color: #f87171; border-color: rgba(239,68,68,0.25); }
  .btn-danger-ghost:hover { background: var(--danger-soft); color: #fecaca; }
  .btn-sm { padding: 6px 11px; font-size: 0.78rem; border-radius: 7px; }

  /* Inputs */
  input[type="text"], input[type="password"], select, textarea {
    width: 100%;
    background: var(--bg);
    color: var(--txt);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 10px 13px;
    font-family: var(--sans);
    font-size: 0.88rem;
    outline: none;
    transition: border-color 0.15s;
  }
  input:focus, select:focus, textarea:focus { border-color: var(--accent); }
  label.field-label { display: block; font-size: 0.78rem; font-weight: 600; color: var(--txt-sec); margin: 0 0 6px; }

  /* Provider Radio Cards */
  .prov-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-bottom: 16px; }
  .prov-option {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 11px 13px;
    cursor: pointer;
    transition: all 0.14s ease;
  }
  .prov-option:hover { border-color: var(--border-strong); }
  .prov-option.selected {
    background: var(--accent-soft);
    border-color: var(--accent);
  }
  .prov-option-title { font-size: 0.85rem; font-weight: 600; color: #fff; display: flex; align-items: center; justify-content: space-between; }
  .prov-option-sub { font-size: 0.74rem; color: var(--muted); margin-top: 3px; }

  /* Sleek Toggle Switches */
  .toggle-list { display: flex; flex-direction: column; gap: 8px; margin: 12px 0 14px; }
  .toggle-row {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 10px 13px;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    cursor: pointer;
    transition: border-color 0.14s;
  }
  .toggle-row:hover { border-color: var(--border-strong); }
  .toggle-info-title { font-size: 0.86rem; font-weight: 600; color: var(--txt); }
  .toggle-info-sub { font-size: 0.74rem; color: var(--muted); margin-top: 1px; }

  .switch { position: relative; width: 38px; height: 21px; flex-shrink: 0; }
  .switch input { opacity: 0; width: 0; height: 0; position: absolute; }
  .slider {
    position: absolute; inset: 0;
    background: #242c3d;
    border-radius: 999px;
    transition: 0.18s;
  }
  .slider::before {
    content: "";
    position: absolute;
    height: 15px; width: 15px;
    left: 3px; bottom: 3px;
    background: #cbd5e1;
    border-radius: 50%;
    transition: 0.18s;
  }
  .switch input:checked + .slider { background: var(--accent); }
  .switch input:checked + .slider::before { transform: translateX(17px); background: #fff; }

  /* Activity Timeline */
  .feed-list { display: flex; flex-direction: column; }
  .feed-item {
    display: grid;
    grid-template-columns: 74px 150px 1fr;
    gap: 12px;
    align-items: baseline;
    padding: 10px 4px;
    border-bottom: 1px solid var(--border);
    font-size: 0.83rem;
  }
  .feed-item:last-child { border-bottom: none; }
  .feed-ts { font-family: var(--mono); font-size: 0.76rem; color: var(--muted); }
  .feed-src { font-weight: 600; color: var(--txt-sec); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .feed-msg { color: var(--muted); font-family: var(--mono); font-size: 0.77rem; overflow: hidden; text-overflow: ellipsis; }

  /* Terminal Log Box */
  .term {
    background: #06070a;
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 14px 16px;
    font-family: var(--mono);
    font-size: 0.78rem;
    line-height: 1.55;
    color: #cbd5e1;
    max-height: 440px;
    overflow: auto;
    white-space: pre-wrap;
    word-break: break-word;
  }

  /* Vault Key Chips */
  .ns-card {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 13px 15px;
    margin-bottom: 10px;
  }
  .ns-title { font-family: var(--mono); font-size: 0.8rem; font-weight: 600; color: var(--sky); margin-bottom: 8px; }
  .key-chip {
    display: inline-flex; align-items: center; gap: 7px;
    background: var(--surface); border: 1px solid var(--border);
    padding: 4px 10px; border-radius: 7px;
    font-family: var(--mono); font-size: 0.76rem; color: var(--txt-sec);
    margin: 0 6px 6px 0;
  }
  .key-del {
    background: none; border: none; color: var(--muted); cursor: pointer;
    padding: 0 2px; font-size: 0.9rem; line-height: 1;
  }
  .key-del:hover { color: var(--danger); }

  /* Slide-Over Log Drawer */
  .drawer-backdrop {
    position: fixed; inset: 0;
    background: rgba(0, 0, 0, 0.58);
    backdrop-filter: blur(4px);
    opacity: 0; pointer-events: none;
    transition: opacity 0.2s ease;
    z-index: 90;
  }
  .drawer-backdrop.open { opacity: 1; pointer-events: auto; }
  .drawer {
    position: fixed; top: 0; right: 0; bottom: 0;
    width: min(580px, 94vw);
    background: var(--bg-elev);
    border-left: 1px solid var(--border-strong);
    padding: 24px;
    display: flex; flex-direction: column; gap: 14px;
    transform: translateX(100%);
    transition: transform 0.22s cubic-bezier(0.16, 1, 0.3, 1);
    z-index: 100;
  }
  .drawer.open { transform: translateX(0); }
  .drawer .term { flex: 1; max-height: none; }

  /* Toast Notifications */
  #toastHost {
    position: fixed; right: 24px; bottom: 24px;
    display: flex; flex-direction: column; gap: 8px;
    z-index: 200;
  }
  .toast {
    background: #181f2e;
    border: 1px solid var(--border-strong);
    border-left: 3px solid var(--emerald);
    color: #fff;
    padding: 11px 16px;
    border-radius: 10px;
    font-size: 0.84rem;
    font-weight: 500;
    box-shadow: 0 12px 30px rgba(0,0,0,0.45);
    animation: fadeIn 0.16s ease;
  }
  .toast.err { border-left-color: var(--danger); }

  @media (max-width: 960px) {
    .shell { grid-template-columns: 1fr; }
    aside { position: static; height: auto; border-right: none; border-bottom: 1px solid var(--border); }
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .cols-2 { grid-template-columns: 1fr; }
    main { padding: 22px 18px 48px; }
  }
</style>
</head>
<body>

<div class="shell">
  <!-- Left Navigation Sidebar -->
  <aside>
    <div>
      <div class="brand">
        <div class="brand-mark">
          <svg width="22" height="22" viewBox="0 0 64 64" fill="none">
            <circle cx="32" cy="35" r="10" fill="#ff5a36"/>
            <circle cx="32" cy="20" r="6" fill="#ff5a36"/>
            <path d="M22 28L7 16M22 34L5 33M22 40L9 51M42 28L57 16M42 34L59 33M42 40L55 51" stroke="#ff5a36" stroke-width="4" stroke-linecap="round"/>
          </svg>
        </div>
        <div>
          <div class="brand-title">Spider Mommy</div>
          <div class="brand-sub">Service Store &amp; AI Spine</div>
        </div>
      </div>

      <div class="nav-group-label">Control Plane</div>
      <div class="nav-list">
        <button class="nav-btn active" data-view="fleet" onclick="switchView('fleet')">
          <span class="nav-left">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>
            Fleet Overview
          </span>
          <span class="nav-pill" id="navFleetCount">0/0</span>
        </button>

        <button class="nav-btn" data-view="store" onclick="switchView('store')">
          <span class="nav-left">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>
            Spiderling Store
          </span>
          <span class="nav-pill" id="navStoreCount">0</span>
        </button>

        <button class="nav-btn" data-view="ai" onclick="switchView('ai')">
          <span class="nav-left">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a4 4 0 0 1 4 4v2a4 4 0 0 1-8 0V6a4 4 0 0 1 4-4z"/><path d="M16 14H8a4 4 0 0 0-4 4v2h16v-2a4 4 0 0 0-4-4z"/></svg>
            AI &amp; Permissions
          </span>
          <span class="nav-pill" id="navMcpCount">0 MCP</span>
        </button>

        <button class="nav-btn" data-view="vault" onclick="switchView('vault')">
          <span class="nav-left">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
            Vault &amp; Logs
          </span>
        </button>
      </div>
    </div>

    <div class="sidebar-footer">
      <div class="sf-row">
        <span style="display:inline-flex;align-items:center;gap:6px;font-weight:600;color:#34d399;">
          <span class="dot ok"></span>Spine Online
        </span>
        <span style="color:var(--muted);font-size:0.73rem;">v0.1.0</span>
      </div>
      <div class="sf-endpoint" id="tailnetCopy" onclick="copyTailnet()" title="Click to copy Tailscale Hub URL">
        <span id="tailnetAddr">127.0.0.1:8790</span>
        <span style="color:var(--muted);font-size:0.7rem;">Copy</span>
      </div>
    </div>
  </aside>

  <!-- Main Content -->
  <main>

    <!-- VIEW 1: FLEET OVERVIEW -->
    <section class="view active" id="view-fleet">
      <div class="page-head">
        <div>
          <h1>Fleet Overview</h1>
          <p>Supervised background Spiderlings, Tailscale endpoints, companion downloads, and real-time Spine telemetry.</p>
        </div>
        <div class="btn-group">
          <button class="btn-ghost" onclick="refreshAll(true)">Refresh</button>
          <button class="btn-primary" onclick="switchView('store')">+ Install Spiderling</button>
        </div>
      </div>

      <div class="kpi-grid">
        <div class="kpi">
          <div class="kpi-label">Active AI Engine</div>
          <div class="kpi-val" id="kpiProvider">—</div>
          <div class="kpi-sub" id="kpiMcpSub">0 MCP rules active</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Supervised Services</div>
          <div class="kpi-val" id="kpiServices">0 / 0</div>
          <div class="kpi-sub">Auto-restart watchdog on</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Speech-to-Text</div>
          <div class="kpi-val" id="kpiStt">0</div>
          <div class="kpi-sub">Whisper local transcriptions</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">AI &amp; Voice Replies</div>
          <div class="kpi-val" id="kpiAiTts">0</div>
          <div class="kpi-sub" id="kpiAiSub">0 chat • 0 TTS clips</div>
        </div>
      </div>

      <div class="section-bar">
        <div class="section-title">Installed Spiderlings</div>
      </div>
      <div class="svc-list" id="installedList"></div>

      <div class="section-bar">
        <div class="section-title">Recent Spine Activity</div>
      </div>
      <div class="panel" style="padding: 12px 18px;">
        <div class="feed-list" id="eventsFeed"></div>
      </div>
    </section>

    <!-- VIEW 2: SPIDERLING STORE -->
    <section class="view" id="view-store">
      <div class="page-head">
        <div>
          <h1>Spiderling Release Store</h1>
          <p>Download packaged GitHub Releases into isolated virtual environments on <code>Z:\</code>. Services inherit AI, Speech, and Tailscale routing automatically.</p>
        </div>
      </div>

      <div class="panel" style="margin-bottom: 22px; display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
        <div style="flex:1; min-width:240px;">
          <input type="text" id="customRepo" placeholder="Install any GitHub repository with a spiderling.json release (e.g. owner/repo)">
        </div>
        <button class="btn-primary" onclick="installCustom()">Download Release &amp; Start</button>
      </div>

      <div class="store-grid" id="catalogList"></div>
    </section>

    <!-- VIEW 3: AI & PERMISSIONS -->
    <section class="view" id="view-ai">
      <div class="page-head">
        <div>
          <h1>AI Engine &amp; MCP Permissions</h1>
          <p>Every Spiderling talks to this shared AI gateway instead of managing its own logins, CLI paths, or API keys.</p>
        </div>
      </div>

      <div class="cols-2">
        <!-- Left Column: Engine + Playground -->
        <div style="display:flex;flex-direction:column;gap:20px;">
          <div class="panel">
            <div class="section-title" style="margin-bottom:6px;">Default AI Provider</div>
            <p class="svc-desc" style="margin-top:0;">Select how Spider Mommy answers <code>POST /api/v1/ai/chat</code> requests.</p>

            <div class="prov-grid" id="provCards">
              <div class="prov-option" data-prov="claude_cli" onclick="pickProvider('claude_cli')">
                <div class="prov-option-title">Claude Code CLI <span class="chip sky">Recommended</span></div>
                <div class="prov-option-sub">Uses your logged-in OAuth session &amp; MCP connectors</div>
              </div>
              <div class="prov-option" data-prov="codex_cli" onclick="pickProvider('codex_cli')">
                <div class="prov-option-title">OpenAI Codex CLI</div>
                <div class="prov-option-sub">Uses existing Codex CLI login (zero API keys)</div>
              </div>
              <div class="prov-option" data-prov="ollama" onclick="pickProvider('ollama')">
                <div class="prov-option-title">Local Ollama</div>
                <div class="prov-option-sub">100% offline local GPU model</div>
              </div>
              <div class="prov-option" data-prov="openai_api" onclick="pickProvider('openai_api')">
                <div class="prov-option-title">OpenAI REST API</div>
                <div class="prov-option-sub">Uses <code>openai_api_key</code> from Vault</div>
              </div>
              <div class="prov-option" data-prov="anthropic_api" onclick="pickProvider('anthropic_api')">
                <div class="prov-option-title">Anthropic REST API</div>
                <div class="prov-option-sub">Uses <code>anthropic_api_key</code> from Vault</div>
              </div>
              <div class="prov-option" data-prov="gemini_api" onclick="pickProvider('gemini_api')">
                <div class="prov-option-title">Gemini REST API</div>
                <div class="prov-option-sub">Uses <code>gemini_api_key</code> from Vault</div>
              </div>
            </div>
          </div>

          <div class="panel">
            <div class="section-bar" style="margin-top:0;">
              <div class="section-title">Live Spine Playground</div>
              <span class="chip mono" id="testLatency">Ready</span>
            </div>
            <div style="display:flex;gap:8px;margin-bottom:12px;">
              <input type="text" id="testPrompt" value="Summarize my single most recent email in one short sentence." onkeydown="if(event.key==='Enter')testSpine()">
              <button class="btn-primary" id="testBtn" onclick="testSpine()">Send</button>
            </div>
            <div class="term" id="spineOut" style="min-height:92px;max-height:220px;">Responses from the central AI Spine will appear here.</div>
          </div>
        </div>

        <!-- Right Column: MCP Allow-List -->
        <div class="panel">
          <div class="section-bar" style="margin-top:0;">
            <div class="section-title">Claude Headless Tool Allow-List</div>
            <div class="btn-group">
              <button class="btn-ghost btn-sm" onclick="presetMcp(true)">Enable Workspace</button>
              <button class="btn-ghost btn-sm" onclick="presetMcp(false)">Clear All</button>
            </div>
          </div>
          <p class="svc-desc" style="margin-top:0;">
            Background &amp; watch voice requests run headlessly (<code>claude -p</code>), so only tools enabled below can execute without an interactive prompt.
          </p>

          <div class="toggle-list">
            <label class="toggle-row">
              <div>
                <div class="toggle-info-title">Gmail</div>
                <div class="toggle-info-sub">Read, summarize, search, draft &amp; manage emails</div>
              </div>
              <span class="switch"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Gmail__*"><span class="slider"></span></span>
            </label>

            <label class="toggle-row">
              <div>
                <div class="toggle-info-title">Google Calendar</div>
                <div class="toggle-info-sub">Check schedule, search events &amp; create meetings</div>
              </div>
              <span class="switch"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Calendar__*"><span class="slider"></span></span>
            </label>

            <label class="toggle-row">
              <div>
                <div class="toggle-info-title">Google Drive</div>
                <div class="toggle-info-sub">Search recent files, metadata &amp; folder contents</div>
              </div>
              <span class="switch"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Drive__*"><span class="slider"></span></span>
            </label>

            <label class="toggle-row">
              <div>
                <div class="toggle-info-title">Google Docs</div>
                <div class="toggle-info-sub">Read &amp; update Google Docs documents</div>
              </div>
              <span class="switch"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Docs__*"><span class="slider"></span></span>
            </label>

            <label class="toggle-row">
              <div>
                <div class="toggle-info-title">Google Sheets</div>
                <div class="toggle-info-sub">Read cells, spreadsheets &amp; append rows</div>
              </div>
              <span class="switch"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Sheets__*"><span class="slider"></span></span>
            </label>

            <label class="toggle-row">
              <div>
                <div class="toggle-info-title">Google Slides</div>
                <div class="toggle-info-sub">Inspect slide decks &amp; presentation pages</div>
              </div>
              <span class="switch"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Slides__*"><span class="slider"></span></span>
            </label>

            <label class="toggle-row">
              <div>
                <div class="toggle-info-title">Web Search &amp; Fetch</div>
                <div class="toggle-info-sub">Look up live web information &amp; documentation URLs</div>
              </div>
              <span class="switch"><input type="checkbox" class="mcp-cb" value="WebSearch,WebFetch"><span class="slider"></span></span>
            </label>
          </div>

          <label class="field-label" for="extraTools">Custom Tool Patterns (optional, comma-separated)</label>
          <input type="text" id="extraTools" placeholder="e.g. mcp__other_server__*" style="margin-bottom:12px;">

          <label class="toggle-row" style="margin-bottom:16px;">
            <div>
              <div class="toggle-info-title">Also sync to global <code>~/.claude/settings.json</code></div>
              <div class="toggle-info-sub">Apply these same MCP permissions to terminal Claude sessions</div>
            </div>
            <span class="switch"><input type="checkbox" id="syncGlobalClaude"><span class="slider"></span></span>
          </label>

          <button class="btn-primary" style="width:100%;justify-content:center;padding:11px;" onclick="saveAiSettings()">
            Save AI Provider &amp; Tool Permissions
          </button>
        </div>
      </div>
    </section>

    <!-- VIEW 4: VAULT & LOGS -->
    <section class="view" id="view-vault">
      <div class="page-head">
        <div>
          <h1>Local Vault &amp; Process Logs</h1>
          <p>Secrets stay strictly in <code>Z:\DeveloperData\spider-mommy\vault.json</code> (gitignored) and are never exposed in public repositories.</p>
        </div>
      </div>

      <div class="cols-2">
        <div class="panel">
          <div class="section-title" style="margin-bottom:6px;">Stored Vault Keys</div>
          <p class="svc-desc" style="margin-top:0;">Key names currently saved per namespace (secret values are write-only in the UI).</p>
          <div id="vaultSummary" style="margin-bottom:18px;"></div>

          <div style="border-top:1px solid var(--border);padding-top:16px;">
            <div class="section-title" style="margin-bottom:12px;">Add or Rotate Secret</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px;">
              <div>
                <label class="field-label">Namespace</label>
                <input type="text" id="vNs" value="api_keys" placeholder="e.g. api_keys or cmf_watch">
              </div>
              <div>
                <label class="field-label">Key Name</label>
                <input type="text" id="vKey" placeholder="e.g. openai_api_key">
              </div>
            </div>
            <div style="margin-bottom:12px;">
              <label class="field-label">Secret Value</label>
              <input type="password" id="vVal" placeholder="Paste secret or token...">
            </div>
            <button class="btn-primary" onclick="saveVault()">Save Secret to Local Vault</button>
          </div>
        </div>

        <div class="panel">
          <div class="section-bar" style="margin-top:0;">
            <div class="section-title">Service Stdout / Stderr</div>
            <div class="btn-group" id="logPicker"></div>
          </div>
          <div class="term" id="vaultLogBox">Select an installed Spiderling to view its process output.</div>
        </div>
      </div>
    </section>

  </main>
</div>

<!-- Slide-Over Log Drawer -->
<div class="drawer-backdrop" id="drawerBg" onclick="closeDrawer()"></div>
<div class="drawer" id="logDrawer">
  <div class="sf-row">
    <div>
      <div style="font-weight:700;font-size:1.05rem;" id="drawerTitle">Service Logs</div>
      <div style="font-size:0.76rem;color:var(--muted);margin-top:2px;">Live stdout/stderr tail from supervisor</div>
    </div>
    <div class="btn-group">
      <button class="btn-ghost btn-sm" onclick="copyDrawerLogs()">Copy</button>
      <button class="btn-ghost btn-sm" onclick="closeDrawer()">Close</button>
    </div>
  </div>
  <div class="term" id="drawerTerm">Loading...</div>
</div>

<div id="toastHost"></div>

<script>
const PROVIDER_LABELS = {
  claude_cli: 'Claude CLI',
  codex_cli: 'Codex CLI',
  ollama: 'Local Ollama',
  openai_api: 'OpenAI API',
  anthropic_api: 'Anthropic API',
  gemini_api: 'Gemini API'
};

let selectedProvider = 'claude_cli';
let settingsHydrated = false;
let activeLogId = null;
let drawerOpen = false;
let cachedTailnetUrl = 'http://127.0.0.1:8790';

function esc(str) {
  return String(str ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));
}

function toast(msg, isErr = false) {
  const host = document.getElementById('toastHost');
  const el = document.createElement('div');
  el.className = 'toast' + (isErr ? ' err' : '');
  el.textContent = msg;
  host.appendChild(el);
  setTimeout(() => { el.remove(); }, 3400);
}

async function api(path, opts) {
  const r = await fetch(path, opts);
  const j = await r.json();
  if (!r.ok) throw new Error(j.detail || JSON.stringify(j));
  return j;
}

function switchView(name) {
  document.querySelectorAll('.view').forEach(v => v.classList.toggle('active', v.id === 'view-' + name));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.toggle('active', b.dataset.view === name));
}

function pickProvider(prov) {
  selectedProvider = prov;
  document.querySelectorAll('.prov-option').forEach(card => {
    card.classList.toggle('selected', card.dataset.prov === prov);
  });
}

function presetMcp(enableWorkspace) {
  document.querySelectorAll('.mcp-cb').forEach(cb => {
    if (cb.value.startsWith('mcp__claude_ai_')) cb.checked = enableWorkspace;
    else if (!enableWorkspace) cb.checked = false;
  });
}

function formatUptime(sec) {
  const s = Number(sec || 0);
  if (s < 60) return `${s}s`;
  if (s < 3600) return `${Math.floor(s / 60)}m ${s % 60}s`;
  return `${Math.floor(s / 3600)}h ${Math.floor((s % 3600) / 60)}m`;
}

function copyText(txt, label) {
  navigator.clipboard.writeText(txt);
  toast(`Copied ${label}`);
}

function copyTailnet() {
  copyText(cachedTailnetUrl, cachedTailnetUrl);
}

async function refreshAll(manual = false) {
  try {
    const [h, svcs, cat, evs, cfg, vkeys] = await Promise.all([
      api('/api/v1/health'),
      api('/api/v1/services'),
      api('/api/v1/catalog'),
      api('/api/v1/events'),
      api('/api/v1/settings'),
      api('/api/v1/vault-keys')
    ]);

    const allowedList = cfg.claude_allowed_tools || [];
    cachedTailnetUrl = `http://${h.tailscale_ip}:${h.port}`;
    document.getElementById('tailnetAddr').textContent = `${h.tailscale_ip}:${h.port}`;

    // Nav & KPI counters
    document.getElementById('navFleetCount').textContent = `${h.running_services}/${h.installed_services}`;
    document.getElementById('navStoreCount').textContent = `${(cat.catalog || []).length}`;
    document.getElementById('navMcpCount').textContent = `${allowedList.length} MCP`;

    document.getElementById('kpiProvider').textContent = PROVIDER_LABELS[h.default_provider] || h.default_provider;
    document.getElementById('kpiMcpSub').textContent = `${allowedList.length} allowed tool rule(s)`;
    document.getElementById('kpiServices').textContent = `${h.running_services} / ${h.installed_services}`;
    document.getElementById('kpiStt').textContent = h.metrics.stt_calls;
    document.getElementById('kpiAiTts').textContent = h.metrics.ai_calls + h.metrics.tts_calls;
    document.getElementById('kpiAiSub').textContent = `${h.metrics.ai_calls} chat • ${h.metrics.tts_calls} TTS`;

    // Hydrate AI & MCP controls once (or on explicit save) so background polling never overwrites edits
    if (!settingsHydrated) {
      pickProvider(cfg.default_provider || h.default_provider);
      const allowedSet = new Set(allowedList);
      const handled = new Set();
      document.querySelectorAll('.mcp-cb').forEach(cb => {
        const parts = cb.value.split(',').map(x => x.trim()).filter(Boolean);
        parts.forEach(p => handled.add(p));
        cb.checked = parts.every(p => allowedSet.has(p));
      });
      document.getElementById('extraTools').value = allowedList.filter(x => !handled.has(x)).join(', ');
      settingsHydrated = true;
    }

    renderFleet(svcs.services || []);
    renderStore(cat.catalog || []);
    renderFeed(evs.events || []);
    renderVault(vkeys.namespaces || {}, svcs.services || []);

    if (activeLogId) {
      await loadLogsInto(activeLogId);
    }
    if (manual) toast('Dashboard refreshed');
  } catch (e) {
    if (manual) toast('Refresh error: ' + e.message, true);
  }
}

function renderFleet(services) {
  const el = document.getElementById('installedList');
  if (!services.length) {
    el.innerHTML = `<div class="panel" style="text-align:center;padding:38px 20px;">
      <div style="font-weight:600;font-size:1.02rem;margin-bottom:6px;">No Spiderlings installed yet</div>
      <div class="svc-desc" style="max-width:440px;margin:0 auto 16px;">Open the Spiderling Store to download and supervise your first background service from GitHub Releases.</div>
      <button class="btn-primary" onclick="switchView('store')">Browse Spiderling Store</button>
    </div>`;
    return;
  }

  el.innerHTML = services.map(s => {
    const assets = s.companion_assets || [];
    const companionBar = assets.length ? `
      <div class="svc-companion-bar">
        <span class="svc-companion-label">Companion Device Downloads</span>
        <div class="btn-group">
          ${assets.map(a => `<a class="btn btn-sky btn-sm" href="/api/v1/services/${encodeURIComponent(s.id)}/assets/${encodeURIComponent(a.asset)}">↓ ${esc(a.label)}</a>`).join('')}
        </div>
      </div>` : '';

    return `<div class="svc-card">
      <div class="svc-body">
        <div class="svc-top">
          <div class="svc-name-row">
            <span class="status-pill ${s.running ? 'ok' : 'off'}">
              <span class="dot ${s.running ? 'ok' : 'off'}"></span>${s.running ? 'Running' : 'Stopped'}
            </span>
            <span class="svc-name">${esc(s.name)}</span>
            <span class="chip mono">${esc(s.installed_tag)}</span>
            <span class="chip mono">:${s.port}</span>
          </div>
          <div style="font-size:0.78rem;color:var(--muted);font-family:var(--mono);">
            ${s.running ? `PID ${s.pid} • Up ${formatUptime(s.uptime_sec)} • Restarts ${s.restarts}` : 'Supervisor idle'}
          </div>
        </div>

        <div class="svc-desc">${esc(s.description)}</div>

        <div class="svc-meta-row">
          <div class="url-chip" onclick="copyText('${esc(s.tailscale_url)}', 'Tailscale URL')" title="Click to copy Tailscale service URL">
            <span>Tailscale: ${esc(s.tailscale_url)}</span>
            <span style="color:var(--muted);">Copy</span>
          </div>

          <div class="btn-group">
            ${s.running
              ? `<a class="btn btn-primary btn-sm" target="_blank" href="${esc(s.local_url)}">Open UI ↗</a>
                 <button class="btn-ghost btn-sm" onclick="openLogsDrawer('${esc(s.id)}', '${esc(s.name)}')">Logs</button>
                 <button class="btn-ghost btn-sm" onclick="svcAct('${esc(s.id)}','restart')">Restart</button>
                 <button class="btn-ghost btn-sm" onclick="svcAct('${esc(s.id)}','stop')">Stop</button>`
              : `<button class="btn-primary btn-sm" onclick="svcAct('${esc(s.id)}','start')">Start Service</button>
                 <button class="btn-ghost btn-sm" onclick="openLogsDrawer('${esc(s.id)}', '${esc(s.name)}')">Logs</button>`}
            <button class="btn-ghost btn-sm" onclick="installRepo('${esc(s.repo)}')">Update</button>
            <button class="btn-danger-ghost btn-sm" onclick="svcAct('${esc(s.id)}','uninstall')">Uninstall</button>
          </div>
        </div>
      </div>
      ${companionBar}
    </div>`;
  }).join('');
}

function renderStore(catalog) {
  const el = document.getElementById('catalogList');
  el.innerHTML = catalog.map(c => `
    <div class="store-card">
      <div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px;">
          <span class="chip sky">${esc(c.category || 'Spiderling')}</span>
          ${c.installed ? `<span class="status-pill ok"><span class="dot ok"></span>Installed</span>` : ''}
        </div>
        <div class="svc-name" style="margin-bottom:4px;">${esc(c.name)}</div>
        <div style="font-family:var(--mono);font-size:0.75rem;color:var(--muted);margin-bottom:10px;">${esc(c.repo)}</div>
        <div class="svc-desc" style="margin:0 0 12px;">${esc(c.description)}</div>
        <div class="btn-group" style="gap:5px;">
          ${(c.capabilities || []).map(cap => `<span class="chip mono">${esc(cap)}</span>`).join('')}
        </div>
      </div>
      <div style="border-top:1px solid var(--border);padding-top:14px;display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:0.76rem;color:var(--muted);font-family:var(--mono);">Default :${c.default_port || 8800}</span>
        <button class="${c.installed ? 'btn-ghost' : 'btn-primary'} btn-sm" onclick="installRepo('${esc(c.repo)}')">
          ${c.installed ? 'Pull Latest Release' : 'Install & Start'}
        </button>
      </div>
    </div>
  `).join('');
}

function renderFeed(events) {
  const el = document.getElementById('eventsFeed');
  if (!events.length) {
    el.innerHTML = `<div style="padding:14px 4px;color:var(--muted);font-size:0.84rem;">No recent events yet — trigger a voice command or AI Spine test to see live activity.</div>`;
    return;
  }
  el.innerHTML = events.slice(-10).reverse().map(ev => {
    const summary = Object.entries(ev.data || {}).map(([k, v]) => `${k}=${v}`).join(' • ');
    return `<div class="feed-item">
      <span class="feed-ts">${esc(ev.ts)}</span>
      <span class="feed-src">${esc(ev.source)}</span>
      <span class="feed-msg"><strong style="color:var(--txt-sec);font-weight:500;">${esc(ev.kind)}</strong> ${summary ? '— ' + esc(summary) : ''}</span>
    </div>`;
  }).join('');
}

function renderVault(namespaces, services) {
  const vEl = document.getElementById('vaultSummary');
  const nsEntries = Object.entries(namespaces);
  if (!nsEntries.length) {
    vEl.innerHTML = `<div style="color:var(--muted);font-size:0.84rem;">Vault is currently empty.</div>`;
  } else {
    vEl.innerHTML = nsEntries.map(([ns, keys]) => `
      <div class="ns-card">
        <div class="ns-title">${esc(ns)}</div>
        <div>
          ${keys.map(k => `<span class="key-chip">${esc(k)} <span style="color:var(--muted);">••••</span>
            <button class="key-del" title="Delete key" onclick="deleteVaultKey('${esc(ns)}','${esc(k)}')">×</button>
          </span>`).join('')}
        </div>
      </div>
    `).join('');
  }

  const picker = document.getElementById('logPicker');
  if (!activeLogId && services.length) activeLogId = services[0].id;
  picker.innerHTML = services.map(s => `
    <button class="${activeLogId === s.id ? 'btn-primary' : 'btn-ghost'} btn-sm" onclick="selectVaultLog('${esc(s.id)}')">${esc(s.name)}</button>
  `).join('');
}

async function selectVaultLog(id) {
  activeLogId = id;
  await loadLogsInto(id);
  await refreshAll();
}

async function loadLogsInto(id) {
  try {
    const r = await api(`/api/v1/services/${encodeURIComponent(id)}/logs`);
    const txt = (r.logs || []).join('\n') || '(No stdout/stderr output recorded yet)';
    const box = document.getElementById('vaultLogBox');
    if (box) box.textContent = txt;
    if (drawerOpen) document.getElementById('drawerTerm').textContent = txt;
  } catch (_) {}
}

async function openLogsDrawer(id, name) {
  activeLogId = id;
  drawerOpen = true;
  document.getElementById('drawerTitle').textContent = `${name} — Live Logs`;
  document.getElementById('drawerBg').classList.add('open');
  document.getElementById('logDrawer').classList.add('open');
  await loadLogsInto(id);
}

function closeDrawer() {
  drawerOpen = false;
  document.getElementById('drawerBg').classList.remove('open');
  document.getElementById('logDrawer').classList.remove('open');
}

function copyDrawerLogs() {
  copyText(document.getElementById('drawerTerm').textContent, 'service logs');
}

async function installRepo(repo) {
  toast(`Downloading latest GitHub Release for ${repo}...`);
  try {
    const r = await api('/api/v1/services/install', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({repo, auto_start: true})
    });
    toast(`Installed & started ${r.service.name} (${r.service.installed_tag})`);
    switchView('fleet');
    await refreshAll();
  } catch (e) {
    toast('Install failed: ' + e.message, true);
  }
}

async function installCustom() {
  const repo = document.getElementById('customRepo').value.trim();
  if (!repo) return toast('Enter a GitHub owner/repo first', true);
  await api('/api/v1/settings', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({add_catalog_repo: repo})
  });
  document.getElementById('customRepo').value = '';
  await installRepo(repo);
}

async function svcAct(id, action) {
  if (action === 'uninstall' && !confirm(`Uninstall ${id} and stop its background process?`)) return;
  try {
    await api(`/api/v1/services/${encodeURIComponent(id)}/${action}`, {method: 'POST'});
    toast(`${id}: ${action} complete`);
    await refreshAll();
  } catch (e) {
    toast(`${action} failed: ` + e.message, true);
  }
}

async function saveAiSettings() {
  const rules = [];
  document.querySelectorAll('.mcp-cb:checked').forEach(cb => {
    cb.value.split(',').map(x => x.trim()).filter(Boolean).forEach(r => rules.push(r));
  });
  document.getElementById('extraTools').value.split(',').map(x => x.trim()).filter(Boolean).forEach(r => rules.push(r));
  const sync_global_claude = document.getElementById('syncGlobalClaude').checked;

  try {
    await api('/api/v1/settings', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        default_provider: selectedProvider,
        claude_allowed_tools: rules,
        sync_global_claude
      })
    });
    settingsHydrated = false;
    await refreshAll();
    toast(`Saved ${PROVIDER_LABELS[selectedProvider]} + ${rules.length} allowed tool rule(s)`);
  } catch (e) {
    toast('Save failed: ' + e.message, true);
  }
}

async function testSpine() {
  const prompt = document.getElementById('testPrompt').value.trim();
  if (!prompt) return;
  const btn = document.getElementById('testBtn');
  const out = document.getElementById('spineOut');
  const lat = document.getElementById('testLatency');
  btn.disabled = true;
  lat.textContent = 'Running...';
  out.textContent = 'Waiting for AI Spine response...';
  const t0 = performance.now();
  try {
    const r = await api('/api/v1/ai/chat', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({caller: 'hub-playground', prompt})
    });
    const sec = ((performance.now() - t0) / 1000).toFixed(1);
    lat.textContent = `${r.provider} • ${sec}s`;
    out.textContent = r.reply;
    await refreshAll();
  } catch (e) {
    lat.textContent = 'Error';
    out.textContent = 'Error: ' + e.message;
  } finally {
    btn.disabled = false;
  }
}

async function saveVault() {
  const ns = document.getElementById('vNs').value.trim();
  const key = document.getElementById('vKey').value.trim();
  const value = document.getElementById('vVal').value;
  if (!ns || !key || !value) return toast('Enter namespace, key, and secret value', true);
  try {
    await api(`/api/v1/kv/${encodeURIComponent(ns)}`, {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({key, value})
    });
    document.getElementById('vKey').value = '';
    document.getElementById('vVal').value = '';
    toast(`Saved ${ns}.${key} to local Vault`);
    await refreshAll();
  } catch (e) {
    toast('Vault error: ' + e.message, true);
  }
}

async function deleteVaultKey(ns, key) {
  if (!confirm(`Delete secret ${ns}.${key} from local Vault?`)) return;
  await api(`/api/v1/kv/${encodeURIComponent(ns)}/${encodeURIComponent(key)}`, {method: 'DELETE'});
  toast(`Deleted ${ns}.${key}`);
  await refreshAll();
}

refreshAll();
setInterval(() => refreshAll(false), 8000);
</script>
</body>
</html>"""
