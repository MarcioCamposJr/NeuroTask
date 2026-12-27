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
   It uses `app.state.trigger` for EEG markers and `app.state.navigation`
   for coil tracking and `app.state.tms` for stimulator commands.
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

## Trigger adapter

`app.py` assigns one Arduino connection to `app.state.trigger`. The trigger
routes and experiment share this instance. To substitute a compatible device,
implement `TriggerDevice` in `hardware/triggers/` and select it in `app.py`.
The current connection UI expects a port and baud rate. The API retains the
legacy JSON spelling `boudrate`. Other connection types may require UI changes.

The TMS marker records an event request, not a confirmed physical pulse.
The bundled firmware accepts numeric codes 1–15. The adapter retains the
legacy uncoded commands for compatibility with older setups.

## TMS adapter

The operator routes and experiment share a `TMSDevice` selected in `app.py`.
Only `hardware/tms/magventure.py` calls magicpy. The current controls expect
serial port selection, software arming, intensity in percent MSO and single
pulses. Verify these capabilities before substituting another adapter.

`app.state.experiment["tms"]` tracks the operator's requested setting.
It does not confirm connection, arming or delivery of a physical pulse.

## Planned extension points

- Paradigms generate trials and phases. A shared engine will handle execution,
  cancellation and pause. Participant rendering will consume stimulus descriptions.
- Preserve existing JSON compatibility when replacing Portuguese condition
  keys with stable English identifiers. Keep the original display text.
- Record requested events separately from measured events. A command timestamp
  alone cannot establish physical stimulus onset.
