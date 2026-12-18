"""Inbox's document (docs/formats/inbox.md): the shared hello@ mailbox and the staff's own, with
two months of mail in them (content/mail.yaml), and a few events and files: the weekly team
meeting, the timetable, pose sheets and policies in the team's files.

Who the staff and members are comes from the world, so the people writing in are the people in
Contact, Members and Bookings. Addresses of the studio's own mailboxes are given as the mailbox's
key: Inbox makes them at the account's domain.
"""

from __future__ import annotations

from datetime import timedelta
from email.utils import parseaddr
from typing import Any

import yaml

from .. import scenario
from ..config import Settings
from ..world import World
from . import iso


def export(w: World, settings: Settings) -> dict[str, Any]:
    threads = yaml.safe_load(scenario.text(settings.scenario, "content/mail.yaml"))["threads"]
    domain = w.business["email"].split("@", 1)[1]
    logins = [p for p in w.staff() if p.login]
    staff = {s["key"]: s for s in w.scenario["people"]["staff"]}
    crowd = sorted(
        (p for p in w.people.values() if p.key.startswith("member-") and w.active(p.key)), key=lambda p: p.key
    )
    boxes = {"hello"} | {p.key for p in logins}

    def who(ref: str) -> dict[str, str]:
        if ref in boxes:
            return {"mailbox": ref}
        if ref.startswith("member:"):
            p = crowd[int(ref.split(":", 1)[1]) % len(crowd)]
            return {"name": p.name, "email": p.email}
        if ref in staff:
            s = staff[ref]
            return {"name": f"{s['first']} {s['last']}", "email": s["email"]}
        if ref in w.people:
            return {"name": w.people[ref].name, "email": w.people[ref].email}
        name, address = parseaddr(ref)
        if not address:
            raise ValueError(f"Who is {ref!r}?")
        return {"name": name, "email": address}

    messages: list[dict[str, Any]] = []
    for t_index, thread in enumerate(threads):
        mailbox = thread["mailbox"]
        if mailbox not in boxes:
            raise ValueError(f"No mailbox {mailbox!r}")
        ids: list[str] = []
        them: dict[str, str] | None = None
        listed = thread["messages"]
        for m_index, m in enumerate(listed):
            ours = m["from"] == "us"
            sender = {"mailbox": mailbox} if ours else who(m["from"])
            if not ours:
                them = sender
            if them is None:
                raise ValueError(f"{thread['subject']}: the first message is ours, so who is it to?")
            days, at = m["at"]
            later = listed[m_index + 1 :]
            key = f"mail-{t_index + 1:02d}-{m_index + 1}"
            message_id = f"<{key}.demo@{domain}>"
            last_inbound = not ours and not any(n["from"] != "us" for n in later)
            messages.append({
                "key": key, "mailbox": mailbox,
                "folder": "sent" if ours else thread.get("folder", "inbox"),
                "from": sender, "to": [{"mailbox": mailbox} if not ours else them],
                "subject": thread["subject"] if m_index == 0 else f"Re: {thread['subject']}",
                "at": iso(w.ago(days, at)), "text": m["body"],
                "message_id": message_id, "in_reply_to": ids[-1] if ids else None, "references": list(ids),
                "seen": ours or not (last_inbound and thread.get("seen") is False),
                "flagged": bool(thread.get("flagged")) and m_index == 0,
                "answered": not ours and any(n["from"] == "us" for n in later),
            })  # fmt: skip
            ids.append(message_id)

    return {
        "records": {
            "events": _events(w, logins),
            "files": _files(w, settings, logins),
            "domain": domain,
            "staff": [{"key": p.key, "name": p.name, "email": p.email} for p in logins],
            "mailboxes": [
                {
                    "key": "hello",
                    "kind": "shared",
                    "local": w.business["email"].split("@", 1)[0],
                    "name": w.business["name"],
                    "members": [p.key for p in logins if p.login != "accountant"] + ["owners"],
                },
                *({"key": p.key, "kind": "person"} for p in logins),
            ],
            "messages": sorted(messages, key=lambda m: m["at"]),
        }
    }


def _local(w: World, days: int, at: str) -> str:
    """A local time `days` from today, as Inbox's events take it (with `time_zone`)."""
    return f"{(w.today + timedelta(days=days)).isoformat()}T{at}"


