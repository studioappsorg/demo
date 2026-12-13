"""Bookings' document (docs/formats/bookings.md): the team, rooms, classes and timetable, and the
last 12 weeks of classes with who came, plus the next 4 weeks as booked so far."""

from __future__ import annotations

import random
from datetime import datetime, time, timedelta
from typing import Any

from ..config import Settings
from ..world import DAYS, World
from . import iso

COLOURS = {
    "vinyasa": "#2f7a68", "power": "#b5523b", "hatha": "#4768da", "gentle": "#6f8f72", "yin": "#7b5ea7",
    "restorative": "#3d7ea6", "pregnancy": "#c0639a", "workplace": "#8a6d3b", "private": "#555f6d",
}  # fmt: skip
STATUS = {"attended": "confirmed", "booked": "confirmed", "no_show": "no_show", "late_cancel": "cancelled",
          "cancelled": "cancelled"}  # fmt: skip
REASON = {"late_cancel": "Cancelled late: the credit was used", "cancelled": "Cancelled in time: credit back"}


WEEKLY = {"priya", "mei"}
"""Instructors who get next week's classes by email on Sunday."""

CREDIT = {"booked": "held", "attended": "used", "no_show": "used", "late_cancel": "used", "cancelled": "returned"}


def credit_ref(place: Any) -> str:
    """What Members and Bookings both call the class a place took from a pack."""
    return f"demo-{place.key}"


def unlimited_order(w: World, person: str, at: datetime) -> Any:
    """Their unlimited membership that covers `at`, if any."""
    return next((o for o in w.orders_of(person) if not o.credits and o.paid_at <= at < o.expires_at), None)


def class_credit(w: World, place: Any, at: datetime) -> str:
    """What happened to the class a place took: held, used or returned (from a pack or an unlimited
    membership), or waived (no pack: paid at the door)."""
    if place.order or unlimited_order(w, place.person, at) is not None:
        return CREDIT[place.status]
    # A place cancelled to make room gave its class back long ago; Bookings needn't show one.
    return "" if place.status == "cancelled" else "waived"


def export(w: World, settings: Settings) -> dict[str, Any]:
    rng = random.Random(f"{w.business['seed']}-bookings")
    classes = w.classes()
    rooms = w.rooms()
    window = min(s.starts for s in w.sessions if not s.workplace).astimezone(w.tz).date()

    team = [{"key": p.key, "name": p.name, "email": p.email, "weekly_email": p.key in WEEKLY} for p in w.instructors()]
    usual: dict[str, str] = {}
    for slot in w.slots.values():
        usual.setdefault(slot.class_key, slot.instructor)
    types = [
        {"key": f"type-{key}", "name": cls["name"], "slug": key, "kind": "group", "owner": usual.get(key, "alex"),
         "duration": int(cls["minutes"]), "capacity": int(rooms[cls["room"]]["capacity"]),
         "description": f"{cls['about']} {cls['level']}.", "colour": COLOURS.get(key, "#2f7a68"), "location": "",
         "needs_credit": True, "credit_cost": 1, "waitlist": True}
        for key, cls in classes.items()
    ]  # fmt: skip
    company = w.marks.get("workplace_company", "")
    types += [
        {"key": "type-workplace", "name": f"Workplace yoga: {company}", "slug": "workplace-coastline",
         "kind": "group", "owner": "tom", "duration": 45, "capacity": 15, "colour": COLOURS["workplace"],
         "description": "On-site lunchtime sessions. Not on the public timetable.",
         "location": "Coastline Engineering, 14 Marine Tce, Fremantle WA 6160"},
        {"key": "type-private", "name": "Private session", "slug": "private", "kind": "appointment",
         "owner": "alex", "duration": 60, "capacity": 1, "colour": COLOURS["private"], "location": "",
         "description": "One-to-one with Alex: build a practice around you, or work on a pose."},
    ]  # fmt: skip
    timetable = [
        {"key": f"tt-{slot.key}", "type": f"type-{slot.class_key}", "by": slot.instructor, "room": slot.room,
         "weekday": DAYS.index(slot.day) + 1, "start": slot.at.strftime("%H:%M"), "starts_on": window.isoformat()}
        for slot in w.slots.values()
    ]  # fmt: skip

    customers: dict[str, dict[str, Any]] = {}

    def customer(key: str) -> str:
        if key not in customers:
            p = w.people[key]
            customers[key] = {
                "key": key, "name": p.name, "email": p.email, "phone": p.phone,
                "notes": f"Injury or condition: {p.injury}" if p.injury else "", "created_at": iso(p.created),
            }  # fmt: skip
        return key

    sessions, places, waitlist = [], [], []
    for s in sorted(w.sessions, key=lambda s: s.starts):
        local = s.starts.astimezone(w.tz)
        sessions.append({
            "key": s.key, "type": "type-workplace" if s.workplace else f"type-{s.class_key}",
            "timetable": f"tt-{s.slot}" if s.slot else None, "occurs_on": local.date().isoformat() if s.slot else None,
            "by": s.instructor, "room": s.room or None, "start": iso(s.starts),
            "end": iso(s.starts + timedelta(minutes=s.minutes)), "capacity": s.capacity, "note": s.note,
            "cover": bool(s.cover_for),
        })  # fmt: skip
        for place in s.places:
            credit = "" if s.workplace else class_credit(w, place, s.starts)
            places.append({
                "key": place.key, "session": s.key, "customer": customer(place.person), "status": STATUS[place.status],
                "booked_at": iso(place.booked_at), "cancelled_at": iso(place.cancelled_at),
                "reason": REASON.get(place.status, ""), "credit": credit,
                "credit_ref": credit_ref(place) if credit not in ("", "waived") else "",
            })  # fmt: skip
        for n, (person, joined) in enumerate(s.waitlist):
            waitlist.append({
                "key": f"w-{s.key}-{person}", "session": s.key, "customer": customer(person), "joined_at": iso(joined),
                "status": "offered" if n == 0 and w.marks.get("offered") == person else "waiting", "via": "member",
            })  # fmt: skip

    # Alex's private sessions: mornings when Alex isn't teaching.
    regulars = sorted(p.key for p in w.people.values() if p.kind == "member" and w.active(p.key))
    appointments = []
    for n, offset in enumerate((-40, -33, -26, -19, -12, -5, 2, 4, 9, 16)):
        day = w.today + timedelta(days=offset)
        while day.weekday() not in (0, 2, 4):  # Mondays, Wednesdays, Fridays at 10:30
            day += timedelta(days=1)
        start = w.local(day, time(10, 30))
        who = "sarah" if offset == 9 else rng.choice(regulars)
        appointments.append({
            "key": f"appt-{n + 1}", "type": "type-private", "by": "alex", "customer": customer(who),
            "start": iso(start), "end": iso(start + timedelta(minutes=60)),
            "status": "confirmed" if offset > 0 or rng.random() > 0.1 else "no_show",
            "booked_at": iso(start - timedelta(days=rng.randint(3, 14))),
        })  # fmt: skip

    # What Swan River Yoga calls its staff (Bookings 0.28: Settings > Business).
    staff = w.business.get("staff") or {"one": "Instructor", "many": "Instructors"}
    return {"business": {"staff": staff}, "records": {
        "team": team,
        "rooms": [{"key": r["key"], "name": r["name"], "capacity": r["capacity"]} for r in rooms.values()],
        "types": types, "timetable": timetable, "customers": sorted(customers.values(), key=lambda c: c["key"]),
        "sessions": sessions, "places": places, "appointments": appointments, "waitlist": waitlist,
    }}  # fmt: skip
