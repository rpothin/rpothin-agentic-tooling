---
name: skill-release-gate
description: "Reviews Agent Skill and Agent Plugin release readiness using structural validation, evidence traceability, host behavior, workflow security, and provenance. Use when assessing a candidate package, preparing a release checklist, or reporting readiness gaps. Do NOT use for authoring skill content, changing the candidate, publishing releases, or running protected model trials."
metadata:
  client: portable
  version: "0.5.0"
---

# Skill Release Gate

Assess one exact Agent Skill or Agent Plugin candidate. Read and report
evidence; do not change files, install tools, access credentials, publish,
tag, push, or invoke protected model activity.

## Resolve the release unit

Identify the exact package or skill root, version, source revision (when
available), intended host, and release claim. For an Agent Plugin, resolve the
root `plugin.json` and immediate children of `skills/`. Never infer the
candidate from a marketplace entry or a similarly named installed copy.

Record required checks from the project's own release policy. Do not invent
universal behavioral or host checks: Agent Plugins defines package structure,
not a universal marketplace, installer, runtime, or release process.

## Build an evidence ledger

Run only checks already available and authorized for the candidate. Use
read-only commands where possible. Mark each applicable check `PASS`, `FAIL`,
`BLOCKED`, or `NOT RUN`; use `NOT APPLICABLE` only with a reason.

For Agent Plugin structure, run the bundled
`agent-plugin-maintainer/scripts/plugin_maintainer.py validate <package-root>`
when available. Run `skill-builder/scripts/validate_skill.py <skill-root>` for
each changed bundled skill, plus the package's deterministic tests and
repository checks. A validator's successful exit does not prove client
discovery or task behavior.

Separate evidence into:

- **Structure:** schemas, fixed component locations, immediate skill
  discovery, frontmatter, path containment, and optional MCP configuration.
- **Deterministic checks:** repository tests and repeatable assertions with
  explicit expected outputs.
- **Behavior:** representative positive, negative, edge, and approval-order
  tasks, if the release claim depends on agent behavior. Choose a suitable
  runner separately; this plugin does not install or require one.
- **Host:** fresh-session discovery, routing, installation lifecycle, MCP
  startup, and authorization, only for surfaces the package declares.
- **Security and provenance:** workflow permissions, credential handling,
  artifact hygiene, exact source revision, and archive attestation.

See `references/release-checklist.md` for evidence and security controls. See
`references/host-validation.md` when a real client/runtime claim is in scope.

## Keep claims proportional to evidence

- Static conformance is not behavioral evidence.
- A mock or deterministic check is not proof of real model behavior.
- A successful model run is not proof of a hard spend cap.
- A receipt cannot prove its own assertions; verify its independent provenance
  and the actual source of any security or enforcement claim.
- A missing optional Agent Plugin component is not a failure. A malformed
  present component fails its own boundary without hiding unrelated valid
  components.
- Do not require an evaluation backend where the release policy does not
  require behavioral evidence. Report an unrun check rather than implying it
  passed.

## Decide and report

Use `READY` only when all required checks pass. Use `NOT READY` when required
checks fail. Use `BLOCKED` when a required check cannot be performed safely or
its evidence cannot be verified. An optional or out-of-scope check may be
`NOT RUN` or `NOT APPLICABLE` with a short reason.

Report the candidate identity and a compact evidence table:

| Check | Status | Evidence | Gap or limitation |
| --- | --- | --- | --- |
| Package structure | PASS/FAIL/BLOCKED/NOT RUN | command and result | exact finding |
| Skill validation | PASS/FAIL/BLOCKED/NOT RUN | paths and result | exact finding |
| Deterministic tests | PASS/FAIL/BLOCKED/NOT RUN | runner and result | exact finding |
| Behavior | PASS/FAIL/BLOCKED/NOT RUN/NOT APPLICABLE | task set and evidence | what was not established |
| Host checks | PASS/FAIL/BLOCKED/NOT RUN/NOT APPLICABLE | host/version and evidence | exact limitation |
| Security and provenance | PASS/FAIL/BLOCKED/NOT RUN | policy and source identity | exact limitation |

End with one decision: `READY`, `NOT READY`, or `BLOCKED`, and state which
required evidence is absent. Route content changes to `skill-builder` and
package changes to `agent-plugin-maintainer`; do not apply them in this gate.
