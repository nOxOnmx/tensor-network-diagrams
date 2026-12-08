"""Render trusted, glyph-only TeX labels as one compound path each."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from itertools import accumulate
from pathlib import Path

import pymupdf as pdf
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".cache"
SCALE = 4 / 3  # 1 canvas unit = 0.75 PDF points
PREAMBLE = r"""\documentclass[11pt]{article}
\pdfmapfile{+lm.map}
\usepackage{lmodern,amsmath,amssymb}
\pagestyle{empty}
\newcommand{\labelpage}[1]{%
  \setbox0=\hbox{$\displaystyle #1$}%
  \pdfpagewidth=\dimexpr\wd0+8bp\relax
  \pdfpageheight=\dimexpr\ht0+\dp0+8bp\relax
  \pdfhorigin=4bp\pdfvorigin=4bp\shipout\box0}
\begin{document}
\fontsize{10.95}{13.6}\selectfont
"""


def num(x):
    return f"{round(x, 3):g}" if abs(x) >= 0.0005 else "0"


def outline(page):
    """Resolve the glyph references once. Reject extra artwork instead of dropping it."""
    root = ET.fromstring(page.get_svg_image(text_as_path=True))
    paths = {p.get("id"): p.get("d") for p in root.findall("./{*}defs/{*}path")}
    pen = RecordingPen()
    ends = []
    for use in root:
        if use.tag.endswith("}defs"):
            continue
        t = use.get("transform", "")
        if not use.tag.endswith("}use") or not t.startswith("matrix("):
            raise ValueError(
                "Only glyph outlines are supported. Keep rules and complex equations in TeX."
            )
        a, b, c, d, x, y = map(float, t[7:-1].replace(",", " ").split())
        key = use.attrib["{http://www.w3.org/1999/xlink}href"][1:]
        parse_path(paths[key], TransformPen(pen, tuple(SCALE * v for v in (a, b, c, d, x, y))))
        ends.append(len(pen.value))
    bounds = BoundsPen(None)
    pen.replay(bounds)
    if not bounds.bounds:
        raise ValueError("Empty label")
    x0, y0, x1, y1 = bounds.bounds
    paths = []
    start = 0
    for end in ends:
        paths.append(path_string(pen.value[start:end], x0, y0))
        start = end
    path = "".join(paths)
    anchors = [
        [round(SCALE * (box[0] + box[2]) / 2 - x0, 4), round(SCALE * origin[1] - y0, 4)]
        for span in page.get_texttrace()
        for _, _, origin, box in span["chars"]
    ]
    return {
        "d": path,
        "ends": list(accumulate(map(len, paths))),
        "w": round(x1 - x0, 3),
        "h": round(y1 - y0, 3),
        "anchors": anchors,
    }


def path_string(ops, x0, y0):
    # Explicitly close contours so Figma retains the holes in letters.
    tags = {"moveTo": "M", "lineTo": "L", "curveTo": "C", "closePath": "Z", "endPath": "Z"}
    return "".join(
        tags[k] + " ".join(num(x - x0) + " " + num(y - y0) for x, y in pts)
        for k, pts in ops
    )


def fitted(shape, glyph=1, superscript=None, main=10, script=4, offset=(6, 6)):
    """Fit two ink boxes. Glyph numbers start at one. Positive offsets go right and up."""
    ends = [0] + shape["ends"]
    if len(ends) != len(shape["anchors"]) + 1 or not 1 <= glyph < len(ends):
        raise ValueError("Check glyph order before applying drawing sizes")
    if superscript is not None and (not 1 <= superscript < len(ends) or glyph == superscript):
        raise ValueError("Choose a separate superscript glyph")
    paths = [shape["d"][a:b] for a, b in zip(ends, ends[1:])]

    def metrics(path, limit):
        bounds = BoundsPen(None)
        parse_path(path, bounds)
        x, y, u, v = bounds.bounds
        return (x + u) / 2, (y + v) / 2, limit / max(u - x, v - y)

    cx, cy, scale = metrics(paths[glyph - 1], main)
    pen = RecordingPen()
    for i, path in enumerate(paths, 1):
        k, dx, dy = scale, -cx * scale, -cy * scale
        if i == superscript:
            x, y, k = metrics(path, script)
            dx, dy = offset[0] - x * k, -offset[1] - y * k
        parse_path(path, TransformPen(pen, (k, 0, 0, k, dx, dy)))
    bounds = BoundsPen(None)
    pen.replay(bounds)
    x, y, u, v = bounds.bounds
    baseline = (shape["anchors"][glyph - 1][1] - cy) * scale
    return dict(d=path_string(pen.value, x, y), w=u - x, h=v - y, ax=-x, ay=baseline - y)


def render(expressions):
    """One local pdfLaTeX invocation for all misses. Never run on untrusted input."""
    CACHE.mkdir(exist_ok=True)
    style = PREAMBLE + str(SCALE) + pdf.VersionBind + Path(__file__).read_text(encoding="utf8")
    files = {
        s: CACHE / (hashlib.sha256((style + s).encode()).hexdigest() + ".json") for s in expressions
    }
    missing = [s for s, f in files.items() if not f.is_file()]
    if missing:
        with tempfile.TemporaryDirectory() as temp:
            src = (
                PREAMBLE
                + "".join("\\labelpage{" + s + "}\n" for s in missing)
                + "\\end{document}\n"
            )
            Path(temp, "labels.tex").write_text(src, encoding="utf8")
            result = subprocess.run(
                [
                    "pdflatex",
                    "-no-shell-escape",
                    "-halt-on-error",
                    "-interaction=nonstopmode",
                    "labels.tex",
                ],
                check=False,
                cwd=temp,
                env=dict(os.environ, openin_any="p", openout_any="p"),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=45,
            )
            if result.returncode:
                raise RuntimeError(result.stdout.decode(errors="replace")[-1800:])
            with pdf.open(Path(temp, "labels.pdf")) as doc:
                if len(doc) != len(missing):
                    raise ValueError("Expected exactly one page per label")
                for s, page in zip(missing, doc):
                    files[s].write_text(json.dumps(outline(page)))
    return {s: json.loads(f.read_text()) for s, f in files.items()}


def anchored(shape, glyph=1):
    if not 1 <= glyph <= len(shape["anchors"]):
        raise ValueError("Anchor is a one-based glyph in PDF drawing order")
    ax, ay = shape["anchors"][glyph - 1]
    return {"d": shape["d"], "w": shape["w"], "h": shape["h"], "ax": ax, "ay": ay}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tex", help="Trusted math without dollar signs. Use -- before a leading minus.")
    p.add_argument("--anchor", type=int, default=1, help="One-based glyph, default 1")
    p.add_argument("--json", action="store_true", help="Emit path and anchor for a native vector")
    p.add_argument("--fit", action="store_true", help="Fit the main glyph to the starter 10*10 box")
    p.add_argument("--superscript", type=int, help="Fit this one-based script glyph at (6, 6)")
    args = p.parse_args()
    shape = render([args.tex])[args.tex]
    if args.fit or args.superscript is not None:
        s = fitted(shape, args.anchor, args.superscript)
    else:
        s = anchored(shape, args.anchor)
    if args.json:
        print(json.dumps(s))
    else:
        print(
            '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            'viewBox="0 0 {w} {h}"><path d="{d}" fill="#17191a"/></svg>'.format(**s)
        )
        print(f"Anchor from top left = ({s['ax']}, {s['ay']})", file=sys.stderr)
