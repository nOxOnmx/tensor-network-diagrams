"""Small editable tensor diagrams. One drawing unit is one PDF point."""

import json
from pathlib import Path

import pymupdf as pdf

from labels import num, render

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
INK = "#17191a"
WHITE = "#ffffff"
GRAY = "#b3b3b3"
WIDTH = 1
SITE = 40
PROJECTOR = 8
CENTER = (20, 20)
LR = {"L": (0, 20), "R": (40, 20)}
masters = {}


def segment(*points):
    return " ".join(
        ("M" if i == 0 else "L") + num(x) + " " + num(y) for i, (x, y) in enumerate(points)
    )


def put(name, ports, wire="", body="", fill=WHITE, dot=None, roots=None):
    """Roots are the actual starts of independently adjustable legs."""
    m = {
        "size": (40, 40),
        "origin": CENTER,
        "ports": ports,
        "wire": wire,
        "dot": dot,
        "roots": roots or {},
    }
    if body:
        m.update(body=body, fill=fill)
    masters[name] = m


for direction, sign in (("down", 1), ("up", -1)):
    put(
        "site/" + direction,
        dict(LR, P=(20, 20 + 20 * sign)),
        dot=CENTER,
        roots={"L": (18, 20), "R": (22, 20), "P": (20, 20 + 2 * sign)},
    )

horizontal = {"L": (12, 20), "R": (28, 20)}
put(
    "site/center",
    dict(LR, P=(20, 40)),
    roots=dict(horizontal, P=(20, 28)),
    body="M28 20 C28 24.418 24.418 28 20 28 C15.582 28 12 24.418 12 20 "
    "C12 15.582 15.582 12 20 12 C24.418 12 28 15.582 28 20 Z",
)
put(
    "bond/center",
    LR,
    roots=horizontal,
    body="M28 20 C28 22.209 24.418 24 20 24 C15.582 24 12 22.209 12 20 "
    "C12 17.791 15.582 16 20 16 C24.418 16 28 17.791 28 20 Z",
)
put("bond/singular-values", LR, roots=horizontal, body="M12 20 L20 12 L28 20 L20 28 Z")
put(
    "operator/mpo",
    dict(LR, U=(20, 0), D=(20, 40)),
    roots=dict(horizontal, U=(20, 12), D=(20, 28)),
    body="M12 12 L28 12 L28 28 L12 28 Z",
)

