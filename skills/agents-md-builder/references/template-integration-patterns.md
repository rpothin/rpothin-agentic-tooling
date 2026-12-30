# Template: integration pattern library

Use when the deliverable is a library of self-contained patterns or examples. Verify how examples are organized, checked, and rendered. Examples in this template are not repository defaults.

```markdown
# AGENTS.md

<One-sentence purpose, such as a catalog of integration patterns for business applications.>

## Commands

- Lint changed Markdown: `<configured lint command>`
- Check links: `<repository link-check command>`
- Build the docs site: `<site build command, if published>`

## Stack

- Source format and renderer: <Markdown, diagrams, and publishing tool>.
- Sample runtime: <language and version, if applicable>.

## Boundaries

- Always: keep a pattern and its example together; use the same section layout as sibling patterns.
- Always: link to the canonical example instead of duplicating runnable code.
- Ask first: change the shared pattern format, folder conventions, or docs tooling.
- Never: change unrelated patterns or shared assets without checking their consumers.

## Testing

- <How to run one pattern example and check its rendered docs.>

## References

- Read `agent_docs/pattern-template.md` before adding a pattern.
- Read `agent_docs/review-checklist.md` before changing the shared structure.
```
