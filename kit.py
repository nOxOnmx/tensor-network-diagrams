"""Reusable tensor elements and small print fixtures."""

import json
from pathlib import Path

import pymupdf as pdf

from labels import fitted, num, render

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
INK = "#17191a"
WIDTH = 0.8


# All local frames span 40 units. Ports are attachment points measured from
# the top left. On a shared port the body's center covers the touching legs.
CENTER = (20, 20)
LR = {"L": (0, 20), "R": (40, 20)}
JOINT = {"L": CENTER, "R": CENTER}
masters = {}


def put(name, ports, wire="", body="", fill="#ffffff", dot=None, origin=CENTER):
    m = dict(size=(40, 40), origin=origin, ports=ports, wire=wire, dot=dot)
    if body:
        m.update(body=body, fill=fill)
    masters[name] = m


put("site/down", dict(LR, P=(20, 40)), "M0 20 L40 20 M20 20 L20 40", dot=CENTER)
put("site/up", dict(LR, P=(20, 0)), "M0 20 L40 20 M20 20 L20 0", dot=CENTER)
put("site/center", dict(LR, P=(20, 40)), "M0 20 L12 20 M28 20 L40 20 M20 28 L20 40",
    "M28 20 C28 24.418 24.418 28 20 28 C15.582 28 12 24.418 12 20 "
    "C12 15.582 15.582 12 20 12 C24.418 12 28 15.582 28 20 Z")
put("bond/center", JOINT, body="M13 13 L27 13 L27 27 L13 27 Z")
put("bond/center-oval", JOINT, body=(
    "M28 20 C28 22.209 24.418 24 20 24 C15.582 24 12 22.209 12 20 "
    "C12 17.791 15.582 16 20 16 C24.418 16 28 17.791 28 20 Z"))
# Physical legs belong to the neighboring sites. Draw the opaque square last.
for role, half in (("operator/mpo", 8), ("operator/mpo-compact", 5)):
    a, b = 20 - half, 20 + half
    put(role, dict(LR, U=CENTER, D=CENTER), f"M0 20 L{a} 20 M{b} 20 L40 20",
        f"M{a} {a} L{b} {a} L{b} {b} L{a} {b} Z")

for side, dx in (("left", -1), ("right", 1)):
    name = "isometry/" + side
    for suffix, dy in (("", 1), ("/conjugate", -1)):
        py = 20 + 20 * dy
        legs = f"M0 20 L40 20 M20 20 L20 {py}"
        diagonal = f"M{20 + 10 * dx} 20 L20 {20 + 10 * dy}"
        put(name + suffix, dict(LR, P=(20, py)), legs + " " + diagonal)
        # The two short sides of the filled triangle already draw these wires.
        corner = 20 + 10 * dx
        cut = f"M0 20 L{min(corner, 20)} 20 M{max(corner, 20)} 20 L40 20 M20 {20+10*dy} L20 {py}"
        put(name + "/discarded" + suffix, dict(LR, P=(20, py)), cut,
            diagonal + " L20 20 Z", "#b3b3b3")

    # The optional tip-to-tip assembly keeps 40-unit site spacing too.
    left, right = (0, 32) if dx < 0 else (8, 40)
    put(name + "/bond-insert", {"L": (left, 20), "R": (right, 20), "P": (20, 40)},
        f"M{left} 20 L{right} 20 M20 20 L20 40 M{20 + 10 * dx} 20 L20 30")

    for role, radius in (("projector", 4), ("overlap", 20)):
        top, bottom = 20 - radius, 20 + radius
        outer = 20 + dx * radius
        k = 0.55228475 * radius
        cx = num(20 + dx * k)
        arc = (f"M20 {top} C{cx} {top} {outer} {num(20-k)} {outer} 20 "
               f"C{outer} {num(20+k)} {cx} {bottom} 20 {bottom}")
        put(f"identity/{role}-{side}", {"U": (20, top), "D": (20, bottom)}, arc)

    # The three exits meet bra, operator and ket at y = 0, 20 and 40.
    ports = {"B": (20, 0), "W": CENTER, "K": (20, 40)}
    x, tip = 20 + 17 * dx, 20 + 10 * dx
    cx = num(20 + dx * 17 * 0.55228475)
    arc = (f"M20 0 C{cx} 0 {x} 8.954305 {x} 20 "
           f"C{x} 31.045695 {cx} 40 20 40 M{x} 20 L20 20")
    put(f"environment/{side}-compact", ports, arc, dot=(x, 20))
    bend = num(x - dx * 7 / 3)
    put(f"environment/{side}", ports,
        f"M20 0 L{tip} 0 C{bend} 0 {x} 2.333333 {x} 7 L{x} 33 "
        f"C{x} 37.666667 {bend} 40 {tip} 40 L20 40 "
        f"M{x} 13 L{tip} 20 L{x} 27 M{tip} 20 L20 20")

