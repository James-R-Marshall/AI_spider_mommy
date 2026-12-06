"""Windows System Tray Launcher & Background Daemon Runner (`tray.py` & `cli.py`)."""
from __future__ import annotations

import argparse
import os
import sys
import threading
import time
import webbrowser
from pathlib import Path

import uvicorn

from .config import REPO_ROOT, load_settings


def _make_spider_icon():
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((4, 4, 60, 60), fill=(18, 22, 33, 255), outline=(255, 77, 45, 255), width=3)
    # Spider legs
    for y0, y1 in ((28, 16), (34, 34), (40, 50)):
        d.line((23, y0, 9, y1), fill=(255, 77, 45, 255), width=3)
        d.line((41, y0, 55, y1), fill=(255, 77, 45, 255), width=3)
    # Spider body & head
    d.ellipse((22, 26, 42, 46), fill=(255, 77, 45, 255))
    d.ellipse((26, 16, 38, 28), fill=(255, 110, 72, 255))
    return img


def _is_windows_autostart_enabled() -> bool:
    if os.name != "nt":
        return False
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_READ) as k:
            winreg.QueryValueEx(k, "AISpiderMommy")
            return True
    except OSError:
        return False


def _set_windows_autostart(enable: bool) -> None:
    if os.name != "nt":
        return
    import winreg

    vbs = REPO_ROOT / "Start_Spider_Mommy_Tray.vbs"
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE) as k:
        if enable and vbs.is_file():
            winreg.SetValueEx(k, "AISpiderMommy", 0, winreg.REG_SZ, f'wscript.exe "{vbs}"')
        else:
            try:
                winreg.DeleteValue(k, "AISpiderMommy")
            except OSError:
                pass


def run_tray() -> None:
    import pystray

    cfg = load_settings()
    port = int(cfg.get("port", 8790))
    hub_url = f"http://127.0.0.1:{port}"

    uv_cfg = uvicorn.Config("spider_mommy.server:app", host=cfg.get("host", "0.0.0.0"), port=port, log_level="info")
    server = uvicorn.Server(uv_cfg)
    srv_thread = threading.Thread(target=server.run, daemon=True)
    srv_thread.start()

    def open_hub(_icon, _item):
        webbrowser.open(hub_url)

    def restart_services(_icon, _item):
        import urllib.request
        import json

        try:
            with urllib.request.urlopen(f"{hub_url}/api/v1/services", timeout=4) as r:
                svcs = json.loads(r.read().decode("utf-8")).get("services", [])
            for s in svcs:
                if s.get("desired_running"):
                    req = urllib.request.Request(f"{hub_url}/api/v1/services/{s['id']}/restart", method="POST")
                    urllib.request.urlopen(req, timeout=8).close()
        except Exception:
            pass

    def toggle_autostart(_icon, _item):
        _set_windows_autostart(not _is_windows_autostart_enabled())

    def quit_app(icon, _item):
        server.should_exit = True
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("Open Spider Mommy Hub", open_hub, default=True),
        pystray.MenuItem("Restart All Spiderlings", restart_services),
        pystray.MenuItem(
            "Start Automatically with Windows",
            toggle_autostart,
            checked=lambda _item: _is_windows_autostart_enabled(),
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit AI_spider_mommy", quit_app),
    )

    icon = pystray.Icon("ai_spider_mommy", _make_spider_icon(), f"AI_spider_mommy (:{port})", menu)
    time.sleep(0.5)
    icon.run()


def run_headless() -> None:
    cfg = load_settings()
    uvicorn.run("spider_mommy.server:app", host=cfg.get("host", "0.0.0.0"), port=int(cfg.get("port", 8790)))
