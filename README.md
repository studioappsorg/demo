# Demo

The Studio Apps **Demo module**: install it from StudioHub's catalog into a new account, press
**Load the sample business**, and every app fills up with a realistic, connected business
(**Swan River Yoga**, a Perth yoga studio) for a demo or a trial. It resets itself every night, so
today's timetable is always today. MIT licensed.

Design: [`docs/Demo-Design.md`](docs/Demo-Design.md). Putting a demo online:
[`docs/Demo-Site-Setup.md`](docs/Demo-Site-Setup.md). Each app's sample data format:
[`docs/formats/`](docs/formats/).

## How it works

- Demo is a StudioHub app marked `demo_module`. It builds the sample business (a year of
  members, packs, classes and the journeys in the design) and hands it to StudioHub (0.11.0 or
  later), which loads it into each app that has a demo loader. See StudioHub's README,
  "Demo accounts".
- It only goes into a **new account**, so nothing real is replaced, and it brings its own **mail
  sink** (Mailpit, inside its container): loading points the account's email at it, so no
  email reaches anyone.
- Visitors sign in with the **demo logins** shown on the Demo screen (everyday roles, so they can't
  change email, domains or people). Your Owner login stays private.
- Every date is worked out at load time from now, and the same moment always gives the same
  business (one random seed).

## Settings

StudioHub's runner sets `STUDIO_HUB_URL`, `STUDIO_APP_CREDENTIAL`, `STUDIO_BASE_PATH` and
`STUDIO_GATEWAY_IPS`. The catalog entry sets these:

| Variable | Default | Meaning |
| --- | --- | --- |
| `DEMO_SINK_PORT` | `1025` | Where the mail sink takes email from the other apps, inside StudioHub's network |
| `DEMO_SINK_MAX` | `20000` | How many emails the sink keeps (the oldest go first) |
| `DEMO_PASSWORD` | `demo-studio-2026` | The password every demo login gets (it's published) |
| `DEMO_MEMBER_CODE` | `246810` | The 6-digit code sample members sign in to Members with (it's published) |
| `DEMO_RESET_AT` | `02:00` | The nightly reset, in the business's time zone; each account can choose another |
| `DEMO_SCENARIO` | `yoga` | Which sample business |
| `DEMO_DATA_DIR` | `/data` | The shared data folder; each account's choices go in `<account>/demo/` |

## Working on it

```sh
python3 -m venv .venv && .venv/bin/pip install -e "server[dev]"
cd server && ../.venv/bin/pytest -q
../.venv/bin/studio-demo build --now 2026-12-12T07:30:00Z            # the whole run, as JSON
../.venv/bin/studio-demo build --app contact > contact-demo.json      # one app's document
```

`studio-demo build --app <slug>` is how an app's loader test gets its copy of the document.

The sample business lives in `server/studioapps/demo/scenario/yoga/` (YAML), the simulation in
`world.py`, and each app's exporter in `exporters/`.

## Releasing

Set the version in `server/pyproject.toml` and `server/studioapps/demo/__init__.py`, merge to main,
then Actions → Release → Run workflow with that version. The run's summary has the image digest
for StudioHub's catalog.
