# Architecture sketchnotes

Use for explanatory system, solution, deployment, and integration images. Reuse the
general brief/render/review pipeline, not a second diagramming toolchain.

## Set the question and view

Choose the view that answers the audience's question. Default to a solution overview
when the source supports it; one useful view beats a poster of every concern.

| Question | View | Focus |
| --- | --- | --- |
| What interacts with this system? | Context | People, external systems, scope |
| What are the main building blocks? | Solution/components | Roles, technology, dependencies |
| Where does it run? | Deployment | Evidence-backed hosting and boundaries |
| How does this scenario work? | Focused flow | Named data, integration, or identity interactions |

Borrow C4's abstraction levels and clear notation without claiming C4 conformance.
Its visual style is not mandatory. Do not mix logical grouping with physical hosting.

## Brief before drawing

Use the optional architecture section of `assets/brief.md.template`.

- Give components stable IDs, nearby display names, a responsibility, technology if
  known, and source evidence. IDs are planning aids, not required visible text.
- Record boundaries separately: ID, meaning, member IDs, evidence. Draw only relevant,
  supported tenant, environment, subscription, network, or external-system boundaries.
  A container labelled as a logical group must not imply unverified hosting.
- Record each relationship: source and target IDs, direction, meaning, known protocol
  or sequence, evidence. Do not infer identity/token flows from an Entra logo, encryption
  from a padlock, or network placement from the use of an Azure service.
- List unknowns, exclusions, and proposed assumptions. Omit unknown protocol/hosting
  details. Ask if a missing fact changes required topology; do not guess it.
- If designing rather than documenting, mark the view "Proposed" and distinguish
  proposed elements/relationships from verified existing ones.

A first-party architecture example explains a pattern, not proof that the user's system
implements it. Keep design guidance separate from evidence about this architecture.

## Scope, text budget, and splitting

- **Draw what was asked.** Include the components the user requested plus those strictly
  needed to make the requested path true. Put optional design additions (routing
  appliances, NAT, firewall rules, DNS zone designs) in `sources-and-assumptions.md`
  as proposals, not in the image, unless the user asks for them.
- **Keep caveats out of the picture.** The image carries names, short responsibility
  labels, edge labels, and at most one short scope note (e.g. "Proposed"). Region
  limits, prerequisites, assumptions, and source links go in `sources-and-assumptions.md`
  next to the PNG. As a guide, aim for about 60 visible words or fewer per view.
- **Split complex scenarios.** When a scenario needs more than about 8 nodes, 3 nested
  boundaries, or mixes configuration with traffic, render separate views (e.g.
  1 = control plane / configuration, 2 = runtime traffic path) that share names and
  colours. Two clean images beat one crowded image that fails review.

## Select symbols

See `references/icon-sources.md` for current first-party icon-family discovery and terms.
Generic symbols with exact product names are the default, not lookalike product logos.
Do not decorate a generic symbol with a copied brand silhouette.

## Creative direction

Use the existing style anchors and creative palette. Paper, marker texture, shading,
highlights, character doodles, composition, and callouts remain creative decisions.
Keep decoration away from connector endpoints and boundary edges.

Use named services with small responsibility labels, clear directional flows, and a
compact legend when line/border styles carry meaning. Separate known request and
response paths when relevant; do not use double-headed arrows as vague "integration".
Sequence numbers express order only when the source establishes it.

## Review against the inventory

Inspect the actual PNG and trace every selected edge from source to target. Check:

- Every required node is present and named correctly; no invented infrastructure.
- Every flow has the intended endpoints, direction, and meaning; no extra arrows.
- Boundary membership matches evidence; a private endpoint does not relocate the
  managed service into a subnet. An app using Dataverse does not prove colocation.
- Legend matches the rendered line styles; colour is not the only semantic cue.
- Products are not misidentified by outdated or distorted artwork.

Incorrect topology, misleading containment, and unsupported security claims are
blockers. If an edge cannot be visually verified, record it as unverified, not PASS.
Preserve creative touches when editing a semantic defect.

Deliver the PNG with its brief, prompt, review, and `sources-and-assumptions.md`. State
unresolved facts and generic symbol substitutions; never claim official-icon fidelity
from an image-model result.
