"""OpenAI-compatible JSON calls with retries, same-provider model fallback and usage stats."""
from __future__ import annotations

import json
import logging
import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any

import httpx

from .config import Settings, llm_provider

log = logging.getLogger(__name__)


@dataclass
class LLMStats:
    calls: int = 0
    ok: int = 0
    failed: int = 0
    fallbacks: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    seconds: float = 0.0
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def add(self, **kw: float) -> None:
        with self._lock:
            for k, v in kw.items():
                setattr(self, k, getattr(self, k, 0) + v)  # new counters (verify_cut…) start at 0

    def as_dict(self) -> dict[str, Any]:
        return {k: v for k, v in self.__dict__.items() if not k.startswith("_")}


class LLMError(RuntimeError):
    pass


class LLMFatal(LLMError):
    """Account-level failure (no balance / bad key): retrying is pointless until a human fixes it."""


def _parse_json(text: str) -> Any:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"(\{.*\}|\[.*\])", text, re.S)
        if not m:
            raise
        return json.loads(m.group(1))


class LLM:
    def __init__(self, settings: Settings):
        self.cfg = settings["llm"]
        self.base, self.key = llm_provider(self.cfg["provider"])
        self.stats = LLMStats()
        self.client = httpx.Client(timeout=self.cfg.get("timeout", 90))

    def _call(self, model: str, system: str, user: str, max_tokens: int) -> Any:
        payload: dict[str, Any] = {
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.3,
            "max_tokens": max_tokens,
            "response_format": {"type": "json_object"},
        }
        if self.cfg.get("provider") == "deepseek" and str(self.cfg.get("thinking", "disabled")) == "disabled":
            payload["thinking"] = {"type": "disabled"}  # DeepSeek-specific switch; other providers reject unknown fields
        t0 = time.time()
        r = self.client.post(
            self.base.rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {self.key}"},
            json=payload,
        )
        r.raise_for_status()
        body = r.json()
        usage = body.get("usage") or {}
        self.stats.add(
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            seconds=time.time() - t0,
        )
        return _parse_json(body["choices"][0]["message"]["content"])

    def balance(self) -> float | None:
        """Remaining DeepSeek account balance (CNY); None for other providers or if it cannot be read."""
        if self.cfg.get("provider") != "deepseek":
            return None
        try:
            r = self.client.get(self.base.rstrip("/") + "/user/balance", headers={"Authorization": f"Bearer {self.key}"})
            return float(r.json()["balance_infos"][0]["total_balance"])
        except Exception:
            return None

    def json(self, role: str, system: str, user: str, max_tokens: int = 4000) -> Any:
        """role = triage|card|editor|verify. Retries with backoff, then falls back to fallback_model."""
        primary = self.cfg[f"{role}_model"]
        models = [primary]
        if self.cfg.get("fallback_model") and self.cfg["fallback_model"] != primary:
            models.append(self.cfg["fallback_model"])
        attempts = int(self.cfg.get("attempts", 3))
        last: Exception | None = None
        for mi, model in enumerate(models):
            for i in range(attempts):
                pause = 0 if model == models[-1] and i + 1 == attempts else min(2 ** i * 2, 20)
                self.stats.add(calls=1)
                try:
                    out = self._call(model, system, user, max_tokens)
                    self.stats.add(ok=1, fallbacks=1 if mi else 0)
                    return out
                except httpx.HTTPStatusError as e:
                    code = e.response.status_code
                    if code in (401, 402, 403):
                        self.stats.add(failed=1)
                        reason = "insufficient balance" if code == 402 else "invalid API key or no permission"
                        raise LLMFatal(f"{self.cfg.get('provider', 'llm')} {code}: {reason}") from e
                    if 400 <= code < 500 and code not in (408, 409, 429):
                        last = e  # a malformed request will not succeed on retry: try the fallback model instead
                        log.warning("llm %s %s rejected the request (%s); not retrying", role, model, code)
                        break
                    last = e
                    log.warning("llm %s %s attempt %d failed: %s", role, model, i + 1, e)
                    time.sleep(pause)
                except Exception as e:  # network, 5xx, bad JSON
                    last = e
                    log.warning("llm %s %s attempt %d failed: %s", role, model, i + 1, e)
                    time.sleep(pause)
        self.stats.add(failed=1)
        raise LLMError(f"{role} failed after fallbacks: {last}")
