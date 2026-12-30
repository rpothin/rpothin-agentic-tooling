# Agent Plugin package contract

## Normative references

- [Agent Plugins Specification](https://agent-plugins.org/specification) (the live page may describe a newer version)
- [Agent Plugins plugin schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)
- [Agent Plugins MCP schema](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json)
- [Agent Skills Specification](https://agentskills.io/specification)

The plugin schemas are bundled in the maintainer skill's `assets/` directory
so ordinary validation does not fetch a mutable network resource. The specification text is authoritative
when it adds semantic rules beyond a schema. Review schema/spec changes and
update the bundled snapshots deliberately.

## Package shape and discovery

The plugin root contains the required `plugin.json`. Agent Plugins 1.0.0
discovers only these portable components:

- `skills/<immediate-child>/SKILL.md`; it does not recursively search skills.
- Optional root `mcp.json`.

An absent fixed location is valid. A present location of the wrong filesystem
kind is a component error. Skills must satisfy the Agent Skills format; an
invalid skill is skipped without rejecting other components. Invalid MCP
configuration disables MCP while other component types continue loading;
invalid individual server entries are skipped independently.

`plugin.json` has a closed top-level shape. Its allowed fields are `$schema`,
`name`, `version`, `description`, `author`, `homepage`, `repository`,
`license`, `keywords`, and `extensions`. Under the v1.0.0 text, unknown
top-level fields are reported and ignored; a non-object `extensions` field is
also reported and ignored. Other manifest schema violations are fatal to the
plugin. Client-specific manifest data belongs under a reverse-domain
namespace in `extensions`; client-specific files belong in a top-level
directory with the exact namespace name. Use a stable, lowercase namespace
based on a domain under the owner's control. The core validator checks
reverse-domain namespace shape and extension object values but does not
validate private client semantics.

## Path and MCP safety

Any package file a client reads or executes must resolve within the real
plugin root. Reject escapes through symlinks, junctions, reparse points, or
traversal. Plugin-relative paths begin with `./`. A stdio command is one
executable token, never a shell command string. Stdio `cwd` is omitted, starts
with `./`, or is rooted at `${PLUGIN_ROOT}` / `${PLUGIN_DATA}`. The validator
can verify package-rooted paths; the client controls the actual data root.

Use `stdio` for bundled local executables and `streamable-http` for remote
services; use `sse` only for legacy compatibility. A bundled executable must
use a `./` command path; verify that any bare executable is available on the
intended host. Match the specification versions declared in `mcp.json` and
`plugin.json`. A version mismatch disables only MCP.

`${PLUGIN_ROOT}` identifies bundled package files; `${PLUGIN_DATA}` identifies
client-managed writable state. The client expands these placeholders once
only in stdio `args`, `env` values, and `cwd`, never in `command`, URLs, or
headers. Do not set either reserved variable in `env`. Keep explicit `cwd`
inside the root it selects. An empty `mcpServers` object is valid.

Remote MCP URLs must be absolute HTTP(S), contain no user information or
fragment, and use HTTPS except for loopback. MCP headers are visible package
data. Do not embed credentials in `headers` or `env`; authorization is
client-managed. A static check does not start servers or verify handshake,
tool allowlists, or authorization.

## Registration and runtime boundaries

The validator reports known marketplace/client-discovery manifest paths
near the package. It does not read or rewrite their contents, and those files
are not part of the Agent Plugins core specification. Client install,
upgrade, rollback, routing, MCP authorization, and release provenance need
separate host-specific evidence. Report those checks as `NOT RUN` or
`BLOCKED` when they were not performed.
