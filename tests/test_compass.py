"""COMPASS.md guides every agent that works here, so it must not drift from the code (see scripts/compass.py)."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def compass():
    spec = importlib.util.spec_from_file_location("compass", ROOT / "scripts/compass.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_compass_is_up_to_date(compass):
    assert compass.problems() == []


def test_every_agent_is_pointed_at_the_compass():
    assert "@COMPASS.md" in (ROOT / "CLAUDE.md").read_text() and "@AGENTS.md" in (ROOT / "CLAUDE.md").read_text()
    assert "COMPASS.md" in "\n".join((ROOT / "AGENTS.md").read_text().splitlines()[:12])


@pytest.mark.parametrize("change, expected", [
    (lambda t: t.replace("`grounding` ", "`grounding` (old) "), "out of date"),
    (lambda t: t.replace("Last reviewed for: ", "Last reviewed for: 0.0."), "last reviewed for"),
    (lambda t: t + "\nmore" * 200, "the limit is"),
    (lambda t: t + "\n[gone](docs/not-here.md)", "docs/not-here.md"),
])
def test_drift_is_reported(compass, monkeypatch, tmp_path, change, expected):
    text = (ROOT / "COMPASS.md").read_text()
    assert change(text) != text
    for name in ("src", "docs", "pyproject.toml", "AGENTS.md", "CONTRIBUTING.md", "CHANGELOG.md", "eval"):
        (tmp_path / name).symlink_to(ROOT / name)
    (tmp_path / "COMPASS.md").write_text(change(text))
    monkeypatch.setattr(compass, "ROOT", tmp_path)
    assert [p for p in compass.problems() if expected in p]


def test_a_new_module_needs_a_place_in_the_map(compass, monkeypatch):
    monkeypatch.setitem(compass.MAP, "Check", ["grounding", "verify", "polish"])
    assert any("`check` has no place" in p for p in compass.problems())
