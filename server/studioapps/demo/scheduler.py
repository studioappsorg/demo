"""The nightly reset: once a day, at the chosen time in the business's time zone, every demo account
that wants it is reset, so today's timetable is always today."""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from datetime import datetime, time
from zoneinfo import ZoneInfo

from . import builder, scenario, store
from .config import Settings
from .hubclient import Hub, HubError

log = logging.getLogger("demo")


class Scheduler:
    def __init__(self, settings: Settings, hub: Hub, clock: Callable[[], datetime]) -> None:
        self.settings = settings
        self.hub = hub
        self.clock = clock
        self.tz = ZoneInfo(scenario.load(settings.scenario)["business"]["time_zone"])

    def due(self, choices: store.Choices, now: datetime) -> bool:
        local = now.astimezone(self.tz)
        at = time.fromisoformat(store.reset_time(self.settings, choices))
        return choices.nightly and local.time() >= at and choices.last_reset != local.date().isoformat()

    def tick(self) -> int:
        """Reset every account that's due. Returns how many were started."""
        started = 0
        try:
            accounts = self.hub.accounts()
        except HubError as exc:
            log.warning("Couldn't ask StudioHub for the accounts: %s", exc)
            return 0
        for entry in accounts:
            account = str(entry["account"])
            now = self.clock()
            try:
                choices = store.load(self.settings, account)
                if not self.due(choices, now):
                    continue
                if not self.hub.status(account).get("demo"):
                    continue  # never loaded, or no longer a demo: nothing to reset
                body = builder.build(self.settings, now, "reset", store.reset_time(self.settings, choices))
                self.hub.start(account, body)
                choices.last_reset = now.astimezone(self.tz).date().isoformat()
                store.save(self.settings, account, choices)
                started += 1
                log.info("Started the nightly reset for %s", account)
            except (HubError, OSError, ValueError) as exc:
                log.warning("Nightly reset for %s didn't start: %s", account, exc)
        return started

    def loop(self, stop: threading.Event, every: float = 60.0) -> None:
        while not stop.wait(every):
            try:
                self.tick()
            except Exception:
                log.exception("The nightly reset check failed")
