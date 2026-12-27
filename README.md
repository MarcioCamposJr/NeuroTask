# NeuroTask

NeuroTask is a FastAPI application for EEG and TMS-EEG research. It supports resting EEG, motor imagery and
a finger tapping protocol with randomized conditions, configurable phases,
participant cues and operator monitoring. Existing integrations cover MagVenture,
InVesalius and Arduino/ESP32 markers. Additional paradigms and vendor adapters
are planned in the [architecture guide](docs/architecture.md).

## Local setup

Install Python 3.11 or later and uv. Run these commands in PowerShell.

```powershell
git clone https://github.com/MarcioCamposJr/NeuroTask.git
Set-Location NeuroTask
uv sync --locked
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
uv run --locked python app.py
```

Keep your existing `.env` if you already have one. On Linux or macOS use
`cp -n .env.example .env` from the repository root. The example uses
`IP=127.0.0.1`, `PORT=8000` and `DEV=false`. Without an IP setting the app
binds to all interfaces. Keep the control endpoints on a trusted network.
Environment variables override the file. Restart the server after edits.

### Optional hardware defaults

Uncomment the relevant lines from [the example](.env.example) in your local
`.env`. Use `TMS_PORT=COM3` and `TRIGGER_PORT=COM4` as examples only.
`TRIGGER_BAUDRATE` defaults to 115200. Set `NAVIGATION_HOST` and
`NAVIGATION_PORT` together. The supported drivers are MagVenture, Arduino
and InVesalius. Unsupported driver names stop startup.

These settings prefill the operator form. Check the selected ports before
connecting. A missing preferred port is marked unavailable. An active
connection overrides the saved preference. Editing the form leaves `.env`
unchanged. Startup does not connect or arm devices.

## Operator workflow

1. Open the [participant display](http://127.0.0.1:8000/experiment) on the
   participant screen before starting a run.
2. Open [configuration](http://127.0.0.1:8000/config) to select conditions,
   timing, markers and equipment. Device connections use the UI today.
3. During a run, use the [monitor](http://127.0.0.1:8000/monitor) to review
   progress, pause, resume or cancel.

Use **Export** to share a JSON protocol and **Import** to review one before starting.
Starting a run saves local defaults in `protocols/local/last.json`. The tracked
`default_config.json` remains the fallback when no local defaults exist.
Verify timing independently if your analysis depends on physical stimulus onset.

## Equipment

- The marker firmware is in `firmware/firmware-trigger.ino`. Check board
  compatibility and wiring before use.
- Configure the MagVenture serial connection in the operator interface.
  Follow the manufacturer instructions and approved laboratory procedures.
- For InVesalius, run `uv run python navigation_server.py HOST PORT` in a
  separate terminal with your bridge address and port, or use an existing
  compatible Socket.IO server. Enter the endpoint in the configuration page.

## Development

Start a focused branch from the latest `dev` and open a pull request against
`dev`. See [development guidelines](AGENTS.md). Keep local settings and
research session data out of version control.

Run `uv run --locked pytest` from the repository root. Tests must run without
physical equipment.

Check Python changes with `uv run --locked ruff check` and
`uv run --locked ruff format --check`. Both accept file paths for focused
reviews. Keep unrelated formatting changes in separate commits.

## Resting State

Run a single EEG block with eyes open (steady central fixation, default marker 6)
or closed (dark background, default marker 7). The operator instructs the
participant beforehand and signals the end. Confirm the condition and marker
before each run. The defaults are examples. Review duration, viewing distance,
display luminance and acquisition markers locally. The screen does not verify
eye closure. This paradigm schedules no TMS pulses.

## Session records

Each run creates an ignored `sessions/<UTC timestamp>-<random ID>/` folder.
`protocol.json` captures the submitted settings and `hardware.json` captures
software versions, configured adapters and initial state. `sequence.json`
contains trials generated up to termination, including scheduled phases
that may have been canceled. `events.tsv` timestamps software requests in
seconds since session initialization on a monotonic clock. It does not
confirm physical events. A missing terminal event or sequence indicates
an incomplete run. Keep these records private and back them up separately.

## Motor Imagery

This EEG-only template uses an even number of trials, alternating right and
left unless shuffled. A central cross (marker 1) precedes a directional
arrow (right 3, left 4). Imagine the indicated hand tapping only while the
neutral ring is visible (right 8, left 9). Stop at the next cross or blank
screen. Practice the instructions before recording. Durations are editable
examples. Check stimulus geometry on the participant display and review
cue-related activity separately from the imagery interval. The software
does not verify whether a participant moved.
