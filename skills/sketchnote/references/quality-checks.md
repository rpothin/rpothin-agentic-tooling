# Quality checks

Inspect the actual image (view the PNG), not the prompt. Check arrows by eye.

| Check | Pass when | Severity if failed |
| --- | --- | --- |
| Factual fidelity | No invented claims; qualifications retained | Blocker |
| Text accuracy | Required labels, numbers, technical names match exactly (incl. case) | Blocker |
| Coverage | Each selected idea appears exactly once | Blocker |
| Relationships | Arrows, grouping, position express only the brief's relationships | Blocker |
| Reading order | Entry point obvious; progression clear | Minor |
| Legibility | Readable at intended display size (post, slide, print) | Blocker if unreadable |
| Consistency | Same concept → same icon/colour; style anchors present | Minor |
| Appeal | Feels hand-made and engaging; creative touches support the content | Minor |
| Format | Requested orientation; text contrasts with background | Minor |

Creative variation (paper tone, shading, extra doodles, stickers) is not a defect unless
it hurts legibility, adds unsupported text, or changes meaning.

## Architecture-only checks

Use the brief's component, boundary, and relationship inventory, not the prompt alone.
Omit these checks for ordinary article, concept, or profile sketchnotes.

| Check | Pass when | Severity if failed |
| --- | --- | --- |
| Topology | Every selected node and directed edge matches evidence; no invented infrastructure or flows | Blocker |
| Boundaries | Members and boundary meanings match evidence; logical groups do not imply unverified hosting | Blocker |
| Names and symbols | Service names are correct; symbols do not misidentify products or imply official artwork | Blocker if misleading |
| Legend | Used semantic line/border styles have consistent, clear meanings | Blocker if misleading |
| Uncertainty | Unsupported details omitted; proposals and unresolved facts disclosed | Blocker if asserted as fact |
| Scope and density | Only requested/needed components drawn; caveats live in `sources-and-assumptions.md`; no orphan connector fragments | Minor (Blocker if a fragment implies a flow) |

Trace every rendered arrow by eye. An obscured endpoint is unverified, not PASS. Record
generic-symbol choices, reference provenance, and reproduction limitations in the review.

## Revision budget and escalation

1. v1 = initial generation.
2. v2, v3 = targeted edits for blockers; minors only if no blockers remain.
3. If a blocker remains after v3, stop rendering. Propose a simpler brief with
   fewer ideas or shorter labels, or split the brief into independent images.
   Get the user's approval before a new render.
4. Record any unresolved defect and the proposed adjustment in `review.md`.
