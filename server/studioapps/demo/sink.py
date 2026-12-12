"""Demo's own mail sink: Mailpit, run inside Demo's container, keeping every email the demo sends
and delivering none of them.

StudioHub points the demo account's email at it when the sample business loads (the run's
`own_sink`), so Settings > Email reads "this container, port 1025". Mailpit has no onward delivery
configured, so it can't send anything anywhere. Its own web page is never opened to anyone: the
Demo screen shows the mail through Mailpit's API, for the account's Owner only.
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

import httpx

from .config import Settings

log = logging.getLogger("demo")


class SinkError(RuntimeError):
    """Mailpit didn't answer."""


class Sink:
    """Starts Mailpit, keeps it running, and reads what it has."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.api = settings.sink_api.rstrip("/")
        self._process: subprocess.Popen[bytes] | None = None
        self._stop = threading.Event()
        self.folder = settings.sink_dir

    # ------------------------------------------------------------------ running it

    def command(self) -> list[str]:
        folder = self.folder
        return [
            self.settings.mailpit_bin,
            "--database", str(folder / "mailpit.db"),
            "--max", str(self.settings.sink_max),
            "--smtp", f"0.0.0.0:{self.settings.sink_port}",
            "--listen", self.api.removeprefix("http://"),
            "--smtp-auth-accept-any",       # apps that always log in are let in, with any password
            "--smtp-auth-allow-insecure",   # inside the server, without TLS
            "--disable-version-check",
        ]  # fmt: skip

    def start(self) -> None:
        """Run Mailpit in the background, restarting it if it stops, until `stop`."""
        if shutil.which(self.settings.mailpit_bin) is None and not os.path.isfile(self.settings.mailpit_bin):
            log.warning("No Mailpit (%s): the mail sink is off", self.settings.mailpit_bin)
            return
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:  # the shared folder isn't writable here: keep the mail until a restart
            self.folder = Path(tempfile.gettempdir()) / "demo-sink"
            self.folder.mkdir(parents=True, exist_ok=True)
            log.warning(
                "Can't write %s (%s); the mail sink keeps its mail in %s", self.settings.sink_dir, exc, self.folder
            )
        threading.Thread(target=self._keep_running, name="demo-sink", daemon=True).start()

    def _keep_running(self) -> None:
        while not self._stop.is_set():
            log.info("Starting the mail sink on port %s", self.settings.sink_port)
            self._process = subprocess.Popen(self.command(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            while self._process.poll() is None and not self._stop.wait(2):
                pass
            if self._stop.is_set():
                break
            log.warning("The mail sink stopped (code %s); starting it again", self._process.returncode)
            time.sleep(3)

    def stop(self) -> None:
        self._stop.set()
        if self._process is not None and self._process.poll() is None:
            self._process.terminate()

    # ------------------------------------------------------------------ reading it

    def _get(self, path: str, **params: Any) -> Any:
        try:
            response = httpx.get(f"{self.api}{path}", params=params, timeout=5)
        except httpx.HTTPError as exc:
            raise SinkError("The mail sink isn't answering") from exc
        if response.status_code == 404:
            return None
        if response.status_code >= 400:
            raise SinkError(f"The mail sink answered {response.status_code}")
        return response.json()

    def running(self) -> bool:
        try:
            return self._get("/api/v1/info") is not None
        except SinkError:
            return False

    def messages(self, start: int = 0, limit: int = 50, search: str = "") -> dict[str, Any]:
        """The newest first: who from and to, the subject, when, and a snippet."""
        if search:
            found = self._get("/api/v1/search", query=search, start=start, limit=limit)
        else:
            found = self._get("/api/v1/messages", start=start, limit=limit)
        found = found or {}
        return {
            "total": int(found.get("messages_count", found.get("total", 0)) or 0),
            "messages": [_summary(m) for m in found.get("messages") or []],
        }

    def message(self, message_id: str) -> dict[str, Any] | None:
        found = self._get(f"/api/v1/message/{message_id}")
        if found is None:
            return None
        return {**_summary(found), "html": found.get("HTML") or "", "text": found.get("Text") or ""}

    def clear(self) -> None:
        try:
            response = httpx.request("DELETE", f"{self.api}/api/v1/messages", json={"IDs": []}, timeout=10)
        except httpx.HTTPError as exc:
            raise SinkError("The mail sink isn't answering") from exc
        if response.status_code >= 400:
            raise SinkError(f"The mail sink answered {response.status_code}")


def _address(value: Any) -> str:
    if not isinstance(value, dict):
        return ""
    name, email = value.get("Name") or "", value.get("Address") or ""
    return f"{name} <{email}>" if name else email


def _summary(m: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": m.get("ID", ""),
        "from": _address(m.get("From")),
        "to": [_address(a) for a in m.get("To") or []],
        "subject": m.get("Subject") or "(no subject)",
        "at": m.get("Created") or m.get("Date") or "",
        "snippet": m.get("Snippet") or "",
    }
