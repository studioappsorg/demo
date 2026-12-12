"""Sample businesses. Each is a folder of YAML files; `load` reads one."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).parent


def names() -> list[str]:
    return sorted(p.name for p in HERE.iterdir() if p.is_dir() and (p / "business.yaml").exists())


def load(name: str) -> dict[str, Any]:
    """Every YAML file in the scenario's folder, by file name: {"business": {...}, "people": {...}}."""
    folder = HERE / name
    if not (folder / "business.yaml").exists():
        raise LookupError(f"No sample business called {name!r}")
    out: dict[str, Any] = {}
    for path in sorted(folder.glob("*.yaml")):
        out[path.stem] = yaml.safe_load(path.read_text()) or {}
    return out


def text(name: str, relative: str) -> str:
    """A content file (Markdown) from the scenario's folder."""
    return (HERE / name / relative).read_text()
