"""Contact's document (docs/formats/contact.md): everyone the studio deals with, their timeline,
the workplace deals, the follow-ups and the studio's to-do list."""

from __future__ import annotations

import random
from datetime import timedelta
from typing import Any

from ..config import Settings
from ..world import Person, World
from . import iso, money

MANAGER = "priya"
"""Who looks after people, owns deals and sends follow-ups: the studio manager, who signs in."""

COMPANY_DEALS = (
    # (title, value, stage, created days ago, closed days ago or None, lost reason)
    ("Lunchtime yoga for the practice", 1800, "proposal", 18, None, ""),
    ("Staff wellbeing week", 950, "qualified", 6, None, ""),
    ("Weekly classes, term 1", 3600, "negotiation", 25, None, ""),
    ("Team day: yoga and breakfast", 1200, "won", 70, 52, ""),
    ("Yoga for the warehouse crew", 2400, "lost", 90, 60, "Price"),
    ("Chair yoga for reception", 600, "qualified", 3, None, ""),
    ("End-of-year wind-down session", 450, "won", 40, 33, ""),
    ("Monthly mindfulness", 2100, "lost", 120, 95, "Timing"),
    ("Desk stretches workshop", 750, "proposal", 11, None, ""),
)


def _stage(w: World, p: Person) -> str:
    if p.kind == "member":
        return "client" if w.active(p.key) else "past"
    if p.kind == "lead":
        return "lead"
    if p.kind == "contact":
        return "client" if p.key == "coastline" else "prospect"
    return ""


def _tags(w: World, p: Person) -> list[str]:
    tags = set(p.tags) - {"staff"}
    if p.kind == "member" and not w.active(p.key):
        tags.add("lapsed")
    if p.kind == "staff":
        tags.add("instructor")
    if p.newsletter:
        tags.add("newsletter")
    return sorted(tags)


