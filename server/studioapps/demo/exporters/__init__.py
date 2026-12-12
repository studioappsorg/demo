"""One exporter per app: the world → that app's document (docs/formats/<slug>.md).

Each takes the world and the settings and returns the document's `records` (and anything else
the format has besides `format`, which the builder adds). An app joins the demo when its loader
and its exporter both exist; until then the hub reports it as skipped.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from ..config import Settings
from ..world import World

Exporter = Callable[[World, Settings], dict[str, Any]]

EXPORTERS: dict[str, Exporter] = {}
"""App slug → exporter, in load order. Campaign's slug is `mail`."""


def iso(moment: datetime | None) -> str | None:
    """A moment as every format has it: UTC, to the second, with a Z."""
    if moment is None:
        return None
    return moment.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def money(amount: float) -> str:
    """Amounts are strings with two decimals, so no format loses cents to floating point."""
    return f"{amount:.2f}"


def _register() -> None:
    from . import bookings, contact, forms, ledger, members

    EXPORTERS["contact"] = contact.export
    EXPORTERS["ledger"] = ledger.export
    EXPORTERS["members"] = members.export
    EXPORTERS["bookings"] = bookings.export
    EXPORTERS["forms"] = forms.export


_register()
