# Visual style

A house style gives sketchnotes a recognisable family look; creative direction gives each
one its own personality. Keep the **anchors** consistent; choose freely from the
**creative palette** to fit the topic. Describe style in words; never bundle or copy
third-party example images.

## Anchors (keep across sketchnotes)

- Hand-drawn look: marker ink lines with slightly irregular strokes, handwritten-style
  lettering that stays highly legible.
- Clear hierarchy: bold hand-lettered title, bold panel headings, smaller annotations.
- Content grouped in hand-drawn containers (panels, cards, bands, or speech bubbles).
- Icons are simple, friendly, lightly coloured doodles; same concept → same icon.
- Light background (white board, off-white paper, or light dotted notebook) so text
  contrasts well.
- Exact letter case of every quoted label. Never ask the model for all capitals.

## Creative palette (pick what serves the topic)

- **Surface:** whiteboard with thin frame · off-white paper · notebook page · light kraft.
- **Texture:** clean marker · marker + pencil shading · watercolour-style light washes.
- **Colour:** 2–4 accent colours; one highlighter colour (often yellow) for key phrases;
  red reserved for risks.
- **Structuring elements:** numbered circles, ribbon or banner headings, arrows with
  labels, dividers, frames, tabs, speech bubbles, callout stars.
- **Personality touches (0–3):** sticky notes, a small generic character doodle, a mascot,
  stickers ("WIP", "NEW"), a signature or handle, motion/emphasis marks, small scene
  illustrations.
- **Focal element:** a hero illustration, central diagram, or (only with a user photo) a
  portrait, when the content has a natural centre.

Every touch should add meaning or warmth, not compete with the content. Stop adding when
labels start to crowd.

## Architecture: precise meaning, creative presentation

Keep the same anchors and creative palette for architecture images. The agent can choose
texture, shading, layout, focal illustration, colour, and personality; component identity,
boundary membership, and flow direction must match the brief.

Generic product-labelled symbols can be friendly doodles. Official product marks are not
part of this doodle vocabulary: do not hand-redraw or recolour restricted artwork.
See `icon-sources.md` when choosing product symbols; it points to current publisher
catalogues rather than storing icons.

## Style starter (adapt, don't paste blindly)

```text
Style: hand-drawn sketchnote, <SURFACE>, dark navy marker ink with slightly irregular
strokes, <TEXTURE>. Bold hand-lettered title and panel headings, small legible
handwritten annotations keeping the exact letter case of every quoted label. Content in
hand-drawn <CONTAINERS>. Friendly doodle icons with light colour fills. Accent colours
<ACCENTS>, <HIGHLIGHTER> highlighter on key phrases. <PERSONALITY TOUCHES>. Playful but
professional, generous whitespace. No photographs or 3D renders.
```

## Palette guidance

- Ink: dark navy / near-black.
- Common accents: blue, teal, green, orange, purple; yellow as highlighter.
- Assign colours to meaning when useful (one per layer, column, or category) and keep the
  mapping across the image.
- Meaning must survive grayscale: pair colour with a label, icon, or position.

## Lettering hierarchy

1. Title — largest, bold handwriting; optional underline, banner, or emphasis marks.
2. Headings — bold handwriting; circled numbers when reading order matters.
3. Annotations — short mixed-case bullets or phrases.

## Icon dictionary (keep meanings consistent; extend as used)

| Concept | Icon |
| --- | --- |
| Policy / security | shield or padlock |
| Approval / gate | gate or checkmark in circle |
| Pending work | queue of boxes |
| Verification / assessment | magnifying glass |
| Data | cylinder |
| Automation / flow | gears or chevrons |
| People / roles | simple figure(s) |
| Risk / warning | triangle with exclamation, red |
| Insight / idea | light bulb |
| Value / outcome | rising bar chart or target |
| Lifecycle / iteration | circular arrows |
| Environment / cloud | cloud |
| Building block / module | stacked blocks or puzzle piece |
| Deployment / launch | rocket |

## People

Generic figures and character doodles are welcome. A real person's likeness only from a
user-supplied photo passed as an input image with role "portrait of the subject".
