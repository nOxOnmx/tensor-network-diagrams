# Draw with TNKit

## Start in your own copy

Duplicate the [Figma file](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=0-1). Keep its URL with your project. Only the introduction has a fixed layout. You can add drawings anywhere on the canvas.

1. **Conventions** contains four expandable texts. Edit values or add a sentence on a new line. Set **Active set** to **Default**, **Alternative** or a new group you define in the mathematics block. A local choice can override one symbol.
2. **Elements** displays each reusable component once. Place an instance to draw. Edit the component to update linked uses. Duplicate the component when you want an independent shape.
3. **Examples** contains four editable figures at their original print scale. Duplicate a figure or begin in open space. Keep descriptions outside the transparent export frame.

## Give an assistant access

Use [SKILL.md](SKILL.md) as project instructions. A client that accepts directory skills can use the checkout as the skill directory. Otherwise attach the Markdown directly. Give the assistant the exact link to your copy, permission to edit it and a local TeX renderer for new formulas. Verify that the instances in `pair` link to the component in your copy.

> Follow the attached TNKit instructions in [my Figma copy URL]. Read my current conventions and manual edits before each operation. Draw my sketch in free space. Keep each label in one vector. Check the connections and return a preview, a frame link and a list of affected objects.

The assistant checks the preview on the next authorized edit. Linked shapes can inherit component changes immediately. Separate wires, captions and saved PDFs need verification. The assistant reports changes, protected overrides and any remaining work.

## Try three edits

| Request | Expected result |
| --- | --- |
| “Use Alternative for a new two-site drawing.” | The sites use X and the shared bond uses α. Earlier drawings retain their notation. |
| “Change only the second label in my copy of wide to `-A_{\ell+1}^{\dagger}`.” | A stays over the second site. A bond label moved by hand stays in place. |
| “Shorten the legs of the shared downward site.” | The assistant checks every linked use, repairs affected connections, preserves overrides and lists figures and exports by name. |

## Finish a figure

Use **Inter Regular 15** for new captions and notes. A teal diagram title uses the same size. If your editor remembers another text style, copy a nearby text layer or select these settings once. Move a typeset label directly. To change its expression, regenerate the single vector using the TeX in its layer name.

Inspect the drawing at its intended print size. Export just its transparent frame as PDF. Choose a readable final width for new figures. The [README](README.md) explains print scaling and optional compression for the supplied examples.
