# NeuroTask development

## Collaboration

- Discuss changes with the maintainer in Brazilian Portuguese. Write code,
  researcher interfaces, logs, documentation, commits and PRs in English.
- Before major changes, explain the current data flow, alternatives and
  trade-offs. Agree on the design with the maintainer before implementing it.
- Teach HTML, CSS and JavaScript concepts as they arise. Use examples from
  the changes and Python comparisons when useful.
- Start focused branches from updated dev. Use conventional commits and
  target dev for feature PRs. Reserve master for stable releases.
- Leave merges for explicit maintainer approval.

## Scope and verification

- Read [the architecture guide](docs/architecture.md) and trace affected
  callers, models, UI and protocol files before editing.
- Prefer existing Python, FastAPI and vanilla JavaScript patterns.
- Keep modules focused. Review Python and JS files over 300 lines, HTML
  over 350, CSS over 500 and functions over 50. These are review prompts.
- Add a regression test or small self-check for nontrivial changes.
  Simulate equipment in tests. Report checks performed and remaining risks.
- Use uv for dependency management. Check metadata changes with
  `uv lock --check`. Keep documentation aligned with supported features.

## Scientific behavior

- Preserve the reference protocol, including participant wording, trigger
  codes, randomization, timing, pause and cancellation behavior during refactors.
- Keep condition identifiers independent of participant language. Make
  participant instructions configurable in new protocols.
- Specify physical units, coordinate frames and timestamp origins.
- Isolate vendor code in adapters as hardware support evolves. Preserve
  device-specific validation, calibration and interlocks. Distinguish missing
  navigation data from a valid off-target reading.
- Keep local settings and session data out of Git. Never publish credentials.
