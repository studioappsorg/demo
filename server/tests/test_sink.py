"""Demo's own mail sink against a real Mailpit (skipped without one: set DEMO_TEST_MAILPIT)."""

from __future__ import annotations

import os
import smtplib
import socket
import time
from email.message import EmailMessage
from pathlib import Path

import pytest

from studioapps.demo.config import Settings
from studioapps.demo.sink import Sink

MAILPIT = os.environ.get("DEMO_TEST_MAILPIT", "")


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.mark.skipif(not MAILPIT, reason="no Mailpit (set DEMO_TEST_MAILPIT)")
def test_it_keeps_what_it_is_sent_and_shows_it(tmp_path: Path) -> None:
    settings = Settings(
        data_dir=tmp_path, mailpit_bin=MAILPIT, sink_port=_free_port(), sink_api=f"http://127.0.0.1:{_free_port()}"
    )
    sink = Sink(settings)
    sink.start()
    try:
        deadline = time.monotonic() + 15
        while not sink.running() and time.monotonic() < deadline:
            time.sleep(0.2)
        assert sink.running()
        assert (settings.sink_dir / "mailpit.db").exists()

        # An app logs in (any password) and sends, without TLS, as the apps do inside the server.
        message = EmailMessage()
        message["From"] = "Swan River Yoga <hello@swanriveryoga.example>"
        message["To"] = "sarah@mail.example"
        message["Subject"] = "Your booking for tomorrow"
        message.set_content("See you at 9:30.")
        message.add_alternative("<p>See you at <b>9:30</b>.</p>", subtype="html")
        with smtplib.SMTP("127.0.0.1", settings.sink_port, timeout=10) as smtp:
            smtp.login("anyone", "anything")
            smtp.send_message(message)
        deadline = time.monotonic() + 5
        while sink.messages()["total"] == 0 and time.monotonic() < deadline:
            time.sleep(0.1)

        listed = sink.messages()
        assert listed["total"] == 1
        first = listed["messages"][0]
        assert first["subject"] == "Your booking for tomorrow" and first["to"] == ["sarah@mail.example"]
        assert first["from"] == "Swan River Yoga <hello@swanriveryoga.example>"
        one = sink.message(first["id"])
        assert one is not None and "9:30" in one["text"] and "<b>9:30</b>" in one["html"]
        assert sink.messages(search="booking")["total"] == 1
        assert sink.messages(search="invoice")["total"] == 0
        assert sink.message("nope") is None
        sink.clear()
        assert sink.messages()["total"] == 0
    finally:
        sink.stop()
