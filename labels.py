"""Render a requested TeX expression as one vector, preserving its complete typesetting."""

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pymupdf as pdf
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".cache"
PREAMBLE = r"""\documentclass[11pt]{article}
\pdfmapfile{+lm.map}
\usepackage{lmodern,amsmath,amssymb}
\pagestyle{empty}
\newcommand{\labelpage}[1]{%
  \setbox0=\hbox{$\displaystyle #1$}%
  \typeout{TNBASE=\number\ht0}%
  \pdfpagewidth=\dimexpr\wd0+8bp\relax
  \pdfpageheight=\dimexpr\ht0+\dp0+8bp\relax
  \pdfhorigin=4bp\pdfvorigin=4bp\shipout\box0}
\begin{document}
\fontsize{10.95}{13.6}\selectfont
"""


def num(x):
    return f"{round(x, 3):g}" if abs(x) >= 0.0005 else "0"


def add_rule(pen, element):
    """Turn a straight TeX rule, including a fraction bar, into a filled outline."""
    if element.get("fill") != "none" or element.get("stroke-linecap", "butt") != "butt":
        raise ValueError("Inspect nonstandard TeX artwork before import")
    line = RecordingPen()
    parse_path(element.attrib["d"], line)
    if (
        [op for op, _ in line.value[:2]] != ["moveTo", "lineTo"]
        or len(line.value) > 3
        or (len(line.value) == 3 and line.value[2][0] != "endPath")
    ):
        raise ValueError("Only straight TeX rules can be combined automatically")
    (x, y), (u, v) = (pts[0] for _, pts in line.value[:2])
    half = float(element.attrib["stroke-width"]) / (2 * math.hypot(u - x, v - y))
    dx, dy = (y - v) * half, (u - x) * half
    pen.moveTo((x - dx, y - dy))
    for point in [(u - dx, v - dy), (u + dx, v + dy), (x + dx, y + dy)]:
        pen.lineTo(point)
    pen.closePath()


def outline(page, baseline):
    """Retain the TeX box baseline and the horizontal midpoint of the whole ink."""
    root = ET.fromstring(page.get_svg_image(text_as_path=True))
    paths = {p.get("id"): p.get("d") for p in root.findall("./{*}defs/{*}path")}
    pen = RecordingPen()
    for item in root:
        kind = item.tag.split("}")[-1]
        if kind == "defs":
            continue
        t = item.get("transform", "")
        if (
            not t.startswith("matrix(")
            or item.get("fill", "#000000") not in ("#000000", "none")
            or item.get("stroke", "#000000") != "#000000"
        ):
            raise ValueError(
                "Inspect this expression separately. The importer supports plain monochrome TeX."
            )
        target = TransformPen(pen, tuple(map(float, t[7:-1].replace(",", " ").split())))
        if kind == "use":
            parse_path(paths[item.attrib["{http://www.w3.org/1999/xlink}href"][1:]], target)
        elif kind == "path":
            add_rule(target, item)
        else:
            raise ValueError("Unsupported TeX artwork. Preserve the original and inspect it.")
    bounds = BoundsPen(None)
    pen.replay(bounds)
    if not bounds.bounds:
        raise ValueError("Empty label")
    x, y, u, v = bounds.bounds
    return {
        "d": path_string(pen.value, x, y),
        "w": u - x,
        "h": v - y,
        "ax": (u - x) / 2,
        "ay": baseline - y,
    }


def path_string(ops, x0, y0):
    # Explicitly close contours so Figma retains the holes in letters.
    tags = {"moveTo": "M", "lineTo": "L", "curveTo": "C", "closePath": "Z", "endPath": "Z"}
    return "".join(
        tags[k] + " ".join(num(x - x0) + " " + num(y - y0) for x, y in pts) for k, pts in ops
    )


def render(expressions):
    """One local pdfLaTeX invocation for all misses. Never run on untrusted input."""
    CACHE.mkdir(exist_ok=True)
    style = PREAMBLE + pdf.VersionBind + Path(__file__).read_text(encoding="utf8")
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
            heights = re.findall(rb"TNBASE=(-?[0-9]+)", result.stdout)
            if len(heights) != len(missing):
                raise ValueError("Missing TeX baseline")
            with pdf.open(Path(temp, "labels.pdf")) as doc:
                if len(doc) != len(missing):
                    raise ValueError("Expected exactly one page per label")
                for s, page, height in zip(missing, doc, heights):
                    # TeX reports scaled points. The page has a 4 bp top margin.
                    baseline = 4 + int(height) * 72 / (65536 * 72.27)
                    files[s].write_text(json.dumps(outline(page, baseline)))
    return {s: json.loads(f.read_text()) for s, f in files.items()}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tex", help="Trusted math without dollar signs. Use -- before a leading minus.")
    p.add_argument(
        "--json", action="store_true", help="Emit one path, ink midpoint and TeX baseline"
    )
    args = p.parse_args()
    s = render([args.tex])[args.tex]
    if args.json:
        print(json.dumps(s))
    else:
        print(
            '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            'viewBox="0 0 {w} {h}"><path d="{d}" fill="#17191a"/></svg>'.format(**s)
        )
        print(f"Anchor from top left = ({s['ax']}, {s['ay']})", file=sys.stderr)
