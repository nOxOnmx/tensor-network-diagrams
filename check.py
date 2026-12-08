"""Exercise the starter without Figma or a network connection."""

import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import pymupdf as pdf
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path

import kit
import labels


def check_elements():
    """Exercise every standalone SVG and the specialized bond-insertion ports."""
    assert len(kit.masters) == 34
    for name, m in kit.masters.items():
        w, h = m["size"]
        assert (w, h) == (40, 40) and m["origin"] == (20, 20), name
        assert all(0 <= x <= w and 0 <= y <= h for x, y in m["ports"].values()), name
        assert bool(m["ports"]) != name.startswith("marker/"), name
        svg = kit.svg(m["size"], kit.shape(m))
        assert all(len(child) == 0 for child in ET.fromstring(svg)), name
        with pdf.open(stream=svg.encode(), filetype="svg") as doc:
            assert any(doc[0].get_pixmap(alpha=True).samples[3::4]), name
    insertion = {
        "nodes": {
            "a": ("isometry/left/bond-insert", 20, 20),
            "s": ("bond/singular-values-body", 40, 20),
            "b": ("isometry/right/bond-insert", 60, 20),
        },
        "joins": ["a.R s.L", "s.R b.L"],
        "free": "a.L a.P b.P b.R",
        "labels": [],
        "size": (80, 40),
    }
    assert not kit.layout(insertion, {})["wires"]
    print("Checked all element SVGs, marker anchors and bond insertion.")


def check_reference():
    spec = kit.reference
    fig = kit.layout(spec, {})
    assert len(spec["joins"]) == 10 and not fig["wires"]
    assert set(spec["free"].split()) == {"braR.R", "wR.R", "ketL.R", "open.D"}
    assert spec["nodes"]["left"][0] == "environment/left"
    centers = {key: (x, y) for key, (_, x, y) in spec["nodes"].items()}
    x, y = centers["braL"]
    assert centers["braR"] == (x + 40, y)
    assert centers["ketL"] == (x, y + 40)
    assert centers["bond"] == (x + 20, y)
    assert centers["wL"] == (x, y + 20) and centers["wR"] == (x + 40, y + 20)
    for role in ("bond/center", "bond/center-oval", "operator/mpo", "operator/mpo-compact"):
        m = kit.masters[role]
        a, b = "LR" if role.startswith("bond") else "UD"
        assert m["ports"][a] == m["ports"][b] == m["origin"]
        assert m["fill"] == "#ffffff"
    order = [p["name"] for p in fig["parts"]]
    assert set(order[-3:]) == {"bond", "wL", "wR"}
    return fig


def check_script(shape):
    # T and the star are each one contour in this fixture. Check their ink
    # centers, the local fit and the unscaled drawing units independently.
    boxes = []
    for sub in shape["d"].split("M")[1:]:
        pen = BoundsPen(None)
        parse_path("M" + sub, pen)
        boxes.append(pen.bounds)
    (x, y, u, v), (a, b, c, d) = boxes
    assert abs(max(u - x, v - y) - 10) < 0.002
    assert abs(max(c - a, d - b) - 2.5) < 0.002
    assert abs((a + c - x - u) / 2 - 6) < 0.002
    assert abs((y + v - b - d) / 2 - 6) < 0.002


def check():
    check_elements()
    with tempfile.TemporaryDirectory() as temp, patch.object(labels, "CACHE", Path(temp)):
        inputs = [s for e in kit.examples.values() for _, s, *_ in e["labels"]]
        with patch.object(labels.subprocess, "run", wraps=labels.subprocess.run) as run:
            shapes = labels.render(inputs)
            assert run.call_count == 1 and len(shapes) == len(set(inputs))
            assert labels.render(inputs) == shapes and run.call_count == 1
            labels.render(inputs + ["Y_3"])
            assert run.call_count == 2
        for g in shapes.values():
            # Implicitly closed subpaths lose counters in some Figma imports.
            assert all(sub.endswith("Z") for sub in g["d"].split("M")[1:])
        figs = {k: kit.layout(v, shapes) for k, v in kit.examples.items()}
        figs["reference"] = check_reference()
        assert not figs["reference"]["labels"]
        check_script(figs["sandwich"]["labels"][0])
        assert not figs["pair"]["wires"] and not figs["sandwich"]["wires"]
        assert [w["length"] for w in figs["wide"]["wires"]] == [16]
        before, after = figs["wide"], figs["prefix"]
        assert before["parts"] == after["parts"] and before["wires"] == after["wires"]
        assert before["labels"][::2] == after["labels"][::2]
        tex = kit.examples["prefix"]["labels"][1][1]
        fitted = labels.fitted(shapes[tex], 2, 3)
        ax, ay = fitted["ax"], fitted["ay"]
        placed = after["labels"][1]
        assert abs(placed["x"] + ax - 82) < 0.001 and abs(placed["y"] + ay - 21) < 0.001
        try:
            kit.pair(pitch=39)
        except ValueError:
            pass
        else:
            raise AssertionError("Overlapping stubs went undetected")
        for key, fig in figs.items():
            # Compare the committed print PDF with newly drawn artwork at equal scale.
            svg = kit.svg(fig["size"], kit.artwork(fig))
            assert all(len(child) == 0 for child in ET.fromstring(svg))
            with (
                pdf.open(kit.ROOT / "examples" / (key + ".pdf")) as doc,
                pdf.open(stream=svg.encode(), filetype="svg") as ref,
            ):
                page = doc[0]
                assert len(doc) == 1 and not page.get_images() and not page.get_xobjects()
                assert not page.get_fonts() and len(page.get_contents()) == 1
                assert [page.rect.width, page.rect.height] == [u * 0.75 for u in fig["size"]]
                a = page.get_pixmap(matrix=pdf.Matrix(8, 8), alpha=True)
                b = ref[0].get_pixmap(matrix=pdf.Matrix(6, 6), alpha=True)
                assert (a.width, a.height) == (b.width, b.height)
                diff = sum(abs(x - y) for x, y in zip(a.samples, b.samples)) / sum(b.samples)
                assert diff < 0.02, (key, diff)
                print(
                    f"{key}   {Path(doc.name).stat().st_size} bytes   render difference {diff:.3%}"
                )
    print("Passed label caching, contours, placement, connectivity and print checks.")


if __name__ == "__main__":
    check()
