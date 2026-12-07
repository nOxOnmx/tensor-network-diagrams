# Tensor Network Diagram Kit

**TNKit · starter 0.1** turns a tensor-network sketch into an editable Figma drawing. Each tensor is a local component instance. Each mathematical label is one vector with its TeX source in the layer name. A paper needs just the finished PDF.

[Open the Figma template](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=3-187) · [Drawing guide](GUIDE.md) · [Print example](paper.tex) · [Release checklist](ROADMAP.md)

This is a working prototype. Template access depends on its sharing settings. The four print examples work offline.

## Start a drawing

1. Duplicate the entire Figma file into your own workspace. Copy the URL of your duplicate.
2. Edit the teal values on **01 Conventions**. Find the local shapes on **02 Elements**. Copy a figure from **03 Examples** into **My diagrams**.
3. For assisted drawing, save [GUIDE.md](GUIDE.md) and your copy's URL in the project. Give your assistant write access to that copy. Keep `labels.py` available locally for new labels.

### First prompt

> Use the attached TNKit guide and my own Figma copy at [paste the copy URL]. Read the current conventions. Draw the attached sketch in My diagrams with local instances. Keep each full label in one vector layer. Check the open ends and show me a preview, a frame link and any uncertain marks. Leave the template and existing examples unchanged.

An assistant needs a way to edit Figma to carry out that prompt. Changing a field or a layer name alone does not redraw the artwork.

## Try an example

| Print PDF | What to change | What to check |
| --- | --- | --- |
| [Two sites](examples/pair.pdf) | Start with the default symbols | Four free legs and a single shared bond label |
| [Wider spacing](examples/wide.pdf) | Set the site symbol to X and the pitch to 56 | One 16-unit connector |
| [Signed label](examples/prefix.pdf) | Replace only the second label | A stays over the site, with the minus to its left |
| [MPO contraction](examples/sandwich.pdf) | Read the bra, operator and ket rows | Eight joined pairs and no open legs |

## Include a diagram in a paper

Load `graphicx` and use `\includegraphics{examples/pair.pdf}`. Run `pdflatex paper.tex` for all four examples at print size. The sample sheet also uses `geometry`, `xcolor` and Latin Modern. The paper build reads the saved PDFs and makes **zero label-rendering calls**.

For a new Figma drawing, export just the transparent figure frame at native size. Choose one route.

- **Direct inclusion.** Use `\includegraphics[scale=.75]{raw.pdf}` for the export scale observed in this template.
- **Smaller print asset.** Run `python compact.py raw.pdf figure.pdf` once. Include `figure.pdf` at natural size. The helper handles simple single-page Figma path artwork, converts the scale and checks a rendered comparison. It drops document metadata, tagging and the embedded color profile. Keep the original when those matter.

A 92-unit frame should measure **69 PDF points** in the paper. Check this if the exporter changes. Save an updated PDF only when the drawing changes.

## Generate or revise artwork

The optional tools use Python 3.10+ and the packages in `requirements.txt`. Generating labels also needs pdfLaTeX, Latin Modern and AMS math packages. Use trusted TeX only. Disabling shell escape is insufficient to sandbox arbitrary input.

```sh
python -m pip install -r requirements.txt
python labels.py --anchor 2 -- '-A_{\ell+1}^{\dagger}' > label.svg
python check.py
```

`python kit.py` rebuilds the four tracked PDFs from the small examples and port definitions in `kit.py`. Identical PDFs keep their modification times. The script also writes disposable SVGs and a Figma import description to `build/`. It does not connect to Figma. Use a separate filename for your own work. The ignored `.cache/` holds reusable outlines. Clear it after changing the TeX installation or fonts.

**Release status.** Cross-account duplication and reuse terms are pending. See [ROADMAP.md](ROADMAP.md) for the publication steps and remaining documentation.
