# Recurring Reminders

Recurring Reminders is an early Home Assistant custom integration scaffold.
**It is not usable yet:** the configuration flow deliberately aborts and any
existing config entry fails setup. It is not ready to install or publish.

## Current product direction

The current, revisable product brief describes each **Reminder** as an
independently configurable Home Assistant device. A Reminder has a name, one
or more configured Home Assistant actions or targets, a weekly schedule, an
optional repeat interval, and termination conditions. One integration should
manage multiple Reminders.

The schedule selects days of the week and a time in 5-minute increments.
Repeating is optional; when enabled, the action repeats at a configurable
interval in multiples of 5 minutes until a termination condition is met. By
default, repeating stops when the `repeat_status` boolean is turned off.
Acknowledgment is an expected way to stop a medication reminder in the example
use case.

The goal is to make common recurring tasks easier than building separate
automations, while reusing Home Assistant actions and capabilities. It should
be flexible and reusable for household and maintenance tasks as well as
medication and pet-feeding reminders. For example, a medication Reminder could
run at 9:00 AM on selected days and repeat until acknowledged.

These are intended capabilities, not working features: **the integration does
not yet create Reminder devices or execute actions.**

The [technical documentation](docs/README.md) records this current brief,
implementation status, proposed architecture, and unresolved decisions. The
brief is authoritative for current product direction but may change; its
details must not be presented as implemented behavior or silently treated as
settled technical design.

## Development

The current test environment targets Python 3.14 and
`pytest-homeassistant==2026.11.3`. These are development targets, not a
declared compatibility range.

```shell
python -m pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest
```

Tests use Home Assistant's pytest fixtures and exercise the scaffold through
Home Assistant. Custom integrations ship completed translations in
`custom_components/recurring_reminders/translations/en.json`; this project
does not use `strings.json`.

## Repository publication checklist

The GitHub repository has not been created or published. Before considering a
release or Marketplace listing:

- Create the public repository at
  `https://github.com/AndresDuran53/recurring-reminders`.
- Set a repository description and relevant topics, enable issues, and enable
  private vulnerability reporting.
- Run the CI, hassfest, and HACS validation workflows successfully.
- Publish a GitHub release whose tag matches the integration manifest version.
- Submit the repository to the HACS default catalog when the project is ready.

Passing repository checks does not make this scaffold functional. Do not
present it as usable until reminder behavior has been implemented and tested.

## References

- [Home Assistant integration architecture](https://developers.home-assistant.io/docs/architecture_index/)
- [Integration manifest](https://developers.home-assistant.io/docs/creating_integration_manifest/)
- [Config entries and flows](https://developers.home-assistant.io/docs/config_entries_config_flow_handler/)
- [Entity conventions](https://developers.home-assistant.io/docs/core/entity/)
- [Integration testing](https://developers.home-assistant.io/docs/core/integration/testing/)
- [HACS integration requirements](https://www.hacs.xyz/docs/publish/integration/)
