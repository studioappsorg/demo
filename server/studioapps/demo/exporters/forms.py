"""Forms' document (docs/formats/forms.md): the studio's four forms and six months of answers."""

from __future__ import annotations

import random
from collections import Counter
from datetime import timedelta
from typing import Any

from ..config import Settings
from ..world import Person, World
from . import iso

GOALS = ["Flexibility", "Strength", "Less stress", "Recovering from an injury", "Meeting people"]
FEEDBACK = [
    "Loved it, thank you!",
    "Great pace for a beginner.",
    "Room was a bit warm today.",
    "Best class of my week.",
    "Could we have more Yin on weekends?",
    "Really clear cues, I finally got my headstand prep.",
    "The music was a little loud.",
    "So calming after work.",
    "Tough but brilliant.",
    "",
]


def _theme(w: World) -> dict[str, Any]:
    return {"preset": "light", "accent": w.business.get("accent", "#6f8f72"), "radius": 10, "font": "system"}


def export(w: World, settings: Settings) -> dict[str, Any]:
    rng = random.Random(f"{w.business['seed']}-forms")
    since = w.now - timedelta(days=182)
    classes = w.classes()
    staff = {p.key: p for p in w.staff()}

    def contact_fields() -> list[dict[str, Any]]:
        return [
            {
                "key": "name",
                "type": "short_text",
                "label": "Your name",
                "required": True,
                "contact": "name",
                "width": "half",
            },
            {"key": "email", "type": "email", "label": "Email", "required": True, "contact": "email", "width": "half"},
        ]

    def submission(key: str, person: Person, at: Any, answers: dict[str, Any], status: str = "") -> dict[str, Any]:
        age = (w.now - at).days
        return {
            "key": key,
            "answers": {"name": person.name, "email": person.email, **answers},
            "name": person.name,
            "email": person.email,
            "status": status or ("new" if age < 4 else "read" if age < 14 else "done"),
            "starred": False,
            "created_at": iso(at),
            "notes": [],
        }

    forms: list[dict[str, Any]] = []

    # 1. New students, before their first class.
    newcomers = sorted(
        (p for p in w.people.values() if p.kind == "member" and p.created >= since), key=lambda p: p.created
    )
    student: dict[str, Any] = {
        "key": "form-new-student",
        "name": "New student form",
        "slug": "new-student",
        "definition": {
            "title": "Welcome to Swan River Yoga",
            "intro": "A few questions before your first class, so your teacher can look after you.",
            "fields": [
                *contact_fields(),
                {"key": "phone", "type": "phone", "label": "Mobile", "contact": "phone"},
                {
                    "key": "experience",
                    "type": "single_choice",
                    "label": "Have you done yoga before?",
                    "options": ["Never", "A little", "Regularly"],
                    "required": True,
                },
                {
                    "key": "goals",
                    "type": "multiple_choice",
                    "label": "What would you like from yoga?",
                    "options": GOALS,
                },
                {
                    "key": "injuries",
                    "type": "long_text",
                    "label": "Anything your teacher should know?",
                    "help": "Injuries, conditions, pregnancy. Only your teachers see this.",
                },
                {
                    "key": "newsletter",
                    "type": "consent",
                    "label": "Newsletter",
                    "text": "Send me the studio newsletter (about once a month). I can unsubscribe any time.",
                },
            ],
            "submit_label": "Send",
            "theme": _theme(w),
            "success": {
                "kind": "message",
                "message": "**Thanks!** See you on the mat. Arrive 10 minutes early for your first class.",
            },
        },
        "published_at": iso(w.now - timedelta(days=400)),
        "submissions": [
            submission(
                f"sub-new-{p.key}",
                p,
                p.created,
                {
                    "phone": p.phone,
                    "experience": rng.choice(["Never", "A little", "A little", "Regularly"]),
                    "goals": sorted(rng.sample(GOALS, rng.randint(1, 3))),
                    "injuries": p.injury,
                    "newsletter": p.newsletter,
                },
            )
            for p in newcomers
        ],
    }
    sarah = w.people["sarah"]
    student["submissions"].append(
        submission(
            "sub-new-sarah",
            sarah,
            sarah.created,
            {
                "phone": "",
                "experience": "Never",
                "goals": ["Flexibility", "Less stress"],
                "injuries": sarah.injury,
                "newsletter": True,
            },
        )
    )
    student["submissions"][-1]["notes"].append(
        {
            "author": "Priya Nair",
            "body": "Booked her into Gentle Hatha first. Told Tom about her back.",
            "at": iso(sarah.created + timedelta(hours=14)),
        }
    )
    forms.append(student)

    # 2. Workplace yoga requests, over three pages.
    corporate = sorted((p for p in w.people.values() if p.kind == "contact"), key=lambda p: p.created)
    workplace: dict[str, Any] = {
        "key": "form-workplace",
        "name": "Workplace yoga request",
        "slug": "workplace-yoga",
        "definition": {
            "title": "Yoga at your workplace",
            "intro": "Tell us about your team and we'll send a quote within two working days.",
            "fields": [
                {"key": "company", "type": "short_text", "label": "Company", "required": True, "contact": "company"},
                *contact_fields(),
                {"key": "phone", "type": "phone", "label": "Phone", "contact": "phone"},
                {"key": "p2", "type": "page_break", "label": "Your team"},
                {
                    "key": "team_size",
                    "type": "number",
                    "label": "How many people?",
                    "min": 2,
                    "max": 200,
                    "required": True,
                },
                {
                    "key": "how_often",
                    "type": "single_choice",
                    "label": "How often?",
                    "options": ["Once", "Weekly", "Fortnightly", "Monthly"],
                },
                {
                    "key": "day",
                    "type": "single_choice",
                    "label": "Best day",
                    "options": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                    "display": "dropdown",
                },
                {"key": "p3", "type": "page_break", "label": "The space"},
                {"key": "start", "type": "date", "label": "When would you like to start?"},
                {"key": "room", "type": "file", "label": "A photo of the room (optional)", "accept": ["images"]},
                {"key": "notes", "type": "long_text", "label": "Anything else?"},
            ],
            "submit_label": "Ask for a quote",
            "theme": _theme(w),
        },
        "published_at": iso(w.now - timedelta(days=380)),
        "submissions": [],
    }
    for p in corporate:
        when = p.created
        if p.key == "coastline":
            when = w.ago(40, "11:02")
        workplace["submissions"].append(
            submission(
                f"sub-work-{p.key}",
                p,
                when,
                {
                    "company": p.company,
                    "phone": p.phone,
                    "team_size": str(12 if p.key == "coastline" else rng.randint(6, 40)),
                    "how_often": "Weekly" if p.key == "coastline" else rng.choice(["Once", "Weekly", "Monthly"]),
                    "day": "Thursday" if p.key == "coastline" else rng.choice(["Monday", "Wednesday", "Friday"]),
                    "start": (when + timedelta(days=21)).astimezone(w.tz).date().isoformat(),
                    "room": [],
                    "notes": "Meeting room, carpet, fits about 15." if p.key == "coastline" else "",
                },
                status="done" if p.key == "coastline" else "",
            )
        )
    forms.append(workplace)

    # 3. Newsletter sign-ups from the website.
    readers = sorted(
        (p for p in w.people.values() if p.kind == "lead" and p.newsletter and p.created >= since),
        key=lambda p: p.created,
    )
    newsletter: dict[str, Any] = {
        "key": "form-newsletter",
        "name": "Newsletter sign-up",
        "slug": "newsletter",
        "definition": {
            "title": "The Swan River Yoga newsletter",
            "intro": "Timetable changes, workshops and the odd recipe. Monthly.",
            "fields": [
                *contact_fields(),
                {
                    "key": "consent",
                    "type": "consent",
                    "label": "Newsletter",
                    "required": True,
                    "text": "Yes, send me the newsletter. I can unsubscribe any time.",
                },
            ],
            "submit_label": "Sign me up",
            "theme": _theme(w),
        },
        "published_at": iso(w.now - timedelta(days=420)),
        "submissions": [
            submission(f"sub-news-{p.key}", p, p.created, {"consent": True}, status="done") for p in readers
        ],
    }
    newsletter["submissions"].append(
        {
            "key": "sub-news-spam",
            "answers": {"name": "SEO Expert", "email": "rank@seo-growth.example", "consent": True},
            "name": "SEO Expert",
            "email": "rank@seo-growth.example",
            "status": "spam",
            "starred": False,
            "created_at": iso(w.now - timedelta(days=6)),
            "notes": [],
        }
    )
    forms.append(newsletter)

    # 4. After-class feedback, from a sample of the classes people came to.
    names = sorted({c["name"] for c in classes.values()})
    teachers = sorted({staff[s.instructor].first for s in w.slots.values()})
    feedback: dict[str, Any] = {
        "key": "form-feedback",
        "name": "After-class feedback",
        "slug": "feedback",
        "definition": {
            "title": "How was your class?",
            "intro": "Two minutes, and it really helps.",
            "fields": [
                {
                    "key": "class",
                    "type": "single_choice",
                    "label": "Which class?",
                    "options": names,
                    "display": "dropdown",
                    "required": True,
                },
                {
                    "key": "teacher",
                    "type": "single_choice",
                    "label": "Who taught it?",
                    "options": teachers,
                    "display": "dropdown",
                },
                {"key": "rating", "type": "number", "label": "Out of 5", "min": 1, "max": 5, "required": True},
                {"key": "comments", "type": "long_text", "label": "Anything to tell us?"},
                {"key": "email", "type": "email", "label": "Email (if you'd like a reply)", "contact": "email"},
            ],
            "submit_label": "Send",
            "theme": _theme(w),
        },
        "published_at": iso(w.now - timedelta(days=200)),
        "submissions": [],
    }
    attended = [
        (s, p) for s in w.sessions if s.starts < w.now and not s.workplace for p in s.places if p.status == "attended"
    ]
    for n, (session, place) in enumerate(rng.sample(attended, min(110, len(attended)))):
        person = w.people[place.person]
        at = session.starts + timedelta(minutes=session.minutes + rng.randint(20, 300))
        rating = rng.choices([5, 4, 3, 2], (60, 30, 8, 2))[0]
        answers = {
            "class": classes[session.class_key]["name"],
            "teacher": staff[session.instructor].first,
            "rating": str(rating),
            "comments": rng.choice(FEEDBACK),
            "email": person.email if rng.random() < 0.4 else "",
        }
        age = (w.now - at).days
        feedback["submissions"].append(
            {
                "key": f"sub-fb-{n + 1}",
                "answers": answers,
                "name": "",
                "email": answers["email"],
                "status": "new" if age < 3 else "done",
                "starred": rating <= 2,
                "created_at": iso(at),
                "notes": [],
            }
        )
    feedback["submissions"].sort(key=lambda s: s["created_at"])
    forms.append(feedback)

    # Visits: a handful of views for every answer, spread over the days before it.
    for form in forms:
        days: Counter[str] = Counter()
        for sub in form["submissions"]:
            moment = w.now - timedelta(days=(w.now - _parse(sub["created_at"])).days)
            for _ in range(rng.randint(2, 7)):
                day = (moment - timedelta(days=rng.randint(0, 3))).astimezone(w.tz).date().isoformat()
                days[day] += 1
        form["views"] = [{"day": d, "views": v} for d, v in sorted(days.items())]
    return {"records": {"forms": forms}}


def _parse(moment: str) -> Any:
    from datetime import datetime

    return datetime.fromisoformat(moment.replace("Z", "+00:00"))
