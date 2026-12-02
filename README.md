# Recurring Reminders

Recurring Reminders is an early Home Assistant custom integration. You can
create named Reminder devices and associate each with another Home Assistant
device. This association is configuration only: reminders do not yet run.

## Installation and setup

You need a running Home Assistant 2026.11 or later, which includes the
[Marketplace](https://www.home-assistant.io/integrations/marketplace/). Nothing
else needs to be installed. Older versions can use HACS with the same
repository.

1. Go to **Settings > Marketplace** (administrators only) and accept the
   warning.
2. Select **Add from link**, enter `AndresDuran53/recurring-reminders`, and
   select **Add**. Adding a custom repository requires connecting a GitHub
   account; the Marketplace guides you through it.
3. Open **Recurring Reminders** in the Marketplace list and select **Install**.
4. Restart Home Assistant if the Marketplace asks you to.
5. In **Settings > Devices & services**, add the **Recurring Reminders**
   integration. Enter a name and select an existing Home Assistant device for
   the first Reminder.
6. Open the integration entry to add, edit, or remove individual Reminders.
   The device selection can be changed when editing a Reminder.

To install without the Marketplace, copy `custom_components/recurring_reminders` into
your Home Assistant configuration directory's `custom_components` directory
and restart Home Assistant.

The integration creates one Home Assistant device per Reminder. Selecting a
device does not control it or create an automation. Scheduling, repetition,
notifications, actions, and termination are not implemented.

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
not yet schedule Reminders or execute actions.**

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

### Disposable Home Assistant test instance

To test installing the integration the way users do, run a throwaway Home
Assistant container with [`scripts/dev-ha.sh`](scripts/dev-ha.sh). It needs
Docker usable by your user and keeps all state in the git-ignored `.dev/`
directory.

```shell
scripts/dev-ha.sh up        # start http://localhost:8123 (HA_TEST_PORT to change)
```

Complete Home Assistant onboarding in the browser, then optionally save that
state:

```shell
scripts/dev-ha.sh snapshot  # optional: save the post-onboarding state
```

Install the integration through the Marketplace as described in
[Installation and setup](#installation-and-setup). To retry from a clean state:

```shell
scripts/dev-ha.sh reset     # wipe, restore the snapshot if any, and start again
scripts/dev-ha.sh logs      # follow container logs
scripts/dev-ha.sh down      # remove the container, keep the state
scripts/dev-ha.sh destroy   # remove the container and all of .dev/
```

The container uses a published port rather than host networking, so it can run
next to another Home Assistant instance if the ports differ. The default
`stable` image must be 2026.11 or later to include the Marketplace. Adding the
repository needs a GitHub account to authorize, and the Marketplace downloads
the published repository, not your local working tree.

Tests use Home Assistant's pytest fixtures and exercise the integration through
Home Assistant. Custom integrations ship completed translations in
`custom_components/recurring_reminders/translations/en.json`; this project
does not use `strings.json`.

## Repository publication checklist

Before considering a release or Marketplace listing:

- Confirm the repository is public at
  `https://github.com/AndresDuran53/recurring-reminders`.
- Set a repository description and relevant topics, enable issues, and enable
  private vulnerability reporting.
- Run the CI, hassfest, and HACS validation workflows successfully.
- Publish a GitHub release whose tag matches the integration manifest version.
- Submit the repository to the HACS default catalog when the project is ready.

Passing repository checks does not mean scheduling or action execution is
implemented.

## References

- [Home Assistant integration architecture](https://developers.home-assistant.io/docs/architecture_index/)
- [Integration manifest](https://developers.home-assistant.io/docs/creating_integration_manifest/)
- [Config entries and flows](https://developers.home-assistant.io/docs/config_entries_config_flow_handler/)
- [Entity conventions](https://developers.home-assistant.io/docs/core/entity/)
- [Integration testing](https://developers.home-assistant.io/docs/core/integration/testing/)
- [HACS integration requirements](https://www.hacs.xyz/docs/publish/integration/)
