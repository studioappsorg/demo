"""One exporter per app: the world → that app's document (docs/formats/<slug>.md).

Each takes the world and the settings and returns the document's `records` (and anything else
the format has besides `format`, which the builder adds). An app joins the demo when its loader
and its exporter both exist; until then the hub reports it as skipped.
"""

from __future__ import annotations

import random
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


def pack_slug(key: str) -> str:
    """A class pack's address in Members (its public page is /members/my/p/<slug>)."""
    return "unlimited-month" if key == "unlimited" else key.replace("_", "-") + "-pack"


def unsubscribed(w: World) -> list[str]:
    """Three lapsed members who asked for no more email. Contact marks them withdrawn; Campaign
    has them unsubscribe from the newsletter."""
    rng = random.Random(f"{w.business['seed']}-unsubscribed")
    lapsed = sorted(
        p.key for p in w.people.values() if p.key.startswith("member-") and p.newsletter and not w.active(p.key)
    )
    return sorted(rng.sample(lapsed, min(3, len(lapsed))))


def _register() -> None:
    from . import bookings, campaign, contact, forms, groups, inbox, ledger, members, pages

    EXPORTERS["contact"] = contact.export
    EXPORTERS["ledger"] = ledger.export
    EXPORTERS["members"] = members.export
    EXPORTERS["bookings"] = bookings.export
    EXPORTERS["forms"] = forms.export
    EXPORTERS["mail"] = campaign.export
    EXPORTERS["pages"] = pages.export
    EXPORTERS["groups"] = groups.export
    EXPORTERS["inbox"] = inbox.export


_register()
