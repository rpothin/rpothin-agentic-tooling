---
name: agents-md-builder
description: >-
  Authors, improves, or audits repository instructions for coding agents.
  Use when asked to create, scaffold, shorten, or audit AGENTS.md, CLAUDE.md,
  or .github/copilot-instructions.md, or to give a coding agent repository-specific
  onboarding guidance. Do NOT use for general documentation, CI workflows,
  Copilot Studio agent YAML, or Agent Skill authoring.
metadata:
  client: portable
  version: "1.0.0"
---

# AGENTS.md Builder

Write lean, repository-specific instructions grounded in the actual tooling and the maintainer's constraints.

## Scope

- Author an instruction file, improve an existing one, or audit it without editing. For a new file, default to root `AGENTS.md` unless the user asks for a host-specific format.
- For Copilot Studio agent YAML (`agent.mcs.yml`), use the project's Copilot Studio tooling or sub-agents if available. For `SKILL.md` packages, use `skill-builder` from the `agent-skill-maintainer` plugin if available. Neither is required to use this skill.

## Workflow

### 1. Select the mode and target

Check for `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md`, including applicable scoped instructions for monorepo work. State the mode and target in one sentence:

- **Bootstrap:** No applicable instruction file exists. Create the requested format, or `AGENTS.md` at the root by default.
- **Improve:** Update the requested existing file in place; preserve verified project rules.
- **Audit:** Review an existing file without editing, regardless of its format.

If only a host-specific file exists, use it for improvement or audit. Do not create a competing file, migrate formats, or add symlinks without approval. When multiple files apply, check how the target host loads them and flag conflicting rules.

### 2. Discover repository facts

Start with targeted reads of existing instructions, manifests, lockfiles, tool version files, and CI. Read a referenced script only to resolve a specific command or prerequisite. Do not turn a directory inventory into instructions.

- Node: `package.json`, `packageManager`, `engines`, the lockfile, and workspace config.
- Python: `pyproject.toml`, `.python-version`, dependency files, and the lockfile.
- Go, Rust, JVM, or infrastructure: use the corresponding manifests and version pins.
- CI: confirm exact build, test, and lint commands and how they are invoked. Prefer a verified file-scoped command when available; record full-suite checks when CI or the project requires them.
- Monorepos: identify package-local workflows and use root instructions for shared rules. Verify how the target host combines root and nested files.

### 3. Ask only about missing, consequential rules

Use the client's question mechanism or ask in chat. Ask targeted questions about the project's purpose, prohibited changes, approvals, hard-won gotchas, or the default package. Skip questions the repo already answers. Do not guess commands, versions, or approval rules.

### 4. Draft and self-audit

Select one reference template below for scaffolding. Use only sections supported by real facts, in this order: purpose, commands, stack and version pins, boundaries, testing, nonstandard Git workflow, and pointers to longer docs.

- Aim for under 100 lines; keep it under 300. Use `Always`, `Ask first`, and `Never` for actionable boundaries.
- Put exact commands and necessary flags early. Record version constraints only where verified. Do not invent defaults or add flags just to satisfy the template.
- Describe capabilities; use stable paths for commands, exclusions, and links, not file-and-line navigation.
- Omit generic advice, linter rules, task logs, and duplicated snippets. Link to existing long-form docs with a condition for when to read them.
- Treat template commands as examples to verify, not actions to run. Do not deploy, publish, connect to environments, or run commands that change shared state while drafting.

See [the checklist](references/checklist.md) when drafting or self-auditing. See [anti-patterns](references/anti-patterns.md) when auditing or reducing a bloated file.

### 5. Deliver

- **Bootstrap or improve:** Show the proposed scope if approval is needed, then write only the requested file. Offer compatibility work separately if the target clients need it.
- **Audit:** Return findings grouped by severity with concrete replacement text. Leave the working tree unchanged.

Stop after delivering the requested file or report. Do not change CI, application code, or other docs as a side effect.

## References

- Read [cross-tool compatibility](references/symlinks.md) when the user wants more than one client to consume the same instructions.
- Use the [Copilot Studio template](references/template-copilot-studio-agent.md) when the repo contains `agent.mcs.yml`.
- Use the [Power Apps code app template](references/template-powerapps-codeapp.md) when `power.config.json` and code app tooling indicate a Power Apps code app.
- Use the [Power Platform ALM template](references/template-powerplatform-alm.md) when the repo manages unpacked solutions or promotes them through environments.
- Use the [integration-patterns template](references/template-integration-patterns.md) for a docs-heavy pattern library.
- Use the [generic template](references/template-generic.md) when no domain template fits.
