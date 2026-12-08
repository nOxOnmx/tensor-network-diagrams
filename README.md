# Tensor Network Diagram Kit

Turn a sketch into an editable tensor network in Figma. Each reusable shape has one source. A manuscript needs only the finished vector PDF.

[Open the template](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=3-187) · [Drawing guide](GUIDE.md) · [Assistant instructions](SKILL.md) · [Print example](paper.tex) · [Release checks](ROADMAP.md)

## Start a drawing

1. Duplicate the template. Edit the convention texts in your copy. **Your explicit instructions take priority over every convention in the file.**
2. Place an instance from [Elements](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=2-5) or copy a drawing from [Examples](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=2-6). Extend the open canvas in any direction.
3. Give your assistant the link to your copy, your sketch and the drawing instructions. Mark any symbols you want. **Labels are optional and off by default.** Each requested expression retains its complete TeX layout in one movable vector.
4. Export the transparent drawing frame at **1:1**. Include it at natural size with `graphicx`, for example `\includegraphics{examples/reference.pdf}`.

The assistant reads live edits before each operation, preserves manual work, updates affected drawings when shared elements change and reports changes, conflicts and missing conventions.

## Inspect the drawings

The [dimensioned preview](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=96-123) shows the drawing units. The 29 compact elements retain their dimensions when spacing changes.

| Vector PDF | What to inspect |
| --- | --- |
| [Left environment](examples/reference.pdf) | The oval and two MPO squares sit on shared ports. Five connections use shortened legs. Four ends remain open. |
| [Projector identity](examples/projector.pdf) | The two rows match the 8-unit separation of the small identity arc. |
| [Two sites](examples/pair.pdf) | At pitch 40 the inner virtual tips meet directly. |
| [Wider spacing](examples/wide.pdf) | At pitch 56 a 16-unit connector spans the gap. The dots and open legs keep their sizes. |
| [Requested label](examples/prefix.pdf) | One complete signed expression above the second site illustrates the optional label workflow. |
| [Closed contraction](examples/sandwich.pdf) | The default wedge environments close both sides. The bra and ket are 40 apart. |

## Print and optional tools

Run `pdflatex paper.tex` to see the six saved PDFs at their natural sizes. The manuscript makes zero label-rendering calls. A 112 by 60 frame occupies 112 by 60 PDF points. Avoid width and scale overrides.

The optional Python tools require Python 3.10+ and the packages in `requirements.txt`. Rendering new expressions also requires pdfLaTeX, Latin Modern and AMS math packages. Use trusted TeX only.

```sh
python -m pip install -r requirements.txt
python labels.py -- '-A_{\ell+1}^{\dagger}' > label.svg
python kit.py
python check.py
```

- `labels.py --json` returns the complete outline, size, midpoint and baseline. Scripts and standard fraction or radical bars stay in their original positions.
- `kit.py` rebuilds the saved fixtures from the source geometry. It writes disposable SVGs and a small transport description under `build/`. It leaves identical PDFs untouched. Keep personal drawings separate. Clear the ignored label cache after changing the local fonts or TeX installation.
- `python compact.py raw.pdf figure.pdf` optionally simplifies a plain single-page Figma vector export. It preserves dimensions and compares the rendering, including transparency. It drops metadata, tagging and the embedded color profile. Keep the original when these matter.

Template access depends on sharing settings. Cross-account duplication and distribution terms remain to be checked.
