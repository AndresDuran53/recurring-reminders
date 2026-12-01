# Recurring Reminders: technical reference

This document is the technical source of truth for project goals, proposed
architecture, current implementation, Home Assistant constraints, and open
design decisions. It is intentionally compact and does not duplicate generic
Home Assistant documentation.

## Status and scope

**Implemented:** one integration config entry manages Reminder config
subentries. Users create a named Reminder and select an existing Home Assistant
device, add more Reminders, and edit or remove them independently. Each
subentry registers a distinct Home Assistant device. The selected device ID is
stored as configuration and is not acted upon.

**Not implemented:** scheduling or recurrence, action execution, condition
evaluation, persistent runtime state, runtime coordination, and entities.
Configuration is persisted by Home Assistant; it does not yet produce reminders.

## Current product brief

This is the project's current official product summary, subject to change. It
guides product documentation, but it does not describe implemented behavior or
settle the technical design.

- A **Reminder** is intended to be an independently configurable Home
  Assistant device. A single integration manages multiple Reminders.
- Each Reminder has a name, configured Home Assistant actions or targets, a
  weekly schedule, optional repetition, and termination conditions.
- The schedule selects days of the week and an execution time in 5-minute
  increments.
- Repetition is optional. When configured, the action repeats at an interval
  in multiples of 5 minutes until a termination condition is met. The
  interval's allowed range is not specified.
- The default termination condition is that the `repeat_status` boolean is
  turned off. The medication example expects acknowledgment to stop repeating;
  whether acknowledgment is this default, a separate condition, or an explicit
  control is not specified.
- Action examples include a Home Assistant action or script, a notification
  target such as a connected phone, and a media player configured for TTS.
  These are examples, not a finalized configuration schema.
- The goals are simplicity, flexible schedules and intervals, native use of
  Home Assistant functionality, reuse of one integration for multiple
  Reminders, and extensibility to household, maintenance, and other scheduled
  tasks. It should reduce the need to build separate automations for simple
  recurring work.

### Example use cases

- **Medication:** Run a Reminder at 9:00 AM on selected days. Its action could
  send a phone notification or use a media player configured for TTS. Optional
  repetitions continue until the task is acknowledged or another configured
  termination condition is met.
- **Pet feeding:** Use the same schedule-and-repeat mechanism for feeding
  prompts, stopping when the task is acknowledged or its termination
  condition is satisfied.

These examples describe intended configuration, not built-in templates or
working behavior.

Earlier project requirements also called for pause, resume, snooze, reset, and
persistent reminder state. The current brief does not mention these features,
but does not explicitly remove them. Preserve them as previously requested
requirements and consult the owner before changing their scope or semantics.
None is implemented.

## Codebase navigation

| Location | Responsibility today |
| --- | --- |
| `custom_components/recurring_reminders/manifest.json` | Domain metadata, Marketplace links, category, and config-flow declaration. |
| `__init__.py` | Registers Reminder devices and synchronizes them with subentries. |
| `config_flow.py` | Creates the integration and its first Reminder; adds and reconfigures Reminders. |
| `const.py` | Integration domain and Reminder subentry type. |
| `translations/en.json` | Complete English translation for the custom integration. |
| `brand/` | Home Assistant integration icon and logo. |
| `tests/test_config_flow.py` | Exercises creation, editing, validation, and removal. |
| `tests/test_init.py` | Exercises setup, reload, and entry removal. |
| `pyproject.toml`, `requirements-dev.txt` | Pytest/Ruff configuration and dev dependencies. |
| `.github/workflows/ci.yml` | Ruff, pytest, and hassfest validation. |
| `.github/workflows/validate.yaml` | HACS repository validation. |
| `README.md` | Project introduction, development quick start, publication notes. |
| `AGENTS.md` | Concise project-specific coding-agent context and navigation. |

Files such as `scheduler.py`, `reminder.py`, `coordinator.py`, `sensor.py`,
`switch.py`, and `button.py` do not yet exist. Add them only when their
responsibilities and interfaces are justified; do not create empty shells.

## Proposed architecture

**Status: future components are proposals, not implemented or validated.**
Keep Home Assistant integration concerns separate from reminder policy, and
avoid additional layers until needed.

