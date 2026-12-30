---
name: agent-plugin-maintainer
description: "Initializes, validates, and maintains skills-first Agent Plugin packages using Agent Plugins 1.0.0. Use when creating or checking plugin.json, immediate skills/ discovery, optional mcp.json, extension namespaces, package paths, local package lifecycle scripts, or repository integration metadata. Do NOT use for authoring SKILL.md content (use skill-builder), implementing a plugin client, host deployment, broad repository migrations, marketplace publication, or GitHub writes."
metadata:
  client: portable
  version: "0.5.0"
---

# Agent Plugin Maintainer

Create and validate portable Agent Plugins packages without inventing client
metadata or modifying repository registration surfaces. Treat the live
[Agent Plugins specification](https://agent-plugins.org/specification) as the
normative source for the declared version. The bundled CLI validates 1.0.0
offline. If the target declares another version, use that version's schema
and validator rather than claiming conformance from these checks.

## Resolve one package root

Identify the exact plugin root containing `plugin.json`. Do not infer it from
the current directory or a marketplace entry. If multiple roots or target
installations are plausible, stop and report them.

Route skill content authoring to `skill-builder`. This workflow owns package
scaffolding and package-level conformance; it does not write or rewrite
authored skill instructions.

Identify whether the candidate includes only skills, optional MCP, or a
namespaced extension. Include only applicable manifest metadata, prefer
Semantic Versioning, and omit optional fields with no real value. Never
embed MCP configuration or override fixed discovery paths in `plugin.json`.

If the package lives in a repository with catalog or build automation, see
`references/repository-integration.md` to keep package and catalog metadata
consistent without assuming a universal registration mechanism.

## Initialize a skills-first plugin

The bundled CLI requires Python 3.11+ and the pinned packages in the plugin
root `requirements.txt`. Install those explicitly only when needed:

```powershell
python -m pip install --requirement "<plugin-root>/requirements.txt"
```

Preview initialization first:

```powershell
python "<plugin-root>/skills/agent-plugin-maintainer/scripts/plugin_maintainer.py" `
  init "<existing-parent>/<plugin-name>" `
  --name "<plugin-name>" `
  --description "<purpose>" `
  --dry-run
```

Review the JSON preview, exact target, generated `plugin.json` diff, and
`approvalHash`. Obtain approval for that plan, then repeat the same command
with `--approve "<approvalHash>"` instead of `--dry-run`. Do not change any
arguments. The parent directory must already exist. Initialization refuses
existing targets, stages the package beside the target, validates it, then
renames the stage into place. It creates only `plugin.json` and `skills/`;
`skill-builder` owns authoring each skill.

The approval hash is target-bound and consumed after successful creation. The
CLI stores approval state under the user's Copilot data directory, outside the
target package. If staging fails, the target remains unchanged and the
reservation is released; retry only after reviewing the plan again. The CLI
never invokes Git or GitHub operations.

## Check or validate a package

These commands are read-only:

```powershell
python "<plugin-root>/skills/agent-plugin-maintainer/scripts/plugin_maintainer.py" `
  check "<target-plugin-root>"

python "<plugin-root>/skills/agent-plugin-maintainer/scripts/plugin_maintainer.py" `
  validate "<target-plugin-root>"
```

Both print structured JSON. Exit code `0` means no blocking findings; `2`
means the package has conformance errors; `1` means the operation was blocked
by an invalid target, approval, or local prerequisite. Warnings do not imply
runtime conformance.

The validator checks:

- canonical Agent Plugins v1.0.0 manifest schema and semantic package name;
- immediate `skills/<name>/SKILL.md` discovery and Agent Skills frontmatter;
- resolved package containment for fixed locations and discovered skills;
- optional root `mcp.json`, version pairing, server schemas, paths, URLs, and
  package-visible credential hazards; and
- known marketplace/client-discovery manifest paths for reporting only.

Marketplace and client-discovery references are never edited by these
commands. Agent Plugins v1 does not define a universal marketplace registry
or a `sync` operation, so do not add generated fields to `plugin.json` or
invent cross-client registrations. Review any reported references separately.

See `references/package-contract.md` when checking failure boundaries,
extensions, path rules, or what a static pass does not establish.

## Validation boundaries

- Missing `skills/` and `mcp.json` are valid optional component locations.
- A malformed root manifest blocks package conformance. A malformed skill or
  MCP server is reported at its component boundary; it does not hide other
  discovered components.
- A passing static check does not prove that a client installs the package,
  routes prompts to the intended skill, starts an MCP server, or enforces
  runtime authorization. Use `skill-release-gate` to define and report those
  host-specific checks.
- Never put secrets in plugin metadata, MCP headers, or MCP environment
  values. Agent Plugins defines no portable secret-reference mechanism.
- Do not add an upgrade/sync command unless a real, package-owned derived file
  requires it. Preserve authored files and fail closed on drift or ambiguity.
