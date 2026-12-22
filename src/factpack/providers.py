"""The model services FactPack knows: where they are, which models to use, and how each likes to be asked."""
from __future__ import annotations

import os
from typing import Any

import httpx

ROLES = ("triage", "card", "editor", "verify", "fallback")


def use(model: str, editor: str | None = None) -> dict[str, str]:
    """Settings that put one model in every role, or another in the editor's chair."""
    return {f"{r}_model": (editor or model) if r == "editor" else model for r in ROLES}


# llm: settings used unless the reader's own say otherwise. Free tiers get few calls at a time and more patience.
# omit: request fields the service refuses. room: its models think before they answer, and that counts as output.
# key_page: where a key comes from. free: costs nothing to use. note: what a reader should know before choosing it.
KNOWN: dict[str, dict[str, Any]] = {
    "gemini": {
        "label": "Google Gemini", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai", "free": True, "room": 4,
        "key_page": "https://aistudio.google.com/apikey",
        "llm": {**use("gemini-3.5-flash-lite", "gemini-3.8-flash"), "workers": 2, "attempts": 6, "timeout": 180, "triage_batch": 50},
        "note": "Free tier, no card. Google may use what you send to improve its products; it isn't offered everywhere "
                "(not in mainland China or Hong Kong).",
        "note_zh": "有免费额度，不用绑卡。发送的内容可能被 Google 用来改进产品；部分地区不可用（包括中国大陆和香港）。"},
    "ollama": {
        "label": "Ollama", "base_url": "http://localhost:11434", "free": True, "local": True,
        "llm": {**use("gemma4:12b"), "workers": 1, "timeout": 1200, "triage_batch": 20, "card_batch": 2, "context": 16384},
        "note": "Runs on this computer: no key, nothing leaves it. Needs about 8 GB for a model, and an edition takes longer.",
        "note_zh": "在这台电脑上运行：不需要密钥，内容不外传。模型约占 8 GB，写一份早报要久一些。"},
    "openrouter": {
        "label": "OpenRouter", "base_url": "https://openrouter.ai/api/v1", "free": True, "room": 4,
        "key_page": "https://openrouter.ai/settings/keys",
        "llm": {**use("openrouter/free"), "workers": 2, "attempts": 6, "timeout": 240, "triage_batch": 50},
        "note": "Its free models change and vary in quality: 50 calls a day, about 2 editions.",
        "note_zh": "免费模型会变动，质量不一；每天 50 次调用，大约够写 2 份。"},
    "deepseek": {
        "label": "DeepSeek", "base_url": "https://api.deepseek.com", "key_page": "https://platform.deepseek.com/api_keys", "llm": {},
        "note": "Paid, a few cents for each edition. What FactPack's own daily edition runs on.",
        "note_zh": "付费，每份几美分。FactPack 自己每天的早报用的就是它。"},
    "openai": {
        "label": "OpenAI", "base_url": "https://api.openai.com/v1", "key_page": "https://platform.openai.com/api-keys", "room": 4,
        "llm": use("gpt-6-luna"), "note": "Paid, a few cents for each edition.", "note_zh": "付费，每份几美分。"},
    "anthropic": {
        "label": "Anthropic", "base_url": "https://api.anthropic.com/v1", "key_page": "https://platform.claude.com/settings/keys", "room": 4,
        "omit": ("response_format", "temperature"),
        "llm": use("claude-haiku-5-5"), "note": "Paid, a few cents for each edition.", "note_zh": "付费，每份几美分。"},
}


def about(name: str) -> dict[str, Any]:
    return KNOWN.get(name, {})


def key_names(name: str) -> tuple[str, str]:
    return f"FACTPACK_{name.upper()}_API_KEY", f"{name.upper()}_API_KEY"


def has_key(name: str) -> bool:
    return bool(about(name).get("local")) or any(os.environ.get(k) for k in key_names(name))


def installed(base_url: str | None = None) -> list[dict[str, Any]] | None:
    """The models Ollama has on this computer, or None when it isn't running."""
    base = (base_url or os.environ.get("FACTPACK_OLLAMA_BASE_URL") or KNOWN["ollama"]["base_url"]).rstrip("/").removesuffix("/v1")
    try:
        r = httpx.get(f"{base}/api/tags", timeout=3)
        r.raise_for_status()
        return [{"name": str(m["name"]), "size": int(m.get("size") or 0)} for m in r.json()["models"]]
    except Exception:  # noqa: BLE001 - not running, or something else on that port
        return None


def best_local(models: list[dict[str, Any]]) -> str | None:
    """Of the installed models, the one to write with: the largest that writes text and leaves room on a small machine."""
    fits = [m for m in models if 2e9 < m["size"] < 22e9 and not any(x in m["name"] for x in ("embed", "coder", "-vl", "ocr", "guard"))]
    return max(fits, key=lambda m: m["size"])["name"] if fits else None
