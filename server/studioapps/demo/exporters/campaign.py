"""Campaign's document (docs/formats/mail.md): two lists, six months of newsletters, one members'
announcement, a scheduled workshop email and next month's draft.

Campaign's slug is `mail`. Who gets each sent campaign follows from the lists: everyone subscribed
when it went, less anyone suppressed by then. Two addresses bounce and one person complains, so the
bounce and complaint figures aren't empty; three lapsed members unsubscribe (the same three Contact
marks as withdrawn).
"""

from __future__ import annotations

import random
from datetime import date, datetime, time, timedelta
from typing import Any

import yaml

from .. import scenario
from ..config import Settings
from ..world import Person, World
from . import iso, unsubscribed

SEASONS = {
    "summer": (
        "Summer at the studio",
        "The early classes are the coolest part of the day, so the 6am Vinyasa and Power fill up fast: "
        "book a day or two ahead. Bring water, and a towel for Power.\n\n"
        "The small studio's air conditioning has been serviced, and Restorative is as calm as ever.",
    ),
    "autumn": (
        "Autumn: a good time to slow down",
        "As the evenings draw in, our Yin and Restorative classes are a lovely way to finish the day. "
        "If you've only ever come to flow classes, try one this month.\n\n"
        "Gentle Hatha is still the best place to start if you have a friend who's curious.",
    ),
    "winter": (
        "Winter warmth",
        "The heaters are on and the blankets are out. Arrive five minutes early so you can settle in "
        "before class starts.\n\n"
        "Cold mornings make the 6am classes quieter, so there are usually places if you book the night before.",
    ),
    "spring": (
        "Spring into it",
        "Longer days, more energy: Power and Vinyasa are filling up again, and Saturday's 7:30 class "
        "with Tom has a waiting list most weeks.\n\n"
        "If you're coming back after a break, Gentle Hatha or Hatha will ease you in.",
    ),
}
WORKSHOPS = [
    ("Yin & breath", "Two slow hours of long holds and simple breathing, with Mei. Mats and bolsters provided."),
    ("Beginners' course", "Four Saturdays covering the basics: posture, breath and the poses every class uses."),
    ("Restorative evening", "Candles, bolsters and the quietest two hours of your month. No experience needed."),
    ("Arm balances", "Crow, side crow and the strength behind them, with Sam. Some yoga experience helps."),
]
PALETTE = {
    "light": {
        "outer": "#eef2ec", "background": "#fbfcfa", "featured": "#e6ede4", "text": "#4a5649",
        "heading": "#243024", "link": "#4f7352", "accent": "#6f8f72", "buttonText": "#ffffff",
    },
    "dark": {
        "outer": "#0f140f", "background": "#161c16", "featured": "#223024", "text": "#d3dccf",
        "heading": "#f1f5ef", "link": "#a9c7ab", "accent": "#8fb092", "buttonText": "#ffffff",
    },
}  # fmt: skip
BOUNCE = "550 5.1.1 The email account that you tried to reach does not exist"


def _season(month: int) -> str:
    """Perth's seasons."""
    return {12: "summer", 1: "summer", 2: "summer", 3: "autumn", 4: "autumn", 5: "autumn",
            6: "winter", 7: "winter", 8: "winter"}.get(month, "spring")  # fmt: skip


def _first(day: date, weekday: int) -> date:
    """The first `weekday` (Monday 0) of `day`'s month."""
    start = day.replace(day=1)
    return start + timedelta(days=(weekday - start.weekday()) % 7)


