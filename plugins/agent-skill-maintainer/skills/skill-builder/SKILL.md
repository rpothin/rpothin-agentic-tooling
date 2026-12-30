---
name: skill-builder
description: "Authors and structurally refactors Agent Skills (SKILL.md packages), including frontmatter, references, assets, scripts, routing, progressive disclosure, and authoring workflow. Use when creating, scaffolding, designing, or editing skill content or structure; use ONLY for those authoring tasks. Guides the agent through elicit-real-expertise → scope → frontmatter → scaffold → calibrate control → apply patterns → trim → validate → refine-with-real-execution. Do NOT use for: external performance evaluations, model trials, transcript analysis, regression gates, release readiness, Agent Plugin package validation, unrelated business logic, or Copilot Studio agent YAML."
metadata:
  client: portable
  version: "0.5.0"
---

# skill-builder

Authors skills compatible with the [Agent Skills specification](https://agentskills.io/specification).

## When to activate

Trigger on requests to create, scaffold, design, refactor, or review a skill / `SKILL.md` / skill package. Do NOT activate for edits to a specific skill's domain logic unrelated to structure or best practices.

## Non-negotiable rules

These apply to every skill you author (including this one). Enforce them without asking.

- **Frontmatter:** `name` (1–64 chars, `[a-z0-9-]`, no consecutive hyphens, **must equal the parent directory name**, no reserved words `anthropic` / `claude`) and `description` (≤1024 chars, third-person, non-empty).
- **Description = discovery.** Include what it does, positive triggers ("Use when…"), and **negative triggers** ("Do NOT use for…"). Third person only — never "I" or "you".
- **`SKILL.md` budget:** ≤500 lines / ~5000 tokens. Split into `references/` before crossing.
- **Progressive disclosure:** put only per-invocation content in `SKILL.md`. Rationale, edge cases, examples → JiT files under `references/`. Reference them explicitly ("See `references/x.md` when …") so the agent knows *when* to load them.
- **Layout is flat:** `references/`, `scripts/`, `assets/` are exactly **one level deep**. Use forward slashes in all paths.
- **Skills are for agents, not humans.** No `README.md`, `CHANGELOG.md`, `INSTALLATION_GUIDE.md`. No library code in `scripts/` — only tiny single-purpose CLIs.
- **Assume the agent is smart.** For each line ask "would the agent get this wrong without it?" If no, cut it.
- **Defaults, not menus.** Pick one tool/approach as the default; mention alternatives briefly as escape hatches.
- **Procedures, not answers.** Teach *how to approach* the class of problems; don't hard-code the answer for one instance.

## Workflow

Follow these steps in order. Do not skip elicitation.

### 0. Resolve the request

Extract only missing inputs: skill name, one-sentence purpose, positive trigger phrases,
negative boundaries, and install location. Search installed and repository skills for
overlapping triggers before creating a new skill. If an existing skill already owns the job,
stop and propose extending it. If multiple skill roots, registration surfaces, or target
locations are plausible, stop and ask for a choice rather than guessing.

### 1. Elicit real expertise (mandatory)

Do **not** synthesize a skill from generic training knowledge alone. Ask the user for at least one of:

- A hands-on task they've done successfully and want to encode
- Existing artifacts: runbooks, style guides, API specs, PR review comments, incident post-mortems, code patches
- Concrete gotchas / corrections they've had to make when an agent tried this task

If the user offers none of the above, ask targeted questions until you have specifics. A skill grounded in real cases beats a generic one every time.

### 2. Decide scope

One coherent unit of work. Test by asking:

- Too narrow → will the user need to load 3 skills together for one task? Merge.
- Too broad → is the description doing two different jobs joined by "and"? Split.

State the scope back to the user in one sentence and confirm before scaffolding.

### 3. Choose install location

Ask if unclear. Defaults:

- **User** — use the host's user skill directory (for example, `~/.copilot/skills/<name>/` in Copilot CLI).
- **Project** — use the repository's documented skill directory (for example, `.github/skills/<name>/` in Copilot CLI).
- **Session** — throwaway, current session only.

### 3a. Preview the change

Before writing, show the planned skill path, files to create or change, and any validation
commands. Obtain explicit approval for that change set. Apply the unchanged approved plan;
changed inputs require a new preview. Preserve existing authored files unless replacement was
explicitly approved, and do not create empty directories or unrelated documentation.

### 4. Draft frontmatter

Use `assets/SKILL.md.template` as the starting point. For description quality, load `assets/description-examples.md` and pattern-match. Enforce the non-negotiable rules above. If in doubt about a rule's edge case, load `references/authoring-deep-dive.md`.

### 5. Scaffold the layout

Create only the directories that will hold real content. Empty `references/` or `scripts/` are noise — delete them.

```text
<name>/
├── SKILL.md
├── references/   # only if SKILL.md would exceed budget or content is truly JiT
├── scripts/      # only if there's a fragile/repetitive op worth a tiny CLI
└── assets/       # only if outputs need templates or static files
```

### 6. Calibrate control per section

Match specificity to fragility. Do this **per section** — one skill often mixes all three.

- **High freedom** (prose, principles): multiple valid approaches, context-dependent. Explain *why* so the agent generalizes.
- **Medium freedom** (parameterized templates / pseudocode): a preferred pattern with acceptable variation.
- **Low freedom** (exact commands / scripts): fragile, must be consistent, specific sequence required. Say "Run exactly this" and forbid modifications.

### 7. Apply high-leverage patterns

- **Gotchas section** — concrete corrections the agent will get wrong by default (soft-deletes, non-obvious API quirks, project conventions). This is often the single most valuable section.
- **JiT pointers** — `See references/foo.md when <specific trigger>`. Never a bare "see references/ for details".
- **Output templates** — put format skeletons in `assets/` and tell the agent to copy the structure. Agents pattern-match better than they follow prose.
- **Third-person imperative** — "Extract the text…", not "I will…" or "You should…".
- **Consistent terminology** — pick one term per concept and use it everywhere.

### 8. Trim ruthlessly

Re-read the draft. For every paragraph:

- Does the agent already know this? → cut.
- Would omitting it change behavior? → if no, cut.
- Is this the third way of saying the same thing? → cut two.

Target `SKILL.md` ≤300 lines when possible; hard cap 500.

### 9. Validate

Run the validator:

```powershell
python <plugin-root>/skills/skill-builder/scripts/validate_skill.py <path-to-new-skill>
```

Resolve `<plugin-root>` from the loaded package rather than guessing a global
user path. Fix every finding before proceeding. The validator checks frontmatter
shape, `name` == directory, forbidden files, layout depth, and line budget.
For a skill inside an Agent Plugin, also run the `agent-plugin-maintainer`
package validator on the plugin root; it checks the published package contract
with a real YAML parser.

### 10. Refine with real execution

Draft-one is never done. Run the new skill against a real task in a fresh session and read the **execution trace**, not just the final output. Red flags:

- Agent tried several approaches before finding the one that worked → instructions too vague
- Agent followed a step that didn't apply → over-broad instruction, add a condition
- Agent ignored an instruction → likely buried; move it up or make it more specific
- Agent asked the user something the skill should have answered → add a default
- Agent produced correct output but spent excessive tokens exploring → add a "start here"
  pointer or trim instructions.

Do at least one execute-then-revise pass. Complex domains need several.

## Gotchas

- Do not create a new skill before checking for an existing skill with the same job or
  overlapping trigger phrases; extend the existing skill when it is the better owner.
- Do not guess a repository convention, registration surface, or install location when more
  than one is plausible; fail closed and ask for the missing choice.
- Do not treat a successful final answer as sufficient dogfooding; inspect the fresh-session
  execution trace for wasted exploration, skipped rules, and unnecessary questions.
- Do not overwrite an existing skill or apply a changed plan after approval; preview again.

## Exit criteria

- The skill has valid frontmatter, a focused scope, and no forbidden files or nested support
  directories.
- Every JiT reference is conditional and every created support file is needed.
- The validator passes with no errors; warnings are either fixed or explicitly explained.
- At least one fresh-session execution trace was inspected and the skill was revised when it
  exposed ambiguity, misrouting, skipped instructions, or wasted effort.
- The final handoff names the install path, discovery scope, changed files, and validation
  result.

## Handing off

When the skill is validated and dogfooded, tell the user:

- Where it was installed (path)
- How discovery works at that scope (user → every session; project → sessions in that repo; session → this session only)
- The one-line trigger summary so they can invoke it deliberately if auto-discovery is slow

## When to load the deep dive

Load `references/authoring-deep-dive.md` only when you hit one of:

- A frontmatter edge case (reserved words, character limits, name/dir mismatch resolution)
- Uncertainty about degrees-of-freedom calibration for a specific section
- Need for the full source citations (Anthropic, agentskills.io, mgechev)
- Designing a behavioral check beyond the single execute-then-revise pass in step 10