def export(w: World, settings: Settings) -> dict[str, Any]:
    rng = random.Random(f"{w.business['seed']}-contact")
    classes = w.classes()
    staff_names = {p.key: p.name for p in w.staff()}
    manager = staff_names[MANAGER]
    records: dict[str, list[dict[str, Any]]] = {
        "staff": [{"key": p.key, "name": p.name, "email": p.email} for p in w.staff() if p.login],
        "organisations": [],
        "people": [],
        "activities": [],
        "deals": [],
        "tasks": [],
        "sequences": [],
    }

    # Organisations: the workplaces.
    orgs: dict[str, str] = {}
    for p in sorted(w.people.values(), key=lambda p: p.key):
        if p.company and p.company not in orgs:
            key = "org-" + "".join(c for c in p.company.lower().replace(" ", "-") if c.isalnum() or c == "-")
            orgs[p.company] = key
            records["organisations"].append({
                "key": key, "name": p.company, "tags": ["workplace"],
                "website": f"https://{key.removeprefix('org-')}.example",
                "created_at": iso(p.created - timedelta(days=1)),
            })  # fmt: skip

    # People: members, enquiries, workplace contacts and the instructors.
    instructors = {s["key"] for s in w.scenario["people"]["staff"] if s.get("instructor")}
    unsubscribed = 0
    for p in sorted(w.people.values(), key=lambda p: p.key):
        if p.kind == "staff" and p.key not in instructors:
            continue
        marketing = "granted" if p.newsletter else "unknown"
        do_not_email = False
        if p.kind == "member" and not w.active(p.key) and unsubscribed < 3 and rng.random() < 0.1:
            marketing, do_not_email = "withdrawn", True
            unsubscribed += 1
        notes = p.injury and f"Injury or condition: {p.injury}"
        records["people"].append({
            "key": p.key, "first_name": p.first, "last_name": p.last, "email": p.email, "phone": p.phone,
            "job_title": p.job_title if p.kind != "member" else "",
            "organisation": orgs.get(p.company) if p.company else None, "role": p.job_title if p.company else "",
            "stage": _stage(w, p), "tags": _tags(w, p), "source": p.source or "website",
            "marketing": marketing, "do_not_email": do_not_email, "notes": notes or "",
            "owner": MANAGER if p.kind in ("member", "contact") else None, "created_at": iso(p.created),
        })  # fmt: skip
        for at, text in p.notes:
            records["activities"].append({
                "key": f"note-{p.key}-{len(records['activities'])}", "type": "note", "person": p.key,
                "subject": "Note", "body": text, "occurred_at": iso(at), "by": manager, "by_key": MANAGER,
            })  # fmt: skip
        if "enquiry" in p.tags or p.key in ("sarah", "coastline"):
            records["activities"].append({
                "key": f"form-{p.key}", "type": "external", "app": "forms", "person": p.key,
                "subject": "Sent the workplace yoga request" if p.key == "coastline" else "Sent a class enquiry",
                "occurred_at": iso(p.created), "by": "",
            })  # fmt: skip

    # Pack purchases from Members: everyone's timeline shows what they bought.
    packs = w.packs()
    for order in w.orders:
        records["activities"].append({
            "key": f"buy-{order.key}", "type": "external", "app": "members", "person": order.person,
            "subject": f"Bought the {packs[order.pack]['name']}" + (" (renewal)" if order.renewal else ""),
            "body": f"${money(order.amount)}", "occurred_at": iso(order.paid_at), "by": "",
        })  # fmt: skip

    # Classes from Bookings, for the people the journeys follow.
    followed = {"sarah", "daniel", "grace", "liam", "nadia"}
    for session in w.sessions:
        for place in session.places:
            if place.person not in followed or place.status == "cancelled":
                continue
            name = classes[session.class_key]["name"]
            what = {"attended": "Came to", "booked": "Booked", "late_cancel": "Cancelled late:", "no_show": "Missed"}
            when_at = place.booked_at if place.status == "booked" else session.starts
            records["activities"].append({
                "key": f"class-{place.key}", "type": "external", "app": "bookings", "person": place.person,
                "subject": f"{what[place.status]} {name} with {staff_names[session.instructor].split()[0]}",
                "body": session.starts.astimezone(w.tz).strftime("%a %d %b, %I:%M %p").replace(" 0", " "),
                "occurred_at": iso(when_at), "by": "",
            })  # fmt: skip

    # The workplace deal (J4) and the other workplaces.
    coastline = w.people["coastline"]
    org = orgs[coastline.company]
    records["deals"].append({
        "key": "deal-coastline", "title": "Workplace yoga, 8 weeks", "person": "coastline", "organisation": org,
        "value": money(2400), "stage": "won", "owner": MANAGER, "created_at": iso(w.ago(39, "11:30")),
        "closed_at": iso(w.ago(30, "15:10")), "notes": "Wednesdays 12:30 on site, Tom teaching. Half paid up front.",
    })  # fmt: skip
    for kind, days, subject, body, direction in (
        ("email", 38, "Your workplace yoga quote", "Hi Megan, here's the quote for 8 lunchtime sessions...", "out"),
        ("email", 36, "Re: Your workplace yoga quote", "Thanks! Could we start on a Wednesday?", "in"),
        ("call", 34, "Call with Megan", "Agreed Wednesdays 12:30, starting in three weeks. 12 people.", "out"),
        ("email", 31, "Re: Your workplace yoga quote", "Great, we'll go ahead. Please send the invoice.", "in"),
        ("meeting", 22, "First session on site", "Went well: 11 came. Room is small; bring 12 mats.", None),
    ):
        records["activities"].append({
            "key": f"coast-{days}", "type": kind, "person": "coastline", "organisation": org,
            "deal": "deal-coastline", "subject": subject, "body": body, "occurred_at": iso(w.ago(days, "11:00")),
            "direction": direction, "by": manager, "by_key": MANAGER,
        })  # fmt: skip
    contacts = [p for p in w.people.values() if p.kind == "contact" and p.key != "coastline"]
    for n, (title, value, stage, created, closed, reason) in enumerate(COMPANY_DEALS[: len(contacts)]):
        who = contacts[n]
        records["deals"].append({
            "key": f"deal-{n + 1}", "title": title, "person": who.key, "organisation": orgs[who.company],
            "value": money(value), "stage": stage, "owner": MANAGER, "created_at": iso(w.ago(created)),
            "closed_at": iso(w.ago(closed)) if closed else None, "lost_reason": reason,
            "expected_close": (w.today + timedelta(days=rng.randint(7, 40))).isoformat() if not closed else None,
        })  # fmt: skip

    # The studio's to-do list: (key, title, due in days, priority, done this many days ago, person, deal).
    for key, title, due, priority, done, person, deal in (
        ("call-grace", "Call Grace about coming back", 1, "normal", None, "grace", None),
        ("coast-invoice", "Send Coastline the second half invoice", 7, "high", None, "coastline", "deal-coastline"),
        ("props", "Order more blocks and straps", 3, "normal", None, None, None),
        ("practice", "Follow up the lunchtime yoga proposal", -2, "normal", None, contacts[0].key, "deal-1"),
        ("welcome-sarah", "Welcome call to Sarah", -73, "normal", 73, "sarah", None),
        ("mats", "Wash the hire mats", -5, "low", 5, None, None),
    ):
        records["tasks"].append({
            "key": f"task-{key}", "title": title, "due_date": (w.today + timedelta(days=due)).isoformat(),
            "priority": priority, "person": person, "deal": deal, "assignee": MANAGER,
            "created_at": iso(w.ago(max(-due, 0) + 4)),
            "completed_at": iso(w.ago(done, "16:00")) if done is not None else None,
        })  # fmt: skip

    records["sequences"] += _sequences(w, rng)
    return {"records": records}


