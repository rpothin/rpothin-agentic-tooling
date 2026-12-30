# Lessons

Use these troubleshooting patterns when a draft misses a requirement. Record
run-specific findings in that run's review, not in the skill.

| Symptom | Adjustment |
| --- | --- |
| A title or hub repeats a panel's symbol | Assign it a distinct generic symbol. See [icon-family discovery](icon-sources.md) for product-specific references. |
| Exact mixed-case labels render in capitals | Remove style instructions that override letter case. |
| Actual orientation differs from the prompt | Inspect the PNG. State orientation in the prompt and omit `size` unless the user requests it. |
| The image feels sterile or overcrowded | Adapt density to the content. Keep the style anchors but leave textures, accents, and decoration flexible. |
| Read and write flows look interchangeable | Use separate labelled arrows if the source establishes both directions. Keep edge labels out of node cards. |
| A dense architecture view buries the main flow | Split configuration and runtime into separate views. Keep caveats in the companion note and omit unrequested components. |
| An edit drops a label or leaves an orphan arrow | Repeat the full label and edge inventory, name the fragment to remove, then trace every edge after the edit. |
