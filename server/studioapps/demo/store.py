"""Each account's choices for Demo, in `<data>/<account>/demo/demo.json`: the nightly reset and
when it last ran. Everything else (is it a demo, how runs went) the hub keeps."""

from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from .config import SLUG, Settings

ACCOUNT = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
TIME = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


@dataclass
class Choices:
    nightly: bool = True
    reset_at: str = ""
    """HH:MM in the business's time zone; "" means the install's default (DEMO_RESET_AT)."""
    last_reset: str = ""
    """The business's date (YYYY-MM-DD) the nightly reset last ran for."""


def _path(settings: Settings, account: str) -> Path:
    if not ACCOUNT.match(account):
        raise ValueError(f"Not an account name: {account!r}")
    return settings.data_dir / account / SLUG / "demo.json"


def load(settings: Settings, account: str) -> Choices:
    path = _path(settings, account)
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return Choices()
    known = {k: v for k, v in data.items() if k in Choices.__dataclass_fields__}
    return Choices(**known)


def save(settings: Settings, account: str, choices: Choices) -> None:
    """Written to a temporary file and moved into place, so a crash never leaves half a file."""
    path = _path(settings, account)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".demo-", suffix=".json")
    with os.fdopen(handle, "w") as out:
        json.dump(asdict(choices), out, indent=2)
    os.replace(temporary, path)


def reset_time(settings: Settings, choices: Choices) -> str:
    return choices.reset_at if TIME.match(choices.reset_at) else settings.reset_at
