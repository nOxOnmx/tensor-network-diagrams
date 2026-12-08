"""Check reusable shapes, joins, optional TeX and actual-size print assets offline."""

import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import pymupdf as pdf

import kit
import labels


def check_elements():
    assert len(kit.masters) == 29 and kit.WIDTH == 1
    assert [n for n in kit.masters if n.startswith("operator/")] == ["operator/mpo"]
    for name, m in kit.masters.items():
        assert m["size"] == (40, 40) and m["origin"] == (20, 20), name
        assert all(0 <= x <= 40 and 0 <= y <= 40 for x, y in m["ports"].values()), name
        assert bool(m["ports"]) != name.startswith("marker/"), name
        if m.get("body"):
            assert m["fill"] == (kit.GRAY if "/discarded" in name else kit.WHITE)
        svg = kit.svg(m["size"], kit.shape(m))
        assert all(len(child) == 0 for child in ET.fromstring(svg)), name
        with pdf.open(stream=svg.encode(), filetype="svg") as doc:
            assert any(doc[0].get_pixmap(alpha=True).samples[3::4]), name


def check_joins():
    # The same two sites work at three pitches. Only positions and lines change.
    assert not kit.layout(kit.pair())["wires"]
    assert kit.layout(kit.pair(56))["wires"][0]["d"] == "M46 30 L62 30"
    close = kit.layout(kit.pair(32))
    assert [p["omit"] for p in close["parts"]] == [["R"], ["L"]]
    assert close["wires"][0]["d"] == "M28 30 L42 30 L56 30"
    try:
        kit.layout(kit.pair(3))
    except ValueError:
        pass
    else:
        raise AssertionError("Overlapping bodies went undetected")

    ref = kit.layout(kit.reference)
    assert len(kit.reference["joins"]) == 9
    assert set(kit.reference["free"].split()) == {"braR.R", "wR.R", "ketL.R", "wR.D"}
    assert kit.reference["nodes"]["left"][0] == "environment/left"
    centers = {key: (x, y) for key, (_, x, y) in kit.reference["nodes"].items()}
    x, y = centers["braL"]
    assert centers["braR"] == (x + 40, y) and centers["ketL"] == (x, y + 40)
    assert centers["bond"] == (x + 20, y)
    assert centers["wL"] == (x, y + 20) and centers["wR"] == (x + 40, y + 20)
    # Both original legs disappear wherever the two shortened halves share a path.
    trimmed = {p["name"] + "." + k for p in ref["parts"] for k in p["omit"]}
    assert len(ref["wires"]) == 5 and len(trimmed) == 10
    assert trimmed == {end for w in ref["wires"] for end in w["name"].split()}
    assert len(kit.layout(kit.sandwich)["wires"]) == 2

    diamond = dict(
        kit.reference, nodes=dict(kit.reference["nodes"], bond=("bond/singular-values", x + 20, y))
    )
    assert kit.layout(diamond)["wires"] == ref["wires"]
    assert kit.PROJECTOR == 8 and not kit.layout(kit.projector)["wires"]
    for side in ("left", "right"):
        ports = kit.masters["identity/projector-" + side]["ports"]
        assert ports["D"][1] - ports["U"][1] == 8


def check_labels():
    tex = kit.examples["prefix"]["labels"][0][1]
    fraction = r"\frac{A_i^*}{\sqrt{1+x^2}}"
    with tempfile.TemporaryDirectory() as temp, patch.object(labels, "CACHE", Path(temp)):
        with patch.object(labels.subprocess, "run", wraps=labels.subprocess.run) as run:
            assert labels.render([]) == {} and run.call_count == 0
            shapes = labels.render([tex, fraction, tex])
            assert run.call_count == 1
            assert labels.render([tex, fraction]) == shapes and run.call_count == 1
        for g in shapes.values():
            assert all(sub.endswith("Z") for sub in g["d"].split("M")[1:])
            assert g["ax"] == g["w"] / 2
        # Both the fraction bar and the radical overbar survive as closed paths.
        assert (
            sum(sub.count("L") == 3 and "C" not in sub for sub in shapes[fraction]["d"].split("M"))
            >= 2
        )
        figs = {k: kit.layout(v, shapes) for k, v in kit.examples.items()}
        assert [k for k, f in figs.items() if f["labels"]] == ["prefix"]
        before, after = figs["wide"], figs["prefix"]
        assert before["parts"] == after["parts"] and before["wires"] == after["wires"]
        (placed,) = after["labels"]
        assert placed["name"] == "tex b | " + tex
        assert abs(placed["x"] + shapes[tex]["ax"] - 82) < 0.001
        assert abs(placed["y"] + shapes[tex]["ay"] - 21) < 0.001
        return figs


def check_print(key, fig):
    svg = kit.svg(fig["size"], kit.artwork(fig))
    assert all(len(child) == 0 for child in ET.fromstring(svg))
    with (
        pdf.open(kit.ROOT / "examples" / (key + ".pdf")) as doc,
        pdf.open(stream=svg.encode(), filetype="svg") as ref,
    ):
        page = doc[0]
        assert len(doc) == 1 and not page.get_images() and not page.get_xobjects()
        assert not page.get_fonts() and len(page.get_contents()) == 1
        assert (page.rect.width, page.rect.height) == tuple(fig["size"])
        zoom = pdf.Matrix(8, 8)
        a = page.get_pixmap(matrix=zoom, alpha=True)
        b = ref[0].get_pixmap(matrix=zoom, alpha=True)
        assert (a.width, a.height) == (b.width, b.height) and a.samples[3] == 0
        diff = sum(abs(x - y) for x, y in zip(a.samples, b.samples)) / sum(b.samples)
        assert diff < 0.02, (key, diff)
        print(f"{key}   {Path(doc.name).stat().st_size} bytes   render difference {diff:.3%}")


if __name__ == "__main__":
    check_elements()
    check_joins()
    for key, fig in check_labels().items():
        check_print(key, fig)
    print("Passed shape, connection, whole-formula and natural-size export checks.")