diamond = "M12 20 L20 12 L28 20 L20 28 Z"
put("bond/singular-values", LR, "M0 20 L12 20 M28 20 L40 20", diamond)
put("bond/singular-values-body", {"L": (12, 20), "R": (28, 20)}, body=diamond)
for h in (10, 20):
    put(f"identity/physical-{2*h}", {"U": (20, 20-h), "D": (20, 20+h)},
        f"M20 {20-h} L20 {20+h}")

lo, hi = "18.585786", "21.414214"
put("marker/boundary", {}, f"M{lo} {lo} L{hi} {hi} M{lo} {hi} L{hi} {lo}")
for direction, a, b in (("up", (lo, hi), (hi, hi)), ("down", (lo, lo), (hi, lo)),
                        ("left", (hi, lo), (hi, hi)), ("right", (lo, lo), (lo, hi))):
    put("marker/direction-" + direction, {}, f"M20 20 L{a[0]} {a[1]} M20 20 L{b[0]} {b[1]}")


# This drawing also drives the unlabelled reference and the enlarged Figma
# preview. Order matters. Insert opaque bodies after the legs that meet there.
reference = {
    "size": (112, 60),
    "nodes": {
        "left": ("environment/left", 26, 30),
        "braL": ("isometry/left", 46, 10),
        "braR": ("isometry/right", 86, 10),
        "ketL": ("isometry/left/discarded/conjugate", 46, 50),
        "open": ("identity/physical-20", 86, 40),
        "bond": ("bond/center-oval", 66, 10),
        "wL": ("operator/mpo-compact", 46, 30),
        "wR": ("operator/mpo-compact", 86, 30),
    },
    "joins": [
        "left.B braL.L", "left.W wL.L", "left.K ketL.L",
        "braL.R bond.L", "bond.R braR.L", "wL.R wR.L",
        "braL.P wL.U", "wL.D ketL.P", "braR.P wR.U", "wR.D open.U",
    ],
    "free": "braR.R wR.R ketL.R open.D",
    "labels": [],
}


def pair(letter="T", pitch=40, replace=False):
    if pitch < 40:
        raise ValueError("Shorten the stubs before placing centers closer than 40")
    x, y = 26, 30
    return {
        "size": (52 + pitch, 56),
        "nodes": {"a": ("site/down", x, y), "b": ("site/down", x + pitch, y)},
        "joins": ["a.R b.L"],
        "free": "a.L a.P b.P b.R",
        "labels": [
            ("a", letter + "_1", x, y - 9, 1),
            (
                "b",
                r"-A_{\ell+1}^{\dagger}" if replace else letter + "_2",
                x + pitch,
                y - 9,
                2 if replace else 1,
            ),
            ("a.R", r"\gamma_1", x + pitch / 2, y + 12, 1),
        ],
    }


sandwich = {
    "size": (122, 94),
    "nodes": {
        "left": ("environment/left", 41, 47),
        "right": ("environment/right", 81, 47),
        "bra": ("site/down", 61, 27),
        "ket": ("site/up", 61, 67),
        "w": ("operator/mpo", 61, 47),
    },
    "joins": [
        "left.B bra.L", "left.W w.L", "left.K ket.L",
        "bra.R right.B", "w.R right.W", "ket.R right.K",
        "bra.P w.U", "w.D ket.P",
    ],
    "free": "",
    "labels": [
        ("bra", r"T^{*}", 61, 18, 1),
        ("w", "W", 61, 50.5, 1),
        ("ket", "T", 61, 84, 1),
        ("left", "L", 12, 50.5, 1),
        ("right", "R", 110, 50.5, 1),
    ],
}

examples = {
    "pair": pair(),
    "wide": pair("X", 56),
    "prefix": pair("X", 56, True),
    "sandwich": sandwich,
}


