"""FastAPI Server for AI_spider_mommy (`server.py`)."""
from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from .config import HOME_DIR, load_settings, save_settings
from .spine import SpiderSpine
from .supervisor import ServiceSupervisor
from .ui_html import render_hub_html

spine = SpiderSpine()
supervisor = ServiceSupervisor()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await supervisor.start_desired_services()
    supervisor.start_watchdog()
    yield
    await supervisor.stop_all()


app = FastAPI(title="AI_spider_mommy — Orchestrator & AI Spine", version="0.1.0", lifespan=lifespan)


# ---------------------------------------------------------------------------
# Request Models
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    caller: str = "external"
    session_id: str = "default"
    system_prompt: str = ""
    prompt: str
    provider: str | None = None


class TranscribeRequest(BaseModel):
    caller: str = "external"
    format: str = "cmf_adpcm_8k"
    adpcm_b64: list[str] = []
    pcm16_b64: str | None = None
    sample_rate: int = 16000


class SynthesizeRequest(BaseModel):
    caller: str = "external"
    text: str
    output_format: str = "cmf_wp2_adpcm_8k"


class KvWriteRequest(BaseModel):
    key: str
    value: str


class EventPublishRequest(BaseModel):
    source: str
    kind: str
    data: dict[str, Any] = {}


class InstallServiceRequest(BaseModel):
    repo: str
    port: int | None = None
    auto_start: bool = True


class SettingsUpdateRequest(BaseModel):
    default_provider: str | None = None
    claude_max_turns: int | None = None
    claude_allowed_tools: list[str] | None = None
    sync_global_claude: bool = False
    ollama_url: str | None = None
    ollama_model: str | None = None
    auto_restart: bool | None = None
    add_catalog_repo: str | None = None


# ---------------------------------------------------------------------------
# Host Spine Endpoints (Consumed by Managed Spiderling Services)
# ---------------------------------------------------------------------------
@app.get("/api/v1/health")
async def api_health() -> dict[str, Any]:
    cfg = load_settings()
    statuses = supervisor.list_statuses()
    return {
        "ok": True,
        "version": "0.1.0",
        "home_dir": str(HOME_DIR),
        "tailscale_ip": supervisor.tailscale_ip,
        "port": cfg.get("port", 8790),
        "default_provider": cfg.get("default_provider", "claude_cli"),
        "running_services": sum(1 for s in statuses if s["running"]),
        "installed_services": len(statuses),
        "metrics": spine.metrics,
    }


@app.post("/api/v1/ai/chat")
async def api_ai_chat(req: ChatRequest) -> dict[str, Any]:
    try:
        reply, used_provider = await spine.chat(
            caller=req.caller,
            prompt=req.prompt,
            system_prompt=req.system_prompt,
            session_id=req.session_id,
            provider_override=req.provider,
        )
        return {"ok": True, "reply": reply, "provider": used_provider}
    except Exception as e:
        raise HTTPException(500, str(e)) from e


@app.post("/api/v1/speech/transcribe")
async def api_transcribe(req: TranscribeRequest) -> dict[str, Any]:
    try:
        txt = await spine.transcribe(
            fmt=req.format,
            adpcm_b64=req.adpcm_b64,
            pcm16_b64=req.pcm16_b64,
            sample_rate=req.sample_rate,
        )
        return {"ok": True, "text": txt}
    except Exception as e:
        raise HTTPException(500, str(e)) from e


@app.post("/api/v1/speech/synthesize")
async def api_synthesize(req: SynthesizeRequest) -> dict[str, Any]:
    try:
        res = await spine.synthesize(req.text, req.output_format)
        return {"ok": True, **res}
    except Exception as e:
        raise HTTPException(500, str(e)) from e


@app.get("/api/v1/vault-keys")
async def api_vault_keys() -> dict[str, Any]:
    return {"namespaces": spine.list_vault_keys()}


@app.get("/api/v1/kv/{namespace}")
async def api_kv_get(namespace: str) -> dict[str, Any]:
    return {"namespace": namespace, "values": spine.get_kv_namespace(namespace)}


@app.post("/api/v1/kv/{namespace}")
async def api_kv_set(namespace: str, body: KvWriteRequest) -> dict[str, Any]:
    spine.set_kv(namespace, body.key, body.value)
    return {"ok": True, "namespace": namespace, "key": body.key}


@app.delete("/api/v1/kv/{namespace}/{key}")
async def api_kv_delete(namespace: str, key: str) -> dict[str, Any]:
    spine.delete_kv(namespace, key)
    return {"ok": True, "namespace": namespace, "key": key}


@app.get("/api/v1/events")
async def api_events_list() -> dict[str, Any]:
    return {"events": list(spine.events)[-60:]}


@app.post("/api/v1/events")
async def api_events_pub(body: EventPublishRequest) -> dict[str, Any]:
    ev = spine.publish_event(body.source, body.kind, body.data)
    return {"ok": True, "event": ev}


# ---------------------------------------------------------------------------
# Service Registry, Store & Process Supervisor Endpoints
# ---------------------------------------------------------------------------
@app.get("/api/v1/catalog")
async def api_catalog() -> dict[str, Any]:
    installed_by_repo = {m["repo"].lower(): sid for sid, m in supervisor.installed.items()}
    out = []
    for item in supervisor.get_catalog():
        sid = installed_by_repo.get(item["repo"].lower())
        out.append(
            {
                **item,
                "installed": sid is not None,
                "installed_id": sid,
                "status": supervisor.status_for(sid) if sid else None,
            }
        )
    return {"catalog": out}