for side, dx in (("left", -1), ("right", 1)):
    for suffix, dy in (("", 1), ("/conjugate", -1)):
        corner = 20 + 10 * dx
        triangle = segment((corner, 20), (20, 20 + 10 * dy), CENTER) + " Z"
        roots = {"L": (min(corner, 20), 20), "R": (max(corner, 20), 20), "P": (20, 20 + 10 * dy)}
        for sector, color in (("", WHITE), ("/discarded", GRAY)):
            put(
                "isometry/" + side + sector + suffix,
                dict(LR, P=(20, 20 + 20 * dy)),
                roots=roots,
                body=triangle,
                fill=color,
            )

    for role, radius in (("projector", PROJECTOR // 2), ("overlap", 20)):
        top, bottom = 20 - radius, 20 + radius
        outer = 20 + dx * radius
        k = 0.55228475 * radius
        cx = num(20 + dx * k)
        arc = (
            f"M20 {top} C{cx} {top} {outer} {num(20 - k)} {outer} 20 "
            f"C{outer} {num(20 + k)} {cx} {bottom} 20 {bottom}"
        )
        put(f"identity/{role}-{side}", {"U": (20, top), "D": (20, bottom)}, arc)

    ports = {"B": (20, 0), "W": CENTER, "K": (20, 40)}
    x, tip = 20 + 17 * dx, 20 + 10 * dx
    cx = num(20 + dx * 17 * 0.55228475)
    arc = (
        f"M20 0 C{cx} 0 {x} 8.954305 {x} 20 C{x} 31.045695 {cx} 40 20 40 M{x + (-2 * dx)} 20 L20 20"
    )
    put(f"environment/{side}-arc", ports, arc, dot=(x, 20))
    bend = num(x - dx * 7 / 3)
    put(
        f"environment/{side}",
        ports,
        f"M20 0 L{tip} 0 C{bend} 0 {x} 2.333333 {x} 7 L{x} 13 "
        f"M{x} 27 L{x} 33 C{x} 37.666667 {bend} 40 {tip} 40 L20 40 "
        f"M{tip} 20 L20 20",
        body=f"M{x} 13 L{tip} 20 L{x} 27 Z",
    )

for h in (10, 20):
    put(
        f"identity/physical-{2 * h}",
        {"U": (20, 20 - h), "D": (20, 20 + h)},
        f"M20 {20 - h} L20 {20 + h}",
    )

lo, hi = "18.585786", "21.414214"
put("marker/boundary", {}, f"M{lo} {lo} L{hi} {hi} M{lo} {hi} L{hi} {lo}")
for direction, a, b in (
    ("up", (lo, hi), (hi, hi)),
    ("down", (lo, lo), (hi, lo)),
    ("left", (hi, lo), (hi, hi)),
    ("right", (lo, lo), (lo, hi)),
):
    put("marker/direction-" + direction, {}, f"M20 20 L{a[0]} {a[1]} M20 20 L{b[0]} {b[1]}")


reference = {
    "size": (112, 60),
    "nodes": {
        "left": ("environment/left", 26, 30),
        "braL": ("isometry/left", 46, 10),
        "braR": ("isometry/right", 86, 10),
        "ketL": ("isometry/left/discarded/conjugate", 46, 50),
        "bond": ("bond/center", 66, 10),
        "wL": ("operator/mpo", 46, 30),
        "wR": ("operator/mpo", 86, 30),
    },
    "joins": [
        "left.B braL.L",
        "left.W wL.L",
        "left.K ketL.L",
        "braL.R bond.L",
        "bond.R braR.L",
        "wL.R wR.L",
        "braL.P wL.U",
        "wL.D ketL.P",
        "braR.P wR.U",
    ],
    "free": "braR.R wR.R ketL.R wR.D",
}


def pair(pitch=SITE):
    return {
        "size": (52 + pitch, 56),
        "nodes": {"a": ("site/down", 26, 30), "b": ("site/down", 26 + pitch, 30)},
        "joins": ["a.R b.L"],
        "free": "a.L a.P b.P b.R",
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
}

projector = {
    "size": (58, 60),
    "nodes": {
        "identity": ("identity/projector-left", 8, 30),
        "upper": ("site/up", 28, 30 - PROJECTOR / 2),
        "lower": ("site/down", 28, 30 + PROJECTOR / 2),
    },
    "joins": ["identity.U upper.L", "identity.D lower.L"],
    "free": "upper.P upper.R lower.P lower.R",
}

# This existing example explicitly supplies one complete expression and its baseline.
# All other fixtures have no notation. The same renderer accepts handwritten
# labels after transcription, without assigning symbols to roles.
examples = {
    "pair": pair(),
    "wide": pair(56),
    "prefix": dict(pair(56), labels=[("b", r"-A_{\ell+1}^{\dagger}", 82, 21)]),
    "sandwich": sandwich,
    "projector": projector,
    "reference": reference,
}


def connect(a, b, edge):
    """Return one gap or one pair of trimmed legs meeting along a single path."""
    p, q = a["tip"], b["tip"]
    if p == q:
        return None
    if p[0] != q[0] and p[1] != q[1]:
        raise ValueError(f"Route non-collinear ports explicitly on {edge}")
    axis = int(p[0] == q[0])
    x, y = a["center"][axis], b["center"][axis]
    sign = 1 if y > x else -1
    for end, direction in ((a, sign), (b, -sign)):
        root, tip = end["root"], end["tip"]
        if root and (root[1 - axis] != tip[1 - axis] or (tip[axis] - root[axis]) * direction <= 0):
            raise ValueError(f"Ports face away from the join on {edge}")
    if (q[axis] - p[axis]) * sign > 0:
        return segment(p, q)
    # The tips overlap. Stop each leg at the same point. Keep fixed arc
    # endpoints in place. The two halves share one editable vector.
    start, stop = a["root"] or p, b["root"] or q
    lo = max(sign * start[axis], sign * q[axis])
    hi = min(sign * stop[axis], sign * p[axis])
    if lo > hi:
        raise ValueError(f"Bodies or fixed ports overlap on {edge}")
    mid = list(p)
    mid[axis] = sign * min(hi, max(lo, sign * (x + y) / 2))
    for end in (a, b):
        if end["root"]:
            end["part"]["omit"].append(end["key"])
    points = [start] + ([tuple(mid)] if tuple(mid) not in (start, stop) else []) + [stop]
    return segment(*points) if start != stop else None


def layout(spec, glyphs=None):
    ports, parts, wires, labels = {}, [], [], []
    for name, (role, x, y) in spec["nodes"].items():
        m = masters[role]
        dx, dy = x - 20, y - 20
        part = {"name": name, "role": role, "x": dx, "y": dy, "omit": []}
        parts.append(part)
        for key, (u, v) in m["ports"].items():
            root = m["roots"].get(key)
            ports[name + "." + key] = {
                "tip": (u + dx, v + dy),
                "center": (x, y),
                "part": part,
                "key": key,
                "root": (root[0] + dx, root[1] + dy) if root else None,
            }
    for edge in spec["joins"]:
        a, b = edge.split()
        wire = connect(ports.pop(a), ports.pop(b), edge)
        if wire:
            wires.append({"name": edge, "d": wire})
    if sorted(ports) != sorted(spec["free"].split()):
        raise ValueError("Unexpected open ends")
    for owner, tex, x, baseline in spec.get("labels", []):
        g = glyphs[tex]
        dx, dy = round(x - g["ax"], 3), round(baseline - g["ay"], 3)
        if dx < 0 or dy < 0 or dx + g["w"] > spec["size"][0] or dy + g["h"] > spec["size"][1]:
            raise ValueError(f"Move the label or enlarge the frame for {tex}")
        labels.append({"name": f"tex {owner} | {tex}", "x": dx, "y": dy, "d": g["d"]})
    return {"size": spec["size"], "parts": parts, "wires": wires, "labels": labels}


def path(d, x, y, line=False, fill="none"):
    paint = f'fill="{fill}" stroke="{INK}" stroke-width="{WIDTH}"' if line else f'fill="{INK}"'
    return f'<path transform="translate({num(x)} {num(y)})" {paint} d="{d}"/>'


def shape(m, x=0, y=0, omit=()):
    items = [path(m["wire"], x, y, True)] if m["wire"] else []
    for key, start in m["roots"].items():
        if key not in omit:
            items.append(path(segment(start, m["ports"][key]), x, y, True))
    if m.get("body"):
        items.append(path(m["body"], x, y, True, m["fill"]))
    if m["dot"]:
        u, v = m["dot"]
        items.append(f'<circle cx="{x + u}" cy="{y + v}" r="2" fill="{INK}"/>')
    return items


def artwork(fig):
    items = [path(a["d"], 0, 0, True) for a in fig["wires"]]
    for a in fig["parts"]:
        items.extend(shape(masters[a["role"]], a["x"], a["y"], a["omit"]))
    return items + [path(a["d"], a["x"], a["y"]) for a in fig["labels"]]


def svg(size, items):
    w, h = size
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">\n' + "\n".join(items) + "\n</svg>\n"
    )


def compile_kit():
    glyphs = render(t for spec in examples.values() for _, t, *_ in spec.get("labels", []))
    figs = {key: layout(spec, glyphs) for key, spec in examples.items()}
    BUILD.mkdir(exist_ok=True)
    out = ROOT / "examples"
    out.mkdir(exist_ok=True)
    for key, m in masters.items():
        (BUILD / (key.replace("/", "-") + ".svg")).write_text(svg(m["size"], shape(m)))
    for key, fig in figs.items():
        raw = svg(fig["size"], artwork(fig)).encode()
        (BUILD / (key + ".svg")).write_bytes(raw)
        with (
            pdf.open(stream=raw, filetype="svg") as drawing,
            pdf.open(stream=drawing.convert_to_pdf(), filetype="pdf") as doc,
        ):
            doc.set_metadata({})
            data = doc.tobytes(clean=True, garbage=4, deflate=True, no_new_id=True)
            target = out / (key + ".pdf")
            if not target.exists() or target.read_bytes() != data:
                target.write_bytes(data)
    # Disposable input for a drawing client. No geometry records are embedded in PDFs.
    (BUILD / "kit.json").write_text(
        json.dumps({"ink": INK, "stroke": WIDTH, "masters": masters, "examples": figs})
    )
    print(f"{len(masters)} elements, {len(figs)} drawings, {len(glyphs)} requested labels")


if __name__ == "__main__":
    compile_kit()
