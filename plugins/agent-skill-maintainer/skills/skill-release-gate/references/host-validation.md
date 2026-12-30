# Host and runtime validation

Host checks are separate from Agent Plugin structural conformance. Run them
only when the release claim includes client discovery, routing, lifecycle, or
runtime behavior. Record the exact client, version, operating system, package
source, candidate version, commands, and redacted evidence.

## Discovery and routing

- Start a fresh client session without an explicit package mount when that is
  the intended installation mode.
- Confirm the candidate is enabled exactly once and the expected skills are
  discovered.
- Exercise at least one positive trigger and a neighboring negative trigger
  for each skill in scope.
- Confirm a just-in-time reference resolves from the intended package.
- Repeat after a fresh session start; current sessions may retain previously
  loaded skill content.

## Lifecycle

Test install, upgrade, and rollback only in a disposable installation or
isolated account with a recovery path. Confirm the candidate version becomes
active, overlapping copies do not create ambiguous routing, and rollback
restores the previous known-good package. Never use the user's only active
installation as a destructive lifecycle test.

## MCP and client extensions

When root `mcp.json` exists, use a local mock or disposable server first.
Verify startup, protocol handshake, exposed tools, argument schema,
authorization boundaries, failure handling, timeout, and shutdown. Exercise
remote services only with explicit authorization and allowlists. Confirm
credentials do not enter transcripts, snapshots, or artifacts.

Validate namespaced client extensions in each declared target client. A
static manifest or parser check does not prove a client accepts or executes
that extension. If a declared runtime surface is not tested, report it as
`NOT RUN` or `BLOCKED` and limit the release claim accordingly.

Use `assets/host-smoke-matrix.yml` as a case template; replace placeholders
with the actual client and candidate. Do not treat the template itself as
evidence.