| Component | Proposed responsibility | Current status |
| --- | --- | --- |
| Integration lifecycle | Load an entry, initialize any future runtime, and release resources on unload. | Setup registers devices; an unload-owned listener updates them when subentries change. No platforms or runtime resources exist. |
| Configuration | Collect and validate each Reminder's name, action targets, schedule, repetition, and termination conditions through supported Home Assistant UI flows. | Name and one device reference are configured through the entry and subentry flows; other fields are absent. |
| Reminder model | Represent a reminder definition and domain state without Home Assistant I/O or timer resources. | Absent. |
| Scheduler | Determine due instants from the weekly schedule and optional repeat interval, then notify runtime; do not execute actions or own termination policy. | Absent; time-zone, DST, and missed-run semantics are unresolved. |
| Runtime | Coordinate due work, lifecycle policy, conditions, action attempts, and startup/shutdown. | Absent; whether it belongs in a dedicated manager or a module named `coordinator.py` is unresolved. |
| Home Assistant adapters | Validate/invoke configured actions or targets and evaluate termination conditions using supported APIs. | Absent; exact action/condition formats and APIs require future verification. |
| Persistence | Store persistent reminder state and handle schema evolution; keep tasks and timers ephemeral. | Home Assistant persists configuration subentries; runtime state and recovery remain unresolved. |
| Entity platforms | Expose the required state or controls on Reminder devices. | Devices are registered directly without entities; future entity types and whether `repeat_status` is an entity are unresolved. |

These are responsibility boundaries, not instructions to create one class or
file per row. A timer-driven runtime is not automatically a Home Assistant
`DataUpdateCoordinator`; use that abstraction only if its current purpose fits.

The owner chose centralized management in one integration instance. One
config entry holds one subentry per Reminder; the initial flow creates the
first, and the subentry flow adds or edits later Reminders. A stable subentry ID
identifies each device, independently of its name or selected device. The
device registry associates it with its subentry and cleans it up on removal.
Subentry titles are the Reminder names. A config-entry update listener updates
device names and registers newly added devices without reloading. The listener
is removed on unload.

Each Reminder stores one selected device-registry ID, not an action or a
device relationship such as `via_device_id`. New selections must exist, and a
Reminder cannot select itself. If a previously selected device is removed, its
ID remains stored and the Reminder can still load or be renamed; users can
select a replacement. No action or availability behavior is implied.

If the chosen design uses per-entry ephemeral runtime objects, use typed
`ConfigEntry.runtime_data`. Set up runtime resources before forwarding
platforms; register their cleanup with entry unload. Unload must stop
timers/listeners/tasks and unload forwarded platforms. Raise supported setup
errors rather than report success before the entry is ready.

## Repetition and termination

The current brief specifies a recurring action and a condition that stops it,
not a complete lifecycle state machine. A weekly schedule selects eligible
days and a time; an optional repeat interval controls further attempts. A
Reminder stops repeating when its termination condition is satisfied.

The default stop condition is `repeat_status` being off. The medication
example also establishes that acknowledgment is expected to stop repetition in
that use case. Do not assume acknowledgment is always completion or that it
maps to `repeat_status`; its relationship to the default and its UI/API
representation remain unresolved. The brief does not define whether a
Reminder's termination condition resets at the next scheduled day.

## Scheduling and time requirements

The product brief establishes a weekly schedule with selected weekdays, a
scheduled time, and 5-minute selection increments. Repetition is optional and
uses intervals in multiples of 5 minutes. Before claiming reliable recurrence,
define and test:

- How the weekly schedule uses time zones, and how daylight-saving gaps and
  repeated local times behave.
- The allowed interval range and how intervals interact with action duration,
  scheduled occurrences, and termination checks.
- Whether a new interval starts from the scheduled time or action completion,
  and how overlapping attempts for one Reminder are prevented or handled.
- What happens to overdue reminders after downtime or event-loop delays:
  catch up, run once, skip, or another explicit policy.
- How schedule edits affect an already pending occurrence.

Use timezone-aware values and deterministic time tests. Determine what must
be persisted for the chosen restart and missed-run behavior. Exact time
representation, interval bounds, scheduling mechanism, and missed-run policy
remain open; do not infer these from polling interval conventions.

## Actions and completion conditions

Actions are intended to be user-selected Home Assistant operations, not
arbitrary Python. The brief gives examples of actions, scripts, notification
targets, and media-player TTS. Define the accepted configuration, validation,
invocation, and error behavior against current Home Assistant APIs and
selectors. Consider invalid or removed targets, service errors, long-running
operations, and edits while work is pending.

Termination conditions should use a validated Home Assistant model. The brief
sets `repeat_status` off as the default stop condition but does not define how
users configure other conditions. Decide when to check (before/after actions,
on state changes, or a combination), how to handle unknown/unavailable entities
and invalidated references, and whether evaluation has side effects. Do not
execute arbitrary templates or code without an explicit, reviewed design.

