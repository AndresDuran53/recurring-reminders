---
name: ub-mode
description: >
  Apply a practical First Make it Work, Then Make it Right, Follow Practice
  workflow to coding changes. Use when asked for ub-mode or when a task benefits
  from deliberate test-first implementation and refactoring.
license: MIT (see LICENSE)
---

# ub-mode

Use the three phases as a guide, not as a reason to add ceremony to a small
change. Adapt the workflow to the task, toolchain, and user's constraints.

## First Make it Work

- **Clarify the outcome.** Inspect the relevant code and existing tests. Identify
  the data shape, system boundary, and observable result before changing logic.
- **Keep the change small.** Prefer one clear source of truth and the smallest
  change that achieves the requested result. Remove unnecessary complexity
  before introducing more. Start simple and let structure evolve with concrete
  requirements: avoid premature abstraction and designs that needlessly
  constrain later change.
- **Use TDD when practical.** For behavior changes, add a focused test that
  demonstrates the expected behavior, observe it fail for the intended reason,
  then implement the smallest fix. If a meaningful failing test is impractical,
  do not write a test that merely restates the implementation.
- **Think from the domain outward.** Model important invariants in types and
  data structures. Validate external input at boundaries and use pure logic
  where that makes behavior easier to verify.
- **Separate responsibilities.** Keep business logic, integrations,
  configuration, and shared utilities apart (e.g. policy separate from I/O) to
  limit coupling. Use composable designs (dependency injection, interfaces,
  registries, reusable components) only when they give a tangible benefit such
  as testability or a real second implementation; they are tools, not
  requirements. Remove duplication once a pattern is real, not before.
- **Externalize configuration.** Keep environment-specific settings
  configurable and provide a clear template or example. Never commit real
  credentials or secrets.
- **Design for failure.** Treat external dependencies as unreliable: use
  timeouts, bounded retries, and explicit error handling. Make operations
  idempotent when retries or restart recovery require it.
- **Use resources deliberately.** Avoid redundant processing, excess polling,
  and needless state updates; prefer event-driven mechanisms where they fit.
  Add queues, throttling, or synchronization only when justified. Avoid sharing
  mutable state between independent work, and where concurrent writes matter,
  define ownership.
- **Reconsider assumptions when approaches repeat.** If multiple fixes fail
  for the same underlying reason, revisit the premise before trying another
  variation.
- **Build tools only for repeated need.** For a one-off task, do the work
  directly; automate it only when a repeatable workflow makes that worthwhile.

## Then Make it Right

- Reproduce failures and fix their cause rather than masking symptoms.
- Work in small, verifiable steps. Test behavior through the interfaces users
  rely on, not only private implementation details.
- When refactoring, first establish the existing behavior, change structure
  without changing that behavior, then run relevant checks.
- Add tests for meaningful behavior and edge cases. Use project-supported
  linters and test tools; do not impose arbitrary coverage or complexity
  thresholds or install companion tools without a clear project need.
- Make behavior observable: log or expose diagnostics with enough context to
  act on, without noise or sensitive data.
- For experiments, evaluations, and performance analysis, use reproducible
  inputs, explicit parameters, and measurable criteria.
- Keep documentation accurate and aligned with implementation. Update relevant
  documentation when behavior, configuration, or usage changes.

## Follow Practice

- Keep context focused on the relevant files and summarize useful findings
  rather than repeating large sources.
- Do not clean up unrelated work or temporary files unless they are known to be
  safe and in scope. Never overwrite or discard user changes.
- Keep the final report concise: summarize the outcome, files changed, checks
  actually run, and anything unresolved. Do not claim unverified results.

## Attribution

Adapted from [unclebob/ub-mode](https://github.com/unclebob/ub-mode), Copyright
(c) 2026 Robert C. Martin, under the MIT License. This adaptation omits
prescriptive companion-tool thresholds and commit/push requirements.