def _events(w: World, logins: list[Any]) -> list[dict[str, Any]]:
    tz = w.business["time_zone"]
    monday = -w.today.weekday()  # this week's Monday, in days from today
    out: list[dict[str, Any]] = [
        {
            "key": "event-team-meeting", "mailbox": "hello", "title": "Team meeting",
            "start": _local(w, monday, "13:30"), "end": _local(w, monday, "14:15"), "time_zone": tz,
            "location": "Small studio", "notes": "Timetable changes, cover for next week, anything else.",
            "repeat": {"frequency": "weekly", "interval": 1, "days": ["mo"]}, "reminders": [15],
        },
        {
            "key": "event-deep-clean", "mailbox": "hello", "title": "Studio deep clean (closed)",
            "start": _local(w, monday + 12, "13:00"), "end": _local(w, monday + 12, "16:00"), "time_zone": tz,
            "location": "Main studio",
        },
    ]  # fmt: skip
    keys = [p.key for p in logins]
    if "priya" in keys:
        out += [
            {"key": "event-physio", "mailbox": "priya", "title": "Physio",
             "start": _local(w, monday + 3, "14:00"), "end": _local(w, monday + 3, "15:00"), "time_zone": tz,
             "location": "Riverside Physio", "reminders": [60]},
            {"key": "event-training", "mailbox": "priya", "title": "Teacher training day",
             "start": _local(w, monday + 19, "00:00"), "end": _local(w, monday + 20, "00:00"), "all_day": True,
             "time_zone": tz},
        ]  # fmt: skip
    if "jordan" in keys:
        out.append(
            {"key": "event-books", "mailbox": "jordan", "title": "Swan River Yoga: month-end books",
             "start": _local(w, monday + 8, "09:00"), "end": _local(w, monday + 8, "12:00"), "time_zone": tz}
        )  # fmt: skip
    return out


DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def _files(w: World, settings: Settings, logins: list[Any]) -> list[dict[str, Any]]:
    classes = w.classes()
    staff = {s["key"]: f"{s['first']} {s['last']}" for s in w.scenario["people"]["staff"]}
    rows = sorted(w.scenario["timetable"]["timetable"], key=lambda r: (DAYS.index(r["day"]), r["at"]))
    timetable = "Day,Time,Class,Minutes,Instructor\n" + "".join(
        f"{r['day'].title()},{r['at']},{classes[r['class']]['name']},{classes[r['class']]['minutes']},{staff[r['by']]}\n"
        for r in rows
    )
    poses = yaml.safe_load(scenario.text(settings.scenario, "content/poses.yaml"))["poses"][:6]
    out: list[dict[str, Any]] = [
        {"key": "file-timetable", "mailbox": "hello", "path": "Timetable/Weekly timetable.csv",
         "type": "text/csv", "text": timetable},
        {"key": "file-cancellations", "mailbox": "hello", "path": "Policies/Cancellations.md", "type": "text/markdown",
         "text": "# Cancellations\n\nCancel at least 2 hours before a class and the class goes back in your pack.\n"
                 "Later than that, or not coming, uses it.\n\nWe're happy to make an exception when life happens: "
                 "just reply to your booking email.\n"},
        {"key": "file-first-class", "mailbox": "hello", "path": "Policies/Your first class.md", "type": "text/markdown",
         "text": f"# Your first class\n\nArrive ten minutes early, bring water, and tell your teacher about any "
                 f"injuries. Mats and props are free to use.\n\n{w.business['name']}\n"},
        {"key": "file-social", "mailbox": "hello", "path": "Marketing/Social media ideas.md", "type": "text/markdown",
         "text": "# Social media ideas\n\n- Pose of the week (from the pose sheets)\n- Meet the teacher\n"
                 "- Behind the desk on a Monday morning\n- Members' stories (ask first)\n"},
    ]  # fmt: skip
    for n, pose in enumerate(poses):
        out.append({
            "key": f"file-pose-{n + 1}", "mailbox": "hello", "path": f"Pose sheets/{pose['name']}.md",
            "type": "text/markdown",
            "text": f"# {pose['name']} ({pose['sanskrit']})\n\n**How:** {pose['how']}\n\n"
                    f"**Why:** {pose['benefits']}\n\n**Take care:** {pose['cautions']}\n\n"
                    f"**Easier:** {pose['easier']}\n",
        })  # fmt: skip
    if "priya" in [p.key for p in logins]:
        out.append({
            "key": "file-class-plan", "mailbox": "priya", "path": "Class plans/Gentle Hatha this week.md",
            "type": "text/markdown",
            "text": "# Gentle Hatha this week\n\nTheme: steady breath.\n\n1. Arrive and settle (5 min)\n"
                    "2. Cat-cow and gentle twists\n3. Mountain, Warrior II with a chair\n4. Long rest\n",
        })  # fmt: skip
    return out