def _month_after(day: date, months: int) -> date:
    index = day.year * 12 + day.month - 1 + months
    return date(index // 12, index % 12 + 1, 1)


def _brand() -> dict[str, Any]:
    return {
        "radius": 12, "padding": 36,
        "fonts": {"heading": "Georgia, serif", "body": "Arial, Helvetica, sans-serif",
                  "small": "Arial, Helvetica, sans-serif"},
        **PALETTE,
    }  # fmt: skip


def _framed(w: World, tagline: str, middle: list[tuple[str, dict[str, str]]]) -> dict[str, Any]:
    """A campaign document: the studio's header and footer around `middle` (section type, settings)."""
    b = w.business
    a = b["address"]
    sections = [("header", {"brand": b["name"], "tagline": tagline, "featured": "off"}), *middle]
    sections.append(
        ("footer", {
            "company": b["name"], "address": f"{a['line1']}, {a['city']} {a['region']} {a['postcode']}",
            "note": "You're getting this because you signed up at the studio or on our website.",
            "featured": "on",
        })
    )  # fmt: skip
    return {
        "schema": 2,
        "brand": _brand(),
        "sections": [{"id": f"s{i + 1}", "type": t, "settings": s} for i, (t, s) in enumerate(sections)],
    }


def _newsletter(w: World, month: date, poses: list[dict[str, Any]]) -> tuple[str, str, str, dict[str, Any]]:
    """(name, subject, preheader, document) for `month`'s newsletter."""
    label = month.strftime("%B")
    heading, body = SEASONS[_season(month.month)]
    pose = poses[(month.year * 12 + month.month) % len(poses)]
    teachers = [s for s in w.scenario["people"]["staff"] if s.get("instructor")]
    teacher = teachers[(month.year * 12 + month.month) % len(teachers)]
    name, about = WORKSHOPS[(month.year * 12 + month.month) % len(WORKSHOPS)]
    workshop = _first(month, 5) + timedelta(days=14)  # the third Saturday
    site = w.business["website"]
    document = _framed(w, f"{label} newsletter", [
        ("hero", {"eyebrow": f"{label} at Swan River Yoga", "title": heading,
                  "description": "Hi {{first_name|there}}, here's what's happening at the studio this month.",
                  "featured": "on"}),
        ("text", {"heading": "This month", "body": body, "featured": "off"}),
        ("text", {"heading": f"Pose of the month: {pose['name']}",
                  "body": f"{pose['sanskrit']}. {pose['how']}\n\n{pose['benefits']} Easier: {pose['easier']}",
                  "featured": "off"}),
        ("quote", {"text": teacher["bio"], "author": f"{teacher['first']} {teacher['last']}, "
                   + " and ".join(teacher.get("styles", [])), "featured": "off"}),
        ("event", {"eyebrow": "Workshop", "title": name, "date": workshop.strftime("%A %-d %B"),
                   "time": "2pm \u2013 4pm", "place": w.business["address"]["line1"], "placeLink": site,
                   "description": f"{about} $45, or two credits from your pack.", "button": "Book a place",
                   "url": f"{site}/workshops", "featured": "off"}),
        ("button", {"text": "See the timetable", "url": f"{site}/timetable", "featured": "off"}),
    ])  # fmt: skip
    subject = f"{label} at Swan River Yoga: {heading.split(':')[0].lower()}, {pose['name'].lower()} and {name}"
    return f"{label} newsletter", subject, f"Plus {teacher['first']}'s classes and a {name} workshop.", document


def _listed(p: Person) -> bool:
    return p.kind in ("member", "lead") and bool(p.email)


def export(w: World, settings: Settings) -> dict[str, Any]:
    rng = random.Random(f"{w.business['seed']}-mail")
    library = yaml.safe_load(scenario.text(settings.scenario, "content/poses.yaml"))["poses"]
    b = w.business
    sender = {"from_name": b["name"], "from_email": b["email"], "reply_to": b["email"]}
    nine = time(9, 30)

    lists = [
        {"key": "newsletter", "name": "Studio newsletter", "double_opt_in": True,
         "description": "Our monthly email: news, the pose of the month and workshops."},
        {"key": "members", "name": "Member news", "double_opt_in": False,
         "description": "Timetable changes and studio news for members with a pack."},
    ]  # fmt: skip

    # The newsletters already sent: the first Tuesday of each of the last six months.
    sent_months: list[date] = []
    month = _month_after(w.today, 0)
    while len(sent_months) < 6:
        if w.local(_first(month, 1), nine) < w.now - timedelta(hours=1):
            sent_months.append(month)
        month = _month_after(month, -1)
    sent_months.reverse()
    sends = [w.local(_first(m, 1), nine) for m in sent_months]

    # Who's on which list, and from when.
    people = sorted((p for p in w.people.values() if _listed(p)), key=lambda p: p.key)
    contacts: dict[str, dict[str, Any]] = {}
    recent = w.now - timedelta(days=8)
    for p in people:
        memberships: list[dict[str, Any]] = []
        if p.newsletter:
            pending = p.kind == "lead" and p.created >= recent and rng.random() < 0.5
            memberships.append({
                "list": "newsletter", "status": "pending" if pending else "subscribed",
                "consented_at": iso(p.created),
                "subscribed_at": None if pending else iso(p.created + timedelta(minutes=rng.randint(2, 50))),
                "unsubscribed_at": None,
                "source": "New student form" if p.kind == "member" else "Signed up on the website",
            })  # fmt: skip
        if p.kind == "member" and p.joined:
            joined = w.local(p.joined, time(8, 0))
            memberships.append({
                "list": "members", "status": "subscribed", "consented_at": iso(joined), "subscribed_at": iso(joined),
                "unsubscribed_at": None, "source": "Added by the studio with their first pack",
            })  # fmt: skip
        if not memberships:
            continue
        tags = ["member" if p.kind == "member" else "enquiry"]
        if p.kind == "member":
            tags.append("active" if w.active(p.key) else "lapsed")
        contacts[p.key] = {
            "key": p.key, "email": p.email, "first_name": p.first, "last_name": p.last, "tags": tags,
            "created_at": iso(min(p.created, w.local(p.joined, time(8, 0)) if p.joined else p.created)),
            "lists": memberships,
        }  # fmt: skip

    def on(key: str, list_key: str) -> dict[str, Any] | None:
        return next((m for m in contacts[key]["lists"] if m["list"] == list_key), None)

    # Three lapsed members unsubscribe the day after the first newsletter since they stopped.
    for key in unsubscribed(w):
        stopped = w.people[key].stopped
        after = [s for s in sends if stopped and s.date() > stopped] or sends[-1:]
        m = on(key, "newsletter") if key in contacts else None
        if m and m["subscribed_at"] and m["subscribed_at"] < iso(after[0]):
            m["status"], m["unsubscribed_at"] = "unsubscribed", iso(after[0] + timedelta(days=1, hours=3))
            m["unsubscribe_source"] = "Unsubscribe link"
            m["unsubscribe_campaign"] = f"newsletter-{after[0]:%Y-%m}"

    def audience(list_keys: list[str], moment: datetime, suppressed: dict[str, datetime]) -> list[str]:
        stamp = iso(moment)
        chosen = []
        for key, c in contacts.items():
            if key in suppressed and suppressed[key] <= moment:
                continue
            for m in c["lists"]:
                if m["list"] not in list_keys or not m["subscribed_at"] or m["subscribed_at"] > stamp:
                    continue
                if m["unsubscribed_at"] and m["unsubscribed_at"] <= stamp:
                    continue
                chosen.append(key)
                break
        return sorted(chosen)

    # Two newsletter readers' addresses bounce (third newsletter); one complains (fifth).
    campaigns: list[dict[str, Any]] = []
    suppressions: list[dict[str, Any]] = []
    suppressed: dict[str, datetime] = {}

    def leads_then(moment: datetime) -> list[str]:
        return [k for k in audience(["newsletter"], moment, suppressed) if w.people[k].kind == "lead"]

    bouncers = rng.sample(leads_then(sends[2]), 2)
    complainer = rng.choice([k for k in leads_then(sends[4]) if k not in bouncers])

    for i, (month, sent) in enumerate(zip(sent_months, sends, strict=True)):
        name, subject, preheader, document = _newsletter(w, month, library)
        to = audience(["newsletter"], sent, suppressed)
        bounced = sorted(bouncers) if i == 2 else []
        complained = [complainer] if i == 4 else []
        for key in bounced:
            suppressed[key] = sent + timedelta(minutes=3)
            suppressions.append(
                {"email": contacts[key]["email"], "reason": "bounce", "detail": BOUNCE,
                 "created_at": iso(sent + timedelta(minutes=3))}
            )  # fmt: skip
        for key in complained:
            at = sent + timedelta(hours=5)
            suppressed[key] = at
            suppressions.append(
                {
                    "email": contacts[key]["email"],
                    "reason": "complaint",
                    "detail": "Marked as spam",
                    "created_at": iso(at),
                }
            )
            m = on(key, "newsletter")
            assert m is not None
            m.update(
                status="unsubscribed",
                unsubscribed_at=iso(at),
                unsubscribe_source="Marked as spam",
                unsubscribe_campaign=f"newsletter-{month:%Y-%m}",
            )
        campaigns.append({
            "key": f"newsletter-{month:%Y-%m}", "name": name, "subject": subject, "preheader": preheader, **sender,
            "document": document, "status": "sent", "lists": ["newsletter"], "tags": [],
            "created_at": iso(sent - timedelta(days=4, hours=2)), "scheduled_at": iso(sent), "sent_at": iso(sent),
            "recipients": to, "bounced": bounced, "complained": complained,
        })  # fmt: skip

    # A members' announcement, five weeks ago.
    told = w.ago(35, "16:00")
    rafael = next(s for s in w.scenario["people"]["staff"] if s["key"] == "rafael")
    announcement = _framed(w, "Member news", [
        ("hero", {"eyebrow": "For members", "title": "Sunday afternoon Yin is back",
                  "description": "Hi {{first_name|there}}, from this Sunday Rafael's 4pm Yin class returns to "
                                 "the main studio, with room for twenty.", "featured": "on"}),
        ("text", {"heading": "Why the move", "body": "It was booked out almost every week in the small studio. "
                  "Moving it means more of you get a place, and the waiting list should all but disappear.\n\n"
                  f"{rafael['bio']}", "featured": "off"}),
        ("button", {"text": "Book Sunday Yin", "url": f"{b['website']}/timetable", "featured": "off"}),
    ])  # fmt: skip
    campaigns.append({
        "key": "members-sunday-yin", "name": "Sunday Yin moves to the main studio",
        "subject": "Sunday Yin: more places from this week", "preheader": "Rafael's class moves to the main studio.",
        **sender, "document": announcement, "status": "sent", "lists": ["members"], "tags": ["active"],
        "created_at": iso(told - timedelta(hours=3)), "scheduled_at": None, "sent_at": iso(told),
        "recipients": [k for k in audience(["members"], told, suppressed) if "active" in contacts[k]["tags"]],
        "bounced": [], "complained": [],
    })  # fmt: skip

    # Booked to go in three days: the next workshop.
    soon = w.local(w.today + timedelta(days=3), nine)
    title, about = WORKSHOPS[(soon.year * 12 + soon.month + 1) % len(WORKSHOPS)]
    when = _first(_month_after(soon.date(), 1), 5) + timedelta(days=14)
    campaigns.append({
        "key": "workshop-next", "name": f"{title} workshop", "subject": f"New workshop: {title}, {when:%A %-d %B}",
        "preheader": "Places are limited to sixteen.", **sender, "status": "scheduled", "lists": ["newsletter"],
        "tags": [],
        "document": _framed(w, "Workshops", [
            ("hero", {"eyebrow": "New workshop", "title": title, "description": about, "featured": "on"}),
            ("event", {"eyebrow": "Book now", "title": title, "date": when.strftime("%A %-d %B"),
                       "time": "2pm \u2013 4pm", "place": b["address"]["line1"], "placeLink": b["website"],
                       "description": "$45, or two credits from your pack. Sixteen places.",
                       "button": "Book a place", "url": f"{b['website']}/workshops", "featured": "off"}),
        ]),
        "created_at": iso(w.now - timedelta(hours=26)), "scheduled_at": iso(soon), "sent_at": None,
        "recipients": [], "bounced": [], "complained": [],
    })  # fmt: skip

    # Next month's newsletter, started yesterday.
    upcoming = _month_after(w.today, 1)
    name, subject, preheader, document = _newsletter(w, upcoming, library)
    campaigns.append({
        "key": f"newsletter-{upcoming:%Y-%m}", "name": name, "subject": subject, "preheader": preheader, **sender,
        "document": document, "status": "draft", "lists": ["newsletter"], "tags": [],
        "created_at": iso(w.now - timedelta(hours=20)), "scheduled_at": None, "sent_at": None,
        "recipients": [], "bounced": [], "complained": [],
    })  # fmt: skip

    return {
        "records": {
            "lists": lists,
            "contacts": list(contacts.values()),
            "suppressions": suppressions,
            "campaigns": campaigns,
        }
    }
