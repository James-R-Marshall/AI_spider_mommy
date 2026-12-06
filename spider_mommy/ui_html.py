"""Single-Page Web Store, Process Monitor & AI Spine Dashboard (`ui_html.py`)."""
from __future__ import annotations


def render_hub_html() -> str:
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI_spider_mommy • Service Store & AI Spine</title>
<style>
  :root {
    --bg: #090b10;
    --panel: #121621;
    --panel2: #181e2c;
    --border: #252f45;
    --accent: #ff4d2d;
    --accent2: #38bdf8;
    --ok: #34d399;
    --warn: #fbbf24;
    --err: #f87171;
    --txt: #f1f5f9;
    --muted: #94a3b8;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--txt); }
  header {
    background: linear-gradient(90deg, #121621 0%, #1a1221 100%);
    border-bottom: 1px solid var(--border);
    padding: 18px 28px;
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .brand h1 { margin: 0; font-size: 1.35rem; letter-spacing: 0.3px; }
  .brand span { color: var(--accent); }
  .badges { display: flex; gap: 10px; flex-wrap: wrap; font-size: 0.85rem; }
  .badge { background: var(--panel2); border: 1px solid var(--border); padding: 6px 12px; border-radius: 999px; }
  main { max-width: 1180px; margin: 24px auto; padding: 0 20px; display: grid; grid-template-columns: 1fr; gap: 22px; }
  .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 18px; }
  .card { background: var(--panel); border: 1px solid var(--border); border-radius: 16px; padding: 20px; }
  h2 { margin: 0 0 14px; font-size: 1.1rem; color: #e2e8f0; display: flex; align-items: center; justify-content: space-between; }
  .svc-card { background: var(--panel2); border: 1px solid var(--border); border-radius: 14px; padding: 16px; margin-bottom: 12px; }
  .svc-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }
  .svc-title { font-weight: 700; font-size: 1.05rem; }
  .dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px; }
  .dot.ok { background: var(--ok); box-shadow: 0 0 8px var(--ok); }
  .dot.off { background: var(--muted); }
  .muted { color: var(--muted); font-size: 0.88rem; margin: 6px 0 12px; line-height: 1.45; }
  .btn-row { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
  button, a.btn {
    background: var(--accent); color: #fff; border: none; border-radius: 10px;
    padding: 9px 14px; font-weight: 600; font-size: 0.86rem; cursor: pointer; text-decoration: none; display: inline-block;
  }
  button.sec, a.btn.sec { background: #242e42; color: #e2e8f0; }
  button.cyan, a.btn.cyan { background: #0284c7; }
  button.danger { background: #b91c1c; }
  input, select, textarea {
    background: var(--bg); color: var(--txt); border: 1px solid var(--border);
    border-radius: 10px; padding: 10px 12px; width: 100%; font-family: inherit; margin-bottom: 10px;
  }
  pre {
    background: #07090d; border: 1px solid #1e2638; border-radius: 10px;
    padding: 12px; font-size: 0.82rem; max-height: 280px; overflow: auto; white-space: pre-wrap; margin: 0;
  }
  .tag { display: inline-block; background: #1e293b; color: #7dd3fc; font-size: 0.75rem; padding: 3px 8px; border-radius: 6px; margin-right: 5px; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <svg width="30" height="30" viewBox="0 0 64 64" fill="none">
      <circle cx="32" cy="34" r="10" fill="#ff4d2d"/>
      <circle cx="32" cy="20" r="6" fill="#ff4d2d"/>
      <path d="M22 28L6 16M22 33L4 32M22 39L8 50M42 28L58 16M42 33L60 32M42 39L56 50" stroke="#ff4d2d" stroke-width="3.5" stroke-linecap="round"/>
    </svg>
    <h1>AI_<span>spider_mommy</span></h1>
  </div>
  <div class="badges" id="topBadges">
    <div class="badge">Loading Spine...</div>
  </div>
</header>

<main>
  <div class="card">
    <h2>
      <span>Managed Spiderlings (Running & Installed)</span>
      <button class="sec" onclick="refreshAll()">Refresh</button>
    </h2>
    <div id="installedList"><p class="muted">No Spiderlings installed yet — install one from the GitHub Release Store below!</p></div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h2>Spiderling GitHub Release Store</h2>
      <div id="catalogList"></div>
      <hr style="border:0;border-top:1px solid var(--border);margin:14px 0;">
      <div class="muted">Install any GitHub repo with a <code>spiderling.json</code> release bundle:</div>
      <input id="customRepo" placeholder="owner/repo (e.g. James-R-Marshall/cmf-vox-spiderling)">
      <button onclick="installCustom()">Download Release & Start</button>
    </div>

    <div class="card">
      <h2>Central AI & Speech Spine Settings</h2>
      <div class="muted">All Spiderlings share this AI provider — services never need direct CLI paths or API keys:</div>
      <select id="provSelect">
        <option value="claude_cli">Claude Code CLI Login (Zero API Keys)</option>
        <option value="codex_cli">OpenAI Codex CLI Login (Zero API Keys)</option>
        <option value="ollama">Local Ollama (RTX 3070)</option>
        <option value="openai_api">OpenAI API Key (Vault)</option>
        <option value="anthropic_api">Anthropic API Key (Vault)</option>
        <option value="gemini_api">Gemini API Key (Vault)</option>
      </select>

      <div class="muted" style="margin:8px 0 6px;">Claude MCP Tool Allow-List (<code>--allowedTools</code> for headless Spiderling calls):</div>
      <div id="mcpChecks" style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:10px;font-size:0.84rem;">
        <label style="display:flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Gmail__*" style="width:auto;margin:0;"> Gmail</label>
        <label style="display:flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Calendar__*" style="width:auto;margin:0;"> Google Calendar</label>
        <label style="display:flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Drive__*" style="width:auto;margin:0;"> Google Drive</label>
        <label style="display:flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Docs__*" style="width:auto;margin:0;"> Google Docs</label>
        <label style="display:flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Sheets__*" style="width:auto;margin:0;"> Google Sheets</label>
        <label style="display:flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" class="mcp-cb" value="mcp__claude_ai_Google_Slides__*" style="width:auto;margin:0;"> Google Slides</label>
        <label style="display:flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" class="mcp-cb" value="WebSearch" style="width:auto;margin:0;"> WebSearch</label>
        <label style="display:flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" class="mcp-cb" value="WebFetch" style="width:auto;margin:0;"> WebFetch</label>
      </div>
      <input id="extraTools" placeholder="Extra allowed tools (comma-separated, optional)">
      <label style="display:flex;align-items:center;gap:6px;font-size:0.82rem;color:var(--muted);margin-bottom:10px;cursor:pointer;">
        <input type="checkbox" id="syncGlobalClaude" style="width:auto;margin:0;"> Also sync MCP allow-list to global <code>~/.claude/settings.json</code>
      </label>
      <button onclick="saveProvider()">Save AI Provider &amp; Tool Permissions</button>

      <hr style="border:0;border-top:1px solid var(--border);margin:16px 0;">
      <div class="muted">Test Central AI Spine directly (<code>POST /api/v1/ai/chat</code>):</div>
      <input id="testPrompt" value="Say hello from the Spider Mommy central AI spine in one sentence!">
      <button class="cyan" onclick="testSpine()">Test AI Spine</button>
      <pre id="spineOut" style="margin-top:10px;">Ready.</pre>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h2>Live Service Logs <span id="logTarget" style="color:var(--accent);font-size:0.9rem;"></span></h2>
      <pre id="logBox">Click "Logs" on any installed Spiderling to inspect stdout/stderr.</pre>
    </div>

    <div class="card">
      <h2>Local Vault & Recent Spine Events</h2>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;">
        <input id="vNs" placeholder="Namespace (e.g. api_keys)" value="api_keys">
        <input id="vKey" placeholder="Key (e.g. openai_api_key)">
        <input id="vVal" type="password" placeholder="Secret Value">
      </div>
      <button class="sec" onclick="saveVault()">Save to Local Gitignored Vault</button>
      <pre id="eventsBox" style="margin-top:12px;">No events yet.</pre>
    </div>
  </div>
</main>

<script>
let currentLogId = null;
let settingsLoadedOnce = false;

async function api(path, opts) {
  const r = await fetch(path, opts);
  const j = await r.json();
  if (!r.ok) throw new Error(j.detail || JSON.stringify(j));
  return j;
}

async function refreshAll() {
  const [h, svcs, cat, evs, cfg] = await Promise.all([
    api('/api/v1/health'),
    api('/api/v1/services'),
    api('/api/v1/catalog'),
    api('/api/v1/events'),
    api('/api/v1/settings')
  ]);

  if (!settingsLoadedOnce) {
    document.getElementById('provSelect').value = cfg.default_provider || h.default_provider;
    const allowed = cfg.claude_allowed_tools || [];
    const known = new Set();
    document.querySelectorAll('.mcp-cb').forEach(cb => {
      known.add(cb.value);
      cb.checked = allowed.includes(cb.value);
    });
    document.getElementById('extraTools').value = allowed.filter(x => !known.has(x)).join(', ');
    settingsLoadedOnce = true;
  }
  document.getElementById('topBadges').innerHTML = `
    <div class="badge"><span class="dot ok"></span>Spine Online (${h.default_provider})</div>
    <div class="badge">Tailscale: <b>${h.tailscale_ip}:${h.port}</b></div>
    <div class="badge">Running: <b>${h.running_services}/${h.installed_services}</b></div>
    <div class="badge">AI: ${h.metrics.ai_calls} | STT: ${h.metrics.stt_calls} | TTS: ${h.metrics.tts_calls}</div>
  `;

  // Installed services
  const instEl = document.getElementById('installedList');
  if (!svcs.services.length) {
    instEl.innerHTML = '<p class="muted">No Spiderlings installed yet — click "Install from GitHub" below!</p>';
  } else {
    instEl.innerHTML = svcs.services.map(s => {
      const assetsHtml = (s.companion_assets || []).map(a =>
        `<a class="btn cyan" href="/api/v1/services/${s.id}/assets/${a.asset}">${a.label}</a>`
      ).join('');
      return `<div class="svc-card">
        <div class="svc-head">
          <div class="svc-title">
            <span class="dot ${s.running ? 'ok' : 'off'}"></span>${s.name}
            <span class="tag">${s.installed_tag}</span>
            <span class="tag">Port ${s.port}</span>
          </div>
          <div style="font-size:0.82rem;color:var(--muted);">
            ${s.running ? `PID ${s.pid} • Uptime ${s.uptime_sec}s • Restarts ${s.restarts}` : 'Stopped'}
          </div>
        </div>
        <div class="muted">${s.description}<br>
          Tailscale URL: <code>${s.tailscale_url}</code>
        </div>
        <div class="btn-row">
          ${s.running
            ? `<button class="sec" onclick="svcAct('${s.id}','stop')">Stop</button>
               <button class="sec" onclick="svcAct('${s.id}','restart')">Restart</button>
               <a class="btn" target="_blank" href="${s.local_url}">Open Service UI</a>`
            : `<button onclick="svcAct('${s.id}','start')">Start</button>`}
          <button class="sec" onclick="viewLogs('${s.id}')">Logs</button>
          <button class="sec" onclick="installRepo('${s.repo}')">Update Release</button>
          ${assetsHtml}
          <button class="danger" onclick="svcAct('${s.id}','uninstall')">Uninstall</button>
        </div>
      </div>`;
    }).join('');
  }

  // Store catalog
  document.getElementById('catalogList').innerHTML = cat.catalog.map(c => `
    <div class="svc-card">
      <div class="svc-head">
        <div class="svc-title">${c.name}</div>
        <span class="tag">${c.repo}</span>
      </div>
      <div class="muted">${c.description}</div>
      <div>${(c.capabilities || []).map(cap => `<span class="tag">${cap}</span>`).join('')}</div>
      <div class="btn-row">
        <button onclick="installRepo('${c.repo}')">${c.installed ? 'Reinstall / Update Latest Release' : 'Install & Start from GitHub'}</button>
      </div>
    </div>
  `).join('');

  // Events
  const list = evs.events || [];
  document.getElementById('eventsBox').textContent = list.length
    ? list.slice().reverse().map(e => `[${e.ts}] ${e.source} -> ${e.kind}: ${JSON.stringify(e.data)}`).join('\\n')
    : 'No Spine events recorded yet.';

  if (currentLogId) await viewLogs(currentLogId);
}

async function installRepo(repo) {
  document.getElementById('spineOut').textContent = `Downloading latest GitHub Release for ${repo}...`;
  try {
    const r = await api('/api/v1/services/install', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({repo, auto_start: true})
    });
    document.getElementById('spineOut').textContent = `Installed & started ${r.service.name} (${r.service.installed_tag}) on port ${r.service.port}!`;
    await refreshAll();
  } catch (e) {
    alert('Install failed: ' + e.message);
  }
}

async function installCustom() {
  const repo = document.getElementById('customRepo').value.trim();
  if (!repo) return;
  await api('/api/v1/settings', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({add_catalog_repo: repo})
  });
  await installRepo(repo);
}

async function svcAct(id, action) {
  if (action === 'uninstall' && !confirm(`Uninstall ${id}?`)) return;
  await api(`/api/v1/services/${id}/${action}`, {method: 'POST'});
  await refreshAll();
}

async function viewLogs(id) {
  currentLogId = id;
  document.getElementById('logTarget').textContent = `(${id})`;
  const r = await api(`/api/v1/services/${id}/logs`);
  document.getElementById('logBox').textContent = (r.logs || []).join('\\n') || '(no output yet)';
}

async function saveProvider() {
  const default_provider = document.getElementById('provSelect').value;
  const checked = Array.from(document.querySelectorAll('.mcp-cb:checked')).map(cb => cb.value);
  const extra = document.getElementById('extraTools').value.split(',').map(s => s.trim()).filter(Boolean);
  const claude_allowed_tools = [...checked, ...extra];
  const sync_global_claude = document.getElementById('syncGlobalClaude').checked;
  await api('/api/v1/settings', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({default_provider, claude_allowed_tools, sync_global_claude})
  });
  settingsLoadedOnce = false;
  await refreshAll();
  document.getElementById('spineOut').textContent = `Saved provider (${default_provider}) + ${claude_allowed_tools.length} allowed tool rule(s).`;
}

async function testSpine() {
  const prompt = document.getElementById('testPrompt').value;
  document.getElementById('spineOut').textContent = 'Querying AI Spine...';
  try {
    const r = await api('/api/v1/ai/chat', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({caller: 'hub-ui', prompt})
    });
    document.getElementById('spineOut').textContent = `[${r.provider}] ${r.reply}`;
    await refreshAll();
  } catch (e) {
    document.getElementById('spineOut').textContent = 'Error: ' + e.message;
  }
}

async function saveVault() {
  const ns = document.getElementById('vNs').value.trim();
  const key = document.getElementById('vKey').value.trim();
  const value = document.getElementById('vVal').value;
  if (!ns || !key) return;
  await api(`/api/v1/kv/${ns}`, {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({key, value})
  });
  document.getElementById('vVal').value = '';
  alert(`Saved ${ns}.${key} to local Vault.`);
}

refreshAll();
setInterval(refreshAll, 8000);
</script>
</body></html>"""
