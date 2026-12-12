from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import pytest

from studioapps.demo.config import Settings
from studioapps.demo.hubclient import Hub

NOW = datetime(2026, 12, 12, 7, 30, tzinfo=UTC)  # a Saturday, 3:30 pm in Perth


class FakeHub:
    """StudioHub's app API for Demo, in memory."""

    def __init__(self) -> None:
        self.demo = False
        self.sending = {"method": "smtp", "host": "sink.getstudioapps.com"}
        self.runs: list[dict[str, Any]] = []
        self.started: list[dict[str, Any]] = []
        self.ended = 0

    def handler(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/_hub/api/apps/demo")
        if path == "/accounts":
            return httpx.Response(200, json={"data": [{"id": "acc_1", "account": "yoga-demo", "version": 1}]})
        if path == "/accounts/yoga-demo/demo" and request.method == "GET":
            return httpx.Response(200, json={
                "demo": self.demo, "notice": "", "demo_at": None, "sending": self.sending,
                "apps": [
                    {"slug": "contact", "name": "Contact", "format": 1},
                    {"slug": "forms", "name": "Forms", "format": None},
                ],
                "runs": self.runs,
            })  # fmt: skip
        if path == "/accounts/yoga-demo/demo" and request.method == "DELETE":
            self.ended += 1
            self.demo = False
            return httpx.Response(204)
        if path == "/accounts/yoga-demo/demo/runs":
            body = json.loads(request.content)
            self.started.append(body)
            self.demo = True
            return httpx.Response(202, json={"id": f"dmo_{len(self.started)}", "status": "queued"})
        if path.startswith("/accounts/yoga-demo/demo/runs/"):
            return httpx.Response(200, json={"id": path.rsplit("/", 1)[1], "status": "done"})
        return httpx.Response(404, json={"title": "Not found"})


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(data_dir=tmp_path / "data", credential="shc_test", scheduler=False)


@pytest.fixture
def fake_hub() -> FakeHub:
    return FakeHub()


@pytest.fixture
def hub(settings: Settings, fake_hub: FakeHub) -> Hub:
    return Hub(settings, transport=httpx.MockTransport(fake_hub.handler))
