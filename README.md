# Tensor Network Diagram Kit

**TNKit · starter 0.1** turns a tensor-network sketch into an editable Figma drawing. Each tensor is a local component instance. Each mathematical label is one vector with its TeX source in the layer name. A paper needs just the finished PDF.

[Open the Figma template](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=3-187) · [Drawing guide](GUIDE.md) · [Print example](paper.tex) · [Release checklist](ROADMAP.md)

This is a working prototype. Template access depends on its sharing settings. The reference and four print examples work offline.

## Start a drawing

1. Duplicate the Figma file. Save the URL of your own copy.
2. Edit **01 Conventions** directly. Type dimensions with `*`. The left notation column gives each object and its preferred symbol. The right column gives a fallback for that row, or `-` if none is available. The assistant reports naming conflicts, including those resolved with a fallback.
3. Place an instance from [**02 Elements**](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=2-5) or copy a drawing from **03 Examples**. Extend the open canvas in any direction. Only the introduction has a page layout.
4. For assisted work, give your assistant [SKILL.md](SKILL.md), the copy URL and access to edit it. The [drawing guide](GUIDE.md) includes a first prompt and three practice edits.

**Your explicit instructions take priority over every convention in the Figma file.** The assistant applies exceptions at the scope you specify, reads the live file before each operation and preserves unrelated manual edits. Changing a shared element updates dependent drawings by default. The assistant lists every affected object, protected override and outstanding export, even when the change affects no other drawing.

The starter contains **34 local components**, including kept and discarded isometries, centers, identities, environments and direction markers. The [element guide](GUIDE.md#choose-an-element) explains the port variants. The compact collection uses one source scale. Resize instances to fit each drawing.

## Inspect the saved print examples

The reference uses the same **40-unit spacing** between neighboring sites and between bra and ket. Bond and MPO centers sit on the shared ports. Two practice drawings deliberately use X and a wider spacing. The [conventions preview](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=38-43) marks actual dimensions on an enlarged drawing. The assistant updates visible titles with the artwork and checks measurements on the next edit. Your copy can differ.

| Print PDF | Drawing | Check |
| --- | --- | --- |
| [Left environment](examples/reference.pdf) | Two sites above two MPO tensors, with one lower site | Ten joins, four open ends and no extra connectors |
| [Two sites](examples/pair.pdf) | T tensors at pitch 40 with 20-unit legs | Four free legs and a single shared bond label |
| [Wider spacing](examples/wide.pdf) | X tensors at pitch 56 with a local γ bond label | One 16-unit connector |
| [Signed label](examples/prefix.pdf) | The second site carries a signed adjoint | A stays over the site, with the minus to its left |
| [MPO contraction](examples/sandwich.pdf) | Conjugated site, operator and ket between two environments | Eight joined pairs and no open legs |

## Include a diagram in a paper

Load `graphicx` and use `\includegraphics{examples/pair.pdf}`. Run `pdflatex paper.tex` for all five drawings at print size. The sample sheet also uses `geometry`, `xcolor` and Latin Modern. The paper build reads the saved PDFs and makes **zero label-rendering calls**.

Export just the transparent figure frame. Choose a legible width for your manuscript. To reproduce the physical scale of the supplied examples, use one of these routes.

- **Direct inclusion.** Use `\includegraphics[scale=.75]{raw.pdf}` for the export scale observed in this template.
- **Smaller print asset.** Run `python compact.py raw.pdf figure.pdf` once. Include `figure.pdf` at natural size. The helper handles simple single-page Figma path artwork, converts the scale and checks a rendered comparison. It drops document metadata, tagging and the embedded color profile. Keep the original when those matter.

A 92-unit frame should measure **69 PDF points** in the paper. Check this if the exporter changes. Save an updated PDF only when the drawing changes.

## Generate or revise artwork

The optional tools use Python 3.10+ and the packages in `requirements.txt`. Generating labels also needs pdfLaTeX, Latin Modern and AMS math packages. Use trusted TeX only. Disabling shell escape is insufficient to sandbox arbitrary input.

```sh
python -m pip install -r requirements.txt
python labels.py --fit --anchor 2 --superscript 3 -- '-A_{\ell+1}^{\dagger}' > label.svg
python check.py
```

`python kit.py` rebuilds the five tracked PDFs from the small examples and port definitions in `kit.py`. Identical PDFs keep their modification times. The script also writes disposable SVGs for every element and example, plus a Figma import description, to `build/`. It uses the saved print geometry independently of live Figma conventions. Use `--fit` for the starter main glyph box and `--superscript N` to fit a script separately. Without either option, the helper preserves native TeX spacing. See [choices still open](GUIDE.md#choices-still-open) for local fits. Use a separate filename for your own work. The ignored `.cache/` holds reusable outlines. Clear it after changing the TeX installation or fonts.

**Release status.** Cross-account duplication and reuse terms are pending. See [ROADMAP.md](ROADMAP.md) for the publication steps and remaining documentation.
