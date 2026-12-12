"""The Demo module's web app: the hub's calls at /_studio/…, and the Demo screen at /demo/.

(No `from __future__ import annotations` here: FastAPI must see the dependencies declared inside
`create_app` as real types.)

Demo always runs behind StudioHub. The gateway tells it who's asking (X-Studio-* headers), and only
an account's Owner sees the screen. Everything it does to an account it asks the hub to do.
"""

import logging
import re
import threading
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, FastAPI, Header, Query, Response
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from studioapps.common.problems import ProblemError, Problems
from studioapps.hub import GatewayOnly, HubKeys

from . import __version__, builder, scenario, store
from .config import SLUG, Settings
from .exporters import EXPORTERS
from .hubclient import Hub, HubError
from .sink import Sink, SinkError

log = logging.getLogger("demo")

MANIFEST: dict[str, Any] = {
    "slug": SLUG,
    "name": "Demo",
    "version": __version__,
    "contract": 2,
    "roles": [{"id": "owner", "name": "Owner"}],
    "default_role": "owner",
    "port": 8080,
    "icon": f"/{SLUG}/static/icon.svg",
    # It may ask the hub to load a sample business (README "Demo accounts" in studio_hub).
    "demo_module": True,
}

Clock = Callable[[], datetime]


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Who(BaseModel):
    account: str
    role: str
    csrf: str


class LoadIn(BaseModel):
    confirm: Annotated[str, Field(max_length=80)]
    """The account's name, typed in, so nobody loads a sample business into a real one by mistake."""


