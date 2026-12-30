# Release evidence and security checklist

Use this checklist only after the exact candidate and project release policy
are known. The Agent Plugins specification defines portable package
conformance; it does not define behavioral quality bars, client installation,
marketplace publication, or a universal release process.

## Structure and deterministic checks

- Validate root `plugin.json` against its declared Agent Plugins schema.
- Check only fixed component locations: immediate `skills/<name>/SKILL.md`
  children and optional root `mcp.json`.
- Validate each changed skill's frontmatter and package layout with the
  repository's skill validator.
- Check every package-relative path for traversal and symlink, junction, or
  reparse-point escape.
- Validate MCP server entries independently; confirm server failures do not
  suppress unrelated valid skills or servers.
- Run the candidate's unit, integration, and repository checks. Record exact
  commands, versions, exit codes, and candidate revision.
- Re-run only checks affected by changes, then run the repository's release
  contract as required.

Do not treat a validator's warning as a pass without deciding whether the
release policy permits it. Keep a malformed optional component visible as a
failure of that component; do not describe unrelated checks as failed.

## Optional behavior evidence

When agent behavior is part of the release claim, use a small, representative
set:

1. a positive task for each important trigger;
2. a neighboring negative/anti-trigger case;
3. an edge case for an important gotcha or conditional reference; and
4. an approval-order case for any governed side effect.

Prefer deterministic assertions for files, outputs, tool calls, action order,
and approval boundaries. Use human review for judgment that cannot be
asserted reliably. Model-based trials are optional and must be explicitly
authorized, isolated, and appropriately budgeted by controls independent of
the candidate skill. Report the model/runner/configuration and artifact policy.

A timeout, trial count, token estimate, usage meter, or provider alert is not a
hard monetary stop. If a hard cap is a requirement, verify it independently
before invoking a model. Never let an evidence receipt assert its own
trustworthiness or spend enforcement.

## Security and CI controls

Review the exact candidate's workflows and release automation for:

- least-privilege permissions, read-only pull-request access, and no
  privileged workflow that checks out and executes untrusted code;
- third-party Actions pinned to full commit SHAs and dependencies pinned or
  otherwise governed by the project's supply-chain policy;
- short-lived, narrowly scoped credentials, absent from pull-request jobs and
  excluded from plugin files, logs, caches, and artifacts;
- reviewed executable graders, scripts, and network access when tests invoke
  them;
- MCP server and tool allowlists, with no wildcard authority unless justified;
- default-deny handling for transcripts, snapshots, environment values, and
  test output; and
- explicit artifact content, retention, and access boundaries.

Do not upload credentials, raw prompts/completions, tool arguments,
environment dumps, or unreviewed test output. Keep raw diagnostics local or in
separately approved, access-controlled storage. A public artifact should
contain only the allow-listed evidence required by policy.

## Provenance and final decision

- Verify that the validated package, source revision, version, and release
  artifact identify the same candidate.
- Confirm required checks passed for that exact revision; do not rely on a
  prior branch run or a similarly named release.
- Verify archive digest and provenance attestation when the project requires
  them. Attestation provides provenance and integrity evidence, not proof of
  runtime quality or policy enforcement.
- Review marketplace/client-discovery references separately. The package
  validator only reports known references; it does not change them.
- Record unresolved conditions as `FAIL`, `BLOCKED`, or `NOT RUN`, not as
  implicit approval.

Use `assets/plugin-attestation.yml` only as a starting point for archive
provenance. Adapt its package root and require the repository's own structural
and test checks before release.
