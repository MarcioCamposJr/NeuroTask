# NeuroTask development

NeuroTask supports EEG and TMS-EEG research. Finger tapping is the current
reference paradigm. See [the architecture guide](docs/architecture.md) for
the execution flow and the distinction between current and planned features.

## Contributions

- Write code, researcher interfaces, logs, errors, configuration keys,
  documentation, commits and PRs in English. Participant text follows the
  study protocol.
- Discuss major design changes before implementation. Describe the affected
  workflow, alternatives, trade-offs and compatibility implications.
- Start focused branches from updated `dev`. Use Conventional Commits and
  target `dev` for feature PRs. Reserve `master` for stable releases.
- Give each commit one purpose that reviewers can verify and revert as a unit.
  Keep the change with its required caller updates, tests and fixtures.
  Separate unrelated cleanup, formatting and refactors from behavior changes.
- Review the staged diff and run relevant checks before each commit. Keep
  intermediate commits working. One commit is enough for a single focused PR.
- Summarize the motivation, behavior changes, checks and limitations in the PR.
- Leave merges for explicit maintainer approval.

## Scope and verification

- Trace affected callers, models, UI, examples and tests before editing.
  Check both ends of HTTP and WebSocket changes, including field names,
  types, units and optional values.
- Prefer existing Python, FastAPI and vanilla JavaScript patterns.
- Keep modules focused. Review Python and JS files over 300 lines, HTML
  over 350, CSS over 500 and functions over 50. Split by responsibility
  when it improves readability. Exclude generated files and data.
- Focus automated tests on core workflows and safety-critical behavior.
  Before adding a test, inspect existing coverage. Reuse an existing test
  when it already covers the change, or extend it for related cases.
  Add a separate test only for a distinct, important scenario.
- For minor edits, run relevant existing checks or verify the change directly.
  Avoid dedicated tests for cosmetic changes or implementation details.
- Simulate equipment in automated tests. Keep physical devices disconnected
  from test code. Distinguish simulated checks from hardware validation.
- Use uv for dependency management. Check metadata changes with
  `uv lock --check`. Keep documentation aligned with supported features.

## Configuration and reproducibility

- Keep installation settings in local `.env` files. Document supported keys
  with nonsecret examples in `.env.example`. Never publish credentials.
- Keep reusable protocols in JSON. Keep `default_config.json` as a reference.
  Local operator settings belong under ignored `protocols/local/`.
- Keep session data out of Git. When adding session exports, record software
  and device versions, seed, realized trial sequence and event sources.
  Distinguish scheduled events, issued commands and measured onsets.

## Scientific behavior

- Preserve the reference protocol, including participant wording, trigger
  codes, randomization, timing, pause and cancellation behavior during refactors.
- Keep condition identifiers independent of participant language. Make
  participant instructions configurable in new protocols.
- Specify physical units, coordinate frames and timestamp origins.
- Isolate vendor code in adapters as hardware support evolves. Preserve
  device-specific validation, calibration and interlocks. Distinguish missing
  navigation data from a valid off-target reading.
- Characterize existing behavior before refactoring. Check seeded sequences,
  legacy protocol loading and marker mappings with representative fixtures.

## Extending NeuroTask

- Keep paradigm rules separate from shared execution and stimulus rendering.
  Reuse stimulus types across paradigms. Keep TMS and navigation optional
  for EEG-only protocols.
- Keep manufacturer APIs and connection parameters inside device adapters.
  Model capabilities supported by actual integrations. Avoid assuming all
  stimulators support software intensity control or all trackers provide pose.
- Keep device configuration, connection and arming separate. A saved setting
  must never initiate stimulation. Report missing required capabilities
  before a run and handle loss of required navigation explicitly.
