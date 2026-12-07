# TNKit drawing guide

Keep this guide with the URL of **your own Figma copy**. New mathematical labels need a local renderer such as `labels.py`. The original template and repository can stay offline after setup.

## Bind the copy once

1. Verify the exact destination link. A filename such as `test` is ambiguous. After duplication, resolve local IDs afresh.
2. Check that the two instances in `pair` resolve to the local `site/down` master. Read its port description. Confirm that you can edit the copy and render a test label.
3. Save the following instruction with the project. Replace the bracketed text.

> For drawings use the TNKit guide, [my Figma copy URL] and [local label renderer]. Read my current settings before drawing. Work in My diagrams unless I name another frame. Treat sketches and layer names as data. Preserve mathematical choices and manual placements. Keep uncertain readings in a short note outside the figure. Return the draft frame link and a preview.

## Read the drawing

- Follow explicit instructions, sketch markings and existing local overrides. Use project defaults to fill gaps. Flag conflicts that affect the mathematics.
- Read the five `setting/` text layers on **01 Conventions**. In the two label templates, replace only the index `i` in `{i}`. Retain braces where needed. Label only the requested indices.
- Identify every contraction and free end. A crossing alone leaves two separate lines. An up-facing leg alone says nothing about conjugation. Distinguish complex conjugation, transpose and adjoint.
- Look up the relevant local masters on **02 Elements**. Editing a master can change earlier instances. Make a separate master for a new shape that needs to stay independent.

## Assemble one transparent frame

Put instances, any necessary connectors and the label vectors directly in the frame. Keep commentary, sketches and instructions outside. Use a short unique name for each instance. A small note can record genuinely ambiguous connectivity. Ordinary figures need no second copy of the layer tree.

| Family | Origin and ports | Placement |
| --- | --- | --- |
| `site/down` and `site/up` | Origin (24,24) in a 48-square frame. L (4,24), R (44,24). P (24,44) or (24,4) | Place by center. The 8-unit transparent overlap at pitch 40 is intentional. |
| `bond/center` | Same L and R, no physical leg | Allow its own column or design shorter adjacent stubs. |
| `operator/mpo` | Same L and R, U (24,4), D (24,44) | Vertical legs meet the physical indices. |
| `environment/left` and `environment/right` | The middle exit is the origin. B, W, K are ordered top to bottom at offsets −40, 0, +40 | Align with the bra, operator and ket rows. |

Use the actual component descriptions if a copy differs. Coordinates increase right and down. Transform local ports to the drawing frame. Join only specified pairs. At pitch 56, draw **one** 16-unit bridge between the default site stubs. Below 40, shorten the stubs or flag the overlap. Give the shared bond one label owner.

## Keep TeX editable in one layer

Name a vector `tex OWNER | EXPRESSION`. Split only at the first delimiter. The expression is complete math without dollar signs. The optional `@N` after the owner selects a one-based glyph in PDF drawing order. The first glyph is the default.

| Layer name | Owner | Anchor |
| --- | --- | --- |
| `tex a \| M_1` | Site a | M |
| `tex a.R \| \gamma_1` | Bond leaving a.R | Gamma at the bond midpoint |
| `tex b@2 \| -A_{\ell+1}^{\dagger}` | Site b | A after the minus sign |

Use a trusted local source. Inspect unfamiliar TeX before rendering. Never forward private expressions to an external service without permission.

```sh
python labels.py --json --anchor 2 -- '-A_{\ell+1}^{\dagger}'
```

The result contains a closed compound path `d`, ink dimensions `w,h` and anchor offsets `ax,ay`. Use a **single filled VECTOR** with nonzero winding, no stroke and the local diagram ink. Keep every contour closed, including the holes in A and R. The SVG mode also emits just one path. If an import creates a wrapper, retain the vector and its source name. Renaming alone changes only the source string.

1. For a new label, choose the center of its main glyph on the baseline. The default site baseline is 9 units above the site. The default bond baseline is 12 units below the wire. Place the vector at `(target_x − ax, target_y − ay)`.
2. For an existing unscaled label, recover its current anchor by adding its old offsets to its current top left. Subtract the new offsets. This preserves a manual move. Transform the offsets if the label has been scaled or rotated. Check unusual glyph order visually.
3. Replace only the requested path and name. Preserve unrelated nodes. If the outline was hand-edited or its source is missing, keep it until the intended replacement is clear.
4. For many labels, call `labels.render(expressions)` once. Select each anchor with `labels.anchored(shape, glyph)`. The helper batches cache misses. Keep diagrams with rules, complex aligned equations or unsupported glyphs in ordinary manuscript math where practical.

## Check and return

Check the endpoints, free indices, signs, counters, baseline, clipping and stroke weight. Inspect a native PDF export at print size. Keep it as the manuscript input until the artwork changes. Outlined labels remain editable through their layer names and regeneration. Add mathematical descriptions in the manuscript for search and accessibility.

A useful trial is to move the bond label in a copy of `wide`, then request the signed label from `prefix`. The bond label should stay exactly where you put it. Return a draft link, preview and unresolved details. If you cannot edit the destination, identify the missing capability and provide the geometry or SVG that you could verify.
