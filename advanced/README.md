# Advanced use

Not required for the [two-step quick start](../README.md). Use the [skill](../SKILL.md) for ordinary drawing.

## Customization and shared changes

Explicit instructions override defaults within their scope. Treat the live Figma file as the authority for geometry, ports, spacing and notation.

- **Conventions:** edit the relevant live text only; preserve the user's notes and layout. Refresh the dimensioned preview and caption, keeping its actual-size reference and enlarged view consistent. Defaults apply to new work; migrate existing drawings only when requested. A local exception does not change the default.
- **Shared components:** enumerate relevant pages, nested and hidden instances, swaps, scales, overrides and variable/style consumers. Resolve actual links, not just names or visual similarity. Update the source in place; repair affected wires, labels, titles, measurements and export bounds. Preserve protected overrides; flag ambiguous detached copies. For a genuinely new shape, add one source on Elements with its origin and ports.
- **Verification:** check all affected objects and unintended changes; refresh authorized mapped PDFs or identify stale/inaccessible outputs. A live Figma change does not update a saved PDF. Report affected sources, figures, repairs, preserved exceptions, conflicts and unverified outputs. Defer conflicting shared edits rather than overwrite manual work.

Do not perform project-wide migrations or repairs merely because an unrelated difference is visible. Keep audit records in the reply, not as extra drawing layers.

## Optional rendering and print tools

Run the commands below from the repository root. Python 3.10+ and the listed dependencies are needed only for these helpers. New TeX outlines also require pdfLaTeX, Latin Modern and AMS math packages. Use trusted TeX only; disabling shell escape alone is not a sandbox.

```sh
cd advanced
python -m pip install -r requirements.txt
python labels.py -- '-A_{\ell+1}^{\dagger}' > label.svg
python kit.py
python check.py
pdflatex -recorder paper.tex
```

- [labels.py](labels.py) with `--json` returns the complete outline, size, midpoint and baseline. Clear the ignored cache after font or TeX changes.
- [kit.py](kit.py) regenerates the six saved print fixtures and disposable `build/kit.json` (sources, ports, switchable legs, wires and labels). These are offline test fixtures, not a second authority for a user's live Figma copy.
- `python compact.py raw.pdf figure.pdf` optionally simplifies a plain single-page vector export while preserving dimensions and comparing transparency and rendering. It drops metadata, tagging and the embedded color profile; keep the original when those matter.
- [paper.tex](paper.tex) includes the saved PDFs at natural size without label-rendering calls. A 112 by 60 frame should yield a 112 by 60 point PDF; verify this if export behavior changes.

## Maintainer release checks

These are maintainer tasks, not onboarding requirements.

1. From another account verify viewer/copy access, local instance links and repository/template links.
2. In a fresh AI conversation, try a bare MPS/MPO sketch, a marked expression, ambiguous handwriting and a multi-term projector or environment sketch. Check that the ordinary workflow needs no configuration and yields a mathematically correct editable drawing, preview and requested PDF.
3. For advanced edits, move a label/caption manually, then change a shared component or spacing. Check dependent connections, protected placements, titles, preview and saved exports. Confirm isolated edits leave siblings untouched.
4. Run offline checks and compare native exports at equal page dimensions when changing the template. The fixtures cover 29 source shapes, touching/wider/narrower joins, shared ports, projector alignment, TeX caching and six transparent PDFs. Verify the paper inputs in `paper.fls`. Rebuilding fixtures does not prove that the live Figma file or an independent duplicate is correct.
5. Agree on code/artwork reuse terms before announcing a public release. External duplication and reuse terms remain unverified.

Keep private sketches, caches and temporary exports out of Git.
