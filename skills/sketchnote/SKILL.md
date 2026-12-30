---
name: sketchnote
description: "Plans, renders, and inspects hand-drawn sketchnote images using Copilot's image generation tool. Use when the user asks for a sketchnote, visual summary, visual notes, whiteboard-style infographic, illustrated concept or profile, architecture sketchnote, or hand-drawn solution architecture image. Supports architecture explanations with grounded components, boundaries, and flows and first-party icon-family discovery. Do NOT use for editable Mermaid, SVG, or draw.io diagrams, formal engineering specifications, slide decks, UI mockups, photo editing, logo creation, or unrelated images."
compatibility: "Requires a GitHub Copilot host with the image_generation tool and image inspection."
metadata:
  client: copilot-only
  version: "1.0.0"
---

# Sketchnote

Turns source content into an accurate, legible, and engaging sketchnote image:
source → content brief → visual concept → render → inspect → targeted edits.

The skill fixes **what must be true** (content accuracy) and offers **guidelines** for how
it looks. Within the guidelines, make creative choices that suit the topic: surface,
texture, colours, focal illustration, personality touches. A sketchnote should feel
hand-made and alive, not like a form.

## Choose the mode

- **General:** articles, talks, concepts, comparisons, and profiles use the workflow below.
- **Architecture:** system/solution architecture, deployment, or integration explanations
  also load `references/architecture.md` before briefing. For product symbol selection,
  load `references/icon-sources.md` and visit only the relevant publisher catalogues.
  Keep image-only output; do not generate editable diagram source.

## Firm rules (accuracy and safety)

- Write the content brief and every visible label **before** calling the image tool. Never
  prompt with only "draw a sketchnote of X".
- Render only when the user has asked to create or edit an image. Respect the host's
  approvals. Do not send secrets, confidential source material, or unrelated attachments
  to the image tool.
- Use only claims and wording from the source or the user. Preserve technical terms,
  numbers, and qualifications (preview vs generally available, governance vs enforcement).
- Never depict the likeness of a real, named person unless the user supplies their photo
  as an input image. Generic figures and doodle characters are fine.
- Every arrow or connector must represent a stated relationship.
- In architecture mode, topology and boundary membership come from evidence, not visual
  intuition. Do not invent protocols, hosting, identity flows, or security controls.
  Draw only components the user requested or the source evidences; record suggested
  additions (routing appliances, NAT, DNS designs) as proposals in a companion note.
- Never store icons, downloaded packs, or an icon cache in this skill. Resolve current
  icon families and terms from publisher landing pages when needed. Prefer named generic
  symbols if permitted use or faithful reproduction cannot be established.
- Revision budget: 1 generation + at most 2 targeted edits. If it still fails on a
  blocker, propose a simpler or split version and get approval before starting a new
  render. Image generation is billed separately.

## Guidelines (adapt with judgement)

- **Density:** match the content. `overview` (roughly 4–6 ideas) for a single concept;
  `poster` (roughly 6–12 panels) for rich content such as architectures, module families,
  or profile boards. Ask only if the choice materially changes the result.
- **Style:** keep the anchors in `references/visual-style.md` for family consistency;
  pick freely from its creative palette. Accept a user-supplied style reference image
  as an `input_images` entry, role stated as "style only".
- **Layout:** start from the dominant relationship in `references/layouts.md`; combine or
  adapt when the content suggests a more expressive structure.
- **Text:** short labels render most reliably; longer technical names are fine when quoted
  exactly. Prefer phrases over sentences. A subtitle must add meaning, not restate its
  heading ("Invite contributors / People who contribute" wastes space).
- **Size:** omit `size` unless the user requests one; state the orientation in the prompt.
- **Outputs:** use `sketchnotes/<slug>/` in the current workspace (repository or folder
  root) for `brief.md`, `prompt.md`, `review.md`, and each rendered `<slug>-v<n>.png`.
  `<slug>` is kebab-case of the topic. Use another location only when the user names
  it; use the session `files/` folder only when there is no workspace.

