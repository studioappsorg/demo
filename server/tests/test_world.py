"""The simulated yoga studio: always the same for the same moment, and believable."""

from __future__ import annotations

from collections import Counter
from datetime import timedelta

from studioapps.demo import scenario, world

from .conftest import NOW


def build() -> world.World:
    return world.build(scenario.load("yoga"), NOW)


def test_the_same_moment_gives_the_same_world() -> None:
    a, b = build(), build()
    assert [o.key for o in a.orders] == [o.key for o in b.orders]
    assert [(s.key, len(s.places)) for s in a.sessions] == [(s.key, len(s.places)) for s in b.sessions]
    assert sorted(a.people) == sorted(b.people)


def test_twenty_five_classes_a_week_and_no_class_overfull() -> None:
    w = build()
    assert len(w.slots) == 25
    weeks = Counter(s.starts.isocalendar()[1] for s in w.sessions if not s.workplace)
    full_weeks = [n for n in weeks.values() if n == 25]
    assert len(full_weeks) >= 12
    assert all(s.taken() <= s.capacity for s in w.sessions)


def test_early_and_evening_classes_are_busy() -> None:
    w = build()
    past = [s for s in w.sessions if s.starts < w.now and not s.workplace]

    def average(at: str) -> float:
        chosen = [s for s in past if s.starts.strftime("%H:%M") == at]
        return sum(s.taken() for s in chosen) / len(chosen)

    assert average("06:00") > 10 and average("18:00") > 10
    assert average("12:15") < average("18:00")


def test_credits_add_up() -> None:
    w = build()
    for order in w.orders:
        if order.credits:
            assert order.used <= order.credits, order
    # A cancelled place gives its credit back: only the one cancelled in time an hour ago (whose place
    # is offered to the waiting list) still names the pack it went back to.
    places = [p for s in w.sessions for p in s.places if p.order and p.status == "cancelled"]
    assert len(places) == 1 and places[0].cancelled_at == w.now - timedelta(hours=1)


def test_the_journeys() -> None:
    w = build()
    sarah = w.current_order("sarah")
    assert sarah is not None and sarah.pack == "ten" and sarah.left() == 1
    session = next(s for s in w.sessions if s.key == w.marks["sarah_session"])
    assert session.starts > w.now and session.instructor == "alex"
    assert any(p.person == "sarah" and p.status == "booked" for p in session.places)

    daniel = w.orders_of("daniel")
    assert [o.pack for o in daniel] == ["ten", "twenty"] and daniel[-1].renewal
    assert w.current_order("grace") is None  # still lapsed

    covered = next(s for s in w.sessions if s.key == w.marks["covered"])
    assert (covered.instructor, covered.cover_for) == ("hannah", "mei")
    full = next(s for s in w.sessions if s.key == w.marks["full"])
    # One place came free an hour ago and is offered to the first in line, so it's still full.
    assert full.taken() == full.capacity - 1 and len(full.waitlist) == 3
    assert w.marks["offered"] == full.waitlist[0][0]

    workplace = [s for s in w.sessions if s.workplace]
    assert len(workplace) == 8 and any(s.starts < w.now for s in workplace) and any(s.starts > w.now for s in workplace)


def test_dates_follow_now() -> None:
    later = world.build(scenario.load("yoga"), NOW + timedelta(days=30))
    sarah = later.current_order("sarah")
    assert sarah is not None
    assert sarah.paid_at == build().current_order("sarah").paid_at + timedelta(days=30)  # type: ignore[union-attr]


def test_everyone_is_made_up() -> None:
    w = build()
    for person in w.people.values():
        assert person.email.endswith(".example"), person.email
        assert not person.phone or person.phone.startswith("0491 57")


def test_the_same_whatever_python_hashes() -> None:
    """Sets have no fixed order between runs (PYTHONHASHSEED): nothing may depend on it."""
    import subprocess
    import sys

    script = (
        "import json, sys; from datetime import datetime, UTC; from studioapps.demo import builder;"
        " from studioapps.demo.config import Settings;"
        " run = builder.build(Settings(scheduler=False), datetime(2026, 12, 12, 7, 30, tzinfo=UTC));"
        " sys.stdout.write(json.dumps(run, sort_keys=True))"
    )
    outputs = {
        subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True,
            env={"PYTHONHASHSEED": seed, "PATH": ""},
        ).stdout
        for seed in ("1", "2")
    }  # fmt: skip
    assert len(outputs) == 1
