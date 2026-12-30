# Template: Power Apps code app

Use when `power.config.json`, `@microsoft/power-apps`, or deployment scripts identify a Power Apps code app. Verify the frontend stack and connected data sources instead of assuming React, Vite, or Dataverse.

Check whether the repo uses the [npm-based Power Apps CLI](https://learn.microsoft.com/power-apps/developer/code-apps/reference/cli) (`pa app push`) or the [older Power Platform CLI](https://learn.microsoft.com/power-platform/developer/cli/reference/code) (`pac code push`). Use the project's configured command; do not switch it during instruction authoring.

```markdown
# AGENTS.md

<One-sentence purpose of the code app.>

## Commands

- Lint changed files: `<repository's lint command>`
- Test one component: `<repository's focused test command>`
- Typecheck and build: `<configured project commands>`
- Publish: `<repository's approved command or pipeline, after target confirmation>`

## Stack

- UI: <framework, build tool, and versions>.
- Runtime and CLI: <Power Apps SDK version and CLI used by the repository>.
- Data access: <configured data sources and location of generated models and services>.

## Boundaries

- Always: add data sources with the configured CLI or repository tooling; keep generated models separate from authored UI.
- Ask first: add a connector, change the target environment, or publish to a shared environment.
- Never: hand-edit generated connector models or commit secrets or live connection identifiers.

## Testing

- <Unit and component test runner, one focused invocation, and available fixtures.>

## References

- Read `agent_docs/adding-a-data-source.md` before wiring a new table or connector.
- Read `agent_docs/deploy.md` before publishing to a shared environment.
```
