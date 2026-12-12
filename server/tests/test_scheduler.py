"""The nightly reset."""

from __future__ import annotations

from datetime import UTC, datetime

from studioapps.demo import store
from studioapps.demo.config import Settings
from studioapps.demo.hubclient import Hub
from studioapps.demo.scheduler import Scheduler

from .conftest import FakeHub


def at(hour: int, minute: int = 0) -> datetime:
    """A moment on 13 Dec 2026, Perth time (UTC+8)."""
    return (
        datetime(2026, 12, 12, (hour - 8) % 24, minute, tzinfo=UTC)
        if hour >= 8
        else datetime(2026, 12, 12, hour + 16, minute, tzinfo=UTC)
    )


def test_resets_once_a_night_after_the_time(settings: Settings, hub: Hub, fake_hub: FakeHub) -> None:
    fake_hub.demo = True
    moment = {"now": at(1, 59)}
    scheduler = Scheduler(settings, hub, lambda: moment["now"])
    assert scheduler.tick() == 0
    moment["now"] = at(2, 1)
    assert scheduler.tick() == 1
    assert fake_hub.started[-1]["kind"] == "reset"
    assert scheduler.tick() == 0  # once a night
    assert store.load(settings, "yoga-demo").last_reset == "2026-12-13"


def test_not_a_demo_or_turned_off_means_no_reset(settings: Settings, hub: Hub, fake_hub: FakeHub) -> None:
    scheduler = Scheduler(settings, hub, lambda: at(3))
    assert scheduler.tick() == 0  # never loaded
    fake_hub.demo = True
    store.save(settings, "yoga-demo", store.Choices(nightly=False))
    assert scheduler.tick() == 0
