# Draw with TNKit

## Start in your own copy

Duplicate the [Figma file](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=0-1). Keep its URL with your project. Only the introduction has a fixed layout. You can add drawings anywhere on the canvas.

1. **Conventions** contains three geometry texts and a two-column notation list. Type dimensions as `5*5`. Add an object and its preferred symbol on the left. On the matching line at right, enter a fallback or `-` when none is available. Explicit local choices take priority.
2. **Elements** displays each reusable component once. Place an instance to draw. Edit the component to update linked uses. Duplicate the component when you want an independent shape.
3. **Examples** contains four editable figures at their original print scale. Duplicate a figure or begin in open space. Keep descriptions outside the transparent export frame.

**Your instructions take priority over all conventions in the file.** You can specify a different shape, spacing, symbol or export style for one drawing. The assistant keeps that exception local unless you ask to change the shared rule.

## Choose an element

The [Elements canvas](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=2-5) has one editable source for each shape and port arrangement. Read its description for the origin and local port coordinates. The compact sources use a `48*48` frame. At half scale, a standard site spans 20 units between virtual ports. Choose the scale from the drawing or your explicit instructions. Measure specialized shapes at their actual ports.

| Family | Placement |
| --- | --- |
| Isometries | Choose left or right, kept or shaded discarded space, and the required physical leg orientation. Check conjugation against the expression. |
| Centers and singular values | Use the circle for a site center, the oval for a bond center and the diamond for singular values when following these symbols. The diamond without legs fits between the two shortened isometries. |
| Operators and environments | Match the square body and the spacing between the three environment ports to the drawing. Compact environments have 20-unit port spacing at source size. The saved print example uses 40. |
| Identities | Choose an arc by side and port separation. The two straight identities span 40 or 48 units at source size. |
| Markers | Place the boundary cross or arrow tip on the existing leg. Neither adds a contracted index. |

## Give an assistant access

Use [SKILL.md](SKILL.md) as project instructions. A client that accepts directory skills can use the checkout as the skill directory. Otherwise attach the Markdown directly. Give the assistant the exact link to your copy, permission to edit it and a local TeX renderer for new formulas. Verify that the instances in `pair` link to the component in your copy.

> Follow the attached TNKit instructions in [my Figma copy URL]. Read my current conventions and manual edits before each operation. Draw my sketch in free space. Keep each label in one vector. Check the connections and return a preview, a frame link and a list of affected objects.

The [enlarged preview](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=38-43) labels distances in drawing units. The assistant refreshes its dimensions on the next authorized edit. Every diagram has a permanent text title that the assistant checks with the artwork. Linked shapes can inherit component changes immediately. Separate wires, captions and saved PDFs need verification. The assistant reports changes, protected overrides, naming conflicts and any remaining work. A conflict is reported even when a fallback resolves it. When neither symbol is available, the assistant preserves existing names and flags the unresolved assignment.

## Try three edits

| Request | Expected result |
| --- | --- |
| “M already denotes a matrix in this derivation. Add two site tensors and label their shared bond.” | The sites use X. The bond keeps γ if free. The assistant reports the conflict over M and the affected labels. |
| “Change only the second label in my copy of wide to `-A_{\ell+1}^{\dagger}`.” | A stays over the second site. A bond label moved by hand stays in place. |
| “Shorten the legs of the shared downward site.” | The assistant checks every linked use, repairs affected connections, preserves overrides and lists figures and exports by name. |

## Finish a figure

Use **Inter Regular 15** for editable titles, captions and notes. Put the title on the canvas so the complete name scales with the drawing. Keep it outside the exported artwork. A teal diagram title uses the same size. If your editor remembers another text style, copy a nearby text layer or select these settings once. Move a typeset label directly. To change its expression, regenerate the single vector using the TeX in its layer name.

Inspect the drawing at its intended print size. Export just its transparent frame as PDF. Choose a readable final width for new figures. The [README](README.md) explains print scaling and optional compression for the supplied examples.