class ChoicesIn(BaseModel):
    nightly: bool
    reset_at: Annotated[str, Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")]


def create_app(
    settings: Settings | None = None,
    *,
    hub: Hub | None = None,
    keys: HubKeys | None = None,
    clock: Clock = _utcnow,
    start_scheduler: bool | None = None,
    sink: Sink | None = None,
) -> Any:
    settings = settings or Settings.from_env()
    hub = hub or Hub(settings)
    sink = sink or Sink(settings)
    keys = keys or HubKeys(settings.hub_url, SLUG)
    problems = Problems("https://getstudioapps.com/problems/demo/", log)
    app = FastAPI(title="Demo", version=__version__, docs_url=None, redoc_url=None, openapi_url=None)
    problems.install(app)
    app.state.settings, app.state.hub = settings, hub

    # ------------------------------------------------------------------ the hub's calls

    def signed(authorization: Annotated[str | None, Header()] = None) -> None:
        keys.verify((authorization or "").removeprefix("Bearer ").strip())

    studio = APIRouter(prefix="/_studio")

    @studio.get("/manifest")
    def manifest() -> dict[str, Any]:
        return MANIFEST

    @studio.get("/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "version": __version__}

    hub_calls = APIRouter(prefix="/_studio/accounts/{account}", dependencies=[Depends(signed)])

    @hub_calls.post("/provision", status_code=204)
    def provision(account: str) -> Response:
        store.save(settings, account, store.load(settings, account))
        return Response(status_code=204)

    @hub_calls.get("/local-users")
    def local_users(account: str) -> dict[str, Any]:
        return {"data": []}  # Demo keeps no logins of its own

    @hub_calls.api_route("/{rest:path}", methods=["GET", "POST", "PUT", "DELETE"], status_code=204)
    def nothing_to_do(account: str, rest: str) -> Response:
        """People, sessions, sync, deprovision: Demo keeps nothing about people, so all are done."""
        return Response(status_code=204)

    app.include_router(studio)
    app.include_router(hub_calls)

    # ------------------------------------------------------------------ the Demo screen

    base = settings.base_path.rstrip("/")

    def who(
        x_studio_account: Annotated[str, Header()] = "",
        x_studio_role: Annotated[str, Header()] = "",
        x_studio_csrf: Annotated[str, Header()] = "",
    ) -> Who:
        if not x_studio_account:
            raise ProblemError(401, "sign-in", "Open Demo from StudioHub")
        if x_studio_role != "owner":
            raise ProblemError(403, "owner-only", "Only the account's Owner can use Demo")
        return Who(account=x_studio_account, role=x_studio_role, csrf=x_studio_csrf)

    Person = Annotated[Who, Depends(who)]

    def hub_problem(exc: HubError) -> ProblemError:
        return ProblemError(502 if exc.status in (0, 500) else exc.status, "hub", str(exc))

    screen = APIRouter(prefix=base)

    @screen.get("/", response_class=HTMLResponse, include_in_schema=False)
    def page() -> FileResponse:
        return FileResponse(settings.static_dir / "index.html", headers={"Cache-Control": "no-store"})

    @screen.get("/static/{name}", include_in_schema=False)
    def static(name: str) -> FileResponse:
        if not re.fullmatch(r"[a-z0-9-]+\.(css|js|svg)", name):
            raise ProblemError(404, "not-found", "Not found")
        path = settings.static_dir / name
        if not path.is_file():
            raise ProblemError(404, "not-found", "Not found")
        return FileResponse(path)

    @screen.get("/api/state")
    def state(person: Person) -> dict[str, Any]:
        try:
            status = hub.status(person.account)
        except HubError as exc:
            raise hub_problem(exc) from exc
        choices = store.load(settings, person.account)
        business = scenario.load(settings.scenario)["business"]
        return {
            "account": person.account,
            "csrf": person.csrf,
            "hub": status,
            "sink_ok": sink.running(),
            "business": {"name": business["name"], "time_zone": business["time_zone"]},
            "loaders": sorted(EXPORTERS),
            "choices": {"nightly": choices.nightly, "reset_at": store.reset_time(settings, choices)},
            "logins": builder.logins(settings),
            "password": settings.password,
            "version": __version__,
        }

    async def _start(account: str, kind: str) -> dict[str, Any]:
        choices = store.load(settings, account)
        body = await run_in_threadpool(builder.build, settings, clock(), kind, store.reset_time(settings, choices))
        try:
            run_id = await run_in_threadpool(hub.start, account, body)
        except HubError as exc:
            raise hub_problem(exc) from exc
        return {"id": run_id}

    @screen.post("/api/load", status_code=202)
    async def load(body: LoadIn, person: Person) -> dict[str, Any]:
        if body.confirm.strip().lower() != person.account:
            raise ProblemError(422, "confirm", "Type the account's name to load the sample business")
        return await _start(person.account, "load")

    @screen.post("/api/reset", status_code=202)
    async def reset(person: Person) -> dict[str, Any]:
        return await _start(person.account, "reset")

    @screen.get("/api/runs/{run_id}")
    def run(run_id: str, person: Person) -> dict[str, Any]:
        try:
            return hub.run(person.account, run_id)
        except HubError as exc:
            raise hub_problem(exc) from exc

    @screen.put("/api/choices")
    def choose(body: ChoicesIn, person: Person) -> dict[str, Any]:
        choices = store.load(settings, person.account)
        choices.nightly, choices.reset_at = body.nightly, body.reset_at
        store.save(settings, person.account, choices)
        return {"nightly": choices.nightly, "reset_at": store.reset_time(settings, choices)}

    @screen.post("/api/end", status_code=204)
    def end(person: Person) -> Response:
        try:
            hub.end(person.account)
        except HubError as exc:
            raise hub_problem(exc) from exc
        choices = store.load(settings, person.account)
        choices.nightly = False
        store.save(settings, person.account, choices)
        return Response(status_code=204)

    # The email the demo sent, from the sink: for the Owner, never sent anywhere.

    def sink_problem(exc: SinkError) -> ProblemError:
        return ProblemError(503, "sink", str(exc), "Demo's mail sink starts with Demo; try again in a moment.")

    @screen.get("/api/mail")
    def mail(
        person: Person,
        start: Annotated[int, Query(ge=0, le=100_000)] = 0,
        q: Annotated[str, Query(max_length=200)] = "",
    ) -> dict[str, Any]:
        try:
            return sink.messages(start, 50, q.strip())
        except SinkError as exc:
            raise sink_problem(exc) from exc

    @screen.get("/api/mail/{message_id}")
    def one(message_id: str, person: Person) -> dict[str, Any]:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", message_id):
            raise ProblemError(404, "not-found", "No such email")
        try:
            found = sink.message(message_id)
        except SinkError as exc:
            raise sink_problem(exc) from exc
        if found is None:
            raise ProblemError(404, "not-found", "No such email")
        return found

    @screen.delete("/api/mail", status_code=204)
    def clear(person: Person) -> Response:
        try:
            sink.clear()
        except SinkError as exc:
            raise sink_problem(exc) from exc
        return Response(status_code=204)

    app.include_router(screen)

    @app.get(base, include_in_schema=False)
    def to_page() -> Response:
        return Response(status_code=308, headers={"Location": f"{base}/"})

    # ------------------------------------------------------------------ the mail sink

    if settings.sink:

        @app.on_event("startup")
        def _sink_on() -> None:
            sink.start()

        @app.on_event("shutdown")
        def _sink_off() -> None:
            sink.stop()

    # ------------------------------------------------------------------ the nightly reset

    run_it = settings.scheduler if start_scheduler is None else start_scheduler
    if run_it:
        from .scheduler import Scheduler

        stop = threading.Event()
        scheduler = Scheduler(settings, hub, clock)

        @app.on_event("startup")
        def _begin() -> None:
            threading.Thread(target=scheduler.loop, args=(stop,), name="demo-scheduler", daemon=True).start()

        @app.on_event("shutdown")
        def _end() -> None:
            stop.set()

    return GatewayOnly(app, "Demo", settings.gateway_ips, problems)
