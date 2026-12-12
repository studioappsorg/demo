"""What Demo asks StudioHub, with its credential, at the hub's internal address
(README "Demo accounts" in studioappsorg/studio_hub)."""

from __future__ import annotations

from typing import Any

import httpx

from .config import SLUG, Settings


class HubError(Exception):
    """The hub said no, or couldn't be reached. The message is for the Demo screen."""

    def __init__(self, message: str, status: int = 0) -> None:
        super().__init__(message)
        self.status = status


class Hub:
    def __init__(self, settings: Settings, transport: httpx.BaseTransport | None = None) -> None:
        self.settings = settings
        self.client = httpx.Client(
            base_url=f"{settings.hub_url}/_hub/api/apps/{SLUG}",
            headers={"Authorization": f"Bearer {settings.credential}", "Accept": "application/json"},
            timeout=30,
            transport=transport,
        )

    def _send(self, method: str, path: str, body: dict[str, Any] | None = None) -> Any:
        try:
            response = self.client.request(method, path, json=body)
        except httpx.HTTPError as exc:
            raise HubError(f"Couldn't reach StudioHub: {exc}") from exc
        if response.status_code == 204:
            return None
        try:
            data = response.json()
        except ValueError:
            data = {}
        if response.status_code >= 400:
            title = data.get("title") if isinstance(data, dict) else None
            detail = data.get("detail") if isinstance(data, dict) else None
            message = " ".join(p for p in (title, detail) if p) or f"StudioHub answered {response.status_code}"
            raise HubError(message, response.status_code)
        return data

    def accounts(self) -> list[dict[str, Any]]:
        """Accounts that use Demo: [{id, account, version}]."""
        return list(self._send("GET", "/accounts").get("data", []))

    def status(self, account: str) -> dict[str, Any]:
        result: dict[str, Any] = self._send("GET", f"/accounts/{account}/demo")
        return result

    def start(self, account: str, body: dict[str, Any]) -> str:
        return str(self._send("POST", f"/accounts/{account}/demo/runs", body)["id"])

    def run(self, account: str, run_id: str) -> dict[str, Any]:
        result: dict[str, Any] = self._send("GET", f"/accounts/{account}/demo/runs/{run_id}")
        return result

    def end(self, account: str) -> None:
        self._send("DELETE", f"/accounts/{account}/demo")
