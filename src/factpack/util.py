"""Small shared helpers."""
from __future__ import annotations

import os
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

import yaml

# What the `factpack` command returns.
EXIT_OK, EXIT_USAGE, EXIT_CONFIG, EXIT_FINDINGS = 0, 1, 2, 3  # 3: `factpack check` found something unsupported
EXIT_NETWORK, EXIT_GATED, EXIT_DELIVERY, EXIT_LLM_ACCOUNT, EXIT_BUSY = 10, 11, 12, 13, 14

_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)  # the C parser is about seven times as fast


class ConfigError(RuntimeError):
    """A configuration problem the user must fix (printed without a traceback by the CLI)."""


def load_yaml(path: Path) -> Any:
    return yaml.load(path.read_text(encoding="utf-8"), _LOADER)


def stopwatch(timings: dict[str, float]) -> Callable[[str], None]:
    """A function that notes, under a name, the seconds since it was last called."""
    start = time.time()

    def lap(name: str) -> None:
        timings[name] = round(time.time() - start - sum(timings.values()), 1)
    return lap


def atomic_write(path: Path, data: str | bytes) -> None:
    """Write via a temp file in the same directory and rename, so readers never see a half-written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data.encode() if isinstance(data, str) else data)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
