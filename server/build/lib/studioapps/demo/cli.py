"""`studio-demo serve`: run the Demo module. `studio-demo build`: print a run's JSON, for looking at
or for an app's loader test (`studio-demo build --app contact --now 2026-12-12T07:30:00Z`)."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import UTC, datetime

from . import __version__, builder
from .config import Settings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="studio-demo", description="The Studio Apps Demo module")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve", help="Run the web app and the nightly reset")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)
    build = commands.add_parser("build", help="Print the run the hub would be sent")
    build.add_argument("--now", help="Build as if it were this moment (ISO, e.g. 2026-12-12T07:30:00Z)")
    build.add_argument("--app", help="Only this app's document (its slug)")
    build.add_argument("--kind", default="load", choices=("load", "reset"))
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = Settings.from_env()
    if args.command == "serve":
        import uvicorn

        from .app import create_app

        uvicorn.run(create_app(settings), host=args.host, port=args.port, proxy_headers=False)
        return 0
    now = datetime.fromisoformat(args.now.replace("Z", "+00:00")) if args.now else datetime.now(UTC)
    run = builder.build(settings, now, args.kind)
    if args.app:
        if args.app not in run["apps"]:
            print(f"No exporter for {args.app} yet", file=sys.stderr)
            return 1
        out: object = run["apps"][args.app]
    else:
        out = run
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
