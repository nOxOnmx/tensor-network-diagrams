# Publication checks

## Check distribution

1. Verify [viewer access](https://help.figma.com/hc/en-us/articles/360040531773-Share-files-and-prototypes) and [permission to copy](https://help.figma.com/hc/en-us/articles/360040045574-Restrict-copying-and-sharing-on-files) from another account. Check the repository and template links in both directions.
2. Duplicate the [template](https://www.figma.com/design/oIvclyNIusyHzwLDZ6hzMz?node-id=0-1). Confirm the 29 sources resolve locally. Move a caption and one requested formula manually. Change a shared body and check the linked uses, trimmed legs, preserved offsets and impact report.
3. Try a bare sketch, a single marked expression and ambiguous handwriting. Check that the assistant leaves unmarked objects unlabeled, preserves the supplied symbols and reports ambiguity.
4. Review reuse terms before announcing a release.

## Verify the print files

Run `python kit.py`, `python check.py` and `pdflatex -recorder paper.tex`. The offline test covers 29 source shapes, touching tips, wider and narrower spacing, the shared bond and MPO ports, projector alignment, TeX caching and six transparent print files. The label test includes a fraction with a radical.

For a template revision, also compare fresh native exports with the offline PDFs at identical page dimensions. Check manual edits, leg switches, local wire endpoints, fill colors, clearances and title placement. Verify that optional compression preserves the dimensions, transparency and outlines. Check the paper inputs in `paper.fls`. The build reads the saved PDFs directly.

## Rebuild a copy

The disposable `build/kit.json` contains sources and examples. A source's roots and ports delimit each separately switchable leg. An instance's omit list identifies full legs to switch off. The drawing's wires contain the replacement paths and gap connectors. Import each complete label as a single filled vector. Keep temporary geometry and caches out of the paper.

Use [SKILL.md](SKILL.md) for editing and placement. Keep one source per geometry on Elements, group the two environment styles by side and put components and centers together. Place the actual-size reference and projector on Conventions with separate enlarged measurements. Place the four practice frames on Examples. Rebuilding recovers the example geometry. Preserve live manual work and links in the designated copy.
