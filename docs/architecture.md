# NeuroTask architecture

## Current execution flow

1. FastAPI serves the configuration page from `frontend/pages/configExp/`.
   The HTML defines controls, CSS styles them and `config.js` listens for
   changes and builds the JSON request for `POST /set-config`.
   The static mounts map `/static`, `/assets` and `/utils` to `frontend/pages`,
   `frontend/assets` and `frontend/shared` respectively.
2. FastAPI validates the request against `models/experiment.py`.
   The route in `api/experiment_config.py` writes defaults,
   generates the sequence and schedules execution in the background.
3. `experiments/finger_tapping.py` runs rest, preparation and task phases.
   It updates application state and uses `app.state.navigation` for coil
   tracking. TMS and marker helpers still live in `utils/`.
4. WebSocket messages update the participant display. The monitor reads
   experiment state and provides operator controls.

## Navigation

The API and experiment share a `NavigationSystem` selected in `app.py`.
The InVesalius adapter receives Socket.IO target reports and clears its
history on each connection. It reports on-target when all available samples
in the last ten are true. Before the first sample, `is_on_target()` returns
`None`. The existing HTTP status field remains boolean and reports false
in that case.

The phase timer waits while connected and off target or awaiting a sample.
Disconnected navigation does not block the timer. This is optional tracking,
not a hardware interlock.

## Configuration boundaries

| Data | Current behavior | Intended evolution |
|---|---|---|
| Local installation | Pydantic Settings reads IP, PORT and DEV from the environment or local .env | Add optional device defaults when adapters exist |
| Protocol | Starting a run rewrites the tracked default_config.json | Store reusable JSON protocols separately from local settings |
| Session | Defaults alone cannot reconstruct a run | Save resolved conditions, seed, software and device versions, and observed events under ignored sessions/ |

Future local defaults include `TMS_DRIVER`, `TMS_PORT`, `NAVIGATION_DRIVER`,
`NAVIGATION_HOST`, `NAVIGATION_PORT`, `TRIGGER_DRIVER` and `TRIGGER_PORT`.
These names are proposals. Keep connection parameters specific to each
driver. Expose only required nonsecret defaults to the configuration page.
Keep configuration, connection and arming separate. Validate required
capabilities before starting a protocol. EEG-only runs should require no TMS.

## Planned extension points

- Paradigms generate trials and phases. A shared engine will handle execution,
  cancellation and pause. Participant rendering will consume stimulus descriptions.
- Define small Python Protocol interfaces for TMS and markers.
  Start with existing equipment and simulated test doubles. Keep manufacturer
  APIs, connection details and unit conversions inside adapters.
- Preserve existing JSON compatibility when replacing Portuguese condition
  keys with stable English identifiers. Keep the original display text.
- Record requested events separately from measured events. A command timestamp
  alone cannot establish physical stimulus onset.
