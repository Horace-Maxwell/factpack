"""Settings and source registry loading. Everything is re-read per run.

Two layers:

- **defaults** — `src/factpack/defaults/` (shipped in the package): settings.yaml, the public source catalog, prompts,
  seed people list.
- **instance** — your private deployment, a directory named by `FACTPACK_INSTANCE`:

      <instance>/settings.yaml      deep-merged over defaults/settings.yaml (delivery targets, archive repo, contact)
      <instance>/sources*.yaml      extra sources of your own
      <instance>/overrides.yaml     sources you switch off
      <instance>/state/             written by `factpack evolve`: sources.auto.yaml, sources.people.yaml,
                                    people.yaml, overrides.yaml, sources.pending.yaml, CHANGELOG-evolve.md

  Without an instance, runtime data and evolve state go to the data home (see `data_home`), never into the package.

Secrets never live in either layer: LLM keys come from the environment (see `llm_provider`).
"""
from __future__ import annotations

import copy
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit
from typing import Any

import yaml

PACKAGE_DIR = Path(__file__).resolve().parent
DEFAULTS_DIR = PACKAGE_DIR / "defaults"
ROOT = Path(os.environ.get("FACTPACK_ROOT", PACKAGE_DIR.parents[1]))  # repo root in a source checkout
OPENCLAW_HOME = Path(os.environ.get("OPENCLAW_HOME", Path.home() / ".openclaw"))

# OpenAI-compatible endpoints; override with FACTPACK_<PROVIDER>_BASE_URL
DEFAULT_BASE_URLS = {
    "deepseek": "https://api.deepseek.com",
    "openrouter": "https://openrouter.ai/api/v1",
    "openai": "https://api.openai.com/v1",
}


def expand(p: str | Path) -> Path:
    return Path(os.path.expanduser(str(p)))


class ConfigError(RuntimeError):
    """A configuration problem the user must fix (printed without a traceback by the CLI)."""


def instance_dir() -> Path | None:
    v = os.environ.get("FACTPACK_INSTANCE")
    if not v:
        return None
    d = expand(v)
    if not d.is_dir():  # never silently create a typo'd instance and run on defaults
        raise ConfigError(f"FACTPACK_INSTANCE points to {d}, which does not exist")
    return d


def data_home() -> Path:
    """Base for relative data paths: the instance; else $FACTPACK_HOME if set; else the checkout root when running
    from a source checkout; else ~/.factpack."""
    inst = instance_dir()
    if inst is not None:
        return inst
    if os.environ.get("FACTPACK_HOME"):
        return expand(os.environ["FACTPACK_HOME"])
    if (ROOT / "pyproject.toml").exists() and (ROOT / "src" / "factpack").is_dir():
        return ROOT
    return expand("~/.factpack")


def state_dir() -> Path:
    """Where self-evolution writes: `<instance>/state`, or `<data home>/data/state` without an instance."""
    inst = instance_dir()
    d = inst / "state" if inst is not None else data_home() / "data" / "state"
    d.mkdir(parents=True, exist_ok=True)
    return d


def deep_merge(base: dict[str, Any], over: dict[str, Any]) -> dict[str, Any]:
    """Dicts merge recursively; any other value (lists included) in `over` replaces the base value."""
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out


