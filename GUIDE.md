# Draw with TNKit

Duplicate the [Figma template](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=0-1). Keep its URL with your project. Only the introduction has a fixed layout. Every convention is a default. Explicit instructions take precedence at the scope you specify.

## Give the assistant a sketch

Supply [the drawing instructions](SKILL.md), the URL of your copy and permission to edit it. A useful first prompt is

> Draw this sketch in my copy. Include only the labels marked on the sketch. Preserve my manual placements, check the open ends and give me a link to the drawing with a list of changes.

The assistant checks the current file before every operation. A shared change propagates to linked uses. Separate wires, captions and saved exports need an explicit check. The assistant reports affected objects, preserved exceptions, unresolved notation and missing rules.

## Choose an element

[Elements](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=2-5) lists sizes next to the sources. A component description gives its local origin and ports. Standard footprints are transparent `40*40` with origin `(20, 20)`. A specified size wins. For a new, unspecified body, keep the proportions and use as much of the `16*16` limit as possible.

| Source | Geometry |
| --- | --- |
| Site | Solid ink dot of radius 2. A circular center has diameter 16. |
| Isometry | Right triangle with two sides of length 10. Kept space is white and discarded space is gray. Check the algebra independently of leg direction. |
| Bond | One white `16*8` oval. The `16*16` diamond denotes singular values. Both use the same connection method. |
| MPO | One white `16*16` square with four independently adjustable legs. |
| Environment | Choose the wedge by default. The adjacent arc with a dot is optional. Three exits carry bra, MPO and ket from top to bottom. |
| Identity | The projector arc spans 8. The ordinary overlap arc spans 40. Straight physical segments span 20 or 40. |
| Marker | Place the boundary cross or direction tip on the leg. Neither adds a port. |

## Join the ports

Use a stroke width of 1. A standard leg reaches 20 units from its site center. Ordinary vertical bra–ket spacing follows horizontal site spacing. Both start at 40. For the [projector](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=95-61) use 8 between row centers, matching the small identity. To change spacing, move the centers and adjust only the connecting wires.

1. Leave tips that already meet in place. Close a positive gap with one line. Keep free legs open.
2. For a bond or MPO, place the body center on the shared virtual or physical port. In the [reference](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=75-82) these junctions are halfway between neighboring sites.
3. Where two full legs overlap, switch off those legs on their instances. Draw the two shortened halves as one editable path between the outlines. For example, two radius-2 dots centered at 0 and 32 need a visible line from 2 to 30. The halves meet at 16. Use the same components at all spacings.
4. After moving a body, check both ends of each local wire. Restore full legs where they fit again. Keep the wedge on the intended side and check for any accidental contraction.

## Optional labels

The default drawing has no mathematical labels. Supply symbols explicitly or mark them on the sketch. There is no automatic notation table. Ambiguous symbols and conflicting meanings are reported.

The assistant transcribes each supplied expression into TeX and imports the complete rendering as one vector. Signs, subscripts, superscripts and rules retain their relative positions. Drag the whole vector to move it. To change a formula, edit the TeX after the delimiter in its layer name and have the vector regenerated. Changing the layer name alone leaves the ink unchanged.

| Label | Initial placement |
| --- | --- |
| Upper site | Center the entire label on the site's vertical axis. Start its baseline 9 units above the center. |
| Lower ket | Center on the corresponding axis. Start a common row baseline 9 units below the centers and move the row down for clearance. |
| Bond | Center on the shared wire with the baseline 12 units below it. |
| MPO | Prefer the lower right, outside the body. |
| Environment | Put the label on the outer side, level with the center. |

A marked placement wins. Move the complete expression first if something overlaps. Keep a shared baseline where possible. The signed label in Examples is an explicit test case. The ordinary drawings remain unlabeled.

## Finish the figure

Keep editable titles and captions outside the frame in Inter Regular 15. Use teal for diagram titles. The assistant checks permanent titles and measurements with each drawing update. The enlarged views are measurement aids.

Export the actual-size transparent frame at 1:1. Preserve page dimensions when simplifying the file. Include the PDF in the manuscript at natural size. The [README](README.md) lists the optional commands.
