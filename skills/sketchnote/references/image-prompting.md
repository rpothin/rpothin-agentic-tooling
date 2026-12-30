# Image prompting

## Prompt construction

- Lead with intent: topic, audience, purpose, takeaway.
- State the layout, focal element, and reading order, then list blocks in that order with
  position and **exact labels in double quotes**.
- List connectors explicitly: `arrow from "Assess" to "Design" meaning "then"`. Add
  "no other arrows between content blocks" (decorative emphasis marks are fine).
- Add a **creative direction** paragraph built from the style starter in
  `visual-style.md`: surface, texture, accents, highlighter, personality touches, mood.
  Describe it vividly; avoid prohibitions except for real risks (photos, logos, likeness).
- Close with text constraints: "Use only the quoted text for labels and spell each exactly
  as quoted, keeping its letter case. Do not add unsupported claims, logos, or watermarks."
  Decorative non-text doodles are allowed.

## Reference images

Pass only images that the user asks to edit or use as references via `input_images`.
Name each one's role in the prompt:

- "Image 1: style reference only — match line quality, panel style, palette, and mood;
  ignore its content and layout."
- "Image 2: portrait of the subject — use for the central figure only."
Never pass unrelated attachments.

For architecture reference assets, first follow `icon-sources.md`. Record actual inspected
files and their roles, for example "Product identity reference for node A only; not a style
or topology reference". Do not promise unchanged logos from image generation. If faithful
use cannot be established, omit the asset and request a generic symbol with the exact
product name. Never treat a vendor reference diagram as evidence of the user's topology.

## Architecture prompt additions

- Name the view, scope, and existing/proposed status.
- Map inventory IDs to visible labels and positions; specify boundary members explicitly.
  Leave unsupported hosting and protocols out of both the image and prompt.
- Describe each semantic arrow by source label, target label, direction, and meaning.
  Put known protocols or sequence on the relationship only when supported.
- State legend entries only for line/border styles actually used.
- Keep generic symbols distinct from logos and decorative marks distinct from flow arrows.
- Constrain the topology, not the illustration style. Optional shading or callouts do
  not need to be removed unless they obscure architectural meaning.

## Targeted edits

- Input: the latest version only.
- One defect per edit when possible; at most three closely related fixes.
- Template:
  `Edit this image: <exact fix>. Preserve the layout, all other text, icons, colours,
  illustrations, and style exactly.`
- On dense or architecture images, append the full list of required labels and edges
  ("The image must still contain exactly: …") and name any fragment to remove. Edits
  otherwise drop content or keep stale connector pieces.
- If two edits fail to fix the text, stop and propose shorter wording or a split image.

## Size

- State orientation in the prompt (landscape by default; portrait for tall layouts). Pass
  `size` only when the user explicitly requests one. Omit `quality` unless asked.
