"""GitHub Release Installer, Isolated Venv Provisioner & Process Supervisor (`supervisor.py`)."""
from __future__ import annotations

import asyncio
import collections
import io
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

from .config import (
    CATALOG_PATH,
    HOME_DIR,
    STATE_PATH,
    detect_gh_token,
    detect_tailscale_ip,
    load_settings,
)

CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


@dataclass
class ManagedProcess:
    proc: subprocess.Popen | None = None
    started_at: float = 0.0
    restarts: int = 0
    healthy: bool = False
    last_health_ms: int = -1
    last_error: str = ""
    desired_running: bool = True
    logs: collections.deque[str] = field(default_factory=lambda: collections.deque(maxlen=350))


class ServiceSupervisor:
    def __init__(self) -> None:
        self.installed: dict[str, dict[str, Any]] = self._load_installed()
        self.procs: dict[str, ManagedProcess] = {
            sid: ManagedProcess(desired_running=bool(meta.get("desired_running", True)))
            for sid, meta in self.installed.items()
        }
        self._watchdog_task: asyncio.Task | None = None
        self.tailscale_ip: str = detect_tailscale_ip()

    def _load_installed(self) -> dict[str, dict[str, Any]]:
        if STATE_PATH.is_file():
            try:
                return json.loads(STATE_PATH.read_text(encoding="utf-8"))
            except Exception:
                return {}
        return {}

    def _save_installed(self) -> None:
        STATE_PATH.write_text(json.dumps(self.installed, indent=2), encoding="utf-8")

    def _gh_headers(self) -> dict[str, str]:
        h = {"Accept": "application/vnd.github+json", "User-Agent": "AI-Spider-Mommy/0.1"}
        tok = detect_gh_token()
        if tok:
            h["Authorization"] = f"Bearer {tok}"
        return h

    def get_catalog(self) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        if CATALOG_PATH.is_file():
            try:
                items.extend(json.loads(CATALOG_PATH.read_text(encoding="utf-8")).get("services", []))
            except Exception:
                pass
        extra = load_settings().get("custom_catalog", [])
        seen = {x.get("repo") for x in items}
        for c in extra:
            if c.get("repo") not in seen:
                items.append(c)
        return items

    async def fetch_latest_release(self, repo: str) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
            r = await client.get(
                f"https://api.github.com/repos/{repo}/releases/latest",
                headers=self._gh_headers(),
            )
            if r.status_code == 404:
                raise RuntimeError(f"No published GitHub Releases found for {repo}")
            r.raise_for_status()
            return r.json()

    def _find_uv(self) -> str | None:
        for cand in (
            shutil.which("uv"),
            r"Z:\DeveloperData\toolchains\bin\uv.exe",
        ):
            if cand and Path(cand).is_file():
                return str(cand)
        return None

    def _provision_python_venv(self, sid: str, requirements: list[str]) -> Path:
        venv_dir = HOME_DIR / "venvs" / sid
        py_exe = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        uv = self._find_uv()
        if not py_exe.is_file():
            if uv:
                subprocess.run(
                    [uv, "venv", str(venv_dir), "--python", "3.12"],
                    stdin=subprocess.DEVNULL,
                    check=True,
                    creationflags=CREATE_NO_WINDOW,
                )
            else:
                subprocess.run(
                    [sys.executable, "-m", "venv", str(venv_dir)],
                    stdin=subprocess.DEVNULL,
                    check=True,
                    creationflags=CREATE_NO_WINDOW,
                )
        if requirements:
            if uv:
                subprocess.run(
                    [uv, "pip", "install", "--python", str(py_exe), *requirements],
                    stdin=subprocess.DEVNULL,
                    check=True,
                    creationflags=CREATE_NO_WINDOW,
                )
            else:
                subprocess.run(
                    [str(py_exe), "-m", "pip", "install", "--quiet", *requirements],
                    stdin=subprocess.DEVNULL,
                    check=True,
                    creationflags=CREATE_NO_WINDOW,
                )
        return py_exe

    async def install_from_github(self, repo: str, port_override: int | None = None, auto_start: bool = True) -> dict[str, Any]:
        rel = await self.fetch_latest_release(repo)
        tag = rel["tag_name"]
        assets = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}

        # Find bundle zip (prefer *-bundle.zip, else first .zip asset)
        zip_name = next((n for n in assets if n.endswith("-bundle.zip")), None) or next(
            (n for n in assets if n.endswith(".zip")), None
        )
        if not zip_name:
            raise RuntimeError(f"Release {repo}@{tag} has no .zip spiderling bundle asset.")

        async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
            zb = await client.get(assets[zip_name], headers=self._gh_headers())
            zb.raise_for_status()

        # Inspect manifest inside zip
        zf = zipfile.ZipFile(io.BytesIO(zb.content))
        if "spiderling.json" not in zf.namelist():
            raise RuntimeError(f"Bundle {zip_name} in {repo}@{tag} is missing spiderling.json")
        manifest = json.loads(zf.read("spiderling.json").decode("utf-8"))
        sid = manifest["id"]

        # Stop existing process if upgrading
        if sid in self.procs:
            await self.stop_service(sid)

        svc_root = HOME_DIR / "services" / sid
        ver_dir = svc_root / tag
        assets_dir = svc_root / "assets"
        data_dir = HOME_DIR / "data" / sid
        if ver_dir.exists():
            shutil.rmtree(ver_dir, ignore_errors=True)
        ver_dir.mkdir(parents=True, exist_ok=True)
        assets_dir.mkdir(parents=True, exist_ok=True)
        data_dir.mkdir(parents=True, exist_ok=True)
        zf.extractall(ver_dir)

        # Download companion assets (e.g. VoxBridge.apk, vox.wp2app)
        downloaded_companions: list[dict[str, str]] = []
        async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
            for comp in manifest.get("companion_assets", []):
                aname = comp.get("asset", "")
                if aname in assets:
                    resp = await client.get(assets[aname], headers=self._gh_headers())
                    resp.raise_for_status()
                    (assets_dir / aname).write_bytes(resp.content)
                    downloaded_companions.append({"asset": aname, "label": comp.get("label", aname)})

        # Provision runtime venv
        py_exe = None
        if manifest.get("runtime", "python") == "python":
            reqs = manifest.get("requirements", [])
            py_exe = await asyncio.to_thread(self._provision_python_venv, sid, reqs)

        assigned_port = int(port_override or self.installed.get(sid, {}).get("port") or manifest.get("default_port", 8800))
        record = {
            "id": sid,
            "name": manifest.get("name", sid),
            "description": manifest.get("description", ""),
            "repo": repo,
            "installed_tag": tag,
            "release_url": rel.get("html_url", f"https://github.com/{repo}/releases/tag/{tag}"),
            "install_dir": str(ver_dir),
            "assets_dir": str(assets_dir),
            "data_dir": str(data_dir),
            "python_exe": str(py_exe) if py_exe else "",
            "port": assigned_port,
            "manifest": manifest,
            "companion_assets": downloaded_companions,
            "desired_running": auto_start,
            "installed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.installed[sid] = record
        self._save_installed()
        self.procs.setdefault(sid, ManagedProcess(desired_running=auto_start))

        if auto_start:
            await self.start_service(sid)
        return self.status_for(sid)

    async def start_service(self, sid: str) -> dict[str, Any]:
        if sid not in self.installed:
            raise KeyError(f"Service {sid} is not installed")
        meta = self.installed[sid]
        mp = self.procs.setdefault(sid, ManagedProcess())
        mp.desired_running = True
        meta["desired_running"] = True
        self._save_installed()

        if mp.proc and mp.proc.poll() is None:
            return self.status_for(sid)

        cfg = load_settings()
        mommy_port = int(cfg.get("port", 8790))
        manifest = meta["manifest"]
        port = int(meta["port"])
        py_exe = meta.get("python_exe") or sys.executable

        cmd = [
            part.format(python=py_exe, port=port, data_dir=meta["data_dir"])
            for part in manifest["entrypoint"]
        ]
        env = os.environ.copy()
        env.update(
            {
                "SPIDER_MOMMY_URL": f"http://127.0.0.1:{mommy_port}",
                "SPIDER_SERVICE_ID": sid,
                "SPIDER_SERVICE_PORT": str(port),
                "SPIDER_DATA_DIR": meta["data_dir"],
                "SPIDER_ASSETS_DIR": meta["assets_dir"],
                "SPIDER_TAILSCALE_IP": self.tailscale_ip,
                "PYTHONUNBUFFERED": "1",
            }
        )

        mp.logs.append(f"[{time.strftime('%H:%M:%S')}] Starting {sid} ({meta['installed_tag']}) on port {port}...")
        proc = subprocess.Popen(
            cmd,
            cwd=meta["install_dir"],
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=CREATE_NO_WINDOW,
        )
        mp.proc = proc
        mp.started_at = time.time()
        mp.last_error = ""

        log_file = HOME_DIR / "logs" / f"{sid}.log"

        def _pump_logs() -> None:
            assert proc.stdout is not None
            with open(log_file, "a", encoding="utf-8") as lf:
                for line in proc.stdout:
                    clean = line.rstrip("\r\n")
                    mp.logs.append(clean)
                    lf.write(clean + "\n")
                    lf.flush()

        threading.Thread(target=_pump_logs, daemon=True).start()
        self._expose_tailscale_tcp(port)
        await asyncio.sleep(0.8)
        await self.probe_health(sid)
        return self.status_for(sid)

    def _expose_tailscale_tcp(self, port: int) -> None:
        ts = shutil.which("tailscale") or r"C:\Program Files\Tailscale\tailscale.exe"
        if Path(ts).is_file() or shutil.which("tailscale"):
            try:
                subprocess.run(
                    [ts, "serve", "--bg", "--tcp", str(port), f"tcp://127.0.0.1:{port}"],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    timeout=5,
                    creationflags=CREATE_NO_WINDOW,
                )
            except Exception:
                pass

    async def stop_service(self, sid: str, mark_desired: bool = True) -> dict[str, Any]:
        mp = self.procs.get(sid)
        if sid in self.installed and mark_desired:
            self.installed[sid]["desired_running"] = False
            self._save_installed()
        if mp:
            if mark_desired:
                mp.desired_running = False
            if mp.proc and mp.proc.poll() is None:
                mp.proc.terminate()
                try:
                    await asyncio.to_thread(mp.proc.wait, 5)
                except Exception:
                    mp.proc.kill()
            mp.proc = None
            mp.healthy = False
            mp.logs.append(f"[{time.strftime('%H:%M:%S')}] Service stopped.")
        return self.status_for(sid) if sid in self.installed else {"id": sid, "removed": True}

    async def restart_service(self, sid: str) -> dict[str, Any]:
        await self.stop_service(sid, mark_desired=False)
        await asyncio.sleep(0.3)
        return await self.start_service(sid)

    async def uninstall_service(self, sid: str) -> dict[str, Any]:
        await self.stop_service(sid, mark_desired=True)
        self.procs.pop(sid, None)
        self.installed.pop(sid, None)
        self._save_installed()
        shutil.rmtree(HOME_DIR / "services" / sid, ignore_errors=True)
        shutil.rmtree(HOME_DIR / "venvs" / sid, ignore_errors=True)
        return {"ok": True, "uninstalled": sid}

    async def probe_health(self, sid: str) -> bool:
        meta = self.installed.get(sid)
        mp = self.procs.get(sid)
        if not meta or not mp or not mp.proc or mp.proc.poll() is not None:
            if mp:
                mp.healthy = False
            return False
        hpath = meta["manifest"].get("health_path", "/health")
        url = f"http://127.0.0.1:{meta['port']}{hpath}"
        t0 = time.monotonic()
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                r = await client.get(url)
                mp.healthy = r.status_code < 400
                mp.last_health_ms = int((time.monotonic() - t0) * 1000)
                return mp.healthy
        except Exception as e:
            mp.healthy = False
            mp.last_error = str(e)
            return False

    def status_for(self, sid: str) -> dict[str, Any]:
        meta = self.installed[sid]
        mp = self.procs.get(sid, ManagedProcess())
        running = mp.proc is not None and mp.proc.poll() is None
        uptime_s = int(time.time() - mp.started_at) if running and mp.started_at else 0
        return {
            "id": sid,
            "name": meta["name"],
            "description": meta["description"],
            "repo": meta["repo"],
            "installed_tag": meta["installed_tag"],
            "release_url": meta.get("release_url", ""),
            "port": meta["port"],
            "running": running,
            "pid": mp.proc.pid if running and mp.proc else None,
            "healthy": mp.healthy if running else False,
            "latency_ms": mp.last_health_ms if running else -1,
            "uptime_sec": uptime_s,
            "restarts": mp.restarts,
            "desired_running": mp.desired_running,
            "local_url": f"http://127.0.0.1:{meta['port']}{meta['manifest'].get('ui_path', '/')}",
            "tailscale_url": f"http://{self.tailscale_ip}:{meta['port']}{meta['manifest'].get('ui_path', '/')}",
            "companion_assets": meta.get("companion_assets", []),
            "capabilities_used": meta["manifest"].get("capabilities_used", []),
        }

    def list_statuses(self) -> list[dict[str, Any]]:
        return [self.status_for(sid) for sid in self.installed]

    def get_logs(self, sid: str) -> list[str]:
        mp = self.procs.get(sid)
        return list(mp.logs) if mp else []

    async def start_desired_services(self) -> None:
        for sid, meta in list(self.installed.items()):
            if meta.get("desired_running", True):
                try:
                    await self.start_service(sid)
                except Exception as e:
                    self.procs[sid].last_error = str(e)

    async def stop_all(self) -> None:
        if self._watchdog_task:
            self._watchdog_task.cancel()
        for sid in list(self.procs):
            await self.stop_service(sid, mark_desired=False)

    def start_watchdog(self) -> None:
        if self._watchdog_task is None or self._watchdog_task.done():
            self._watchdog_task = asyncio.create_task(self._watchdog_loop())

    async def _watchdog_loop(self) -> None:
        while True:
            cfg = load_settings()
            await asyncio.sleep(max(4, int(cfg.get("health_interval_sec", 10))))
            for sid, meta in list(self.installed.items()):
                mp = self.procs.get(sid)
                if not mp:
                    continue
                if mp.proc and mp.proc.poll() is None:
                    await self.probe_health(sid)
                elif mp.desired_running and cfg.get("auto_restart", True):
                    mp.restarts += 1
                    mp.logs.append(f"[{time.strftime('%H:%M:%S')}] Watchdog restarting crashed service (attempt #{mp.restarts})...")
                    try:
                        await self.start_service(sid)
                    except Exception as e:
                        mp.last_error = str(e)
