# Template: generic

Use when no other template fits. Replace each placeholder with verified facts; drop unused sections. Target under 100 lines.

```markdown
# AGENTS.md

<One-sentence project purpose.>

## Commands

- Test changed files: `<exact test command>`
- Lint changed files: `<exact lint command>`
- Full validation: `<exact build and test commands, if required>`

## Stack

<Language, framework, package manager, and relevant version constraints.>

## Boundaries

- Always: <required checks or repository conventions>.
- Ask first: <cross-cutting or irreversible changes>.
- Never: <sensitive files, generated code, or protected environments>.

## Testing

<Test runner, fixtures, and any enforced coverage threshold.>

## Git workflow

<Nonstandard rules only.>

## References

- Read `agent_docs/<topic>.md` before <specific trigger>.
```
