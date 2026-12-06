"""Shared Host Capabilities Spine (`spider_mommy/spine.py`).

Centralizes AI reasoning (Claude CLI, Codex CLI, Ollama, optional REST API keys),
Whisper speech-to-text, Text-to-Speech + device audio codecs, local Vault, and Event Bus
so individual Spiderling services stay tiny and never manage AI credentials or heavy models.
"""
from __future__ import annotations

import asyncio
import base64
import os
import shutil
import struct
import subprocess
import time
import wave
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

import httpx
import numpy as np
from scipy import signal

from .config import HOME_DIR, load_settings, load_vault, save_vault

# ---------------------------------------------------------------------------
# IMA ADPCM 8 kHz Codec + Watch Speaker Acoustic Shaper
# ---------------------------------------------------------------------------
STEPS = [
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97,
    107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796,
    876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871,
    5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623,
    27086, 29794, 32767,
]
INDEX_ADJ = [-1, -1, -1, -1, 2, 4, 6, 8]
ADPCM_SAMPLES = 240


def _adpcm_step(pred: int, idx: int, code: int) -> tuple[int, int]:
    step = STEPS[idx]
    diff = step >> 3
    if code & 4:
        diff += step
    if code & 2:
        diff += step >> 1
    if code & 1:
        diff += step >> 2
    pred = max(-32768, min(32767, pred - diff if (code & 8) else pred + diff))
    idx = max(0, min(88, idx + INDEX_ADJ[code & 7]))
    return pred, idx


def decode_adpcm_block(block: bytes) -> list[int]:
    if len(block) < 4:
        return []
    pred, idx = struct.unpack_from("<hB", block, 0)
    idx = min(88, max(0, idx))
    out: list[int] = []
    for b in block[3:]:
        pred, idx = _adpcm_step(pred, idx, b & 0x0F)
        out.append(pred)
        pred, idx = _adpcm_step(pred, idx, (b >> 4) & 0x0F)
        out.append(pred)
    return out


def encode_adpcm_blocks(samples: np.ndarray) -> list[str]:
    pcm = np.clip(samples, -32768, 32767).astype(np.int16).tolist()
    pred, idx = 0, 0
    blocks_b64: list[str] = []
    for start in range(0, len(pcm), ADPCM_SAMPLES):
        chunk = pcm[start : start + ADPCM_SAMPLES]
        if len(chunk) < ADPCM_SAMPLES:
            chunk.extend([0] * (ADPCM_SAMPLES - len(chunk)))
        hdr = bytearray(struct.pack("<hB", pred, idx))
        for i in range(0, ADPCM_SAMPLES, 2):
            pair_byte = 0
            for shift, s in ((0, chunk[i]), (4, chunk[i + 1])):
                step = STEPS[idx]
                diff = s - pred
                code = 8 if diff < 0 else 0
                diff = abs(diff)
                if diff >= step:
                    code |= 4
                    diff -= step
                if diff >= (step >> 1):
                    code |= 2
                    diff -= step >> 1
                if diff >= (step >> 2):
                    code |= 1
                pred, idx = _adpcm_step(pred, idx, code)
                pair_byte |= code << shift
            hdr.append(pair_byte)
        blocks_b64.append(base64.b64encode(bytes(hdr)).decode("ascii"))
    return blocks_b64


def shape_for_cmf_wp2_speaker(pcm_8k: np.ndarray) -> np.ndarray:
    if len(pcm_8k) < 32:
        return pcm_8k
    x = pcm_8k.astype(np.float32) / 32768.0
    sos_hp = signal.butter(2, 165.0, btype="highpass", fs=8000.0, output="sos")
    x = signal.sosfilt(sos_hp, x)
    b_pk, a_pk = signal.iirpeak(900.0, Q=1.1, fs=8000.0)
    x = x - 0.35 * signal.lfilter(b_pk, a_pk, x)
    peak = float(np.max(np.abs(x)))
    if peak > 1e-4:
        x = x * min(2.4, 0.52 / peak)
    x = 0.58 * np.tanh(x / 0.58)
    return np.clip(x * 32767.0, -32767, 32767).astype(np.int16)


