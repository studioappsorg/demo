"""The run Demo hands to StudioHub (README "Demo accounts" in studioappsorg/studio_hub): the hub's
own parts (business settings, the people who sign in) and one document per app, from the world.

Every date is absolute by now: the world was built relative to `now`, so each load is current.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from . import scenario, world
from .config import Settings
from .exporters import EXPORTERS

FORMAT = 1


def settings_sections(w: world.World) -> dict[str, dict[str, Any]]:
    """Business settings for the hub. Never `sending`: the hub points it at Demo's own sink."""
    b = w.business
    address = b["address"]
    tax = b.get("tax", {})
    return {
        "profile": {
            "business_name": b["legal_name"],
            "trading_name": b["name"],
            "email": b["email"],
            "phone": b["phone"],
            "website": b["website"],
            "address": {k: address.get(k, "") for k in ("line1", "line2", "city", "region", "postcode", "country")},
        },
        "regional": {
            "country": address["country"],
            "time_zone": b["time_zone"],
            "currency": b["currency"],
            "date_format": "dmy",
            "week_starts": "monday",
            "financial_year_start": "07-01",
        },
        "tax": {
            "tax_name": tax.get("name", ""),
            "registration_label": "ABN",
            "registration_number": b.get("abn", ""),
            "registered": bool(tax.get("registered")),
            "default_rate": str(tax.get("rate", 0)),
        },
        "branding": {
            "accent": b.get("accent", ""),
            "email_footer": (
                f"{b['name']} · {address['line1']}, {address['city']} {address['region']} {address['postcode']}"
            ),
        },
    }


def people(w: world.World, password: str) -> list[dict[str, Any]]:
    """Who signs in to StudioHub: staff with a login, each with every app's everyday role,
    the studio manager a Manager in Bookings (everyone's bookings and classes, from Bookings 0.22.0;
    older versions treat her as a team member), and the bookkeeper read-only in Ledger."""
    out = []
    for person in w.staff():
        if not person.login:
            continue
        roles: dict[str, str] = {"*": "default"}
        if person.login == "accountant":
            roles["ledger"] = "accountant"
        else:
            roles["bookings"] = "manager"
        out.append({"key": person.key, "name": person.name, "email": person.email, "password": password, "apps": roles})
    return out


def notice(reset_at: str) -> str:
    return f"Demo · resets daily at {reset_at}"


def build(settings: Settings, now: datetime, kind: str = "load", reset_at: str | None = None) -> dict[str, Any]:
    """The whole run, ready to send. `kind` is "load" or "reset"."""
    w = world.build(scenario.load(settings.scenario), now)
    apps: dict[str, dict[str, Any]] = {}
    for slug, export in EXPORTERS.items():
        doc = export(w, settings)
        apps[slug] = {"format": FORMAT, **doc}
    return {
        "kind": kind,
        # The hub points the account's email at Demo's own sink (sink.py), on every run.
        "own_sink": {"port": settings.sink_port, "from_name": w.business["name"], "from_email": w.business["email"]},
        "notice": notice(reset_at or settings.reset_at),
        "people": people(w, settings.password),
        "settings": settings_sections(w),
        "apps": apps,
    }


def logins(settings: Settings) -> list[dict[str, str]]:
    """The demo logins to publish, for the Demo screen."""
    data = scenario.load(settings.scenario)
    out = []
    for s in data["people"]["staff"]:
        if s.get("login"):
            role = "Bookkeeper (Ledger read only)" if s.get("role") == "accountant" else "Studio manager"
            out.append({"email": s["email"], "who": f"{s['first']} {s['last']}", "role": role, "where": "StudioHub"})
    for n in data["people"]["named"]:
        if n.get("login") == "member":
            out.append(
                {
                    "email": n["email"],
                    "who": f"{n['first']} {n['last']}",
                    "role": "Member",
                    "where": "Members: /members/my/signin",
                }
            )
    return out
