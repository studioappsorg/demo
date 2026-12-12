"""Settings, from the environment. StudioHub's runner sets the STUDIO_* ones when it installs Demo;
the DEMO_* ones come from Demo's catalog entry."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

SLUG = "demo"


def _list(value: str) -> tuple[str, ...]:
    return tuple(v.strip() for v in value.split(",") if v.strip())


@dataclass(frozen=True)
class Settings:
    data_dir: Path = Path("./data")
    """The shared data folder: each account's settings for Demo go in `<data>/<account>/demo/`."""
    base_path: str = "/demo"
    hub_url: str = "http://127.0.0.1:8090"
    """StudioHub's internal address, for its app API and its signing keys."""
    credential: str = ""
    """This install's StudioHub credential (shc_…)."""
    gateway_ips: tuple[str, ...] = ("127.0.0.1",)
    sink_host: str = "sink.getstudioapps.com"
    """The mail sink. The hub won't load anything unless the account sends through this server."""
    password: str = "demo-studio-2026"
    """The password every demo login gets. It's published, so it's nothing secret."""
    member_code: str = "246810"
    """The 6-digit code the sample members sign in to Members with (it's published)."""
    scenario: str = "yoga"
    reset_at: str = "02:00"
    """When the nightly reset runs, in the business's time zone, unless an account chooses another."""
    scheduler: bool = True
    static_dir: Path = field(default_factory=lambda: Path(__file__).parent / "static")

    @classmethod
    def from_env(cls) -> Settings:
        env = os.environ
        return cls(
            data_dir=Path(env.get("DEMO_DATA_DIR", "./data")),
            base_path="/" + env.get("STUDIO_BASE_PATH", "/demo").strip("/"),
            hub_url=env.get("STUDIO_HUB_URL", "http://127.0.0.1:8090").rstrip("/"),
            credential=env.get("STUDIO_APP_CREDENTIAL", ""),
            gateway_ips=_list(env.get("STUDIO_GATEWAY_IPS", "127.0.0.1")),
            sink_host=env.get("DEMO_SINK_HOST", "sink.getstudioapps.com").strip().lower(),
            password=env.get("DEMO_PASSWORD", "demo-studio-2026"),
            member_code=env.get("DEMO_MEMBER_CODE", "246810"),
            scenario=env.get("DEMO_SCENARIO", "yoga"),
            reset_at=env.get("DEMO_RESET_AT", "02:00"),
            scheduler=env.get("DEMO_SCHEDULER", "1") != "0",
        )
