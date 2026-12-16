"""Groups' document (docs/formats/groups.md): the public Studio News group and the members-only
Members' Circle (content/groups.yaml), with posts, comments, likes and events.

The Circle is opened by every class pack in Members, and everyone with an active pack is in it,
added by Members. Hosts are the instructors who post; the owner hosts every group anyway.
"""

from __future__ import annotations

import random
from datetime import timedelta
from typing import Any

import yaml

from .. import scenario
from ..config import Settings
from ..world import Person, World
from . import iso


def export(w: World, settings: Settings) -> dict[str, Any]:
    content = yaml.safe_load(scenario.text(settings.scenario, "content/groups.yaml"))
    rng = random.Random(f"{w.business['seed']}-groups")
    staff = {p.key: p for p in w.staff()}
    active = sorted(
        (p for p in w.people.values() if p.kind == "member" and p.key != "sarah" and w.active(p.key)),
        key=lambda p: p.key,
    )
    lapsed_all = sorted(
        (p for p in w.people.values() if p.key.startswith("member-") and not w.active(p.key) and w.orders_of(p.key)),
        key=lambda p: p.key,
    )
    if not active or not lapsed_all:
        raise ValueError("Groups needs active and lapsed members")
    lapsed = lapsed_all[0]
    sarah = w.people["sarah"]

    def who(ref: str) -> Person:
        if ref == "sarah":
            return sarah
        if ref == "lapsed":
            return lapsed
        if ref.startswith("member:"):
            return active[int(ref.split(":", 1)[1]) % len(active)]
        if ref in staff:
            return staff[ref]
        raise ValueError(f"Who is {ref!r}?")

    def at(pair: list[Any]) -> str:
        days, clock = pair
        return iso(w.ago(int(days), str(clock))) or ""

    people: dict[str, Person] = {}
    posting_staff: dict[str, Person] = {}

    def use(ref: str) -> str:
        person = who(ref)
        (posting_staff if person.key in staff else people)[person.key] = person
        return person.key

    packs = [{"key": f"pack-{p['key']}", "name": p["name"]} for p in w.packs().values()]
    groups = []
    for g in content["groups"]:
        groups.append({
            "key": g["key"], "name": g["name"], "slug": g["slug"], "access": g["access"],
            "visibility": g.get("visibility", "visible"), "who_can_post": g.get("who_can_post", "members"),
            "description": g["description"], "about": g["about"].strip(), "rules": g["rules"],
            "products": packs if g["access"] == "paid" else [],
            "created_at": iso(w.ago(int(g["created"]), "09:00")),
        })  # fmt: skip

    posts = []
    for p in content["posts"]:
        posts.append({"key": p["key"], "group": p["group"], "author": use(p["author"]), "body": p["body"],
                      "at": at(p["at"]), "pinned": bool(p.get("pinned"))})  # fmt: skip
    comments = [
        {"key": c["key"], "post": c["post"], "author": use(c["author"]), "body": c["body"], "at": at(c["at"]),
         **({"parent": c["parent"]} if c.get("parent") else {})}
        for c in content["comments"]
    ]  # fmt: skip
    events = []
    for e in content["events"]:
        starts = w.ago(int(e["at"][0]), str(e["at"][1]))
        events.append({
            "key": e["key"], "group": e["group"], "title": e["title"], "description": e["description"],
            "starts_at": iso(starts), "ends_at": iso(starts + timedelta(minutes=int(e["minutes"]))),
            "location": e["location"], "going": [use(r) for r in e["going"]],
            "created_at": iso(w.ago(20, "09:00")),
        })  # fmt: skip

    # Who's in: Studio News has some of everyone; the Circle has every active member (Members
    # added them), Sarah from J1 day -30, and the lapsed member until their pack ran out.
    members_of: dict[str, dict[str, dict[str, Any]]] = {"news": {}, "circle": {}}

    def add(group: str, person: Person, when: str, role: str = "member", source: str = "join") -> None:
        members_of[group].setdefault(person.key, {"group": group, "person": person.key, "role": role,
                                                  "joined_at": when, "source": source})  # fmt: skip

    for person in posting_staff.values():
        for group in ("news", "circle"):
            add(group, person, iso(w.ago(190, "09:00")) or "", "host", "manual")
    add("circle", sarah, iso(w.ago(30, "19:30")) or "", source="members")
    for person in active:
        order = w.current_order(person.key)
        when = order.paid_at if order else w.ago(30)
        add("circle", person, iso(when + timedelta(minutes=5)) or "", source="members")
    add("circle", lapsed, iso(w.ago(160, "10:00")) or "", source="members")
    people[lapsed.key] = lapsed
    for person in rng.sample(active, min(40, len(active))):
        add("news", person, iso(person.created + timedelta(days=2)) or "")
    add("news", sarah, iso(w.ago(74, "09:00")) or "")
    for person in active:
        people[person.key] = person
    people[sarah.key] = sarah

    # Likes: a few on each post and comment, from people in its group.
    group_of = {p["key"]: p["group"] for p in posts}
    likes = []
    for item in [*posts, *comments]:
        group = group_of[item["key"]] if item["key"] in group_of else group_of[item["post"]]
        crowd = [k for k in members_of[group] if k != item["author"] and k != lapsed.key]
        for key in rng.sample(crowd, min(len(crowd), rng.randint(1, 6))):
            likes.append({"target": item["key"], "person": key, "at": item["at"]})

    return {
        "records": {
            "staff": [{"key": p.key, "name": p.name, "email": p.email} for p in posting_staff.values()],
            "people": [
                {"key": p.key, "name": p.name, "email": p.email, "created_at": iso(p.created)}
                for p in sorted(people.values(), key=lambda p: p.key)
            ],
            "groups": groups,
            "memberships": [m for g in members_of.values() for m in g.values()],
            "posts": posts,
            "comments": comments,
            "likes": likes,
            "events": events,
            "deleted": [lapsed.key],
        }
    }