def layout(spec, glyphs):
    ports, parts, wires, labels = {}, [], [], []
    for name, (role, x, y) in spec["nodes"].items():
        m = masters[role]
        dx, dy = x - m["origin"][0], y - m["origin"][1]
        parts.append({"name": name, "role": role, "x": dx, "y": dy})
        for p, (u, v) in m["ports"].items():
            ports[name + "." + p] = (u + dx, v + dy)
    for edge in spec["joins"]:
        a, b = edge.split()
        p, q = ports.pop(a), ports.pop(b)  # no endpoint may be used twice
        if p != q:
            if not (a.endswith(".R") and b.endswith(".L") and p[1] == q[1] and p[0] < q[0]):
                raise ValueError(f"Unmatched ports on {edge}")
            wires.append({"name": edge, "x": p[0], "y": p[1], "length": q[0] - p[0]})
    if sorted(ports) != sorted(spec["free"].split()):
        raise ValueError("Unexpected open ends")
    for owner, tex, x, y, k in spec["labels"]:
        script = {r"T^{*}": 2, r"-A_{\ell+1}^{\dagger}": 3}.get(tex)
        # A full-height star touches the upper corner of T at the specified
        # center offset. Keep this one glyph inside its box with a visible gap.
        height = 2.5 if tex == r"T^{*}" else 4
        g = fitted(glyphs[tex], k, script, script=height)
        dx, dy = round(x - g["ax"], 3), round(y - g["ay"], 3)
        if dx < 0 or dy < 0 or dx + g["w"] > spec["size"][0] or dy + g["h"] > spec["size"][1]:
            raise ValueError(f"Enlarge the export frame for {tex}")
        tag = owner if k == 1 else f"{owner}@{k}"
        labels.append({"name": f"tex {tag} | {tex}", "x": dx, "y": dy, "d": g["d"]})
    return {"size": spec["size"], "parts": parts, "wires": wires, "labels": labels}


def path(d, x, y, line=False, fill="none"):
    paint = f'fill="{fill}" stroke="{INK}" stroke-width="{WIDTH}"' if line else f'fill="{INK}"'
    return f'<path transform="translate({num(x)} {num(y)})" {paint} d="{d}"/>'


def shape(m, x=0, y=0):
    items = [path(m["wire"], x, y, True)] if m["wire"] else []
    if m.get("body"):
        items.append(path(m["body"], x, y, True, m["fill"]))
    if m["dot"]:
        u, v = m["dot"]
        items.append(f'<circle cx="{x + u}" cy="{y + v}" r="2" fill="{INK}"/>')
    return items


def artwork(fig, x=0, y=0):
    items = []
    for a in fig["parts"]:
        items.extend(shape(masters[a["role"]], a["x"] + x, a["y"] + y))
    for a in fig["wires"]:
        items.append(path(f"M0 0 L{a['length']} 0", a["x"] + x, a["y"] + y, True))
    for a in fig["labels"]:
        items.append(path(a["d"], a["x"] + x, a["y"] + y))
    return items


def svg(size, items, scale=1):
    w, h = size
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * scale}" height="{h * scale}" '
        f'viewBox="0 0 {w} {h}">\n' + "\n".join(items) + "\n</svg>\n"
    )


def compile_kit():
    glyphs = render(t for spec in examples.values() for _, t, *_ in spec["labels"])
    figs = {key: layout(spec, glyphs) for key, spec in examples.items()}
    BUILD.mkdir(exist_ok=True)
    out = ROOT / "examples"
    out.mkdir(exist_ok=True)
    for key, m in masters.items():
        (BUILD / (key.replace("/", "-") + ".svg")).write_text(svg(m["size"], shape(m)))
    preview = layout(reference, {})
    for key, fig in dict(figs, reference=preview).items():
        items = artwork(fig)
        (BUILD / (key + ".svg")).write_text(svg(fig["size"], items))
        # Write at paper size. Strip the converter metadata and empty resources.
        raw = svg(fig["size"], items, 0.75).encode()
        with (
            pdf.open(stream=raw, filetype="svg") as drawing,
            pdf.open(stream=drawing.convert_to_pdf(), filetype="pdf") as doc,
        ):
            doc.set_metadata({})
            data = doc.tobytes(clean=True, garbage=4, deflate=True, no_new_id=True)
            target = out / (key + ".pdf")
            # Leave the timestamp intact when a manuscript dependency is unchanged.
            if not target.exists() or target.read_bytes() != data:
                target.write_bytes(data)
    # A temporary transport for tools that can create native components.
    (BUILD / "kit.json").write_text(
        json.dumps({"ink": INK, "stroke": WIDTH, "masters": masters, "examples": figs, "reference": preview})
    )
    print(f"{len(masters)} elements, {len(figs)} examples, one reference, {len(glyphs)} distinct labels")


if __name__ == "__main__":
    compile_kit()
