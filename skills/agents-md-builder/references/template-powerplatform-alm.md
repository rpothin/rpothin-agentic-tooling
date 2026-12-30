# Template: Power Platform ALM

Use when the repo versions unpacked Power Platform solutions or promotes them through environment-specific pipelines. Verify which solution layout and [Power Platform CLI commands](https://learn.microsoft.com/power-platform/developer/cli/reference/solution) the repository actually uses.

```markdown
# AGENTS.md

<One-sentence purpose, such as maintaining solutions promoted through development, test, and production.>

## Commands

- Unpack a solution: `pac solution unpack --zipfile "<archive>" --folder "<solution-folder>"`
- Pack a solution: `pac solution pack --zipfile "<archive>" --folder "<solution-folder>"`
- Validate components: `<repository validation script or CI job>`
- Promote a solution: `<approved pipeline and its entry point>`

## Stack

- Power Platform CLI (`pac`) <pinned version, if any>.
- Solution source layout and layering: <managed, unmanaged, or both>.
- Pipeline runner: <the repository's CI or deployment service>.

## Boundaries

- Always: work in the unpacked solution source and let the pipeline produce deployment archives.
- Always: configure environment variables and connection references through approved per-environment settings.
- Ask first: modify promotion pipelines, change DLP policy references, or import to a shared environment.
- Never: hand-edit packed solution archives or commit credentials, live environment IDs, or live connection reference IDs.
- Never: rename solution or component schema names without a planned migration.

## Testing

- <Solution checker CI job and any tests for code components or custom plug-ins.>

## References

- Read `agent_docs/pipelines.md` before editing promotion pipelines.
- Read `agent_docs/environments.md` before changing deployment settings.
- Read `agent_docs/dlp-policies.md` before adding a connector.
```

`pac solution check` uploads a solution to the Power Apps Checker service. Treat it as a remote operation; use an approved CI job or obtain approval, rather than running it as a local check.
