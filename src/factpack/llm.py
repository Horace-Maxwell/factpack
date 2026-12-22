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

from . import providers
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


def _asked_to_wait(r: httpx.Response) -> float:
    """Seconds a rate-limited service asks us to wait, up to a minute and a bit: its limits are counted by the minute."""
    try:
        return min(70.0, max(0.0, float(r.headers.get("retry-after", ""))))
    except ValueError:
        return 0.0


class LLM:
    def __init__(self, settings: Settings):
        self.cfg = settings["llm"]
        self.base, self.key = llm_provider(self.cfg["provider"])
        self.stats = LLMStats()
        self.client = httpx.Client(timeout=self.cfg.get("timeout", 90))
        self.service = providers.about(self.cfg["provider"])
        self.omit = set(self.service.get("omit", ()))  # optional request fields this service refuses

    def _ollama(self, model: str, system: str, user: str, max_tokens: int) -> Any:
        """Ollama's own API: the OpenAI-style one can't ask for a longer context than its 4K default, which would cut a
        batch of news off without a word."""
        think = {} if "think" in self.omit else {"think": False}
        r = self.client.post(self.base.rstrip("/").removesuffix("/v1") + "/api/chat", json={
            "model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "stream": False, "format": "json", **think,
            "options": {"num_ctx": int(self.cfg.get("context", 16384)), "num_predict": max_tokens, "temperature": 0.3}})
        if r.status_code == 404:
            raise LLMFatal(f"Ollama doesn't have {model}: run `ollama pull {model}`, or pick an installed one with `factpack init`")
        r.raise_for_status()
        body = r.json()
        return body["message"]["content"], body.get("prompt_eval_count", 0), body.get("eval_count", 0)

    def _call(self, model: str, system: str, user: str, max_tokens: int) -> Any:
        if self.service.get("local"):
            t0 = time.time()
            text, read, written = self._ollama(model, system, user, max_tokens)
            self.stats.add(prompt_tokens=read, completion_tokens=written, seconds=time.time() - t0)
            return _parse_json(text)
        payload: dict[str, Any] = {
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.3,
            "max_tokens": max_tokens * self.service.get("room", 1),
            "response_format": {"type": "json_object"},
        }
        if "max_tokens" in self.omit:  # the newer OpenAI name for the same cap
            payload["max_completion_tokens"] = payload["max_tokens"]
        payload = {k: v for k, v in payload.items() if k not in self.omit}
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

    def _refused(self, why: str) -> str:
        """The optional request field a 400 complains about, if it is one that can be left out."""
        return next((f for f in ("response_format", "temperature", "max_tokens", "think") if f in why and f not in self.omit), "")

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
            i, todo = -1, attempts
            while (i := i + 1) < todo:
                pause = 0 if model == models[-1] and i + 1 == todo else min(2 ** i * 2, 20)
                self.stats.add(calls=1)
                try:
                    out = self._call(model, system, user, max_tokens)
                    self.stats.add(ok=1, fallbacks=1 if mi else 0)
                    return out
                except httpx.HTTPStatusError as e:
                    code = e.response.status_code
                    if code == 400 and (field := self._refused(e.response.text)):
                        log.info("llm %s doesn't take %r; asking without it from now on", model, field)
                        self.omit.add(field)
                        todo += 1
                        continue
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
                    time.sleep(max(pause, _asked_to_wait(e.response)) if code == 429 and pause else pause)
                except LLMFatal:
                    self.stats.add(failed=1)
                    raise
                except Exception as e:  # network, 5xx, bad JSON
                    if isinstance(e, httpx.ConnectError) and self.service.get("local"):
                        raise LLMFatal(f"Ollama isn't answering at {self.base}: start it, then try again") from e
                    last = e
                    log.warning("llm %s %s attempt %d failed: %s", role, model, i + 1, e)
                    time.sleep(pause)
        self.stats.add(failed=1)
        raise LLMError(f"{role} failed after fallbacks: {last}")
