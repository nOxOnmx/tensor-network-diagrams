"""Reusable tensor elements and four small print fixtures."""

import json
from pathlib import Path

import pymupdf as pdf

from labels import anchored, num, render

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
INK = "#17191a"
WIDTH = 0.8


def master(size, origin, ports, wire, dot=None):
    return {"size": size, "origin": origin, "ports": ports, "wire": wire, "dot": dot}


# Ports are in local frame coordinates, measured right and down. The arc's
# origin is the middle exit. Its outer dot is the body of the environment.
LR = {"L": (4, 24), "R": (44, 24)}
masters = {
    "site/down": master(
        (48, 48), (24, 24), dict(LR, P=(24, 44)), "M4 24 L44 24 M24 24 L24 44", (24, 24)
    ),
    "site/up": master(
        (48, 48), (24, 24), dict(LR, P=(24, 4)), "M4 24 L44 24 M24 24 L24 4", (24, 24)
    ),
    "bond/center": master(
        (48, 48), (24, 24), LR, "M4 24 L17 24 M31 24 L44 24 M17 17 L31 17 L31 31 L17 31 Z"
    ),
    "operator/mpo": master(
        (48, 48),
        (24, 24),
        dict(LR, U=(24, 4), D=(24, 44)),
        "M4 24 L14 24 M34 24 L44 24 M24 4 L24 14 M24 34 L24 44 M14 14 L34 14 L34 34 L14 34 Z",
    ),
    "environment/left": master(
        (32, 88),
        (26, 44),
        {"B": (26, 4), "W": (26, 44), "K": (26, 84)},
        "M26 4 C14.954 4 6 21.909 6 44 C6 66.091 14.954 84 26 84 M6 44 L26 44",
        (6, 44),
    ),
    "environment/right": master(
        (32, 88),
        (6, 44),
        {"B": (6, 4), "W": (6, 44), "K": (6, 84)},
        "M6 4 C17.046 4 26 21.909 26 44 C26 66.091 17.046 84 6 84 M26 44 L6 44",
        (26, 44),
    ),
}


def add_elements():
    """Keep each shape once, with port positions in its own local coordinates."""

    def put(name, ports, wire="", body="", fill="#ffffff", dot=None):
        m = master((48, 48), (24, 24), ports, wire, dot)
        if body:
            m.update(body=body, fill=fill)
        masters[name] = m

    for side, dx in (("left", -1), ("right", 1)):
        name = "isometry/" + side
        for suffix, dy in (("", 1), ("/conjugate", -1)):
            ports = dict(LR, P=(24, 24 + 20 * dy))
            legs = f"M4 24 L44 24 M24 24 L24 {ports['P'][1]}"
            diagonal = f"M{24 + 10 * dx} 24 L24 {24 + 10 * dy}"
            put(name + suffix, ports, legs + " " + diagonal)
            put(name + "/discarded" + suffix, ports, legs, diagonal + " L24 24 Z", "#b3b3b3")
        left, right = (4, 36) if dx < 0 else (12, 44)
        put(name + "/bond-insert", {"L": (left, 24), "R": (right, 24), "P": (24, 44)},
            f"M{left} 24 L{right} 24 M24 24 L24 44 M{24 + 10 * dx} 24 L24 34")

        # Each arc runs from the upper port to the lower port, around the outside.
        for role, radius in (("projector", 4), ("overlap", 20)):
            top, bottom = 24 - radius, 24 + radius
            outer = 24 + dx * radius
            k = 0.55228475 * radius
            cx = num(24 + dx * k)
            arc = (f"M24 {top} C{cx} {top} {outer} {num(24-k)} {outer} 24 "
                   f"C{outer} {num(24+k)} {cx} {bottom} 24 {bottom}")
            put(f"identity/{role}-{side}", {"U": (24, top), "D": (24, bottom)}, arc)
            if role == "overlap":
                put(f"environment/{side}-compact", {"B": (24, 4), "W": (24, 24), "K": (24, 44)},
                    arc + f" M{outer} 24 L24 24", dot=(outer, 24))

    legs = "M4 24 L16 24 M32 24 L44 24"
    put("site/center", dict(LR, P=(24, 44)), legs + " M24 32 L24 44",
        "M32 24 C32 28.418 28.418 32 24 32 C19.582 32 16 28.418 16 24 "
        "C16 19.582 19.582 16 24 16 C28.418 16 32 19.582 32 24 Z")
    put("bond/center-oval", LR, legs,
        "M32 24 C32 26.209 28.418 28 24 28 C19.582 28 16 26.209 16 24 "
        "C16 21.791 19.582 20 24 20 C28.418 20 32 21.791 32 24 Z")
    put("operator/mpo-compact", dict(LR, U=(24, 4), D=(24, 44)),
        legs + " M24 4 L24 16 M24 32 L24 44", "M16 16 L32 16 L32 32 L16 32 Z")
    diamond = "M16 24 L24 16 L32 24 L24 32 Z"
    put("bond/singular-values", LR, legs, diamond)
    put("bond/singular-values-body", {"L": (16, 24), "R": (32, 24)}, body=diamond)
    for h in (20, 24):
        put(f"identity/physical-{2*h}", {"U": (24, 24-h), "D": (24, 24+h)},
            f"M24 {24-h} L24 {24+h}")

    # Markers overlay a leg. Their origin is an anchor and consumes no port.
    lo, hi = "22.585786", "25.414214"
    put("marker/boundary", {}, f"M{lo} {lo} L{hi} {hi} M{lo} {hi} L{hi} {lo}")
    for direction, a, b in (("up", (lo, hi), (hi, hi)), ("down", (lo, lo), (hi, lo)),
                            ("left", (hi, lo), (hi, hi)), ("right", (lo, lo), (lo, hi))):
        put("marker/direction-" + direction, {}, f"M24 24 L{a[0]} {a[1]} M24 24 L{b[0]} {b[1]}")


add_elements()


def pair(letter="M", pitch=40, replace=False):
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
    "size": (136, 142),
    "nodes": {
        "bra": ("site/down", 68, 31),
        "w": ("operator/mpo", 68, 71),
        "ket": ("site/up", 68, 111),
        "left": ("environment/left", 48, 71),
        "right": ("environment/right", 88, 71),
    },
    "joins": [
        "left.B bra.L",
        "left.W w.L",
        "left.K ket.L",
        "bra.R right.B",
        "w.R right.W",
        "ket.R right.K",
        "bra.P w.U",
        "w.D ket.P",
    ],
    "free": "",
    "labels": [
        ("bra", r"M^{*}", 68, 21, 1),
        ("w", "W", 68, 76, 1),
        ("ket", "M", 68, 131, 1),
        ("left", "L", 14, 76, 1),
        ("right", "R", 122, 76, 1),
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
        g = anchored(glyphs[tex], k)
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
    for key, fig in figs.items():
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
        json.dumps({"ink": INK, "stroke": WIDTH, "masters": masters, "examples": figs})
    )
    print(f"{len(masters)} masters, {len(figs)} figures, {len(glyphs)} distinct labels")


if __name__ == "__main__":
    compile_kit()
