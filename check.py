"""Exercise the starter without Figma or a network connection."""

import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import pymupdf as pdf

import kit
import labels


def check_elements():
    """Exercise every standalone SVG and the specialized bond-insertion ports."""
    assert len(kit.masters) == 34
    for name, m in kit.masters.items():
        w, h = m["size"]
        assert all(0 <= x <= w and 0 <= y <= h for x, y in m["ports"].values()), name
        assert bool(m["ports"]) != name.startswith("marker/"), name
        svg = kit.svg(m["size"], kit.shape(m))
        assert all(len(child) == 0 for child in ET.fromstring(svg)), name
        with pdf.open(stream=svg.encode(), filetype="svg") as doc:
            assert any(doc[0].get_pixmap(alpha=True).samples[3::4]), name
    insertion = {
        "nodes": {
            "a": ("isometry/left/bond-insert", 24, 24),
            "s": ("bond/singular-values-body", 44, 24),
            "b": ("isometry/right/bond-insert", 64, 24),
        },
        "joins": ["a.R s.L", "s.R b.L"],
        "free": "a.L a.P b.P b.R",
        "labels": [],
        "size": (88, 48),
    }
    assert not kit.layout(insertion, {})["wires"]
    print("Checked all element SVGs, marker anchors and bond insertion.")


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
        assert not figs["pair"]["wires"] and not figs["sandwich"]["wires"]
        assert [w["length"] for w in figs["wide"]["wires"]] == [16]
        before, after = figs["wide"], figs["prefix"]
        assert before["parts"] == after["parts"] and before["wires"] == after["wires"]
        assert before["labels"][::2] == after["labels"][::2]
        tex = kit.examples["prefix"]["labels"][1][1]
        ax, ay = shapes[tex]["anchors"][1]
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