If action attempts and their state are persisted, an action invocation and a
storage write cannot generally be committed atomically. A crash can leave
uncertainty whether an external action ran. Do not promise exactly-once
behavior without a mechanism that proves it; decide retry and
duplicate-side-effect behavior explicitly. Do not register an integration
action merely to run a Reminder's configured action. Home Assistant's UI calls
services "actions"; its Python APIs still use service-call terminology.

## Persistence and recovery

Home Assistant persists Reminder names and selected device IDs as subentry
configuration. The earlier project requirements also called for persistent
reminder state. The current brief does not specify which runtime state survives
a restart, or how recovery works. Clarify those details with the owner before
choosing runtime storage or promising specific recovery behavior.

Keep durable state distinct from ephemeral tasks, timers, callbacks, and entity
objects. Use Home Assistant-supported storage after verifying its current API;
the official storage overview describes the versioned `Store` helper. Do not
use entity attributes or recorder history as authoritative state. Define schema
versioning, migration, write ordering, corruption behavior, and response to
write failures.

Open decisions include the source of truth, atomicity/consistency guarantees,
stored timestamps and attempt results, retry after restart, duplicate-action
risk, and cleanup when Reminders are removed.

## Home Assistant UX

Provide UI-based configuration for independent Reminder devices and clear,
localized state or controls, but avoid unnecessary entities. The brief names
`repeat_status` as a boolean stop condition; it does not define its entity
platform or whether users can control it directly.

Choose future entity types/count and stable unique IDs from the UX and runtime
model. Use appropriate Home Assistant platform base classes and keep entity state
properties in memory with no I/O. Entities delegate state changes to runtime
policy rather than owning reminder logic.

## Engineering constraints and validation

- Follow current Home Assistant conventions and public APIs. Recheck API
  details against official documentation and the project's explicitly declared
  support range.
- Preserve async event-loop safety. Use async APIs in the loop, thread-safe
  scheduling at thread boundaries, and async/executor alternatives for
  blocking work. Clean up entry-owned resources on unload.
- Make configuration and runtime errors visible; avoid silent failures and
  success-shaped fallbacks. Isolate a reminder's error from unrelated reminders
  where the chosen model permits.
- Keep Python typed and changes focused. Add dependencies only when justified.
- Test behavior through Home Assistant's public config-entry, entity, service,
  and registry interfaces. Use direct unit tests only for isolated policy.
- Custom integrations ship complete strings in `translations/en.json`, not
  `strings.json`.
- For code changes, run focused tests, `ruff check .`, and `ruff format --check
  .`. The configured full test command is `pytest`.

The current dev dependency pins `pytest-homeassistant==2026.11.3` (which pins
Home Assistant) and CI uses Python 3.14. These are tooling targets, not a
declared compatibility policy. No minimum Home Assistant version is declared;
set supported Home Assistant and Python ranges before advertising
compatibility.

## Decisions and open questions

The entry/subentry topology described above is the initial implementation
decision; the other boundaries remain proposals. Before implementing future
reminder behavior, resolve at least:

1. Supported Home Assistant and Python versions.
2. Which entities and controls, if any, each Reminder needs.
3. Weekly schedule timezone/DST behavior, repetition interval bounds, and
   downtime/missed-occurrence policy.
4. Action and condition schemas, validation, evaluation timing, and failure
   behavior, including the relationship between acknowledgment and
   `repeat_status`.
5. What reminder state persists and how restart recovery, crash consistency,
   migrations, and retry/deduplication work.
6. Minimal user-facing entities and controls, including the representation of
   `repeat_status`, and their stable identity.
7. The scope and semantics of the previously requested pause, resume, snooze,
   and reset capabilities, which the current brief does not mention.
8. Operational error visibility, retry policy, and per-reminder isolation.

When a consequential choice is made, discuss it with the project owner and add
a concise ADR under `docs/decisions/` only if a durable record is useful. A
proposal does not become an accepted decision merely by appearing here.

## Official references

- [Building Home Assistant integrations](https://contributors.home-assistant.io/core/integrations/)
- [Config entries and lifecycle](https://contributors.home-assistant.io/core/integrations/config-entries/)
- [Config flows](https://contributors.home-assistant.io/core/integrations/config-flow/)
- [Config subentries](https://contributors.home-assistant.io/core/integrations/subentries/)
- [Integration manifest](https://contributors.home-assistant.io/core/integrations/manifest/)
- [Entities](https://contributors.home-assistant.io/core/entities/entity-class/)
- [Integration testing](https://contributors.home-assistant.io/core/development/tests/)
- [Registries and storage](https://contributors.home-assistant.io/architecture/core/registries/)
- [Thread safety](https://contributors.home-assistant.io/core/internals/thread-safety/)
- [Blocking operations](https://contributors.home-assistant.io/core/internals/blocking-operations/)
