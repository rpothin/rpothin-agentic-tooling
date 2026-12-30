# AGENTS.md drafting and self-audit checklist

Use while drafting or before writing changes. Omit sections that add no repository-specific guidance.

## 1. Purpose

Anchor the agent in one sentence. For example: "This library provides accessible chart components for internal dashboards." Avoid an overview of every feature.

## 2. Commands

Use real commands from manifests and CI, including flags and working directory when they affect results. Prefer targeted checks for iteration. For example, in a repository that uses Vitest and a pnpm workspace:

```bash
pnpm --filter @example/api exec vitest run src/routes.test.ts
pnpm -r run build
```

Keep the full-suite command only if it differs from the targeted workflow or is required for a later gate.

## 3. Stack

List only technologies and version constraints the project actually uses. For example: "Node.js 22 (engine constraint), pnpm 9 (pinned in `packageManager`), and Vitest 1." If a version is unknown, omit it rather than inferring it from a tutorial.

## 4. Boundaries

Separate obligations, approval points, and prohibitions. For example:

- Always: run focused tests for the changed package before proposing a diff.
- Ask first: add a dependency, change a public export, or edit migrations.
- Never: commit credentials or hand-edit generated files under `dist/`.

## 5. Testing

Specify the relevant runner, how to run one test, and a meaningful local convention (such as mock transport with the fixtures in `tests/fixtures/`). Include coverage thresholds only if enforced or documented.

## 6. Git workflow

Include nonstandard requirements such as a required issue link, enforced commit format, or special integration branch. Skip typical feature-branch and pull-request steps.

## 7. Pointers

Link to maintained docs and name the trigger. For example: "Read `agent_docs/running-integration-tests.md` before changing tests under `tests/integration/`." Do not add a pointer to a missing file.

## Final checks

- [ ] The file is under 300 lines, preferably under 100.
- [ ] Each instruction is necessary, durable, and verifiable.
- [ ] Commands and version constraints match the repository.
- [ ] Boundaries distinguish what is required, gated, and prohibited.
- [ ] No secrets, environment-specific identifiers, stale file-and-line pointers, duplicate config, or task logs.
- [ ] Related instruction files do not conflict; nested files do not repeat root guidance.
- [ ] Pointers say when to read each existing document.
