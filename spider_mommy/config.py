"""Runtime paths, settings, Tailscale IP detection, and local secret vault."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent


def resolve_home_dir() -> Path:
    env = os.environ.get("SPIDER_MOMMY_HOME")
    if env:
        p = Path(env)
    elif Path(r"Z:\DeveloperData").is_dir():
        p = Path(r"Z:\DeveloperData\spider-mommy")
    else:
        p = Path.home() / ".spider-mommy"
    for sub in ("services", "venvs", "data", "logs", "tmp"):
        (p / sub).mkdir(parents=True, exist_ok=True)
    return p


HOME_DIR = resolve_home_dir()

# Keep temp & ML caches off C:\ automatically when Z:\DeveloperData exists
if Path(r"Z:\DeveloperData").is_dir():
    os.environ.setdefault("HF_HOME", r"Z:\DeveloperData\huggingface-cache")
    os.environ.setdefault("HUGGINGFACE_HUB_CACHE", r"Z:\DeveloperData\huggingface-cache\hub")
    os.environ.setdefault("UV_CACHE_DIR", r"Z:\DeveloperData\uv-cache")
    os.environ.setdefault("UV_PYTHON_INSTALL_DIR", r"Z:\DeveloperData\uv-python")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("TEMP", str(HOME_DIR / "tmp"))
os.environ.setdefault("TMP", str(HOME_DIR / "tmp"))

SETTINGS_PATH = HOME_DIR / "settings.json"
VAULT_PATH = HOME_DIR / "vault.json"
STATE_PATH = HOME_DIR / "installed_services.json"
CATALOG_PATH = REPO_ROOT / "catalog" / "registry.json"


def detect_tailscale_ip() -> str:
    ts = shutil.which("tailscale") or r"C:\Program Files\Tailscale\tailscale.exe"
    if Path(ts).is_file() or shutil.which("tailscale"):
        try:
            r = subprocess.run(
                [ts, "ip", "-4"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=3,
            )
            ip = (r.stdout or "").strip().splitlines()[0].strip()
            if ip:
                return ip
        except Exception:
            pass
    return "127.0.0.1"


def detect_gh_token() -> str:
    env_tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if env_tok:
        return env_tok.strip()
    gh = shutil.which("gh") or r"C:\Program Files\GitHub CLI\gh.exe"
    if Path(gh).is_file() or shutil.which("gh"):
        try:
            r = subprocess.run(
                [gh, "auth", "token"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=3,
            )
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout.strip()
        except Exception:
            pass
    return ""


DEFAULT_SETTINGS: dict[str, Any] = {
    "host": "0.0.0.0",
    "port": 8790,
    "default_provider": "claude_cli",
    "claude_max_turns": 12,
    "claude_allowed_tools": [],
    "whisper_model": "base.en",
    "whisper_device": "cpu",
    "claude_cli_path": "",
    "codex_cli_path": "",
    "ollama_url": "http://127.0.0.1:11434",
    "ollama_model": "llama3.2",
    "openai_model": "gpt-4o-mini",
    "anthropic_model": "claude-3-5-haiku-latest",
    "gemini_model": "gemini-2.5-flash",
    "health_interval_sec": 10,
    "auto_restart": True,
    "custom_catalog": [],
}


def load_settings() -> dict[str, Any]:
    merged = dict(DEFAULT_SETTINGS)
    if SETTINGS_PATH.is_file():
        try:
            merged.update(json.loads(SETTINGS_PATH.read_text(encoding="utf-8-sig")))
        except Exception:
            pass
    else:
        save_settings(merged)
    return merged


def save_settings(cfg: dict[str, Any]) -> None:
    SETTINGS_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def load_vault() -> dict[str, dict[str, str]]:
    if VAULT_PATH.is_file():
        try:
            return json.loads(VAULT_PATH.read_text(encoding="utf-8-sig"))
        except Exception:
            return {}
    return {}


def save_vault(vault: dict[str, dict[str, str]]) -> None:
    VAULT_PATH.write_text(json.dumps(vault, indent=2), encoding="utf-8")
