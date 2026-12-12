"""The Demo screen and the hub's calls."""

from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient
from studioapps.common.problems import ProblemError

from studioapps.demo import builder
from studioapps.demo.app import MANIFEST, create_app
from studioapps.demo.config import Settings
from studioapps.demo.hubclient import Hub

from .conftest import NOW, FakeHub, FakeSink

OWNER = {"X-Studio-Account": "yoga-demo", "X-Studio-Role": "owner", "X-Studio-Csrf": "tok"}


class Keys:
    def verify(self, token: str) -> dict[str, Any]:
        if token != "signed":
            raise ProblemError(401, "bad-token", "Not a StudioHub token")
        return {"aud": "demo"}


@pytest.fixture
def client(settings: Settings, hub: Hub, fake_sink: FakeSink) -> TestClient:
    app = create_app(settings, hub=hub, keys=Keys(), clock=lambda: NOW, start_scheduler=False, sink=fake_sink)  # type: ignore[arg-type]
    return TestClient(app, client=("127.0.0.1", 50000))


def test_manifest_says_it_is_the_demo_module(client: TestClient) -> None:
    body = client.get("/_studio/manifest").json()
    assert body["demo_module"] is True and body["slug"] == "demo"
    assert client.get("/_studio/health").json()["status"] == "ok"
    assert MANIFEST["roles"] == [{"id": "owner", "name": "Owner"}]


def test_the_hubs_calls_need_its_signature(client: TestClient) -> None:
    assert client.put("/_studio/accounts/yoga-demo/users/usr_1", json={}).status_code == 401
    ok = {"Authorization": "Bearer signed"}
    assert client.put("/_studio/accounts/yoga-demo/users/usr_1", json={}, headers=ok).status_code == 204
    assert client.post("/_studio/accounts/yoga-demo/provision", json={}, headers=ok).status_code == 204
    assert client.get("/_studio/accounts/yoga-demo/local-users", headers=ok).json() == {"data": []}


def test_only_the_owner_sees_the_screen(client: TestClient) -> None:
    assert client.get("/demo/api/state").status_code == 401
    member = {**OWNER, "X-Studio-Role": "member"}
    assert client.get("/demo/api/state", headers=member).status_code == 403
    state = client.get("/demo/api/state", headers=OWNER).json()
    assert state["sink_ok"] is True and state["csrf"] == "tok"
    assert {login["email"] for login in state["logins"]} == {
        "user@swanriveryoga.example", "accounts@swanriveryoga.example", "member@swanriveryoga.example",
    }  # fmt: skip
    assert client.get("/demo/").status_code == 200


def test_a_sink_not_running_is_shown_as_a_problem(client: TestClient, fake_sink: FakeSink) -> None:
    fake_sink.up = False
    assert client.get("/demo/api/state", headers=OWNER).json()["sink_ok"] is False


def test_the_owner_reads_what_the_demo_sent(client: TestClient, fake_sink: FakeSink) -> None:
    assert client.get("/demo/api/mail").status_code == 401
    listed = client.get("/demo/api/mail", headers=OWNER).json()
    assert listed["total"] == 1 and listed["messages"][0]["subject"] == "Your booking"
    assert "html" not in listed["messages"][0]
    assert client.get("/demo/api/mail?q=nothing", headers=OWNER).json()["total"] == 0
    one = client.get("/demo/api/mail/m2", headers=OWNER).json()
    assert one["text"] == "See you tomorrow"
    assert client.get("/demo/api/mail/nope", headers=OWNER).status_code == 404
    assert client.get("/demo/api/mail/..%2Fx", headers=OWNER).status_code == 404
    assert client.delete("/demo/api/mail", headers=OWNER).status_code == 204
    assert client.get("/demo/api/mail", headers=OWNER).json()["total"] == 0


def test_loading_needs_the_account_name_typed(client: TestClient, fake_hub: FakeHub) -> None:
    r = client.post("/demo/api/load", json={"confirm": "something else"}, headers=OWNER)
    assert r.status_code == 422
    r = client.post("/demo/api/load", json={"confirm": "Yoga-Demo "}, headers=OWNER)
    assert r.status_code == 202, r.text
    sent = fake_hub.started[0]
    assert sent["kind"] == "load" and "sink_host" not in sent
    assert sent["own_sink"] == {
        "port": 1025,
        "from_name": "Swan River Yoga",
        "from_email": "hello@swanriveryoga.example",
    }
    assert "sending" not in sent["settings"]
    assert sent["settings"]["regional"]["time_zone"] == "Australia/Perth"
    assert {p["email"] for p in sent["people"]} == {"user@swanriveryoga.example", "accounts@swanriveryoga.example"}
    assert sent["notice"] == "Demo · resets daily at 02:00"


def test_choices_and_reset_and_end(client: TestClient, fake_hub: FakeHub, settings: Settings) -> None:
    r = client.put("/demo/api/choices", json={"nightly": True, "reset_at": "03:30"}, headers=OWNER)
    assert r.json() == {"nightly": True, "reset_at": "03:30"}
    assert client.post("/demo/api/reset", headers=OWNER).status_code == 202
    assert fake_hub.started[-1]["kind"] == "reset"
    assert fake_hub.started[-1]["notice"].endswith("03:30")
    assert client.post("/demo/api/end", headers=OWNER).status_code == 204
    assert fake_hub.ended == 1
    assert client.get("/demo/api/state", headers=OWNER).json()["choices"]["nightly"] is False


def test_people_get_every_apps_everyday_role(settings: Settings) -> None:
    run = builder.build(settings, NOW)
    jordan = next(p for p in run["people"] if p["key"] == "jordan")
    assert jordan["apps"] == {"*": "default", "ledger": "accountant"}
    priya = next(p for p in run["people"] if p["key"] == "priya")
    assert priya["apps"] == {"*": "default", "bookings": "manager"}  # sees and runs everyone's bookings
    assert all(p["password"] == settings.password for p in run["people"])
