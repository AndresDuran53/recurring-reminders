# Recurring Reminders

## Project context

Recurring Reminders (`recurring_reminders`) is an early Home Assistant custom
integration. Its current, revisable product brief describes multiple
independently configured Reminder devices, each with a weekly schedule,
configured Home Assistant actions or targets, optional repetition in
5-minute steps, and termination conditions. Repeating defaults to stopping
when `repeat_status` is off. The integration currently creates named Reminder
devices with a stored device reference only; scheduling and action behavior
do not exist yet. Do not imply otherwise.

Read [the technical documentation](docs/project-documentation.md) before
designing or implementing reminder behavior. It distinguishes observed
implementation from proposals and unresolved questions. Do not silently
promote a proposal into a decision; discuss material architectural changes and
update the technical documentation when implementation makes it stale.
Previously requested capabilities not mentioned in the current brief are not
automatically removed; consult the owner before changing their scope.

## Current code map

| Path | Current responsibility |
| --- | --- |
| `custom_components/recurring_reminders/manifest.json` | Integration metadata, Marketplace links, and config-flow declaration. |
| `custom_components/recurring_reminders/__init__.py` | Registers and synchronizes Reminder devices. |
| `custom_components/recurring_reminders/config_flow.py` | Integration and Reminder subentry flows. |
| `custom_components/recurring_reminders/const.py` | Integration domain and subentry type. |
| `custom_components/recurring_reminders/translations/en.json` | Complete English strings for the custom integration. |
| `custom_components/recurring_reminders/brand/` | Integration icon and logo used by Home Assistant and Marketplace. |
| `tests/test_config_flow.py` | Exercises Reminder creation, editing, validation, and removal. |
| `tests/test_init.py` | Exercises entry setup, reload, and removal. |
| `pyproject.toml`, `requirements-dev.txt` | Pytest configuration, Ruff rules, and development dependencies. |
| `.github/workflows/ci.yml` | CI runs Ruff, pytest, and hassfest. |
| `.github/workflows/validate.yaml` | HACS repository validation. |
| `docs/project-documentation.md` | Technical requirements, proposed architecture, boundaries, and unresolved decisions. |

Home Assistant persists Reminder configuration in subentries. No scheduler,
runtime coordinator, persistent runtime state, options flow, or entity
platform exists.

## Development requirements

- Follow current Home Assistant public APIs and official developer guidance.
  Preserve async event-loop safety, config-entry lifecycle and unload behavior,
  entity conventions, translation patterns, and user data.
- Never perform blocking I/O or sleeps on Home Assistant's event loop. Check
  current API behavior and the project's target-version policy before relying
  on a Home Assistant API.
- Keep Python typed, dependencies justified, and changes within the requested
  scope. Do not infer a supported Python or Home Assistant range from the
  development dependency pin or CI interpreter.
- Add behavior tests through Home Assistant's public interfaces. Use the
  configured `pytest-homeassistant` tooling and follow official testing
  guidance.
- For a custom integration, keep the complete English translation in
  `translations/en.json`; do not add `strings.json`.
- For Python changes, run the focused tests and `ruff check .` plus
  `ruff format --check .`. For documentation-only changes, check local links,
  consistency, and proposal-versus-implementation wording.

Install development dependencies with
`python -m pip install -r requirements-dev.txt`; run the suite with `pytest`.

## Design and navigation

Consult `docs/project-documentation.md` for feature requirements, repetition
and termination, timing, persistence, Home Assistant integration patterns,
and open decisions. Its future component boundaries are proposals, not existing
modules or approved implementation choices. Keep that document the single
technical source of truth; update it when behavior or structure changes.

The root `README.md` is the project introduction and development quick start.
Use current official Home Assistant documentation linked from the technical
document rather than copying generic guidance into project files.
