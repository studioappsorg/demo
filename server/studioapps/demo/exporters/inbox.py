"""Inbox's document (docs/formats/inbox.md): the shared hello@ mailbox and the staff's own, with
two months of mail in them (content/mail.yaml).

Who the staff and members are comes from the world, so the people writing in are the people in
Contact, Members and Bookings. Addresses of the studio's own mailboxes are given as the mailbox's
key: Inbox makes them at the account's domain.
"""

from __future__ import annotations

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