## Workflow

1. **Gather.** Read the source. Make reasonable assumptions about audience and purpose
   and record them in the brief.
2. **Brief.** Fill `assets/brief.md.template` as `sketchnotes/<slug>/brief.md`: audience,
   purpose, takeaway, key ideas, relationships, must-keep wording, source evidence.
   Include its architecture inventory only in architecture mode; omit it otherwise.
3. **Visual concept.** Choose layout and focal element (`references/layouts.md`), then a
   creative direction (`references/visual-style.md`): surface, texture, accents, and
   0–3 personality touches. Record the choices and why in the brief.
4. **Write labels.** Draft every visible text element with its position and hierarchy.
   Trim anything the reader does not need.
5. **Compose the prompt.** Fill `assets/prompt.md.template` as `prompt.md`. Be exact about
   text and relationships; be descriptive, not restrictive, about style. See
   `references/image-prompting.md`.
6. **Render.** If the host exposes the current session's `files/transcript-images/`
   folder, note its PNGs before calling `image_generation` once. Use the returned
   artifact/path if available. If it returns only an `image_id`, compare the folder
   before and after and copy a new PNG only if it can be attributed to this call.
   File names may differ from the ID. Apply the same check for edited versions. If the
   tool is unavailable, the call fails or is denied, or no matching PNG can be found,
   keep the brief and prompt and report the limitation. Do not automatically retry or
   claim success.
7. **Inspect.** View the image and fill `assets/review.md.template` as `review.md`. See
   `references/quality-checks.md`.
8. **Correct.** Fix blockers with targeted edits on the latest version ("preserve layout
   and all other content"). Do not edit away intended creative touches. Stop at the budget.
9. **Deliver.** Report the final image path, the creative direction, the review result,
   and known defects. For architecture, disclose generic symbol choices, unverified
   generated artwork, and any unverified topology. It is an explanatory illustration,
   not an authoritative deployment specification.

## Gotchas

- Image models misspell long or rare words. Quote labels exactly; avoid paragraphs.
- Dense posters can drop or duplicate panels. Number or name panels and list them in
  reading order.
- Logos and product icons are often distorted. Use generic icons unless the user wants
  official artwork and its use is permitted, then inspect it. A reference image does not
  guarantee faithful reproduction or override the publisher's restrictions.
- Arrows drift to wrong targets. Describe each as "arrow from A to B meaning …".
- A full regeneration loses fixes that already worked. Prefer edits on the latest version.
- Edits drift on dense images: they drop labels, re-add removed content, and leave stale
  connector fragments. Re-list every required label and edge in each edit prompt and
  re-check the whole inventory, not just the fixed defect. If drift persists, simplify
  or split rather than keep editing.
- Colour must not be the only carrier of meaning; pair it with a label, icon, or shape.
- The model reuses a panel's icon for the title unless told otherwise. Give the title or
  hub its own icon.
- Asking for capitals overrides exact mixed-case labels. Never request all caps.
- Over-constraining style ("flat", "no shading", "only two colours") yields sterile
  output. Constrain text and relationships; describe the mood for style.
- Access through a private endpoint does not put a PaaS service inside its subnet.
- Do not turn an architectural unknown into a confident-looking arrow or boundary.

## References

- `references/layouts.md` — choosing or combining layouts.
- `references/visual-style.md` — style anchors, creative palette, icon dictionary.
- `references/image-prompting.md` — prompt construction, reference images, edits.
- `references/quality-checks.md` — inspection rubric and escalation.
- `references/sources.md` — where the practices come from.
- `references/lessons.md` — consult before rendering dense images or correcting an edit.
- `references/architecture.md` — load for architecture images and topology inspection.
- `references/icon-sources.md` — load when resolving product names or icon families.
