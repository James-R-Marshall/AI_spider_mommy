"""Zero-dependency helper client for Spiderling services (`sdk_client.py`)."""
from __future__ import annotations

import json
import os
import urllib.request
from typing import Any


class SpiderMommyClient:
    """Drop-in client for any Spiderling service to consume AI_spider_mommy's host capabilities."""

    def __init__(self, base_url: str | None = None, service_id: str | None = None) -> None:
        self.base_url = (base_url or os.environ.get("SPIDER_MOMMY_URL", "http://127.0.0.1:8790")).rstrip("/")
        self.service_id = service_id or os.environ.get("SPIDER_SERVICE_ID", "spiderling")

    def _post(self, path: str, payload: dict[str, Any], timeout: float = 60.0) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def chat(self, prompt: str, system_prompt: str = "", session_id: str = "default", provider: str | None = None) -> str:
        res = self._post(
            "/api/v1/ai/chat",
            {
                "caller": self.service_id,
                "session_id": session_id,
                "system_prompt": system_prompt,
                "prompt": prompt,
                "provider": provider,
            },
        )
        return res["reply"]

    def emit(self, kind: str, data: dict[str, Any] | None = None) -> None:
        self._post("/api/v1/events", {"source": self.service_id, "kind": kind, "data": data or {}}, timeout=5.0)
