"""Each app's document: keys unique, every reference resolves, and the journeys are in it."""

from __future__ import annotations

import itertools
from typing import Any

from studioapps.demo import builder
from studioapps.demo.config import Settings

from .conftest import NOW


def run(settings: Settings) -> dict[str, Any]:
    return builder.build(settings, NOW)


def test_every_document_has_unique_keys(settings: Settings) -> None:
    for slug, doc in run(settings)["apps"].items():
        assert doc["format"] == 1
        keys = [r["key"] for name, rs in doc["records"].items() if name != "staff" for r in rs if "key" in r]
        assert len(keys) == len(set(keys)), slug


def test_contact(settings: Settings) -> None:
    doc = run(settings)["apps"]["contact"]["records"]
    keys = {r["key"] for records in doc.values() for r in records}
    people = {p["key"]: p for p in doc["people"]}
    for activity in doc["activities"]:
        for field in ("person", "organisation", "deal"):
            assert activity.get(field) in (None, *keys), activity
    for deal in doc["deals"]:
        assert deal["person"] in people and deal["organisation"] in keys
    for sequence in doc["sequences"]:
        for enrolment in sequence["enrolments"]:
            assert enrolment["person"] in people
            assert len(enrolment["steps"]) <= len(sequence["steps"]) + 1
    assert people["sarah"]["stage"] == "client" and people["grace"]["stage"] == "past"
    assert all(p["email"].endswith(".example") for p in doc["people"])
    assert {s["key"] for s in doc["staff"]} == {"priya", "jordan"}
    won = [d for d in doc["deals"] if d["stage"] == "won" and d["key"] == "deal-coastline"]
    assert won and won[0]["value"] == "2400.00"


def test_ledger(settings: Settings) -> None:
    doc = run(settings)["apps"]["ledger"]["records"]
    contacts = {c["key"] for c in doc["contacts"]}
    items = {i["key"] for i in doc["items"]}
    for kind in ("invoices", "bills", "quotes"):
        for d in doc[kind]:
            assert d["contact"] in contacts, d["key"]
            for line in d["lines"]:
                assert line.get("item") in (None, *items)
                assert line.get("item") or line.get("account"), d["key"]
            for payment in d.get("payments", []):
                assert payment["date"] >= d["date"], d["key"]
    # Pack sales: every order this year is in an invoice or a monthly summary.
    assert any(i["key"].startswith("inv-online-") for i in doc["invoices"])
    assert any(i["key"].startswith("inv-order-") for i in doc["invoices"])
    assert doc["organisation"]["country"] == "AU" and doc["lock_through"] < doc["bank"]["since"]
    repeat = doc["repeats"][0]["document"]
    assert any(b["key"] == repeat for b in doc["bills"])


def test_members(settings: Settings) -> None:
    doc = run(settings)["apps"]["members"]["records"]
    members = {m["key"] for m in doc["members"]}
    products = {p["key"] for p in doc["products"]}
    assert all(o["member"] in members and o["product"] in products for o in doc["orders"])
    assert all(c["unlocked_by"] == sorted(products) or set(c["unlocked_by"]) == products for c in doc["collections"])
    files = [f for c in doc["collections"] for i in c["items"] for f in i["files"]]
    assert [f["filename"] for f in files] == ["yoga-basics.pdf", "pose-library.pdf"]
    assert files[1]["markdown"].count("### ") == 36  # every pose
    assert doc["signin_code"] == settings.member_code
    assert "sarah" in members


def test_bookings(settings: Settings) -> None:
    doc = run(settings)["apps"]["bookings"]["records"]
    team = {t["key"] for t in doc["team"]}
    sessions = {s["key"]: s for s in doc["sessions"]}
    for s in doc["sessions"]:
        assert s["by"] in team
    # Nobody teaches two things at once, and no room holds two classes.
    for field in ("by", "room"):
        seen: dict[str, list[tuple[str, str]]] = {}
        for s in doc["sessions"]:
            if s[field]:
                seen.setdefault(s[field], []).append((s["start"], s["end"]))
        for spans in seen.values():
            spans.sort()
            assert all(b[0] >= a[1] for a, b in itertools.pairwise(spans))
    taken: dict[str, int] = {}
    for p in doc["places"]:
        assert p["session"] in sessions
        if p["status"] != "cancelled":
            taken[p["session"]] = taken.get(p["session"], 0) + 1
    assert all(n <= sessions[k]["capacity"] for k, n in taken.items())
    assert any(s["cover"] for s in doc["sessions"])
    assert len(doc["timetable"]) == 25


def test_forms(settings: Settings) -> None:
    forms = {f["slug"]: f for f in run(settings)["apps"]["forms"]["records"]["forms"]}
    assert set(forms) == {"new-student", "workplace-yoga", "newsletter", "feedback"}
    for f in forms.values():
        fields = {x["key"] for x in f["definition"]["fields"]}
        for s in f["submissions"]:
            assert set(s["answers"]) <= fields, f["key"]
            assert s["created_at"].endswith("Z")
    assert any(s["status"] == "spam" for s in forms["newsletter"]["submissions"])
    assert len(forms["workplace-yoga"]["submissions"]) == 10


def test_campaign(settings: Settings) -> None:
    doc = run(settings)["apps"]["mail"]["records"]
    lists = {li["key"] for li in doc["lists"]}
    contacts = {c["key"]: c for c in doc["contacts"]}
    assert len({c["email"] for c in contacts.values()}) == len(contacts)
    for c in contacts.values():
        assert {m["list"] for m in c["lists"]} <= lists
    campaigns = {c["key"]: c for c in doc["campaigns"]}
    sent = [c for c in campaigns.values() if c["status"] == "sent"]
    assert len(sent) == 7 and {c["status"] for c in campaigns.values()} == {"sent", "scheduled", "draft"}
    for c in sent:
        assert set(c["recipients"]) <= set(contacts)
        assert set(c["bounced"]) | set(c["complained"]) <= set(c["recipients"])
    # Nobody suppressed is sent to afterwards, and the unsubscribes name a real campaign.
    gone = {s["email"]: s["created_at"] for s in doc["suppressions"]}
    for c in sent:
        for key in c["recipients"]:
            assert contacts[key]["email"] not in gone or gone[contacts[key]["email"]] > c["sent_at"]
    left = [m for c in contacts.values() for m in c["lists"] if m["status"] == "unsubscribed"]
    assert len(left) == 4 and all(m["unsubscribe_campaign"] in campaigns for m in left)
    # The withdrawn in Contact are the unsubscribed here.
    withdrawn = {
        p["key"] for p in run(settings)["apps"]["contact"]["records"]["people"] if p["marketing"] == "withdrawn"
    }
    assert withdrawn <= {k for k, c in contacts.items() if any(m["status"] == "unsubscribed" for m in c["lists"])}
