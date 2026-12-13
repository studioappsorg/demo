"""Members' document (docs/formats/members.md): the class packs, the downloads they open, everyone
who bought one, and every purchase."""

from __future__ import annotations

import random
from datetime import timedelta
from typing import Any

import yaml

from .. import scenario
from ..config import Settings
from ..world import World
from . import iso, pack_slug


def _sections(markdown: str) -> list[tuple[str, str]]:
    """A Markdown document's `## ` sections: (heading, body)."""
    out: list[tuple[str, str]] = []
    for chunk in markdown.split("\n## ")[1:]:
        heading, _, body = chunk.partition("\n")
        out.append((heading.strip(), body.strip()))
    return out


def _pose_markdown(pose: dict[str, Any]) -> str:
    return (
        f"### {pose['name']} ({pose['sanskrit']})\n\n{pose['how']}\n\n"
        f"- **What it's for:** {pose['benefits']}\n- **Take care:** {pose['cautions']}\n"
        f"- **Easier:** {pose['easier']}\n"
    )


def export(w: World, settings: Settings) -> dict[str, Any]:
    rng = random.Random(f"{w.business['seed']}-members")
    name = settings.scenario
    basics = scenario.text(name, "content/yoga-basics.md")
    library = yaml.safe_load(scenario.text(name, "content/poses.yaml"))
    packs = w.packs()
    downloads = {d["key"]: d for d in w.scenario["packs"]["downloads"]}

    products = []
    for pack in packs.values():
        products.append({
            "key": f"pack-{pack['key']}", "name": pack["name"], "slug": pack_slug(pack["key"]), "type": "membership",
            "template": "intro_offer" if pack.get("once") else "unlimited" if not pack["classes"] else "class_pack",
            "credits": int(pack["classes"]) or None, "credits_unlimited": not pack["classes"], "credit_kind": "class",
            "summary": pack["about"],
            "description": f"{pack['about']}\n\nBook classes with your credits in Bookings. Opens Yoga Basics and the"
            " Pose Library while it lasts.",
            "price": {"kind": "one_off", "label": pack["name"], "amount": int(pack["price"]) * 100,
                      "access_days": int(pack["days"])},
        })  # fmt: skip
    every_pack = [p["key"] for p in products]

    basics_items = [
        {"key": "basics-intro", "title": "Start here", "preview": True, "files": [{
            "key": "file-basics", "title": downloads["basics"]["name"], "filename": downloads["basics"]["file"],
            "markdown": basics}],
         "body": basics.split("\n## ")[0].split("\n", 1)[1].strip() + "\n\nThe whole guide is in the PDF below."},
    ]  # fmt: skip
    for n, (heading, body) in enumerate(_sections(basics)):
        basics_items.append({"key": f"basics-{n + 1}", "title": heading, "body": body, "preview": False, "files": []})
    full_library = "# Pose Library\n\nEvery pose we teach, by kind.\n\n" + "\n".join(
        f"## {group}\n\n" + "\n".join(_pose_markdown(p) for p in library["poses"] if p["group"] == group)
        for group in library["groups"]
    )
    library_items = [{
        "key": "poses-intro", "title": "About the library", "preview": False,
        "body": "Each pose has how to do it, what it's for, when to take care, and an easier version. "
                "Download the whole library as a PDF below.",
        "files": [{"key": "file-poses", "title": downloads["poses"]["name"], "filename": downloads["poses"]["file"],
                   "markdown": full_library}],
    }]  # fmt: skip
    for group in library["groups"]:
        library_items.append({
            "key": f"poses-{group.lower()}", "title": f"{group} poses", "preview": False, "files": [],
            "body": "\n".join(_pose_markdown(p) for p in library["poses"] if p["group"] == group),
        })  # fmt: skip
    collections = [
        {"key": "col-basics", "title": downloads["basics"]["name"], "summary": downloads["basics"]["about"],
         "unlocked_by": every_pack, "items": basics_items},
        {"key": "col-poses", "title": downloads["poses"]["name"], "summary": downloads["poses"]["about"],
         "unlocked_by": every_pack, "items": library_items},
    ]  # fmt: skip

    buyers = {o.person for o in w.orders}
    members = []
    for key in sorted(buyers):
        person = w.people[key]
        first = min(o.paid_at for o in w.orders_of(key))
        seen = None
        if w.active(key):
            seen = w.now - timedelta(hours=rng.randint(2, 24 * 9))
        members.append({
            "key": key, "name": person.name, "email": person.email, "timezone": "",
            "notes": f"Injury or condition: {person.injury}" if person.injury else "",
            "created_at": iso(first - timedelta(minutes=2)), "last_seen_at": iso(seen),
        })  # fmt: skip

    orders = []
    for order in sorted(w.orders, key=lambda o: o.paid_at):
        orders.append({
            "key": order.key, "member": order.person, "product": f"pack-{order.pack}",
            "amount": round(order.amount * 100), "paid_at": iso(order.paid_at),
            "ends_at": iso(order.expires_at), "renewal": order.renewal, "used": order.used,
        })  # fmt: skip

    # The classes each place took, as Bookings' places name them (exporters/bookings.py).
    from .bookings import class_credit, credit_ref

    class_bookings = []
    for s in w.sessions:
        if s.workplace:
            continue
        when = s.starts.astimezone(w.tz)
        detail = f"{w.classes()[s.class_key]['name']}, {when:%a} {when.day} {when:%b} {when:%I:%M %p}".replace(
            " 0", " "
        )
        for place in s.places:
            state = class_credit(w, place, s.starts)
            if state in ("", "waived"):
                continue
            class_bookings.append({
                "member": place.person, "order": place.order, "ref": credit_ref(place), "at": iso(s.starts),
                "booked_at": iso(place.booked_at), "settled_at": iso(place.cancelled_at), "state": state,
                "detail": detail.replace("AM", "am").replace("PM", "pm"),
            })  # fmt: skip

    fetched = []
    for key in sorted(buyers):
        first = min(o.paid_at for o in w.orders_of(key))
        for file_key, chance in (("file-basics", 0.6), ("file-poses", 0.35)):
            if key == "sarah" or rng.random() < chance:
                fetched.append(
                    {"member": key, "file": file_key, "at": iso(first + timedelta(hours=rng.randint(1, 72)))}
                )

    return {"records": {
        "business_types": ["classes", "digital"],
        "members": members, "products": products, "collections": collections, "orders": orders,
        "class_bookings": class_bookings,
        "downloads": fetched, "signin_code": settings.member_code,
    }}  # fmt: skip