# ---------------------------------------------------------------------------
# Central Host Spine
# ---------------------------------------------------------------------------
class SpiderSpine:
    def __init__(self) -> None:
        self._whisper = None
        self._whisper_name: str | None = None
        self.sessions: dict[tuple[str, str], deque[tuple[str, str]]] = defaultdict(lambda: deque(maxlen=6))
        self.events: deque[dict[str, Any]] = deque(maxlen=150)
        self.metrics: dict[str, int] = {
            "ai_calls": 0,
            "stt_calls": 0,
            "tts_calls": 0,
        }

    # --- Vault ---
    def list_vault_keys(self) -> dict[str, list[str]]:
        v = load_vault()
        return {ns: sorted(list(kv.keys())) for ns, kv in v.items() if isinstance(kv, dict) and kv}

    def get_kv_namespace(self, namespace: str) -> dict[str, str]:
        return dict(load_vault().get(namespace, {}))

    def set_kv(self, namespace: str, key: str, value: str) -> None:
        v = load_vault()
        v.setdefault(namespace, {})[key] = value
        save_vault(v)

    def delete_kv(self, namespace: str, key: str) -> None:
        v = load_vault()
        if namespace in v and key in v[namespace]:
            del v[namespace][key]
            if not v[namespace]:
                del v[namespace]
            save_vault(v)

    # --- Event Bus ---
    def publish_event(self, source: str, kind: str, data: dict[str, Any]) -> dict[str, Any]:
        ev = {
            "ts": time.strftime("%H:%M:%S"),
            "epoch_ms": int(time.time() * 1000),
            "source": source,
            "kind": kind,
            "data": data,
        }
        self.events.append(ev)
        return ev

    # --- Speech-to-Text ---
    def _get_whisper(self, cfg: dict[str, Any]):
        name = cfg.get("whisper_model", "base.en")
        if self._whisper is None or self._whisper_name != name:
            from faster_whisper import WhisperModel

            dl_root = (
                r"Z:\DeveloperData\huggingface-cache\whisper"
                if Path(r"Z:\DeveloperData").is_dir()
                else str(HOME_DIR / "whisper-cache")
            )
            dev = cfg.get("whisper_device", "cpu")
            try:
                self._whisper = WhisperModel(name, device=dev, compute_type="int8", download_root=dl_root)
            except Exception:
                self._whisper = WhisperModel(name, device="cpu", compute_type="int8", download_root=dl_root)
            self._whisper_name = name
        return self._whisper

    async def transcribe(
        self,
        fmt: str,
        adpcm_b64: list[str] | None = None,
        pcm16_b64: str | None = None,
        sample_rate: int = 16000,
    ) -> str:
        self.metrics["stt_calls"] += 1
        cfg = load_settings()

        def _work() -> str:
            if fmt == "cmf_adpcm_8k" and adpcm_b64:
                samples: list[int] = []
                for b64 in adpcm_b64:
                    samples.extend(decode_adpcm_block(base64.b64decode(b64)))
                if len(samples) < 800:
                    return ""
                arr8 = np.array(samples, dtype=np.float32) / 32768.0
                # Remove DC offset & normalize peak to 0.85 so quiet wrist speech is crystal clear to Whisper
                arr8 = arr8 - float(np.mean(arr8))
                peak = float(np.max(np.abs(arr8)))
                if peak > 0.005:
                    arr8 = np.clip(arr8 * min(12.0, 0.85 / peak), -1.0, 1.0)
                arr16 = np.repeat(arr8, 2)
                arr16[1:-1:2] = 0.5 * (arr8[:-1] + arr8[1:])
            elif pcm16_b64:
                raw = base64.b64decode(pcm16_b64)
                arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
                if sample_rate != 16000 and len(arr) > 0:
                    arr16 = signal.resample_poly(arr, 16000, sample_rate).astype(np.float32)
                else:
                    arr16 = arr
            else:
                return ""

            model = self._get_whisper(cfg)
            try:
                segs, _ = model.transcribe(arr16, language="en", vad_filter=True, beam_size=2)
                txt = " ".join(s.text.strip() for s in segs).strip()
                if not txt:
                    segs2, _ = model.transcribe(arr16, language="en", vad_filter=False, beam_size=3)
                    txt = " ".join(s.text.strip() for s in segs2).strip()
                return txt
            except RuntimeError:
                cfg["whisper_device"] = "cpu"
                self._whisper = None
                model = self._get_whisper(cfg)
                segs, _ = model.transcribe(arr16, language="en", vad_filter=False, beam_size=2)
                return " ".join(s.text.strip() for s in segs).strip()

        return await asyncio.to_thread(_work)

    # --- Text-to-Speech ---
    async def synthesize(self, text: str, output_format: str = "cmf_wp2_adpcm_8k") -> dict[str, Any]:
        self.metrics["tts_calls"] += 1
        clean = text.replace('"', " ").replace("\r", " ").replace("\n", " ").strip()[:400]
        if not clean:
            return {"adpcm_b64": [], "wav_b64": ""}

        sr = 8000 if output_format == "cmf_wp2_adpcm_8k" else 16000
        wav_path = HOME_DIR / "tmp" / f"tts_{os.getpid()}_{int(time.time()*1000)}.wav"
        txt_path = wav_path.with_suffix(".txt")
        txt_path.write_text(clean, encoding="utf-8")

        ps_script = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "$s.Rate = 1; "
            f"$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo({sr}, "
            "[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, "
            "[System.Speech.AudioFormat.AudioChannel]::Mono); "
            f"$s.SetOutputToWaveFile('{wav_path}', $fmt); "
            f"$t = Get-Content -Raw -Encoding UTF8 '{txt_path}'; "
            "$s.Speak($t); $s.Dispose()"
        )
        try:
            await asyncio.to_thread(
                subprocess.run,
                ["powershell", "-NoProfile", "-Command", ps_script],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=15,
                check=True,
            )
            if output_format == "cmf_wp2_adpcm_8k":
                with wave.open(str(wav_path), "rb") as wf:
                    raw = wf.readframes(wf.getnframes())
                pcm = np.frombuffer(raw, dtype=np.int16)
                shaped = shape_for_cmf_wp2_speaker(pcm)
                return {"adpcm_b64": encode_adpcm_blocks(shaped), "wav_b64": ""}
            return {"adpcm_b64": [], "wav_b64": base64.b64encode(wav_path.read_bytes()).decode("ascii")}
        finally:
            wav_path.unlink(missing_ok=True)
            txt_path.unlink(missing_ok=True)

    # --- Unified AI Gateway ---
    def _find_claude_cli(self, cfg: dict[str, Any]) -> str:
        cand = cfg.get("claude_cli_path") or shutil.which("claude")
        if cand and Path(cand).is_file():
            return str(cand)
        local_bin = Path.home() / ".local" / "bin" / "claude.exe"
        if local_bin.is_file():
            return str(local_bin)
        return "claude"

    async def chat(
        self,
        caller: str,
        prompt: str,
        system_prompt: str = "",
        session_id: str = "default",
        provider_override: str | None = None,
    ) -> tuple[str, str]:
        self.metrics["ai_calls"] += 1
        cfg = load_settings()
        vault_keys = self.get_kv_namespace("api_keys")
        provider = (provider_override or cfg.get("default_provider", "claude_cli")).strip().lower()
        hist = self.sessions[(caller, session_id)]

        hist_text = "\n".join(f"User: {u}\nAssistant: {a}" for u, a in hist)
        composed = (
            (f"{system_prompt}\n\n" if system_prompt else "")
            + (f"{hist_text}\n" if hist_text else "")
            + f"User: {prompt}\nAssistant:"
        )

        reply = ""
        if provider == "claude_cli":
            cli = self._find_claude_cli(cfg)
            max_turns = str(int(cfg.get("claude_max_turns", 12)))
            cmd = [cli, "-p", composed, "--max-turns", max_turns]
            allowed = [str(t).strip() for t in (cfg.get("claude_allowed_tools") or []) if str(t).strip()]
            if allowed:
                cmd.extend(["--allowedTools", ",".join(allowed)])
            proc = await asyncio.to_thread(
                subprocess.run,
                cmd,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=90,
            )
            reply = (proc.stdout or "").strip()
            if not reply:
                raise RuntimeError(f"claude CLI returned empty output: {(proc.stderr or '')[:200]}")

        elif provider == "codex_cli":
            cli = cfg.get("codex_cli_path") or shutil.which("codex") or "codex"
            out_file = HOME_DIR / "tmp" / f"codex_{os.getpid()}.txt"
            out_file.unlink(missing_ok=True)
            await asyncio.to_thread(
                subprocess.run,
                [cli, "exec", "--skip-git-repo-check", "-o", str(out_file), composed],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=55,
            )
            if out_file.is_file():
                reply = out_file.read_text(encoding="utf-8", errors="replace").strip()
                out_file.unlink(missing_ok=True)
            if not reply:
                raise RuntimeError("codex CLI produced no output; check `codex login` or switch provider.")

        elif provider == "ollama":
            msgs = []
            if system_prompt:
                msgs.append({"role": "system", "content": system_prompt})
            for u, a in hist:
                msgs.append({"role": "user", "content": u})
                msgs.append({"role": "assistant", "content": a})
            msgs.append({"role": "user", "content": prompt})
            async with httpx.AsyncClient(timeout=45.0) as client:
                r = await client.post(
                    f"{cfg.get('ollama_url', 'http://127.0.0.1:11434').rstrip('/')}/api/chat",
                    json={"model": cfg.get("ollama_model", "llama3.2"), "messages": msgs, "stream": False},
                )
                r.raise_for_status()
                reply = r.json()["message"]["content"].strip()

        elif provider == "openai_api":
            key = vault_keys.get("openai_api_key") or os.environ.get("OPENAI_API_KEY", "")
            if not key:
                raise RuntimeError("openai_api selected, but openai_api_key is not set in Spider Mommy Vault.")
            msgs = [{"role": "system", "content": system_prompt}, {"role": "user", "content": prompt}]
            async with httpx.AsyncClient(timeout=35.0) as client:
                r = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}"},
                    json={"model": cfg.get("openai_model", "gpt-4o-mini"), "messages": msgs},
                )
                r.raise_for_status()
                reply = r.json()["choices"][0]["message"]["content"].strip()

        elif provider == "anthropic_api":
            key = vault_keys.get("anthropic_api_key") or os.environ.get("ANTHROPIC_API_KEY", "")
            if not key:
                raise RuntimeError("anthropic_api selected, but anthropic_api_key is not set in Spider Mommy Vault.")
            async with httpx.AsyncClient(timeout=35.0) as client:
                r = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
                    json={
                        "model": cfg.get("anthropic_model", "claude-3-5-haiku-latest"),
                        "max_tokens": 300,
                        "system": system_prompt,
                        "messages": [{"role": "user", "content": prompt}],
                    },
                )
                r.raise_for_status()
                reply = r.json()["content"][0]["text"].strip()

        elif provider == "gemini_api":
            key = vault_keys.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
            if not key:
                raise RuntimeError("gemini_api selected, but gemini_api_key is not set in Spider Mommy Vault.")
            model = cfg.get("gemini_model", "gemini-2.5-flash")
            async with httpx.AsyncClient(timeout=35.0) as client:
                r = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                    json={"contents": [{"parts": [{"text": composed}]}]},
                )
                r.raise_for_status()
                reply = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        else:
            raise ValueError(f"Unsupported AI provider: {provider}")

        hist.append((prompt, reply))
        return reply, provider
