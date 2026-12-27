# NeuroTask

NeuroTask is a FastAPI application for EEG and TMS-EEG research. It currently
runs a finger tapping protocol with randomized conditions, configurable phases,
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

## Operator workflow

1. Open the [participant display](http://127.0.0.1:8000/experiment) on the
   participant screen before starting a run.
2. Open [configuration](http://127.0.0.1:8000/config) to select conditions,
   timing, markers and equipment. Device connections use the UI today.
3. During a run, use the [monitor](http://127.0.0.1:8000/monitor) to review
   progress, pause, resume or cancel.

Starting a run updates the tracked `default_config.json`. Check its diff before
committing. This file stores defaults and does not capture the actual event sequence.
Verify timing independently if your analysis depends on physical stimulus onset.

## Equipment

- The marker firmware is in `INO-files/firmware-trigger.ino`. Check board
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