@dataclass
class Source:
    id: str
    name: str
    url: str
    section: str
    tier: str = "editorial"
    kind: str = "rss"
    lang: str = "en"
    priority: int = 5
    subsection: str | None = None
    enabled: bool = True
    timeout: float | None = None
    attempts: int | None = None
    format: str | None = None
    undated_items: str | None = None
    user_agent: str | None = None   # this source only (some sites refuse the default User-Agent)
    fetcher: str | None = None      # "curl": fetch with the curl binary (hosts that refuse Python's TLS fingerprint)
    also: list[str] = field(default_factory=list)
    notes: str | None = None
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class Settings:
    raw: dict[str, Any]
    sources: list[Source]

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]

    @property
    def data_dir(self) -> Path:
        d = expand(self.raw["paths"]["data_dir"])
        if not d.is_absolute():  # relative to the instance if there is one, else the data home
            d = data_home() / d
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def sections(self) -> list[dict[str, Any]]:
        return self.raw["sections"]

    def section(self, key: str) -> dict[str, Any]:
        return next(s for s in self.sections if s["key"] == key)

    def subsections(self, key: str = "ai") -> list[dict[str, Any]]:
        return self.section(key).get("subsections", [])

    def style(self) -> dict[str, Any]:
        p = self.raw["paths"].get("style")
        return json.loads(expand(p).read_text()) if p and expand(p).exists() else {}

    def discord_target(self) -> dict[str, Any]:
        """Discord delivery target. Preferred: `delivery.discord.{channel,account,target}` in the instance settings.
        Legacy: read from an external targets file (`paths.v1_targets`), never copied."""
        d = self.raw.get("delivery", {}).get("discord", {})
        if d.get("target"):
            return {"channel": d.get("channel", "discord"), "account_id": d.get("account", "default"),
                    "target": d["target"], **({"force_document": True} if d.get("force_document") else {})}
        legacy = self.raw.get("paths", {}).get("v1_targets")
        if not legacy:
            raise ConfigError("no Discord target: set delivery.discord.target in your instance settings")
        return json.loads(expand(legacy).read_text())["targets"]["discord"]


def _load_sources(paths: list[Path]) -> list[Source]:
    """Merge all source files. An entry with `replaces: <id>` supersedes that id; otherwise first id/url wins."""
    known = set(Source.__dataclass_fields__)
    entries = [e for p in paths if p.exists() for e in (yaml.safe_load(p.read_text()) or [])]
    replaced = {e["replaces"] for e in entries if e.get("replaces")}
    out: dict[str, Source] = {}
    urls: set[str] = set()
    for e in entries:
        if e["id"] in replaced and not e.get("replaces"):
            continue
        if e["url"] in urls or e["id"] in out:
            continue
        urls.add(e["url"])
        out[e["id"]] = Source(**{k: v for k, v in e.items() if k in known})
    return list(out.values())


def source_files(cdir: Path) -> list[Path]:
    """Instance files first (first id wins, so an instance entry overrides a default with the same id), then
    evolve-managed state, then the defaults. An evolved people-feed list supersedes the seed one."""
    inst = instance_dir()
    state = state_dir()
    files: list[Path] = []
    if inst is not None:
        files += sorted(inst.glob("sources*.yaml"))
    files += sorted(f for f in state.glob("sources*.yaml") if f.name != "sources.pending.yaml")
    defaults = [cdir / "sources.yaml"] + sorted(cdir.glob("sources.*.yaml"))
    if (state / "sources.people.yaml").exists():
        defaults = [f for f in defaults if f.name != "sources.people.yaml"]
    return files + defaults


def _env_overrides(raw: dict[str, Any]) -> None:
    """A few settings can come from the environment (they win over settings files), so a deployment without a
    settings file, such as the GitHub Actions workflow, can still pick its language and timezone."""
    lang = os.environ.get("FACTPACK_LANGUAGE", "").strip().lower()
    if lang:
        if lang not in ("zh", "en"):
            raise ConfigError(f"FACTPACK_LANGUAGE={lang!r}: use zh or en")
        raw.setdefault("output", {})["language"] = lang
    tz = os.environ.get("FACTPACK_TIMEZONE", "").strip()
    if tz:
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
        try:
            ZoneInfo(tz)
        except (ZoneInfoNotFoundError, ValueError):
            raise ConfigError(f"FACTPACK_TIMEZONE={tz!r} is not a timezone name (e.g. Asia/Shanghai)") from None
        raw["timezone"] = tz
    rsshub = os.environ.get("FACTPACK_RSSHUB_URL", "").strip()
    if rsshub:
        raw.setdefault("rsshub", {})["base_url"] = rsshub
    for key, (block, name) in {"FACTPACK_SEND_AT": ("delivery", "send_at"),
                               "FACTPACK_PREPARE_AT": ("schedule", "prepare_at")}.items():
        v = os.environ.get(key, "").strip()
        if v:
            if not re.fullmatch(r"\d{1,2}:\d{2}", v):
                raise ConfigError(f"{key}={v!r}: use HH:MM, e.g. 07:30")
            raw.setdefault(block, {})[name] = v


