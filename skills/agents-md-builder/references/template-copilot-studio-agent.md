# Template: Copilot Studio agent repository

Use when the repo contains `agent.mcs.yml`. Document the agent's purpose, sync workflow, and approval rules. This template is for repository instructions, not for editing the agent YAML.

Check the [Copilot Studio CLI reference](https://learn.microsoft.com/power-platform/developer/cli/reference/copilot) against the version the repo uses. `pac copilot pull` and `pac copilot push` run in an initialized or cloned workspace and read the target from workspace metadata. Push updates the draft in the connected environment; publish is a separate operation.

```markdown
# AGENTS.md

<One-sentence purpose of this Copilot Studio agent and who it serves.>

## Commands

- Validate locally: `<repository YAML or schema check, if configured>`
- Sync before editing: `pac copilot pull` from the agent workspace.
- Update the approved development draft: `pac copilot push` from that workspace.
- Publish a draft: `pac copilot publish --bot <agent-schema-name> --environment <environment-url>` only through the approved release process.

## Stack

- Copilot Studio agent files with Power Platform CLI (`pac`) <pinned version, if any>.
- Environment and agent selection: <where maintainers verify the target without exposing IDs>.
- Workflow roles: <project's design, authoring, management, and testing roles or sub-agents, if configured>.

## Boundaries

- Always: use the repository's validation workflow and confirm the workspace target before syncing.
- Ask first: push to a shared environment, publish a draft, or add connectors subject to data loss prevention (DLP) policies.
- Never: hand-edit platform-managed component identifiers or commit secrets and live connection details.

## Testing

- <Local schema checks and the approved development test chat or in-product evaluations.>

## References

- Read `agent_docs/topics-conventions.md` before editing topic YAML.
- Read `agent_docs/knowledge-sources.md` before adding a knowledge source.
- Read `agent_docs/connectors-and-actions.md` before adding an action or connector.
```