def _sequences(w: World, rng: random.Random) -> list[dict[str, Any]]:
    miss: dict[str, Any] = {
        "key": "seq-miss-you", "name": "We miss you", "created_at": iso(w.ago(200)),
        "description": "For members whose pack ran out and who haven't renewed.",
        "steps": [
            {"type": "email", "delay_days": 0, "send_mode": "review", "subject": "We miss you at the studio",
             "body": "Hi {first_name},\n\nIt's been a little while since your last class. Your mat's still here! "
                     "Is there a class time that would suit you better?\n\nPriya"},
            {"type": "task", "delay_days": 7, "send_mode": "review", "task_title": "Give {first_name} a call"},
            {"type": "email", "delay_days": 7, "send_mode": "review", "subject": "A class on us",
             "body": "Hi {first_name},\n\nCome back for a free class this month, any time on the timetable. "
                     "Just reply and I'll book you in.\n\nPriya"},
        ],
        "enrolments": [],
    }  # fmt: skip

    def enrol(person: str, started: int, reached: int, status: str, reason: str = "") -> None:
        steps = []
        offsets = (0, 7, 14)
        for n in range(reached):
            day = started - offsets[n]
            last = n == reached - 1
            state = "sent" if n != 1 else "done"
            if last and status == "active":
                state = "due" if n != 1 else "scheduled"
            steps.append({
                "status": state, "scheduled_at": iso(w.ago(day, "09:00")),
                "completed_at": iso(w.ago(day, "09:20")) if state in ("sent", "done") else None,
                "draft_subject": miss["steps"][n].get("subject", ""),
                "draft_body": miss["steps"][n].get("body", "").replace("{first_name}", w.people[person].first),
            })  # fmt: skip
        if status == "stopped":
            steps.append({"status": "cancelled", "scheduled_at": iso(w.ago(started - offsets[reached], "09:00"))})
        miss["enrolments"].append({
            "key": f"enr-miss-{person}", "person": person, "sender": MANAGER, "status": status,
            "started_at": iso(w.ago(started, "08:55")), "stop_reason": reason,
            "finished_at": iso(w.ago(started - offsets[reached - 1] - 1)) if status != "active" else None,
            "steps": steps,
        })  # fmt: skip

    enrol("daniel", 28, 2, "stopped", "Bought a new pack")
    enrol("grace", 14, 3, "active")  # the last email waits in Review first
    lapsed = [
        p for p in w.people.values() if p.kind == "member" and p.key.startswith("member-") and not w.active(p.key)
    ]
    for p in rng.sample(lapsed, min(5, len(lapsed))):
        enrol(p.key, rng.randint(40, 120), 3, "completed")

    intro: dict[str, Any] = {
        "key": "seq-after-intro", "name": "After your intro pack", "created_at": iso(w.ago(300)),
        "description": "Two notes for new students, after their first intro class.",
        "steps": [
            {"type": "email", "delay_days": 2, "send_mode": "auto", "subject": "How was your first class?",
             "body": "Hi {first_name},\n\nThanks for coming in! How did you find it? If anything was tricky, "
                     "tell me and I'll suggest a class that suits.\n\nPriya"},
            {"type": "email", "delay_days": 10, "send_mode": "review", "subject": "Your next pack",
             "body": "Hi {first_name},\n\nYour intro pack is nearly done. Most people go on to a 10-class pack: "
                     "it works out at $21 a class.\n\nPriya"},
        ],
        "enrolments": [],
    }  # fmt: skip
    recent = sorted(
        (o for o in w.orders if o.pack == "intro" and o.paid_at > w.now - timedelta(days=30)), key=lambda o: o.paid_at
    )
    for order in recent[-8:]:
        age = (w.now - order.paid_at).days
        first = w.people[order.person].first
        steps = [{
            "status": "sent" if age >= 2 else "scheduled", "scheduled_at": iso(order.paid_at + timedelta(days=2)),
            "completed_at": iso(order.paid_at + timedelta(days=2, minutes=5)) if age >= 2 else None,
            "draft_subject": intro["steps"][0]["subject"],
            "draft_body": intro["steps"][0]["body"].replace("{first_name}", first),
        }]  # fmt: skip
        if age >= 12:
            steps.append({
                "status": "sent", "scheduled_at": iso(order.paid_at + timedelta(days=12)),
                "completed_at": iso(order.paid_at + timedelta(days=12, minutes=40)),
                "draft_subject": intro["steps"][1]["subject"],
                "draft_body": intro["steps"][1]["body"].replace("{first_name}", first),
            })  # fmt: skip
        intro["enrolments"].append({
            "key": f"enr-intro-{order.person}", "person": order.person, "sender": MANAGER,
            "status": "completed" if age >= 12 else "active", "started_at": iso(order.paid_at),
            "finished_at": iso(order.paid_at + timedelta(days=12, minutes=40)) if age >= 12 else None,
            "stop_reason": "", "steps": steps,
        })  # fmt: skip
    return [miss, intro]