@app.get("/api/v1/services")
async def api_services() -> dict[str, Any]:
    return {"services": supervisor.list_statuses()}


@app.post("/api/v1/services/install")
async def api_install_service(req: InstallServiceRequest) -> dict[str, Any]:
    try:
        st = await supervisor.install_from_github(req.repo.strip(), req.port, req.auto_start)
        spine.publish_event("spider_mommy", "service.installed", {"id": st["id"], "tag": st["installed_tag"]})
        return {"ok": True, "service": st}
    except Exception as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/v1/services/{sid}/start")
async def api_start(sid: str) -> dict[str, Any]:
    return {"ok": True, "service": await supervisor.start_service(sid)}


@app.post("/api/v1/services/{sid}/stop")
async def api_stop(sid: str) -> dict[str, Any]:
    return {"ok": True, "service": await supervisor.stop_service(sid)}


@app.post("/api/v1/services/{sid}/restart")
async def api_restart(sid: str) -> dict[str, Any]:
    return {"ok": True, "service": await supervisor.restart_service(sid)}


@app.post("/api/v1/services/{sid}/uninstall")
async def api_uninstall(sid: str) -> dict[str, Any]:
    return await supervisor.uninstall_service(sid)


@app.get("/api/v1/services/{sid}/logs")
async def api_logs(sid: str) -> dict[str, Any]:
    return {"id": sid, "logs": supervisor.get_logs(sid)}


@app.get("/api/v1/services/{sid}/check-update")
async def api_check_update(sid: str) -> dict[str, Any]:
    if sid not in supervisor.installed:
        raise HTTPException(404, "Not installed")
    meta = supervisor.installed[sid]
    rel = await supervisor.fetch_latest_release(meta["repo"])
    latest = rel["tag_name"]
    return {
        "id": sid,
        "installed_tag": meta["installed_tag"],
        "latest_tag": latest,
        "update_available": latest != meta["installed_tag"],
    }


@app.get("/api/v1/services/{sid}/assets/{filename}")
async def api_download_companion(sid: str, filename: str):
    if sid not in supervisor.installed:
        raise HTTPException(404, "Service not installed")
    safe_name = Path(filename).name
    target = Path(supervisor.installed[sid]["assets_dir"]) / safe_name
    if not target.is_file():
        raise HTTPException(404, f"Asset {safe_name} not found")
    media = "application/vnd.android.package-archive" if safe_name.endswith(".apk") else "application/octet-stream"
    return FileResponse(target, media_type=media, filename=safe_name)


@app.get("/api/v1/settings")
async def api_get_settings() -> dict[str, Any]:
    return load_settings()


@app.post("/api/v1/settings")
async def api_update_settings(body: SettingsUpdateRequest) -> dict[str, Any]:
    cfg = load_settings()
    if body.default_provider:
        cfg["default_provider"] = body.default_provider
    if body.claude_max_turns is not None:
        cfg["claude_max_turns"] = max(1, min(50, int(body.claude_max_turns)))
    if body.claude_allowed_tools is not None:
        cleaned = []
        for item in body.claude_allowed_tools:
            for part in str(item).split(","):
                p = part.strip()
                if p and p not in cleaned:
                    cleaned.append(p)
        cfg["claude_allowed_tools"] = cleaned
        if body.sync_global_claude:
            claude_cfg_path = Path.home() / ".claude" / "settings.json"
            try:
                claude_cfg_path.parent.mkdir(parents=True, exist_ok=True)
                c_data = json.loads(claude_cfg_path.read_text(encoding="utf-8")) if claude_cfg_path.is_file() else {}
                perms = c_data.setdefault("permissions", {})
                existing = [x for x in perms.get("allow", []) if not str(x).startswith("mcp__claude_ai_")]
                for p in cleaned:
                    if p not in existing:
                        existing.append(p)
                perms["allow"] = existing
                claude_cfg_path.write_text(json.dumps(c_data, indent=2) + "\n", encoding="utf-8")
            except Exception:
                pass
    if body.ollama_url is not None:
        cfg["ollama_url"] = body.ollama_url
    if body.ollama_model is not None:
        cfg["ollama_model"] = body.ollama_model
    if body.auto_restart is not None:
        cfg["auto_restart"] = body.auto_restart
    if body.add_catalog_repo:
        repo = body.add_catalog_repo.strip()
        if "/" in repo:
            custom = cfg.setdefault("custom_catalog", [])
            if not any(x.get("repo", "").lower() == repo.lower() for x in custom):
                custom.append(
                    {
                        "id": repo.split("/")[-1].lower(),
                        "name": repo.split("/")[-1],
                        "repo": repo,
                        "category": "Custom GitHub Repo",
                        "description": f"Custom Spiderling repository ({repo}).",
                        "default_port": 8810 + len(custom),
                        "capabilities": ["ai.chat"],
                    }
                )
    save_settings(cfg)
    return {"ok": True, "settings": cfg}


@app.get("/", response_class=HTMLResponse)
async def hub_ui() -> str:
    return render_hub_html()
