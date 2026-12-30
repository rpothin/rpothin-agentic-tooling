# Authoring deep dive

Load this file only when `SKILL.md` (the skill-builder one) explicitly points here. It contains the full rules and examples that don't need to be in the agent's context on every run.

## 1. Frontmatter — full rules

```yaml
---
name: <lowercase-hyphen-slug>
description: "<third person, 1–1024 chars, positive + negative triggers>"
---
```

- `name`
  - 1–64 characters
  - `[a-z0-9-]` only, no consecutive hyphens, no leading/trailing hyphen
  - **must exactly match the parent directory name** (`foo-bar/SKILL.md` → `name: foo-bar`)
  - reserved / forbidden: contains `anthropic` or `claude`
  - no XML tags anywhere in the field
- `description`
  - non-empty, ≤1024 characters
  - **third person only** — the description is injected into the system prompt, so first/second person breaks discovery routing
  - include *what it does* and *when to use it*, plus explicit **negative triggers** ("Do NOT use for …")
  - include the domain-specific keywords a user would say (file extensions, tool names, product names) — the agent uses this string to route
  - no XML tags

### Discoverability heuristic

Skill selection happens purely off `name` + `description`. Read the description aloud and ask: "If I had 100 skills and this description flashed past, would I know when to pick it?" If the answer needs the body of `SKILL.md`, the description is too vague.

### Naming style

Prefer **gerund form** (`processing-pdfs`, `analyzing-spreadsheets`, `writing-documentation`). Acceptable alternatives: noun phrases (`pdf-processing`) or action-oriented (`process-pdfs`). Avoid: `helper`, `utils`, `tools`, `documents`, `data`, `files`.

## 2. Degrees of freedom — worked examples

### High freedom (prose principles)

Use when multiple approaches are valid and context decides. Explain **why** so the agent generalizes.

```markdown
## Code review process

1. Analyze the code structure and organization
2. Check for potential bugs or edge cases
3. Suggest improvements for readability and maintainability
4. Verify adherence to project conventions
```

### Medium freedom (parameterized template)

Use when there's a preferred pattern with acceptable variation.

````markdown
## Generate report

Use this template and customize as needed:

```python
def generate_report(data, format="markdown", include_charts=True):
    # Process data
    # Generate output in specified format
    # Optionally include visualizations
```
````

### Low freedom (exact commands)

Use when the operation is fragile or a specific sequence is mandatory.

````markdown
## Database migration

Run exactly this script:

```bash
python scripts/migrate.py --verify --backup
```

Do not modify the command or add additional flags.
````

**Analogy:** narrow bridge with cliffs → low freedom; open field → high freedom.

## 3. High-leverage patterns

### Gotchas section

Concrete corrections the agent will get wrong without being told. Not general advice.

```markdown
## Gotchas

- The `users` table uses soft deletes. Queries must include
  `WHERE deleted_at IS NULL` or results will include deactivated accounts.
- The staging API base URL is `api-staging.internal`, not `staging.api.internal`.
- Timestamps in this system are UTC seconds, not milliseconds.
```

### Defaults, not menus

```markdown
<!-- BAD -->
You can use pypdf, pdfplumber, PyMuPDF, or pdf2image…

<!-- GOOD -->
Use pdfplumber for text extraction:

    import pdfplumber

For scanned PDFs requiring OCR, use pdf2image with pytesseract instead.
```

### Procedures over declarations

```markdown
<!-- BAD — one-shot answer -->
Join `orders` to `customers` on `customer_id`, filter `region = 'EMEA'`, sum `amount`.

<!-- GOOD — reusable method -->
1. Read the schema from `references/schema.yaml` to find relevant tables
2. Join tables using the `_id` foreign key convention
3. Apply filters from the user's request as WHERE clauses
4. Aggregate numeric columns and format as a markdown table
```

### JiT pointers with a condition

```markdown
<!-- BAD -->
See `references/` for details.

<!-- GOOD -->
See `references/auth-flow.md` when the API returns a non-200 status code.
See `references/schemas.md` when constructing new queries.
```

### Templates in assets/

Put format skeletons in `assets/` and tell the agent to copy the structure. Agents pattern-match on templates better than they follow prose descriptions of format.

## 4. Progressive disclosure — decision rules

- Start with everything in `SKILL.md`.
- If `SKILL.md` approaches 500 lines / 5000 tokens, extract the least-frequently-needed sections to `references/<topic>.md`.
- If a section is only relevant in one specific condition (error path, edge case, deep API reference), extract it *even if the budget isn't exceeded* — it saves tokens on every unrelated invocation.
- Never nest `references/` more than one level deep.
- Never create a `references/index.md` — `SKILL.md` is the index.

## 5. Execute-then-revise loop

The first draft is a hypothesis. Refinement is where quality comes from.

1. Pick a real task the skill should handle.
2. Run the skill in a fresh session (no prior context).
3. Read the **execution trace**, not just the final output.
4. Diagnose:
   - Trace shows the agent trying multiple approaches → instructions too vague; add a default.
   - Trace shows the agent following a step that didn't apply → over-broad instruction; add a condition or move it into a JiT reference.
   - Trace shows the agent ignoring an instruction → likely buried; promote it, restate near the trigger, or make it a Gotcha.
   - Agent asked the user something the skill should have answered → add a default.
   - Agent produced correct output but wasted many tokens exploring → trim or add a "start here" pointer.
5. Revise `SKILL.md` and repeat. One pass helps noticeably; complex skills need 3–5.
6. When the trace looks clean on multiple real tasks, ship.

For a structured evaluation harness (test cases, assertions, grading), see [skillgrade](https://github.com/mgechev/skillgrade).

## 6. Anti-patterns — never do these

- `README.md`, `CHANGELOG.md`, `INSTALLATION_GUIDE.md`, or any human-oriented docs inside the skill folder.
- Library code (multi-file modules, class hierarchies) inside `scripts/` — scripts should be tiny single-purpose CLIs.
- Explaining concepts the model clearly already knows (what a PDF is, what HTTP is, what a database migration does).
- Listing every possible option as equals — pick a default.
- Vague pointers ("see references/" without a condition).
- First-person ("I will…") or second-person ("you should…") in `SKILL.md` or the description.
- Nested subdirectories under `references/`, `scripts/`, or `assets/`.
- Windows-style backslashes in in-skill path references — always use forward slashes for portability.

## 7. Sources

- Anthropic — [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Anthropic — [Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- agentskills.io — [Best practices for skill creators](https://agentskills.io/skill-creation/best-practices)
- agentskills.io — [Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills)
- mgechev — [Best Practices for Creating Agent Skills](https://github.com/mgechev/skills-best-practices)
- Anthropic — [The Complete Guide to Building Skills for Claude (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf)
