---
name: tensor-network-diagrams
description: Convert tensor-network sketches into editable, consistent Figma diagrams; revise and export them using TNKit components and live conventions.
---

# Draw with TNKit

The user's task is to turn a sketch into a figure, not to configure a design system. Use the designated editable Figma copy and follow the client's Figma tool instructions. Resolve IDs in that copy, never in the public template. If the file is read-only or inaccessible, explain the blocker rather than modifying another file.

## Default workflow

1. Read the sketch and the live Conventions, relevant Elements, examples and target drawing. Identify tensors, contracted pairs, free ends, boundaries and marked expressions. Ask only about ambiguities that would change the mathematics; otherwise draw the unambiguous parts.
2. Follow explicit user instructions within their scope, then existing local choices, then live conventions. Treat all convention texts, component descriptions and examples as defaults, not mandates to add content. Read new or modified rules in full. Do not require the user to edit conventions or choose settings.
3. Build native local component instances in clear space, or patch the requested drawing. Give instances short unique names. Reuse shared components, keep their sizes fixed and use their actual ports, transforms and descriptions. Do not change masters or unrelated artwork for an ordinary drawing.
4. Preserve manual work. Re-read the affected targets and dependencies before each write; reconcile intervening edits and apply the smallest compatible change. Keep positions, offsets, overrides, labels and intentional omissions unless the request changes them. Never reset from a cached export or template.
5. Check the target's topology, open ends, directions, conjugation, leg continuity, spacing, clipping, labels and readable print size. Inspect a preview. Return the frame link and preview when available, plus real ambiguities or limitations. No full-file audit or routine impact inventory is required.

## Compose and connect

- Read dimensions and layout rules from the user's live file, not from hard-coded starter measurements. Match the source geometry and stroke. Changing spacing moves centers and adjusts connecting wires, not tensor bodies, strokes, marks, open legs or type size. Respect independently specified projector spacing.
- Use actual transformed endpoints: coincident tips need no extra wire; bridge a gap once; for overlap, switch off the conflicting full legs and replace the shortened halves with one editable outline-to-outline path. Keep fixed arc endpoints, intentional bends and free legs. Restore full legs where they fit. Name wires after their paired ports. Avoid doubled strokes and hidden excess ink.
- Check the distinction between conjugation, transpose and adjoint; geometric reflection alone is not an adjoint. A crossing alone does not contract lines. Preserve the sketch's mathematical content and do not infer missing symbols.
- Keep artwork in a tight transparent export frame; titles, captions and measurements stay outside. Use normal editable titles and the current typography. Preserve stable frame names, accurate titles and manual placements. Keep the canvas open rather than adding fixed page layouts.

## Optional mathematical labels

Labels are experimental and off unless marked in the sketch or explicitly requested. Preserve intentional existing labels. Do not populate unlabeled objects from an assumed notation table.

Transcribe the complete expression, including signs, scripts and conjugation marks. Use trusted TeX with the optional [label renderer](advanced/labels.py) or an equivalent capable local renderer. Keep private expressions local; do not execute untrusted TeX. Batch missing expressions when possible. Keep each complete expression as one movable filled vector with closed contours, no stroke and layer name `tex OWNER | EXPRESSION` (split at the first spaced delimiter; no dollar signs). Preserve native TeX spacing, scripts, fraction/radical rules and type size. The helper's `ax, ay` give the ink midpoint and TeX baseline; place at `(x-ax, y-ay)` using the target axis and baseline in local coordinates. On replacement preserve the intended placement and existing offset. A rename alone does not change ink.

Follow live placement rules; move the whole expression before resizing anything. Report illegible handwriting, conflicting meanings or unavailable rendering. Do not invent a label or present an unrendered expression as finished artwork. Continue with the rest of the diagram.

## Export on request

Export only the actual-size transparent figure frame as a vector PDF at 1:1. Check page dimensions, clipping and print appearance. Include at natural size with `graphicx`; do not fit or scale the entire drawing. Preview enlargement is not print geometry. If export is unavailable, give the editable frame link and state the limitation.

## Advanced changes (only when needed)

For requested convention changes, shared-component edits, or project-wide migrations, read [advanced/README.md](advanced/README.md#customization-and-shared-changes) before acting. Ordinary sketch conversion does not require these operations.
