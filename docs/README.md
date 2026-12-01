# Project documentation

[`project-documentation.md`](project-documentation.md) is the single technical
reference for Recurring Reminders: current implementation, requirements, proposed
architecture, Home Assistant boundaries, and unresolved decisions. It labels
implemented facts separately from proposals. Update it when implementation
changes those facts; do not create an ADR for a proposal.

No Architecture Decision Records have been accepted yet. When a material
decision merits a durable record beyond the technical reference, record its
context, alternatives, decision, status, and consequences in a numbered Markdown
ADR under `docs/decisions/`, then link it from the technical reference.

The root [`AGENTS.md`](../AGENTS.md) is the project-specific coding-agent
context; `.github/copilot-instructions.md` holds personalizable general agent
preferences; `.github/skills/ub-mode/SKILL.md` provides an optional, general
engineering workflow. These files have distinct roles and should point here
instead of duplicating technical design. The current VS Code Copilot
instructions reference lists root `AGENTS.md` as a supported project
instruction format; actual discovery and precedence depend on the selected
agent harness, so this is not a guarantee of identical behavior across tools.

## Official references

- [Home Assistant integration architecture](https://contributors.home-assistant.io/core/integrations/)
- [Config entries and lifecycle](https://contributors.home-assistant.io/core/integrations/config-entries/)
- [Config flows](https://contributors.home-assistant.io/core/integrations/config-flow/)
- [Entity conventions](https://contributors.home-assistant.io/core/entities/entity-class/)
- [Integration tests](https://contributors.home-assistant.io/core/development/tests/)
- [Manifest reference](https://contributors.home-assistant.io/core/integrations/manifest/)
- [Data storage overview](https://contributors.home-assistant.io/architecture/core/registries/#storage)
- [Async thread safety](https://contributors.home-assistant.io/core/internals/thread-safety/)
- [Blocking operations](https://contributors.home-assistant.io/core/internals/blocking-operations/)
- [VS Code custom instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions)
- [VS Code Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills)
- [Agent Skills specification](https://agentskills.io/specification)
- [GitHub Copilot customization formats](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)
