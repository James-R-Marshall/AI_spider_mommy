# AI_spider_mommy

**Desktop AI Service Store, GitHub Release Orchestrator, Process Watchdog, and Shared Host AI/Speech Spine.**

`AI_spider_mommy` runs quietly in your Windows System Tray (or headless) while your computer is up. It downloads, provisions, monitors, and auto-restarts microservice **"Spiderlings"** from GitHub Releases — while providing a single shared **Host Capabilities Spine** (`/api/v1/...`) so individual services never need their own LLM credentials, CLI paths, or heavy speech models.

---

## Core Architecture

```
                     ┌──────────────────────────────────────────────────┐
                     │          AI_spider_mommy (:8790 + Tray)          │
                     │  • GitHub Release Store & Venv Provisioner       │
                     │  • Process Supervisor, Logs & Health Watchdog    │
                     │  • Shared AI Spine (/api/v1/ai/chat)             │
                     │      ├─ Claude Code CLI Login (Zero API Keys)    │
                     │      ├─ OpenAI Codex CLI Login (Zero API Keys)   │
                     │      ├─ Local Ollama (GPU)                       │
                     │      └─ Optional Vault API Keys (OpenAI/Claude)  │
                     │  • Shared Speech Spine (Whisper STT + Device TTS)│
                     │  • Local Gitignored Secret Vault & Event Bus     │
                     └───────────────┬──────────────────┬───────────────┘
                                     │                  │
              ┌──────────────────────▼───┐        ┌─────▼──────────────────────┐
              │ cmf-vox-spiderling :8795 │        │ Future Spiderlings (:88xx) │
              │ (CMF Watch + Android)    │        │ (Agents, Home, Bots, etc.) │
              └──────────────────────────┘        └────────────────────────────┘
```

## Quick Start

```powershell
# 1. Create virtualenv & install
uv venv .venv --python 3.12
uv pip install --python .venv\Scripts\python.exe -e .

# 2. Launch with Windows System Tray icon (or double-click Start_Spider_Mommy_Tray.vbs)
.\.venv\Scripts\python.exe -m spider_mommy.cli tray

# Or run headless daemon:
.\.venv\Scripts\python.exe -m spider_mommy.cli serve
```

Then open **http://127.0.0.1:8790** (or `http://<your-tailscale-ip>:8790`) to install & manage Spiderlings from GitHub Releases!

---

## Authoring a New Spiderling Service

Any GitHub repository becomes installable in **AI_spider_mommy** by publishing a GitHub Release containing a `*-bundle.zip` with a root `spiderling.json`:

```json
{
  "id": "my-spiderling",
  "name": "My Awesome Spiderling",
  "version": "0.1.0",
  "description": "Example service powered by AI_spider_mommy.",
  "repo": "owner/my-spiderling",
  "runtime": "python",
  "python_version": "3.12",
  "requirements": ["fastapi", "uvicorn", "httpx"],
  "entrypoint": ["{python}", "-m", "uvicorn", "service.app:app", "--host", "0.0.0.0", "--port", "{port}"],
  "default_port": 8810,
  "health_path": "/health",
  "ui_path": "/",
  "capabilities_used": ["ai.chat"]
}
```

Every managed Spiderling receives injected environment variables (`SPIDER_MOMMY_URL`, `SPIDER_SERVICE_ID`, `SPIDER_SERVICE_PORT`, `SPIDER_DATA_DIR`, `SPIDER_ASSETS_DIR`, `SPIDER_TAILSCALE_IP`) and calls the shared Spine:

- `POST {SPIDER_MOMMY_URL}/api/v1/ai/chat` — `{caller, session_id, system_prompt, prompt, provider?}`
- `POST {SPIDER_MOMMY_URL}/api/v1/speech/transcribe` — `{format, adpcm_b64 | pcm16_b64}`
- `POST {SPIDER_MOMMY_URL}/api/v1/speech/synthesize` — `{text, output_format}`
- `GET/POST {SPIDER_MOMMY_URL}/api/v1/kv/{namespace}` — Local gitignored secret/config vault
- `GET/POST {SPIDER_MOMMY_URL}/api/v1/events` — Cross-service pub/sub event bus
