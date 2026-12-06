"""CLI entrypoint for `AI_spider_mommy` (`cli.py`)."""
from __future__ import annotations

import argparse
import json
import urllib.request

from .config import load_settings
from .tray import run_headless, run_tray


def main() -> None:
    ap = argparse.ArgumentParser(description="AI_spider_mommy — Service Store, Watchdog & Shared AI Spine")
    sub = ap.add_subparsers(dest="cmd")

    sub.add_parser("serve", help="Run background orchestrator daemon (headless)")
    sub.add_parser("tray", help="Run background orchestrator with Windows System Tray icon")
    sub.add_parser("status", help="Query running AI_spider_mommy hub status")

    p_ins = sub.add_parser("install", help="Install & start a Spiderling from GitHub Releases")
    p_ins.add_argument("repo", help="GitHub owner/repo (e.g. James-R-Marshall/cmf-vox-spiderling)")

    args = ap.parse_args()
    cfg = load_settings()
    base = f"http://127.0.0.1:{cfg.get('port', 8790)}"

    if args.cmd in (None, "tray"):
        run_tray()
    elif args.cmd == "serve":
        run_headless()
    elif args.cmd == "status":
        with urllib.request.urlopen(f"{base}/api/v1/health", timeout=5) as r:
            print(json.dumps(json.loads(r.read().decode("utf-8")), indent=2))
    elif args.cmd == "install":
        req = urllib.request.Request(
            f"{base}/api/v1/services/install",
            data=json.dumps({"repo": args.repo, "auto_start": True}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as r:
            print(json.dumps(json.loads(r.read().decode("utf-8")), indent=2))


if __name__ == "__main__":
    main()
