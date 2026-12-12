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
    sink_port: int = 1025
    """Where Demo's own mail sink (Mailpit) takes email from the apps, inside this container."""
    sink_api: str = "http://127.0.0.1:8025"
    """Mailpit's API, inside this container only. Its web page is never opened to anyone."""
    sink_max: int = 20000
    """How many emails the sink keeps; the oldest go first, so the disk can't fill."""
    mailpit_bin: str = "mailpit"
    sink: bool = True
    """Run the mail sink (off in tests and when working on Demo without Mailpit)."""
    password: str = "demo-studio-2026"
    """The password every demo login gets. It's published, so it's nothing secret."""
    member_code: str = "246810"
    """The 6-digit code the sample members sign in to Members with (it's published)."""
    scenario: str = "yoga"
    reset_at: str = "02:00"
    """When the nightly reset runs, in the business's time zone, unless an account chooses another."""
    scheduler: bool = True
    static_dir: Path = field(default_factory=lambda: Path(__file__).parent / "static")

    @property
    def sink_dir(self) -> Path:
        """Where the sink keeps its mail: Demo's own folder in the shared data folder."""
        return self.data_dir / "_apps" / SLUG / "sink"

    @classmethod
    def from_env(cls) -> Settings:
        env = os.environ
        return cls(
            data_dir=Path(env.get("DEMO_DATA_DIR", "./data")),
            base_path="/" + env.get("STUDIO_BASE_PATH", "/demo").strip("/"),
            hub_url=env.get("STUDIO_HUB_URL", "http://127.0.0.1:8090").rstrip("/"),
            credential=env.get("STUDIO_APP_CREDENTIAL", ""),
            gateway_ips=_list(env.get("STUDIO_GATEWAY_IPS", "127.0.0.1")),
            sink_port=int(env.get("DEMO_SINK_PORT", "1025")),
            sink_max=int(env.get("DEMO_SINK_MAX", "20000")),
            mailpit_bin=env.get("DEMO_MAILPIT", "mailpit"),
            sink=env.get("DEMO_SINK", "1") != "0",
            password=env.get("DEMO_PASSWORD", "demo-studio-2026"),
            member_code=env.get("DEMO_MEMBER_CODE", "246810"),
            scenario=env.get("DEMO_SCENARIO", "yoga"),
            reset_at=env.get("DEMO_RESET_AT", "02:00"),
            scheduler=env.get("DEMO_SCHEDULER", "1") != "0",
        )
