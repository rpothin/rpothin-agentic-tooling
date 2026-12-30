# AGENTS.md anti-patterns

Use these examples when auditing an instruction file or reducing bloat. Preserve unique, verified constraints when proposing replacements.

| Smell | Why it hurts | Rewrite |
| --- | --- | --- |
| Auto-generated overview | A README-like dump competes with instructions the agent actually needs. | Replace it with one sentence on purpose and only verified commands, constraints, and non-obvious gotchas. Do not overwrite a file in audit mode. |
| Directory listing or file-and-line map | It goes stale as code moves. | Describe capabilities, such as HTTP API, persistence, authentication, and background jobs. Keep stable paths when a command or boundary needs them. |
| Linter rules in prose | A deterministic tool already enforces them. | Record the repo's lint command and leave formatting rules in its config. |
| Inlined code examples | The duplicate can drift from the running example. | Point to a maintained example that CI or tests already exercise. |
| Task-specific instructions | They distract across unrelated tasks. | Move the procedure to a focused `agent_docs/` file and link to it only for the tasks it applies to. |
| Vague boundaries | The agent cannot tell when to stop or ask. | Replace "be careful in production" with a precise permission rule, such as "Never run deployment commands against production from a local checkout." |
| Nested files that copy the root | Duplication crowds context and can introduce conflicting rules. | Keep package-local differences in nested files; check the client's inheritance behavior before relying on root rules. |
| Only positive obligations | Irreversible or sensitive actions are left undefined. | Record real prohibitions and approvals, for example "Ask first before changing migration history." Do not add prohibitions just to meet a quota. |
| Changelog or task log | Completed work is not standing guidance. | Use Git history. If a migration is active, keep only the current invariant and retirement condition. |
| Personal or conversational phrasing | It obscures which action applies to the whole team. | Use direct, short imperatives: "Run the focused tests before opening a pull request." |