def load_env_file() -> Path | None:
    """Read KEY=VALUE lines from `<instance>/.env` (or `$FACTPACK_HOME/.env`) into the environment, without
    overriding variables that are already set. Lets a scheduler (launchd, systemd) find the API keys without
    putting secrets in the job definition. Keep the file private: chmod 600."""
    base = instance_dir() or (expand(os.environ["FACTPACK_HOME"]) if os.environ.get("FACTPACK_HOME") else None)
    path = base / ".env" if base else None
    if not path or not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip().removeprefix("export ").strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "'\"":
            val = val[1:-1]
        if key and key not in os.environ:
            os.environ[key] = val
    return path


def load(config_dir: Path | None = None) -> Settings:
    load_env_file()
    cdir = config_dir or Path(os.environ.get("FACTPACK_CONFIG_DIR", DEFAULTS_DIR))
    raw = yaml.safe_load((cdir / "settings.yaml").read_text())
    inst = instance_dir()
    if inst is not None and (inst / "settings.yaml").exists():
        raw = deep_merge(raw, yaml.safe_load((inst / "settings.yaml").read_text()) or {})
    _env_overrides(raw)
    sources = _load_sources(source_files(cdir))
    disabled: dict[str, Any] = {}
    ovs = [cdir / "overrides.yaml", state_dir() / "overrides.yaml"] + ([inst / "overrides.yaml"] if inst else [])
    for ov in dict.fromkeys(ovs):  # defaults, auto-disabled by evolve, and your own
        if ov.exists():
            disabled.update((yaml.safe_load(ov.read_text()) or {}).get("disabled", {}) or {})
    rsshub = str((raw.get("rsshub") or {}).get("base_url") or "").rstrip("/")
    for src in sources:
        if src.id in disabled:
            src.enabled = False
        if "{rsshub}" in src.url:  # needs a self-hosted RSSHub; stays off until rsshub.base_url is set
            if rsshub:
                src.url = src.url.replace("{rsshub}", rsshub)
            else:
                src.enabled = False
    return Settings(raw=raw, sources=sources)


def llm_provider(name: str) -> tuple[str, str]:
    """(base_url, api_key) for an OpenAI-compatible provider.

    1. Environment: FACTPACK_<NAME>_API_KEY (or <NAME>_API_KEY) and optional FACTPACK_<NAME>_BASE_URL.
    2. Opt-in fallback (FACTPACK_USE_OPENCLAW=1): an OpenClaw config file ($OPENCLAW_HOME/openclaw.json).
    Keys are never stored in this repository or in instance settings; non-local endpoints must use https."""
    up = name.upper()
    key = os.environ.get(f"FACTPACK_{up}_API_KEY") or os.environ.get(f"{up}_API_KEY")
    base = os.environ.get(f"FACTPACK_{up}_BASE_URL") or DEFAULT_BASE_URLS.get(name)
    if not key and os.environ.get("FACTPACK_USE_OPENCLAW") == "1":
        cfg_path = OPENCLAW_HOME / "openclaw.json"
        if cfg_path.exists():
            entry = json.loads(cfg_path.read_text())["models"]["providers"][name]
            base, key = entry["baseUrl"], entry["apiKey"]
    if not key:
        raise ConfigError(f"no API key for LLM provider {name!r}: set FACTPACK_{up}_API_KEY "
                          f"(see docs/configuration.md#secrets)")
    if not base:
        raise ConfigError(f"no endpoint for LLM provider {name!r}: set FACTPACK_{up}_BASE_URL")
    u = urlsplit(base.strip())
    scheme, host = u.scheme.lower(), (u.hostname or "").lower()
    if not host or not (scheme == "https" or (scheme == "http" and host in ("localhost", "127.0.0.1", "::1"))):
        raise ConfigError(f"refusing to send the {name} API key to {base!r}: use https:// (plain http only for localhost)")
    return base.strip(), key
