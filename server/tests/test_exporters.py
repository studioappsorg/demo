"""Each app's document: keys unique, every reference resolves, and the journeys are in it."""

from __future__ import annotations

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
