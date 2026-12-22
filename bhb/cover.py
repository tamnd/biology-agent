"""The covers of the volumes: one design for the whole series, drawn from the data of volume.yaml.

Each cover has the cloth colour of its shelf, a motif from the biology of the shelf drawn in thin cream lines with one
mark in gold, and the type: the series and the level at the top, the code in gold, the title and the author at the
bottom. The number of the volume changes the motif (the shape of a cell, the pair of a karyotype, the branches of a
tree, ...), and most shelves have two motifs, one for the odd numbers and one for the even ones, so each volume of a
shelf has its own picture. A school volume has a picture of its subject (SCHOOL: a ladybird for S1, a child for S2, a
bean that grows for S3), or a leaf. The number also makes the cloth a little darker (cloth), so two volumes of a shelf
side by side differ.

The motif is a list of shapes (lines, circles, polygons) in a box of 700 by 1000 units, the page of the PDF at 7 by
10 inches. Two writers draw the same list:

    art_svg(code, title, level)       the picture without type, for the web: the type of the web cover is HTML
                                      over the picture, in the font of the site (cover_html, and shelf_css for the
                                      colours of a shelf)
    cover_png(vol, ...)               the whole cover with its type, with Pillow, for the PDF and the EPUB

A new volume gets its cover from its code, title and level, with no other input.
"""

from __future__ import annotations

import html
import math
import re
import textwrap

W, H = 700, 1000
BOX = (60, 130, 640, 610)          # the box of the motif: left, top, right, bottom

CREAM = "F6F1E4"
GOLD = "E9C46A"

# The cloth of each shelf: dark enough that cream type has a contrast of 4.5 or more.
CLOTH = {
    "S": "A8432C",   # School biology: terracotta
    "F": "3F4B59",   # Foundations and methods: slate
    "M": "5A3796",   # Molecules of life: violet
    "C": "0B6E70",   # Cells: teal
    "G": "24479C",   # Genes and genomes: cobalt
    "D": "A93A63",   # Development, reproduction and ageing: rose
    "B": "77651A",   # Microbes and viruses: mustard
    "P": "2F7A2E",   # Plants, algae and fungi: leaf green
    "A": "7D4A22",   # Animals and physiology: chestnut
    "N": "1D2145",   # Nervous systems and behaviour: night blue
    "H": "861A2C",   # Health, immunity and disease: blood red
    "E": "17402F",   # Evolution and the history of life: forest
    "L": "1C6C9C",   # Ecology and the living Earth: sea blue
    "T": "82308A",   # Systems and synthetic biology: magenta
    "X": "2B2724",   # Frontiers: charcoal
}
SHELF_NAMES = {"S": "School biology", "F": "Foundations and methods", "M": "Molecules of life", "C": "Cells",
               "G": "Genes and genomes", "D": "Development, reproduction and ageing", "B": "Microbes and viruses",
               "P": "Plants, algae and fungi", "A": "Animals and physiology", "N": "Nervous systems and behaviour",
               "H": "Health, immunity and disease", "E": "Evolution and the history of life",
               "L": "Ecology and the living Earth", "T": "Systems and synthetic biology", "X": "Frontiers"}
SOURCE = "bhb/cover.py of tamnd/biology-agent"


def _rgb(hexs: str) -> tuple[int, int, int]:
    return tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb) -> str:
    return "".join(f"{round(c):02X}" for c in rgb)


def mix(a: str, b: str, t: float) -> str:
    """The colour t of the way from a to b."""
    return _hex(x + (y - x) * t for x, y in zip(_rgb(a), _rgb(b), strict=True))


def shelf_of(code: str) -> str:
    return (code[:1] or "A").upper()


def number_of(code: str) -> int:
    m = re.search(r"\d+", code)
    return int(m.group()) if m else 1


def cloth(code: str) -> str:
    """The cloth of a volume: the colour of its shelf, made a little darker by an amount that the number of the
    volume sets, so that two volumes of a shelf side by side are not the same colour. Darker only: the cream type
    keeps its contrast."""
    base = CLOTH.get(shelf_of(code), CLOTH["X"])
    t = (number_of(code) * 0.6180339887) % 1      # the golden ratio spreads the numbers over [0, 1)
    return mix(base, "000000", 0.3 * t)


def palette(code: str) -> dict[str, str]:
    """The colours of a cover: the cloth, the cream of the type, two strengths of line, and the gold."""
    bg = cloth(code)
    return {"bg": bg, "ink": CREAM, "line": mix(bg, CREAM, 0.62), "faint": mix(bg, CREAM, 0.26),
            "fill": mix(bg, CREAM, 0.12), "gold": GOLD}


def luminance(hexs: str) -> float:
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in _rgb(hexs))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ------------------------------------------------------------------ the shapes

# A shape is a tuple: ("line", points, colour, width), ("circle", cx, cy, r, fill, stroke, width) or
# ("poly", points, fill, stroke, width). A colour is a role of palette() or None.

class Rng:
    """A small linear congruential generator, so that a motif is the same on every machine and in every run."""

    def __init__(self, seed: int):
        self.s = (seed * 2654435761 + 12345) % 2**32

    def __call__(self) -> float:
        self.s = (1664525 * self.s + 1013904223) % 2**32
        return self.s / 2**32


def _clip(p, q, box):
    """The part of the segment pq in the box (Liang and Barsky), or None."""
    (x0, y0), (x1, y1) = p, q
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, x0 - box[0]), (dx, box[2] - x0), (-dy, y0 - box[1]), (dy, box[3] - y0)):
        if pp == 0:
            if qq < 0:
                return None
            continue
        t = qq / pp
        if pp < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)


def _centre():
    return (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2


def _arc(x0, x1, y, h, up=True, k=24):
    """Half of an ellipse from (x0, y) to (x1, y), h high, above the line or below it."""
    cx, rx = (x0 + x1) / 2, (x1 - x0) / 2
    s = -1 if up else 1
    return [(cx - rx * math.cos(math.pi * i / k), y + s * h * math.sin(math.pi * i / k)) for i in range(k + 1)]


def _arrow(p, q, role, width, head=26) -> list:
    """A line from p to q with a filled head at q."""
    (x0, y0), (x1, y1) = p, q
    a = math.atan2(y1 - y0, x1 - x0)
    left = (x1 - head * math.cos(a - 0.42), y1 - head * math.sin(a - 0.42))
    right = (x1 - head * math.cos(a + 0.42), y1 - head * math.sin(a + 0.42))
    back = (x1 - 0.8 * head * math.cos(a), y1 - 0.8 * head * math.sin(a))
    return [("line", [p, back], role, width), ("poly", [q, left, right], role, None, 0)]


def _inside(pts, box=BOX, pad=0) -> list:
    """The runs of a polyline that stay in the box, each of two points or more."""
    runs, cur = [], []
    for x, y in pts:
        if box[0] - pad <= x <= box[2] + pad and box[1] - pad <= y <= box[3] + pad:
            cur.append((x, y))
        else:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
    if len(cur) > 1:
        runs.append(cur)
    return runs


def _pol(cx, cy, r, a):
    """The point at the distance r and the angle a (radians, clockwise on the page) from (cx, cy)."""
    return cx + r * math.cos(a), cy + r * math.sin(a)


def _ell(cx, cy, rx, ry, rot=0.0, k=40, a0=0.0, a1=2 * math.pi):
    """The points of an ellipse turned by rot, or of its part from the angle a0 to a1. A whole ellipse has no
    double point at the end, as a polygon wants it."""
    c, s = math.cos(rot), math.sin(rot)
    whole = abs(a1 - a0 - 2 * math.pi) < 1e-9
    out = []
    for i in range(k if whole else k + 1):
        a = a0 + (a1 - a0) * i / k
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


def _smooth(pts, closed=False, k=8):
    """A smooth curve (Catmull and Rom) through the points."""
    m = len(pts)
    out = []
    for i in range(m if closed else m - 1):
        p0, p1, p2, p3 = (pts[j % m] if closed else pts[max(0, min(m - 1, j))] for j in range(i - 1, i + 3))
        for q in range(k):
            t = q / k
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t**3)
                             for a, b, c, d in zip(p0, p1, p2, p3, strict=True)))
    return out if closed else [*out, pts[-1]]


def _move(shapes, scale=1.0, rot=0.0, dx=0.0, dy=0.0) -> list:
    """The shapes made larger by scale, turned by rot about the origin, then moved by (dx, dy). The widths stay."""
    c, s = scale * math.cos(rot), scale * math.sin(rot)

    def at(p):
        return p[0] * c - p[1] * s + dx, p[0] * s + p[1] * c + dy
    return [("circle", *at(x[1:3]), x[3] * scale, *x[4:]) if x[0] == "circle" else (x[0], [at(p) for p in x[1]], *x[2:])
            for x in shapes]


def _fit(shapes, box=BOX, pad=8) -> list:
    """The shapes at the largest size at which they fill the box, in its middle."""
    xs, ys = [], []
    for s in shapes:
        r = s[3] if s[0] == "circle" else 0
        for x, y in [s[1:3]] if r else s[1]:
            xs += [x - r, x + r]
            ys += [y - r, y + r]
    k = min((box[2] - box[0] - 2 * pad) / (max(xs) - min(xs)), (box[3] - box[1] - 2 * pad) / (max(ys) - min(ys)))
    return _move(shapes, k, 0, (box[0] + box[2]) / 2 - k * (max(xs) + min(xs)) / 2,
                 (box[1] + box[3]) / 2 - k * (max(ys) + min(ys)) / 2)


def _leaf(x, y, size, rot, role="line", vein="faint", width=2.0, fill="fill", wide=0.42, veins=5) -> list:
    """A leaf with its stalk at (x, y), that points along the angle rot: the blade, the midrib and side veins."""
    def half(t):
        return wide * size * max(0.0, math.sin(math.pi * t**0.72))**(0.75 + 0.6 * t)
    ts = [(i / 26)**1.7 for i in range(27)]                         # more points near the stalk, where it bends
    edge = [(size * t, -half(t)) for t in ts] + [(size * t, half(t)) for t in reversed(ts[1:-1])]
    out = [("poly", edge, fill, role, width), ("line", [(-0.12 * size, 0), (size * 0.94, 0)], role, width)]
    for i in range(1, veins + 1):
        t = 0.1 + 0.62 * i / (veins + 0.5)
        for s in (-1, 1):
            u = t + 0.17
            out.append(("line", [(size * t, 0), (size * u, s * 0.8 * half(u))], vein, width * 0.8))
    return _move(out, 1, rot, x, y)


def _fish(x, y, size, right=True, role="line", fill="fill", width=2.2) -> list:
    """A fish of the length size with its middle at (x, y): the body, the tail, the fins, the gill cover and the
    eye."""
    s = 1 if right else -1

    def at(u, v):
        return x + s * u * size, y + v * size
    body = [at(0.5 - 0.72 * t, -0.19 * math.sin(math.pi * t**0.72) - 0.012) for t in (i / 18 for i in range(19))]
    under = [at(0.5 - 0.72 * t, 0.17 * math.sin(math.pi * t**0.72) + 0.012)
             for t in (i / 18 for i in range(18, -1, -1))]
    return [("poly", [at(-0.2, 0), at(-0.5, -0.17), at(-0.43, 0), at(-0.5, 0.17)], fill, role, width),
            ("poly", [at(0.16, -0.17), at(-0.02, -0.29), at(-0.1, -0.13)], fill, role, width),
            ("poly", [at(0.02, 0.15), at(-0.08, 0.25), at(-0.12, 0.1)], fill, role, width),
            ("poly", body + under, "bg", role, width),
            ("line", [at(0.27 - 0.05 * math.cos(a), 0.12 * math.sin(a)) for a in (-1.2 + 0.24 * i for i in range(11))],
             role, width * 0.8),
            ("circle", *at(0.37, -0.045), max(2.5, 0.018 * size), role, None, 0)]


def _oval(cx, cy, rx, ry, rot=0.0, fill="fill", stroke="line", width=2.0, k=40):
    return ("poly", _ell(cx, cy, rx, ry, rot, k), fill, stroke, width)


def _inner(p, poly) -> bool:
    """If the point p is in the polygon."""
    inn = False
    for (x0, y0), (x1, y1) in zip(poly, [*poly[1:], poly[0]], strict=True):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0):
            inn = not inn
    return inn


def _rod(cx, cy, length, r, rot=0.0, fill="fill", stroke="line", width=2.0):
    """A rod with round ends, as a bacillus or an arm of a chromosome."""
    h = length / 2 - r
    pts = [_pol(h, 0, r, a) for a in (-math.pi / 2 + math.pi * i / 12 for i in range(13))]
    pts += [_pol(-h, 0, r, a) for a in (math.pi / 2 + math.pi * i / 12 for i in range(13))]
    return _move([("poly", pts, fill, stroke, width)], 1, rot, cx, cy)[0]


def _tbar(pts, role, width, bar=15) -> list:
    """A line with a bar across its end: the sign of repression in a drawing of a gene circuit."""
    (x0, y0), (x1, y1) = pts[-2:]
    a = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
    return [("line", pts, role, width), ("line", [_pol(x1, y1, bar, a), _pol(x1, y1, -bar, a)], role, width)]


# ------------------------------------------------------------------ the school pictures

def school_leaf(n: int) -> list:
    """A leaf with its veins and a gold midrib: the picture of a school volume that has none of its own."""
    cx, cy = _centre()
    out = _leaf(cx - 220, cy + 150, 500, -0.6 - 0.04 * (n % 5), "ink", "line", 2.6, veins=5 + n % 4)
    return [*out[:1], *out[2:], (*out[1][:2], "gold", 3.6)]


def school_ladybird(n: int) -> list:
    """S1, living things: a ladybird with seven spots, six legs and two feelers, on a leaf."""
    cx, cy = _centre()
    out = _leaf(cx - 236, cy + 118, 530, -0.52, "line", "faint", 2.2)
    bug = []
    for s in (-1, 1):
        for dx, a in ((-62, 2.3), (0, 1.62), (58, 0.95)):          # the legs, in three pairs
            p = (dx, s * 70)
            q = _pol(*p, 62, s * a)
            bug.append(("line", [p, q, _pol(*q, 30, s * (a + (0.7 if dx < 0 else -0.5)))], "ink", 4))
        bug.append(("line", _smooth([(118, s * 14), (150, s * 34), (166, s * 62)]), "ink", 3))
    bug.append(_oval(105, 0, 34, 36, 0, "bg", "ink", 3))                           # the head
    bug.append(_oval(74, 0, 42, 66, 0, "line", "ink", 3))                          # the shield
    bug.append(_oval(-14, 0, 102, 88, 0, "gold", "ink", 3))                        # the two wing cases
    bug.append(("line", [(88, 0), (-116, 0)], "bg", 4))
    spots = [(66, 0)] + [(x, s * y) for x, y in ((28, 48), (-28, 34), (-66, 50)) for s in (-1, 1)]
    bug += [("circle", x, y, 14, "bg", None, 0) for x, y in spots]
    return out + _move(bug, 1, -0.52, cx - 20, cy + 4)


def school_body(n: int) -> list:
    """S2, my body: a child with open arms, the big bones in faint lines and the heart in gold."""
    cx, _ = _centre()

    def limb(pts, w):
        return [("line", pts, "ink", w), ("line", pts, "bg", w - 6)]
    arms = [[(cx + s * 40, 262), (cx + s * 118, 232), (cx + s * 180, 168)] for s in (-1, 1)]
    legs = [[(cx + s * 28, 416), (cx + s * 48, 506), (cx + s * 58, 590)] for s in (-1, 1)]
    out = []
    for pts in arms:
        out += limb(pts, 42)
    for pts in legs:
        out += limb(pts, 52)
    out.append(("poly", _smooth([(cx - 58, 246), (cx, 238), (cx + 58, 246), (cx + 52, 340), (cx + 58, 424), (cx, 440),
                                 (cx - 58, 424), (cx - 52, 340)], True), "bg", "ink", 3))
    out += [("line", pts, "faint", 5) for pts in arms + legs]
    out.append(("line", [(cx, 236), (cx, 404)], "faint", 5))
    for i in range(4):                                             # ribs
        out += [("line", _smooth([(cx, 262 + 20 * i), (cx + s * 28, 264 + 20 * i), (cx + s * 40, 278 + 20 * i)]),
                 "faint", 3) for s in (-1, 1)]
    out.append(("poly", _ell(cx, 408, 40, 16), "faint", None, 0))
    out += [("circle", cx, 186, 54, "bg", "ink", 3), ("circle", cx - 18, 180, 5, "ink", None, 0),
            ("circle", cx + 18, 180, 5, "ink", None, 0), ("line", _arc(cx - 20, cx + 20, 200, 13, False), "ink", 3)]
    return [*out, ("poly", _heart(cx + 9, 300, 24), "gold", None, 0)]


def _heart(cx, cy, r):
    """The sign of a heart."""
    return [(cx + r * 16 * math.sin(t)**3 / 16,
             cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
            for t in (2 * math.pi * i / 60 for i in range(60))]


def school_seedling(n: int) -> list:
    """S3, plants and seeds: a bean grows in four steps. The root goes down first, then the stem goes up."""
    x0, x1, soil = BOX[0], BOX[2], 440
    out = [("line", [(x0, soil), (x1, soil)], "line", 2.6)]
    rng = Rng(n)
    out += [("circle", x0 + 10 + (x1 - x0 - 20) * rng(), soil + 16 + 145 * rng(), 2 + 2 * rng(), "faint", None, 0)
            for _ in range(70)]
    for i, x in enumerate((118, 262, 418, 562)):
        if i:                                                      # the root and its side roots
            deep = (0, 70, 110, 140)[i]
            out.append(("line", _smooth([(x, soil + 24), (x + 5, soil + 24 + deep / 2), (x - 3, soil + 24 + deep)]),
                        "ink", 4))
            for j in range(3 * (i - 1)):
                y, s = soil + 44 + 18 * j, 1 if j % 2 else -1
                out.append(("line", _smooth([(x + 3, y), (x + s * 22, y + 14), (x + s * 36, y + 32)]), "line", 2.4))
        if i == 0:
            out.append(_oval(x, soil + 30, 30, 20, 0.2, "gold", "ink", 2.4))
            out.append(("line", _arc(x - 11, x + 11, soil + 20, 8, False), "bg", 3))
        if i == 1:                                                 # the hook of the stem lifts the seed leaves
            out.append(("line", _smooth([(x, soil + 24), (x - 5, soil - 26), (x + 16, soil - 52), (x + 32, soil - 32)]),
                        "ink", 5))
            out.append(_oval(x + 38, soil - 16, 15, 27, 0.25, "gold", "ink", 2.4))
        if i > 1:
            top = soil - (0, 0, 150, 268)[i]
            out.append(("line", _smooth([(x, soil + 24), (x + 4, (soil + top) / 2), (x, top)]), "ink", 5))
            for s in (-1, 1):                                      # the two seed leaves
                out.append(_oval(x + s * 24, soil - 74, 24, 11, s * -0.35, "gold", "ink", 2))
                a = -math.pi / 2 + s * 0.95
                out += _leaf(x, top, 78, a, "ink", "line", 2, veins=4)
                if i == 3:
                    out += _leaf(x + 2, soil - 160, 88, a + s * 0.25, "ink", "line", 2, veins=4)
            if i == 3:
                out += _leaf(x, top, 60, -math.pi / 2, "ink", "line", 2, veins=3)
    return out


def school_nest(n: int) -> list:
    """S4, animals and their homes: a nest of twigs on a branch, with three eggs."""
    cx, _ = _centre()
    rng = Rng(n + 40)
    out = [("line", _smooth([(60, 566), (190, 540), (350, 548), (500, 528), (640, 470)]), "line", 9),
           ("line", _smooth([(500, 528), (560, 440), (580, 330)]), "line", 6)]
    out += _leaf(580, 330, 110, -1.9) + _leaf(572, 380, 100, -0.75) + _leaf(120, 552, 92, -1.9)
    for dx, a in ((-78, -0.22), (78, 0.22), (0, 0.0)):
        egg = [(48 * math.sin(t) * (1 - 0.13 * math.cos(t)), -64 * math.cos(t)) for t in
               (2 * math.pi * i / 48 for i in range(48))]
        fill = "gold" if dx == 0 else "bg"
        out += _move([("poly", egg, fill, "ink", 2.6)] + [
            ("circle", 32 * (rng() - 0.5) * 1.6, -44 + 50 * rng(), 2 + 2.5 * rng(), "bg" if dx == 0 else "line", None,
             0)
            for _ in range(10)], 1, a, cx + dx, 322)
    out.append(("poly", _arc(cx - 212, cx + 212, 340, 212, False) + _arc(cx - 212, cx + 212, 340, 34, False)[::-1],
                "bg", None, 0))
    for i in range(120):                                           # twigs that follow the bowl
        a = math.pi * (0.05 + 0.9 * rng())
        r = 0.4 + 0.6 * rng()
        d = 0.1 + 0.16 * rng()
        lean = 0.12 * (rng() - 0.5)
        pts = [(cx - 212 * math.cos(t) * (0.84 + 0.16 * q), 340 + 34 * math.sin(t) + 178 * q * math.sin(t))
               for t, q in ((a - d + 2 * d * j / 6, max(0.0, min(1.0, r + lean * (j - 3)))) for j in range(7))
               if 0 <= t <= math.pi]
        if len(pts) > 1:
            out.append(("line", pts, ("line", "ink", "faint")[i % 3], 2.2))
    return [*out, ("line", _arc(cx - 212, cx + 212, 340, 34, False), "ink", 3.4),
            ("line", _arc(cx - 212, cx + 212, 340, 212, False), "line", 2.4)]


def school_food_web(n: int) -> list:
    """S5, habitats and food webs: a pond. The arrows go from the food to the animal that eats it: from algae to
    water fleas, from these to small fish, and from these to one large fish in gold."""
    out = []
    algae = [(118, 565), (274, 575), (430, 575), (584, 565)]
    fleas = [(190, 452), (350, 462), (512, 452)]
    small = [(196, 316), (500, 316)]
    for x, y in algae:
        for i in range(7):
            q = _pol(x, y, 0 if i == 0 else 21, i * math.pi / 3)
            out.append(("circle", *q, 9, "fill", "line", 2))
    for i, (x, y) in enumerate(fleas):
        out += _move([_oval(0, 0, 21, 28, 0, "fill", "ink", 2.4), ("circle", 5, -18, 5, "ink", None, 0),
                      ("line", [(4, -28), (26, -46), (44, -42)], "ink", 2.4),
                      ("line", [(26, -46), (36, -56)], "ink", 2.4),
                      ("line", [(0, 27), (-4, 42)], "ink", 2.4), ("circle", -5, 5, 6, "line", None, 0)],
                     0.9, 0, x, y + (4 if i == 1 else 0))
    for x, y in small:
        out += _fish(x, y, 128, x < 350, "ink")
    for (x, y), (u, v) in ((algae[0], fleas[0]), (algae[1], fleas[0]), (algae[1], fleas[1]), (algae[2], fleas[1]),
                           (algae[2], fleas[2]), (algae[3], fleas[2]), (fleas[0], small[0]), (fleas[1], small[0]),
                           (fleas[1], small[1]), (fleas[2], small[1]), (small[0], (292, 206)), (small[1], (408, 206))):
        a = math.atan2(v - y, u - x)
        gap = 44 if y > 400 else 34
        out += _arrow(_pol(x, y, gap, a), _pol(u, v, -(46 if v > 250 else 30), a), "line", 2.2, 15)
    return out + _fish(350, 178, 260, True, "gold", "fill", 3)


def _butterfly(x, y, k, role="gold") -> list:
    """A butterfly with two pairs of wings, a body and two feelers."""
    out = []
    for s in (-1, 1):
        out.append(("poly", _smooth([(s * 4, -6), (s * 30, -54), (s * 74, -66), (s * 78, -30), (s * 46, 0), (s * 4, 6)],
                                    True), "fill", role, 2.6))
        out.append(("poly", _smooth([(s * 4, 4), (s * 44, 4), (s * 58, 32), (s * 36, 58), (s * 14, 34)], True),
                    "fill", role, 2.6))
        out += [("circle", s * 52, -38, 9, role, None, 0), ("circle", s * 36, 28, 7, role, None, 0),
                ("line", _smooth([(0, -34), (s * 8, -56), (s * 20, -70)]), role, 2)]
    return _move([*out, _oval(0, 0, 6, 36, 0, role, None, 0)], k, 0, x, y)


def school_life_cycle(n: int) -> list:
    """S6, life cycles: a butterfly from the egg to the caterpillar, the pupa and the adult, in a ring."""
    cx, cy = _centre()
    r = 178
    out = []
    for i in range(4):
        a = -math.pi / 2 + i * math.pi / 2
        pts = [_pol(cx, cy, r, a + (0.5 if i == 1 else 0.62) + (0.4 * j / 8)) for j in range(9)]
        out += [("line", pts[:-1], "line", 3), *_arrow(pts[-2], pts[-1], "line", 3, 24)]
    out += _butterfly(cx, cy - r + 4, 0.92)
    ex, ey = cx + r + 14, cy
    out += _leaf(ex - 66, ey + 40, 140, -0.38)                     # the eggs on a leaf
    out += [_oval(ex - 22 + 20 * i, ey + 2 - 9 * i, 8, 12, 0.1, "ink", None, 0) for i in range(3)]
    for i in range(7):                                             # the caterpillar: thin legs in front, then stumps
        x, y = cx - 74 + 24 * i, cy + r - 8 * math.sin(math.pi * i / 6)
        out.append(("line", [(x, y + 14), (x + (3 if i > 3 else 0), y + 27)], "ink", 2.4 if i > 3 else 7))
        out.append(("circle", x, y, 17, "bg", "ink", 2.6))
    x, y = cx + 94, cy + r - 6
    out += [("circle", x, y, 20, "bg", "ink", 2.6), ("circle", x + 7, y - 4, 3.4, "ink", None, 0),
            ("line", [(x + 6, y - 19), (x + 14, y - 34)], "ink", 2.4)]
    px, py = cx - r - 14, cy                                       # the pupa hangs from a twig
    out.append(("line", [(px - 58, py - 78), (px + 58, py - 88)], "line", 6))
    pupa = [(px, py - 82), (px + 20, py - 56), (px + 25, py - 16), (px + 12, py + 40), (px, py + 66),
            (px - 14, py + 40),
            (px - 25, py - 16), (px - 20, py - 56)]
    out.append(("poly", _smooth(pupa, True), "fill", "ink", 2.6))
    return out + [("line", _arc(px - w, px + w, py + dy, 7, False), "line", 2)
                  for w, dy in ((22, -30), (22, -10), (18, 10), (13, 28))]


def school_health(n: int) -> list:
    """S7, staying healthy: a heart, and the trace of its beat in gold."""
    cx, cy = _centre()
    out = [("poly", _heart(cx, cy + 4, 232), "fill", "ink", 3),
           ("line", [*_heart(cx, cy + 4, 206), _heart(cx, cy + 4, 206)[0]],
                                                                 "faint", 2)]
    pts = [(BOX[0], cy)]
    for x0 in (120, 350 - 45, 490):                                # a small wave, the sharp beat, a round wave
        pts += [(x0, cy), *((x0 + 24 * i / 8, cy - 16 * math.sin(math.pi * i / 8)) for i in range(1, 9)), (x0 + 34, cy),
                (x0 + 40, cy + 14), (x0 + 50, cy - 128), (x0 + 61, cy + 40), (x0 + 68, cy), (x0 + 84, cy),
                *((x0 + 84 + 38 * i / 10, cy - 30 * math.sin(math.pi * i / 10)) for i in range(1, 11))]
    return [*out, ("line", [*pts, (BOX[2], cy)], "gold", 4)]


def school_trilobite(n: int) -> list:
    """S8, life long ago: a trilobite, an animal of the old seas, with its head shield, its rings and its tail."""
    cx, cy = _centre()
    out = []
    rings = 11
    for i in range(rings):
        y = cy - 72 + 23 * i
        w = 142 - 5.4 * i - 0.24 * i * i
        for s in (-1, 1):
            out.append(("line", _smooth([(cx + s * 44 * (1 - i / 26), y), (cx + s * w * 0.72, y - 3),
                                         (cx + s * w, y + 16), (cx + s * (w + 3), y + 34)]), "ink", 3))
        out.append(("line", _arc(cx - 44 * (1 - i / 26), cx + 44 * (1 - i / 26), y, 11, True), "ink", 3))
    for s in (-1, 1):
        out.append(("line", _smooth([(cx + s * 46, cy - 86), (cx + s * 40, cy + 60), (cx + s * 25, cy + 186)]), "line",
                    2.4))
    tail = [(cx + 84, cy + 182), (cx + 62, cy + 216), (cx, cy + 236), (cx - 62, cy + 216), (cx - 84, cy + 182),
            (cx, cy + 174)]
    out.append(("poly", _smooth(tail, True), "fill", "ink", 3))
    out += [("line", [(cx + 8 * j, cy + 184), (cx + 18 * j, cy + 222 - 2.6 * j * j)], "line", 2)
            for j in (-3, -2, -1, 1, 2, 3)]
    head = _ell(cx, cy - 84, 166, 146, 0, 40, math.pi, 2 * math.pi)
    head += [(cx + 184, cy + 24), (cx + 146, cy - 66), (cx, cy - 78), (cx - 146, cy - 66), (cx - 184, cy + 24)]
    out.append(("poly", head, "bg", "ink", 3))
    out.append(_oval(cx, cy - 132, 44, 66, 0, "fill", "ink", 3))
    out += [("line", [(cx - s * 40, cy - 114 + d), (cx - s * 16, cy - 108 + d)], "line", 2.4) for s in (-1, 1)
            for d in (0, 24)]
    for s in (-1, 1):
        eye = _ell(cx + s * 88, cy - 126, 19, 34, s * -0.25)
        out.append(("poly", eye, "gold", "ink", 2.6))
    return out


def school_onion(n: int) -> list:
    """S9, cells: the skin of an onion in the round field of a microscope. Each cell has a wall and a nucleus."""
    cx, cy = _centre()
    r = 236
    rng = Rng(n)
    out = []
    lean = 0.35
    rows = range(-4, 5)
    c, s = math.cos(lean), math.sin(lean)

    def at(u, v):
        return cx + u * c - v * s, cy + u * s + v * c

    def cut(p, q):                                                 # the part of a wall in the round field
        pts = [(p[0] + (q[0] - p[0]) * i / 40, p[1] + (q[1] - p[1]) * i / 40) for i in range(41)]
        inn = [z for z in pts if math.hypot(z[0] - cx, z[1] - cy) < r - 1]
        return [("line", [inn[0], inn[-1]], "line", 2.8)] if len(inn) > 1 else []
    gold = False
    for i in rows:
        v = 58 * i
        out += cut(at(-300, v), at(300, v))
        u = -330 + 60 * (i % 3) + 30 * rng()
        while u < 300:
            w = 128 + 60 * rng()
            skew = 24 * (rng() - 0.5)
            out += cut(at(u, v), at(u + skew, v + 58))
            q = at(u + w * (0.3 + 0.4 * rng()), v + 18 + 22 * rng())
            if math.hypot(q[0] - cx, q[1] - cy) < r - 24:
                this = not gold and i == 0
                gold = gold or this
                out.append(("circle", *q, 13, "gold" if this else "fill", "ink", 2.2))
                out.append(("circle", q[0] + 3, q[1] - 2, 3.4, "bg" if this else "ink", None, 0))
            u += w
    return [*out, ("circle", cx, cy, r, None, "ink", 4), ("circle", cx, cy, r + 3, None, "faint", 2)]


def _mushroom(x, y, k, role="ink") -> list:
    cap = [*_arc(-56, 56, 0, 58), (56, 0), (0, 10), (-56, 0)]
    out = [("poly", _smooth([(-14, 4), (-12, 40), (-20, 66), (20, 66), (12, 40), (14, 4)]), "fill", role, 2.4),
           ("poly", cap, "bg", role, 2.4), ("circle", -20, -26, 7, "line", None, 0),
           ("circle", 14, -36, 8, "line", None, 0),
           ("circle", 30, -14, 6, "line", None, 0)]
    return _move(out, k, 0, x, y)


def _bacterium(x, y, k, rot, role="ink", whips=3, dna="line") -> list:
    """A rod of a bacterium: the wall, the ring of its DNA in loops, ribosomes and flagella."""
    out = []
    for i in range(whips):
        y0 = 12 * (i - (whips - 1) / 2)
        out.append(("line", [(-58 - 92 * t, y0 * (1 + 1.6 * t) + 11 * math.sin(9 * t + i) * min(1, 3 * t))
                             for t in (j / 24 for j in range(25))], "line", 1.8))
    out += [_rod(0, 0, 130, 34, 0, "bg", role, 2.8), _rod(0, 0, 118, 28, 0, "fill", "line", 1.6)]
    loop = [((30 + 9 * math.cos(6 * a)) * math.cos(a), (11 + 6 * math.cos(5 * a)) * math.sin(a))
            for a in (2 * math.pi * i / 90 for i in range(91))]
    out.append(("line", loop, dna, 2.4))
    out += [("circle", 60 * math.cos(2.4 * i) * 0.82, 22 * math.sin(2.4 * i), 1.8, "line", None, 0) for i in range(14)]
    return _move(out, k, rot, x, y)


def school_variety(n: int) -> list:
    """S10, the variety of life: a plant, a fungus, a fish, a bacterium, a sea star and an insect, each in a round
    frame."""
    out = []
    at = [(156 + 194 * (i % 3), 258 + 224 * (i // 3)) for i in range(6)]
    out += [("circle", x, y, 90, "fill", "line", 2.2) for x, y in at]
    out += _leaf(at[0][0] - 46, at[0][1] + 46, 134, -0.8, "ink", "line", 2.4, "bg")
    out += _mushroom(at[1][0], at[1][1] - 2, 1.0)
    out += _fish(*at[2], 142, False, "ink")
    out += _bacterium(at[3][0] + 18, at[3][1] - 10, 0.56, -0.5)
    x, y = at[4]
    star = [_pol(x, y, 68 if i % 2 == 0 else 26, -math.pi / 2 + i * math.pi / 5) for i in range(10)]
    out.append(("poly", _smooth(star, True, 5), "gold", "ink", 2.4))
    out += [("circle", *_pol(x, y, 14 + 12 * j, -math.pi / 2 + i * 2 * math.pi / 5), 2.6, "bg", None, 0)
            for i in range(5) for j in range(4)]
    return out + _butterfly(at[5][0], at[5][1] + 4, 0.86, "ink")


def school_lungs(n: int) -> list:
    """S11, the human body: the windpipe with its branches in the two lungs, and the heart in gold. The heart lies
    a little to the left of the body, on the right of the picture."""
    cx, cy = _centre()
    out = []
    right = [(cx - 40, cy - 78), (cx - 84, cy - 146), (cx - 142, cy - 110), (cx - 196, cy + 10), (cx - 212, cy + 156),
             (cx - 122, cy + 146), (cx - 48, cy + 172), (cx - 40, cy + 50)]
    left = [(cx + 40, cy - 78), (cx + 84, cy - 146), (cx + 142, cy - 110), (cx + 196, cy + 10), (cx + 212, cy + 156),
            (cx + 142, cy + 146), (cx + 104, cy + 138), (cx + 112, cy + 74), (cx + 56, cy + 34)]
    skins = [_smooth(p, True) for p in (right, left)]
    out += [("poly", p, "fill", "ink", 3) for p in skins]

    def tube(p, a, size, w, depth, s):
        q = _pol(*p, size, a)
        if depth < 4 and not any(_inner(_pol(*p, size * 1.3, a), x) for x in skins):
            return
        out.append(("line", [p, q], "ink" if depth > 2 else "line", w))
        if depth:
            for d in (-0.42, 0.42):
                tube(q, a + d + (-0.3 * s if depth == 4 else 0), size * 0.7, max(1.6, w * 0.68), depth - 1, s)
    fork = (cx, cy - 92)
    tube(fork, math.pi - 0.72, 96, 9, 4, 1)
    tube(fork, 0.66, 102, 8, 4, -1)
    out += [("line", [(cx - 13, cy - 226), (cx - 13, cy - 100)], "ink", 3),
            ("line", [(cx + 13, cy - 226), (cx + 13, cy - 100)],
                                                                            "ink", 3)]
    out += [("line", _arc(cx - 13, cx + 13, cy - 220 + 17 * i, 6, False), "line", 3) for i in range(8)]
    heart = [(cx + 4, cy + 34), (cx + 40, cy + 26), (cx + 76, cy + 62), (cx + 84, cy + 118), (cx + 66, cy + 152),
             (cx + 22, cy + 128), (cx - 14, cy + 78)]
    return [*out, ("poly", _smooth(heart, True), "gold", "bg", 5)]


def school_plant_at_work(n: int) -> list:
    """S12, plants at work: light of the Sun on the leaves, and water that goes up from the roots."""
    cx, soil = 290, 470
    out = [("line", [(BOX[0], soil), (BOX[2], soil)], "line", 2.6)]
    out += [("circle", 540, 214, 44, "gold", None, 0)]
    out += [("line", [_pol(540, 214, 58, a), _pol(540, 214, 76, a)], "gold", 3.4) for a in
            (2 * math.pi * i / 14 for i in range(14))]
    for b in (2.0, 2.4, 2.8):
        out += _arrow(_pol(540, 214, 96, b), _pol(540, 214, 156, b), "gold", 2.8, 18)
    out.append(("line", _smooth([(cx, soil), (cx + 5, 340), (cx, 186)]), "ink", 7))
    for y, a, size in ((424, -0.35, 150), (396, math.pi + 0.4, 160), (324, -0.55, 142), (296, math.pi + 0.55, 146),
                       (226, -0.8, 112), (216, math.pi + 0.85, 108), (188, -math.pi / 2, 58)):
        out += _leaf(cx + 3, y, size, a, "ink", "line", 2.4)
    for s in (-1, 0, 1):
        out.append(("line", _smooth([(cx, soil), (cx + s * 50, soil + 50), (cx + s * 96 + 5, soil + 124)]), "ink", 4))
        for t in (0.35, 0.65):
            x, y = cx + s * 96 * t, soil + 128 * t
            out += [("line", _smooth([(x, y), (x + d * 24, y + 12), (x + d * 44, y + 30)]), "line", 2.4)
                    for d in (-1, 1)]
    for x, y in ((150, 560), (178, 506), (520, 566), (500, 510)):  # drops of water, on their way to the roots
        a = math.atan2(soil + 60 - y, cx - x)
        out.append(("circle", x, y, 8, "ink", None, 0))
        out += _arrow(_pol(x, y, 18, a), _pol(x, y, 54, a), "line", 2.6, 15)
    return out


def school_flower(n: int) -> list:
    """S13, reproduction: a flower cut in half, with its petals, its stamens, and the ovules in gold in the ovary."""
    cx, cy = _centre()
    out = [("line", [(cx, cy + 236), (cx, cy + 140)], "ink", 14), ("line", [(cx, cy + 236), (cx, cy + 140)], "bg", 8)]
    for s in (-1, 1):
        petal = [(cx + s * 30, cy + 130), (cx + s * 110, cy + 70), (cx + s * 212, cy - 60), (cx + s * 250, cy - 176),
                 (cx + s * 170, cy - 190), (cx + s * 92, cy - 90), (cx + s * 44, cy + 40)]
        out.append(("poly", _smooth(petal, True), "fill", "ink", 3))
        out += [("line", _smooth([(cx + s * 44, cy + 104), (cx + s * (100 + 10 * d), cy + 10 - 8 * d),
                                  (cx + s * (176 + 16 * d), cy - 140 + 12 * d)]), "faint", 2) for d in (-1, 0, 1)]
        out.append(("poly", _smooth([(cx + s * 26, cy + 140), (cx + s * 104, cy + 120), (cx + s * 172, cy + 60),
                                     (cx + s * 130, cy + 140), (cx + s * 60, cy + 164)], True), "bg", "line", 2.6))
        for d in (0, 1):                                           # stamens: a thread and a sac of pollen
            top = (cx + s * (58 + 48 * d), cy - 130 + 34 * d)
            out.append(("line", _smooth([(cx + s * 28, cy + 118), (cx + s * (44 + 22 * d), cy), top]), "ink", 3.4))
            out.append(_oval(*top, 11, 24, s * 0.3, "line", "ink", 2.4))
    pistil = [(cx - 16, cy - 158), (cx + 16, cy - 158), (cx + 11, cy - 30), (cx + 42, cy + 40), (cx + 44, cy + 104),
              (cx + 20, cy + 146), (cx - 20, cy + 146), (cx - 44, cy + 104), (cx - 42, cy + 40), (cx - 11, cy - 30)]
    out.append(("poly", _smooth(pistil, True), "bg", "ink", 3.2))
    out.append(_oval(cx, cy - 166, 28, 13, 0, "ink", None, 0))
    return out + [_oval(cx + s * 17, cy + 50 + 32 * i, 11, 9, 0, "gold", None, 0) for i in range(3) for s in (-1, 1)]


def school_pyramid(n: int) -> list:
    """S14, ecosystems: the pyramid of energy. Each step holds a small part of the energy of the step below it."""
    cx, _ = _centre()
    out = []
    widths = (560, 330, 160, 60)
    rng = Rng(n + 3)
    for i, w in enumerate(widths):
        y1, y0 = 596 - 112 * i, 596 - 112 * i - 100
        top = i == len(widths) - 1
        out.append(("poly", [(cx - w / 2, y1), (cx + w / 2, y1), (cx + w / 2, y0), (cx - w / 2, y0)],
                    "gold" if top else "fill", "ink", 3))
        if i == 0:
            for j in range(18):
                x = cx - w / 2 + 24 + (w - 48) * j / 17
                h = 34 + 26 * rng()
                out += [("line", _smooth([(x, y1 - 8), (x + d * 4, y1 - 8 - h / 2), (x + d * 12, y1 - 8 - h)]), "line",
                         2.4)
                        for d in (-1, 0, 1)]
        if i == 1:
            for j in range(4):
                x, y = cx - 114 + 76 * j, y1 - 44
                for q in range(5):
                    out.append(("circle", x - 24 + 12 * q, y - 6 * (q % 2), 11, "bg", "line", 2.2))
                out.append(("circle", x + 27, y - 3, 2.6, "line", None, 0))
        if i == 2:
            out += _fish(cx, (y0 + y1) / 2, 126, True, "line")
    return out


def school_beaks(n: int) -> list:
    """S15, evolution at school: four finches from one ancestor, each with the beak that fits its food."""
    out = []
    tips = [(166, 236), (520, 236), (166, 456), (520, 456)]
    mid = 343
    out.append(("line", [(mid, 602), (mid, 366)], "line", 3))
    for i, (x, y) in enumerate(tips):
        s = -1 if x < mid else 1
        fork, foot = (574 if i > 1 else 366), (x - s * 26, y + 88)
        out.append(("line", _smooth([(mid, fork), ((mid * 2 + foot[0]) / 3, fork - 8), (foot[0] - s * 8, foot[1] + 12),
                                     foot]),
                    "line", 3))
    for i, (x, y) in enumerate(tips):
        s = -1 if x < mid else 1
        long, deep, down = ((52, 46, 4), (92, 22, 8), (64, 30, 2), (104, 18, 40))[i]
        base = x + s * 50
        beak = [(base - s * 6, y - deep / 2 - 6), (base + s * long * 0.55, y - deep * 0.34 + down * 0.3),
                (base + s * long, y + down), (base + s * long * 0.55, y + deep * 0.42 + down * 0.4),
                (base - s * 6, y + deep / 2 + 6)]
        role = "gold" if i == n % 4 else "line"
        out.append(("poly", _smooth(beak[:3]) + _smooth(beak[2:]), role, "ink", 2.4))
        out.append(("line", [(base, y + 1), (base + s * long * 0.9, y + down * 0.8)], "bg", 2))
        bust = [(26, 88), (24, 60), (44, 34), (56, 4), (44, -36), (6, -56), (-38, -44), (-60, -6), (-64, 40), (-82, 88)]
        bust = _smooth([(x + s * u, y + v) for u, v in bust])
        out += [("poly", bust, "bg", None, 0), ("poly", bust, "fill", None, 0), ("line", bust, "ink", 3)]
        out += [("circle", x + s * 22, y - 14, 7, "ink", None, 0),
                ("line", _smooth([(x - s * 40, y + 84), (x - s * 26, y + 62), (x - s * 2, y + 56)]), "line", 2.2)]
    return out


def school_water(n: int) -> list:
    """S16, the chemistry of life: water molecules, two hydrogen atoms on each oxygen at an angle of 104.5 degrees,
    and the hydrogen bonds between them in gold."""
    cx, cy = _centre()
    half = math.radians(104.5) / 2
    bond = 62

    def water(x, y, a):
        hs = [_pol(x, y, bond, a + s * half) for s in (-1, 1)]
        return hs, [*(("line", [(x, y), h], "ink", 4) for h in hs), ("circle", x, y, 36, "fill", "ink", 3),
                    *(("circle", *h, 19, "bg", "ink", 3) for h in hs)]
    a = -math.pi / 2
    mol = [(cx, cy, a)]
    far = 172
    (h0, h1), _ = water(cx, cy, a)
    out = []
    ends = []
    for s, h in ((-1, h0), (1, h1)):                               # each hydrogen of the middle one to an oxygen
        b = a + s * half
        o = _pol(cx, cy, far, b)
        mol.append((*o, b + s * 0.55))
        ends.append((h, o))
    for s in (-1, 1):                                              # each lone pair of the middle one to a hydrogen
        b = math.pi / 2 + s * half * 0.95
        o = _pol(cx, cy, far, b)
        c = b + math.pi - half                                     # one hydrogen points at the middle oxygen
        mol.append((*o, c if s < 0 else b + math.pi + half))
        ends.append((_pol(*o, bond, b + math.pi), (cx, cy)))
    for (x0, y0), (x1, y1) in ends:                                # dots along each hydrogen bond
        d = math.hypot(x1 - x0, y1 - y0)
        for t in range(1, 6):
            f = (19 + (d - 55) * t / 6) / d
            out.append(("circle", x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 4, "gold", None, 0))
    for m in mol:
        out += water(*m)[1]
    return _fit(out, pad=16)


def _mitochondrion(cx, cy, rx, ry, rot, folds=9, outer="ink", inner="gold", width=3.0, fill="fill") -> list:
    """A mitochondrion cut along its length: a smooth outer membrane, and an inner membrane with folds (cristae)."""
    pts = []
    bx, by = rx * 0.9, ry * 0.82
    for s in (-1, 1):                                              # the top from left to right, then the bottom back
        xs = [(-1 + 2 * (i + 0.5) / folds) for i in range(folds)]
        if s > 0:
            xs = [x + 1 / folds for x in reversed(xs[:-1])]
        d = 1 if s < 0 else -1
        w = 0.2 / folds
        for x in xs:
            edge = s * by * math.sqrt(max(0.0, 1 - (0.96 * x)**2))
            tip = -s * by * (0.36 if abs(x) < 0.8 else -0.25) * math.sqrt(max(0.0, 1 - x * x))
            pts += [(bx * (x - d * 2.6 * w), edge), (bx * (x - d * w), edge * 0.86), (bx * (x - d * w), tip),
                    (bx * (x + d * w), tip),
                    (bx * (x + d * w), edge * 0.86), (bx * (x + d * 2.6 * w), edge)]
        pts.append((bx * -s * 1.0, 0) if s < 0 else (-bx, 0))
    return _move([_oval(0, 0, rx, ry, 0, fill, outer, width), ("poly", _smooth(pts, True, 4), "bg", inner, width)],
                 1, rot, cx, cy)


def school_mitochondrion(n: int) -> list:
    """S17, cells and energy: a mitochondrion, with its folded inner membrane in gold."""
    cx, cy = _centre()
    return _mitochondrion(cx, cy, 280, 150, -0.35, 9, "ink", "gold", 3.4)


def school_punnett(n: int) -> list:
    """S18, genes and inheritance: the square of a cross of two pea plants that each carry one hidden allele. One
    child in four, in gold, shows the hidden form."""
    size, gap = 178, 0
    x0, y0 = 190, 236
    out = []

    def allele(x, y, big):
        return ("circle", x, y, 21 if big else 13, "ink" if big else "bg", "ink", 3)
    for i in range(2):
        out.append(allele(x0 + size * (i + 0.5), y0 - 46, i == 0))
        out.append(allele(x0 - 50, y0 + size * (i + 0.5), i == 0))
        for j in range(2):
            x, y = x0 + i * (size + gap), y0 + j * (size + gap)
            hidden = i == 1 and j == 1
            out.append(("poly", [(x, y), (x + size, y), (x + size, y + size), (x, y + size)], "fill", "line", 2.6))
            mx, my = x + size / 2, y + size / 2 - 18
            out += [_oval(*_pol(mx, my, 32, -math.pi / 2 + q * 2 * math.pi / 5), 27, 21,
                          -math.pi / 2 + q * 2 * math.pi / 5,
                          "gold" if hidden else "line", "bg", 2.4) for q in range(5)]
            out.append(("circle", mx, my, 11, "bg", None, 0))
            out += [allele(mx - 22, y + size - 28, i == 0 or j == 0), allele(mx + 22, y + size - 28, i == 0 and j == 0)]
    return out


def school_ribosome(n: int) -> list:
    """S19, DNA, proteins and biotechnology: a ribosome reads a messenger RNA, three letters at a time, and the new
    protein comes out as a chain of beads in gold."""
    cx, cy = _centre()
    y = cy + 98
    out = []
    large = [(cx - 150, y - 26), (cx - 176, y - 120), (cx - 110, y - 220), (cx, y - 206), (cx + 106, y - 226),
             (cx + 172, y - 124), (cx + 146, y - 26), (cx, y - 18)]
    small = [(cx - 162, y + 14), (cx, y + 6), (cx + 158, y + 14), (cx + 150, y + 72), (cx + 30, y + 92),
             (cx - 130, y + 82)]
    out += [("poly", _smooth(large, True), "fill", "ink", 3), ("poly", _smooth(small, True), "fill", "ink", 3)]
    out.append(("line", [(BOX[0], y), (BOX[2], y)], "ink", 4))
    for i in range(49):                                            # the letters, and a longer tick at each third
        x = BOX[0] + 8 + 11.8 * i
        out.append(("line", [(x, y), (x, y - (17 if i % 3 == 0 else 11))], "ink" if i % 3 == 0 else "line", 2.4))
    for x in (cx - 40, cx + 40):                                   # two transfer RNAs in their places
        out.append(("poly", _smooth([(x - 16, y - 22), (x + 16, y - 22), (x + 10, y - 60), (x + 28, y - 82),
                                     (x + 12, y - 100),
                                     (x + 8, y - 128), (x - 8, y - 128), (x - 12, y - 100), (x - 28, y - 82),
                                     (x - 10, y - 60)],
                                    True), "bg", "line", 2.6))
    chain = _smooth([(cx + 40, y - 142), (cx, y - 156), (cx - 38, y - 172), (cx - 40, y - 232), (cx - 96, y - 292),
                     (cx - 196, y - 262), (cx - 246, y - 316)], k=60)
    last = None
    for p in chain:
        if last is None or math.hypot(p[0] - last[0], p[1] - last[1]) >= 25:
            out.append(("circle", *p, 12, "gold", "bg", 2))
            last = p
    return out


def school_stoma(n: int) -> list:
    """S20, how plants live: an open stoma in the skin of a leaf, between two guard cells with their chloroplasts."""
    cx, cy = _centre()
    out = []
    rng = Rng(n + 5)
    walls = []
    for i in range(9):                                             # the wavy walls of the cells of the skin
        a = 2 * math.pi * i / 9 + 0.2 + 0.2 * rng()
        p, q = _pol(cx, cy, 200, a), _pol(cx, cy, 460, a)
        walls.append([(p[0] + (q[0] - p[0]) * t + 13 * math.sin(16 * t) * math.sin(a),
                       p[1] + (q[1] - p[1]) * t - 13 * math.sin(16 * t) * math.cos(a)) for t in (j / 60
                                                                                                 for j in range(61))])
    for w in walls:
        out += [("line", r, "faint", 3) for r in _inside(w)]
    ring = [_pol(cx, cy, 196 + 9 * math.sin(9 * a), a) for a in (2 * math.pi * i / 120 for i in range(120))]
    out.append(("poly", ring, "bg", "line", 2.6))
    for s in (-1, 1):
        cell = _ell(cx, cy, 132, 176, 0, 30, -math.pi / 2, math.pi / 2) + _ell(cx, cy, 40, 120, 0, 30, math.pi / 2,
                                                                               -math.pi / 2)
        out.append(("poly", [(cx + s * (x - cx), y) for x, y in cell], "fill", "ink", 3.2))
        out.append(("line", [(cx + s * (x - cx), y) for x, y in _ell(cx, cy, 40, 120, 0, 30, -math.pi / 2,
                                                                     math.pi / 2)], "ink", 7))
        for i in range(7):
            a = -1.12 + 2.24 * i / 6
            x, y = cx + s * (92 + 8 * (i % 2)) * math.cos(a), cy + 150 * math.sin(a)
            out.append(_oval(x, y, 15, 10, s * a + 1.2, "line", None, 0))
        out.append(("circle", cx + s * 70, cy + 8, 15, "bg", "line", 2.4))
    return [*out, ("poly", _ell(cx, cy, 34, 112), "gold", None, 0)]


def _bone(p, q, w, role="ink", fill="fill", width=2.6, knob=1.55):
    """A long bone from p to q: a shaft of the half width w, and a wider head at each end."""
    size = math.hypot(q[0] - p[0], q[1] - p[1])
    k = min(w * knob, size * 0.3)
    prof = [(0, 0), (0.1 * k, -0.7 * k), (0.8 * k, -k), (1.9 * k, -w), (size / 2, -0.85 * w), (size - 1.9 * k, -w),
            (size - 0.8 * k, -k), (size - 0.1 * k, -0.7 * k), (size, 0)]
    if size < 4 * k:
        prof = [prof[0], prof[1], prof[2], (size / 2, -0.85 * w), *prof[6:]]
    pts = _smooth([*prof, *((x, -y) for x, y in reversed(prof[1:-1]))], True, 5)
    return _move([("poly", pts, fill, role, width)], 1, math.atan2(q[1] - p[1], q[0] - p[0]), *p)[0]


def school_arm(n: int) -> list:
    """S21, how bodies work: the arm. The biceps (gold) pulls the forearm up, and the triceps behind it pulls it
    down."""
    sh, el, wr = (196, 196), (296, 498), (556, 330)
    out = [("poly", _smooth([(130, 152), (178, 146), (196, 172), (176, 214), (166, 310), (118, 250)], True), "fill",
            "line", 2.6)]
    back = [(160, 214), (176, 262), (206, 348), (242, 432), (270, 506), (232, 440), (184, 362), (146, 280)]
    out.append(("poly", _smooth(back, True), "fill", "ink", 2.8))
    out.append(_bone(sh, el, 15, width=3))
    out.append(_bone((268, 512), (538, 356), 9, width=2.8))        # the ulna, with the point of the elbow
    out.append(_bone((314, 474), wr, 9, width=2.8))                # the radius
    front = [(204, 160), (246, 212), (304, 288), (346, 382), (346, 452), (322, 404), (278, 334), (228, 260)]
    out.append(("poly", _smooth(front, True), "gold", "ink", 2.8))
    out += [("line", _smooth([(222 + 7 * i, 204 + 4 * i), (276 + 9 * i, 296 - 6 * i), (330 + 3 * i, 398 - 5 * i)]),
             "bg", 1.8)
            for i in (-1, 0, 1)]
    a = math.atan2(wr[1] - 474, wr[0] - 314)
    out += [("circle", *_pol(*_pol(wr[0] - 6, wr[1] + 10, 14 + 17 * i, a), 13 * j, a + math.pi / 2), 8, "fill", "ink",
             2.4)
            for i in range(2) for j in (-1, 0, 1)]
    for j in range(5):
        b = a - 0.5 + 0.25 * j
        p = _pol(wr[0] + 20, wr[1] - 10, 14, b)
        for size in (26, 17):
            q = _pol(*p, size * (0.8 if j in (0, 4) else 1), b)
            out.append(("line", [p, q], "ink", 7))
            p = _pol(*q, 9, b)
    return _fit(out, pad=10)


def _virus(cx, cy, r, spikes=16, role="ink", turn=0.0) -> list:
    """A virus with an envelope: the spikes, the envelope and the coil of its genome."""
    out = []
    for i in range(spikes):
        a = turn + 2 * math.pi * i / spikes
        out.append(("line", [_pol(cx, cy, r, a), _pol(cx, cy, r * 1.2, a)], role, 3))
        out.append(("circle", *_pol(cx, cy, r * 1.26, a), r * 0.07, "line", role, 2))
    out += [("circle", cx, cy, r, "fill", role, 3), ("circle", cx, cy, r * 0.88, None, "line", 2)]
    coil = [_pol(cx, cy, r * (0.2 + 0.4 * t) + r * 0.09 * math.sin(60 * t), 2 * math.pi * 2.6 * t) for t in
            (i / 220 for i in range(221))]
    return [*out, ("line", coil, "line", 2.4)]


def school_immunity(n: int) -> list:
    """S22, microbes, immunity and disease: a virus, and antibodies that hold on to its spikes. One is gold."""
    cx, cy = _centre()
    r = 104
    out = _virus(cx, cy, r, 14, turn=-math.pi / 2)
    for i, k in enumerate((0, 2, 5, 7, 9, 12)):
        a = -math.pi / 2 + 2 * math.pi * k / 14
        role = "gold" if i == 1 else "ink"
        tip = _pol(cx, cy, r * 1.36, a)
        mid = _pol(*tip, 46, a + 0.5)
        other = _pol(*mid, 46, a + 0.5 + math.pi - 2.2)
        foot = _pol(*mid, 50, a + 0.5 - 1.1 + 0.42)
        out += [("line", [tip, mid, foot], role, 8), ("line", [mid, other], role, 8)]
    return _fit(out, pad=8)


def school_tree(n: int) -> list:
    """S23, evolution and the tree of life: a branching tree. All the tips are alive today, and the gold point is
    the ancestor that they share."""
    cx, _ = _centre()
    out = []
    tips = [100 + 500 * i / 7 for i in range(8)]
    top, foot = 172, 600

    def join(a, b, y):
        m = (a[0] + b[0]) / 2
        for x, y0 in (a, b):
            out.append(("line", _smooth([(m, y), (m + (x - m) * 0.75, y - (y - y0) * 0.32), (x, y0)]), "ink", 4))
        return m, y
    a = join((tips[0], top), (tips[1], top), 300)
    b = join((tips[2], top), (tips[3], top), 258)
    c = join(b, (tips[4], top), 356)
    d = join((tips[6], top), (tips[7], top), 236)
    e = join((tips[5], top), d, 322)
    f = join(a, c, 432)
    g = join(f, e, 512)
    out.append(("line", [g, (g[0], foot)], "ink", 6))
    out += [("circle", x, top - 14, 13, "bg", "ink", 3) for x in tips]
    return [*out, ("circle", *g, 15, "gold", None, 0)]


def school_quadrat(n: int) -> list:
    """S24, ecology and conservation: a square frame on a meadow. The plants in the frame are counted, in gold."""
    cx, cy = _centre()
    rng = Rng(n + 8)
    out = []
    half = 150
    c, s = math.cos(0.12), math.sin(0.12)

    def at(u, v):
        return cx + u * c - v * s, cy + u * s + v * c
    pts = []
    while len(pts) < 70:
        p = (BOX[0] + 26 + 528 * rng(), BOX[1] + 26 + 428 * rng())
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 50 for q in pts):
            pts.append(p)
        elif rng() < 0.0006:
            break
    for x, y in pts:
        u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c
        inn = abs(u) < half - 16 and abs(v) < half - 16
        if not inn and (abs(u) < half + 16 and abs(v) < half + 16):
            continue
        role = "gold" if inn else "line"
        turn = 3 * rng()
        out += [_oval(*_pol(x, y, 11, turn + 2 * math.pi * i / 5), 8.5, 5.5, turn + 2 * math.pi * i / 5, role, None, 0)
                for i in range(5)]
        out.append(("circle", x, y, 3.4, "bg", None, 0))
    for i in range(1, 5):
        d = -half + 2 * half * i / 5
        out += [("line", [at(d, -half), at(d, half)], "faint", 1.8),
                ("line", [at(-half, d), at(half, d)], "faint", 1.8)]
    frame = [at(-half, -half), at(half, -half), at(half, half), at(-half, half)]
    return [*out, ("poly", frame, None, "ink", 6)]


def school_plate(n: int) -> list:
    """S25, biology experiments and data: a dish with a lawn of bacteria and five discs of antibiotic. A wide clear
    ring shows a drug that works; the disc with no ring is the control, or a drug that these bacteria resist."""
    cx, cy = _centre()
    r = 232
    rng = Rng(n)
    zones = [70, 46, 26, 58, 38]
    spots = [_pol(cx, cy, 132, -math.pi / 2 + 2 * math.pi * i / 5) for i in range(5)]
    out = [("circle", cx, cy, r, None, "ink", 3.4), ("circle", cx, cy, r - 13, None, "line", 2)]
    for i in range(1500):
        q = _pol(cx, cy, (r - 20) * math.sqrt((i + 0.5) / 1500), i * 2.39996)
        q = (q[0] + 5 * (rng() - 0.5), q[1] + 5 * (rng() - 0.5))
        if all(math.hypot(q[0] - x, q[1] - y) > z for (x, y), z in zip(spots, zones, strict=True)):
            out.append(("circle", *q, 2.1, "line", None, 0))
    for i, (x, y) in enumerate(spots):
        out.append(("circle", x, y, 17, "gold" if i == 0 else "ink", None, 0))
        if zones[i] > 30:
            out.append(("circle", x, y, zones[i], None, "gold" if i == 0 else "ink", 2))
    return out


def school_crossing(n: int) -> list:
    """S26, olympiad biology I: a pair of chromosomes in meiosis. Two chromatids cross and swap their ends."""
    cx, cy = _centre()
    y0, y1, ym, yc = cy - 226, cy + 226, cy - 40, cy + 92
    out, over = [], []
    for s, role in ((-1, "ink"), (1, "gold")):
        x = cx + s * 168                                           # the outer chromatid does not cross
        out.append(("line", _smooth([(x, y0), (x + s * 4, y0 + 90), (cx + s * 148, ym), (x, yc - 40),
                                     (x + s * 4, yc + 50),
                                     (x, y1)]), role, 20))
        path = _smooth([(cx + s * 112, y0), (cx + s * 116, y0 + 90), (cx + s * 132, ym), (cx + s * 96, yc - 34),
                        (cx, yc + 19),
                        (cx - s * 96, yc + 72), (cx - s * 118, y1)], k=12)
        if s > 0:                                                  # the gold one lies over the other
            over.append(("line", path[40:56], "bg", 32))
        over.append(("line", path, role, 20))
    return out + over + [("circle", cx + s * 140, ym, 26, "bg", "ink", 4) for s in (-1, 1)]


def school_floral_diagram(n: int) -> list:
    """S27, olympiad biology II: the diagram of a flower with five parts in each ring: sepals, petals, stamens and
    an ovary of five chambers, with the ovules in gold. The parts of each ring stand between those of the next."""
    cx, cy = _centre()
    out = []
    step = 2 * math.pi / 5

    def crescent(r, a, wide, thick, role, fill):
        outer = [_pol(cx, cy, r, a - wide + 2 * wide * i / 16) for i in range(17)]
        inner = [_pol(cx, cy, r - thick * math.sin(math.pi * i / 16), a - wide + 2 * wide * i / 16)
                 for i in range(16, -1, -1)]
        return ("poly", outer + inner, fill, role, 2.8)
    for i in range(5):
        a = -math.pi / 2 + step * i
        out.append(crescent(236, a, 0.56, 17, "line", "fill"))     # sepals
        out.append(crescent(192, a + step / 2, 0.56, 13, "ink", "line"))   # petals
        x, y = _pol(cx, cy, 124, a)                                # stamens, each with four sacs
        out += [("circle", *_pol(x, y, 12, a + math.pi / 4 + q * math.pi / 2), 11, "fill", "ink", 2.4)
                for q in range(4)]
    out.append(("circle", cx, cy, 78, "bg", "ink", 3.2))
    for i in range(5):
        a = -math.pi / 2 + step / 2 + step * i
        out.append(("line", [(cx, cy), _pol(cx, cy, 78, a + step / 2)], "ink", 2.6))
        out += [("circle", *_pol(cx, cy, 34, a + s * 0.24), 6.4, "gold", None, 0) for s in (-1, 1)]
    return out


# The picture of a school volume, by its number: the subject of the volume. A volume with none has school_leaf.
SCHOOL = {1: school_ladybird, 2: school_body, 3: school_seedling, 4: school_nest, 5: school_food_web,
          6: school_life_cycle, 7: school_health, 8: school_trilobite, 9: school_onion, 10: school_variety,
          11: school_lungs, 12: school_plant_at_work, 13: school_flower, 14: school_pyramid, 15: school_beaks,
          16: school_water, 17: school_mitochondrion, 18: school_punnett, 19: school_ribosome, 20: school_stoma,
          21: school_arm, 22: school_immunity, 23: school_tree, 24: school_quadrat, 25: school_plate,
          26: school_crossing, 27: school_floral_diagram}


def motif_school(n: int) -> list:
    return SCHOOL.get(n, school_leaf)(n)


# ------------------------------------------------------------------ the pictures of the other shelves

def motif_foundations(n: int) -> list:
    """Odd numbers: a sample with its histogram, the normal curve that fits it, and the mean in gold. Even numbers:
    the sizes of life on a scale of powers of ten, from an atom to a whale, with one size in gold."""
    x0, y0, x1, y1 = BOX[0] + 10, BOX[3] - 20, BOX[2] - 10, BOX[1] + 10
    if n % 2 == 0:
        return _sizes(n)
    rng = Rng(n)
    mean = 0.5 + 0.12 * (rng() - 0.5)
    sd = 0.1 + 0.02 * (n % 4)
    bins = 15 + 2 * (n // 2 % 4)
    size = 260
    data = [mean + sd * math.sqrt(-2 * math.log(1 - rng())) * math.cos(2 * math.pi * rng()) for _ in range(size)]
    count = [0] * bins
    for v in data:
        if 0 <= v < 1:
            count[int(v * bins)] += 1
    peak = size / bins / (sd * math.sqrt(2 * math.pi))
    tall = max(max(count), peak) * 1.08
    out = []
    for i, q in enumerate(count):
        a, b = x0 + (x1 - x0) * i / bins, x0 + (x1 - x0) * (i + 1) / bins
        if q:
            y = y0 - (y0 - y1) * q / tall
            out.append(("poly", [(a + 2, y0), (a + 2, y), (b - 2, y), (b - 2, y0)], "fill", "line", 1.8))
    curve = [(x0 + (x1 - x0) * t, y0 - (y0 - y1) * peak / tall * math.exp(-((t - mean) / sd)**2 / 2)) for t in
             (i / 120 for i in range(121))]
    m = x0 + (x1 - x0) * mean
    top = y0 - (y0 - y1) * peak / tall
    out += [("line", curve, "ink", 3.4), ("line", [(x0, y0), (x1, y0)], "ink", 2.6),
            ("line", [(m, y0 + 14), (m, top)], "gold", 3.4), ("circle", m, top, 8, "gold", None, 0)]
    for s in (-1, 1):                                              # one standard deviation on each side
        x = m + s * sd * (x1 - x0)
        out.append(("line", [(x, y0 + 12), (x, y0 - (y0 - y1) * peak / tall * math.exp(-0.5))], "faint", 2.4))
    return out


def _sizes(n: int) -> list:
    """A scale of powers of ten, from an atom at 10^-10 m to a whale at 30 m, with a sign for each kind of thing."""
    x0, x1, y = BOX[0] + 14, BOX[2] - 14, BOX[3] - 26

    def at(p):                                                     # p: the power of ten of the size in metres
        return x0 + (x1 - x0) * (p + 10.4) / 12.4
    out = [("line", [(x0, y), (x1, y)], "ink", 2.8)]
    out += [("line", [(at(p), y), (at(p), y + (18 if p % 3 == 0 else 11))], "ink", 2.4) for p in range(-10, 3)]
    items = [(-10, 10), (-8.4, 16), (-7, 24), (-5.7, 30), (-4.6, 38), (-2.4, 48), (-0.9, 62), (1.45, 92)]
    mark = (n // 2) % len(items)
    wave = 0.5 * (n // 2 // len(items))
    for i, (p, r) in enumerate(items):
        x = min(at(p), BOX[2] - 1.1 * r)
        h = (48, 84, 122, 164, 228, 200, 300, 412)[i] + 5 * math.sin(i + wave)
        cy = y - h
        role = "gold" if i == mark else "ink"
        out.append(("line", [(at(p), y), (at(p), cy + r)], "gold" if i == mark else "faint", 2))
        if i == 0:                                                 # an atom
            out += [("circle", x, cy, r, "fill", role, 2.2), ("circle", x, cy, 3, role, None, 0)]
        elif i == 1:                                               # a ribosome, of two parts
            out += [_oval(x, cy - 6, 17, 12, 0, "fill", role, 2.2), _oval(x, cy + 9, 14, 7, 0, "fill", role, 2.2)]
        elif i == 2:                                               # a virus
            out += [("poly", [_pol(x, cy, r, math.pi / 6 + q * math.pi / 3) for q in range(6)], "fill", role, 2.4)]
            out += [("line", [(x, cy), _pol(x, cy, r, math.pi / 6 + q * 2 * math.pi / 3)], role, 1.8) for q in range(3)]
        elif i == 3:                                               # a bacterium
            out += [_rod(x, cy, 74, 17, -0.4, "fill", role, 2.4), _rod(x, cy, 40, 6, -0.4, None, role, 1.8)]
        elif i == 4:                                               # a cell with a nucleus
            out += [("circle", x, cy, r, "fill", role, 2.6), ("circle", x + 6, cy - 4, 14, "bg", role, 2.2),
                    ("circle", x + 9, cy - 6, 4, role, None, 0)]
        elif i == 5:                                               # an ant
            for s in (-1, 1):
                out += [("line", [(x + d, cy), (x + d * 2.4 + 4, cy + s * 24), (x + d * 3.2 + 2, cy + s * 40)], role,
                         2.4)
                        for d in (-7, 1, 9)]
                out.append(("line", [(x + 34, cy + s * 4), (x + 48, cy + s * 18), (x + 62, cy + s * 17)], role, 2))
            out += [_oval(x - 30, cy, 23, 15, 0, "fill", role, 2.4), _oval(x + 1, cy, 13, 8, 0, "fill", role, 2.4),
                    ("circle", x + 27, cy, 12, "fill", role, 2.4)]
        elif i == 6:                                               # a leaf
            out += _leaf(x - 42, cy + 44, 124, -0.8, role, role, 2.2, veins=4)
        else:                                                      # a whale
            whale = [(-108, -8), (-70, -40), (0, -46), (52, -20), (86, -6), (104, -38), (122, -44), (118, -22),
                     (104, 4), (58, 20), (0, 36), (-70, 30)]
            out += _move([("poly", _smooth(whale, True), "fill", role, 2.8),
                          ("line", _smooth([(-107, 0), (-76, 6), (-52, -2)]), role, 2.2),
                          ("circle", -50, -14, 4, role, None, 0),
                          ("poly", _smooth([(-30, 24), (-8, 26), (8, 58), (-14, 50)], True), "bg", role, 2.4),
                          *(("line", [(-96 + 13 * q, 16 + 2.4 * q), (-62 + 9 * q, 22 + 2 * q)], role, 1.6)
                            for q in range(3))],
                         0.86, 0, x + 1, cy)
    return out


def motif_molecules(n: int) -> list:
    """Proteins as ribbons. Odd numbers: a right-handed alpha helix with 3.6 residues in a turn, and a hydrogen bond
    in gold from one residue to the fourth after it. Even numbers: a sheet of antiparallel beta strands, with one
    strand in gold."""
    cx, cy = _centre()
    if n % 2 == 0:
        return _sheet(n)
    turns = 3 + (n // 2) % 3
    tilt = (0.5, -0.42, 0.24, -0.2)[(n // 2) % 4]
    r = 96
    half = 205 if abs(tilt) < 0.4 else 232
    pitch = 2 * half / turns
    ca, sa = math.cos(tilt), math.sin(tilt)
    start = 0.7 * n

    def at(t, d=0.0, rad=r):                                       # t in turns, d along the axis
        th = 2 * math.pi * t + start
        u, v = rad * math.cos(th), -half + pitch * t + d           # right and up, seen from the front
        return (cx + u * ca + v * sa, cy + u * sa - v * ca), -math.sin(th)
    steps = 40
    wide = pitch * 0.19
    tiles = []
    for i in range(turns * steps):
        a, b = i / steps, (i + 1.08) / steps
        (p, z), (q, _) = at(a, -wide), at(b, -wide)
        tiles.append((z, [p, q, at(b, wide)[0], at(a, wide)[0]], (at(a, -wide)[0], q),
                      (at(a, wide)[0], at(b, wide)[0])))
    out = []
    for front in (False, True):
        for z, quad, _, _ in tiles:
            if (z > 0) == front:
                out.append(("poly", quad, "faint" if front else "fill", None, 0))
        for z, _, low, high in tiles:
            if (z > 0) == front:
                out += [("line", list(e), "ink" if front else "line", 3 if front else 1.8) for e in (low, high)]
        res = int(turns * 3.6)
        for i in range(res + 1):                                   # the residues, one at each 100 degrees
            p, z = at(i / 3.6)
            if (z > 0) == front:
                far, _ = at(i / 3.6, 0, r + 34)
                if front:
                    out.append(("circle", *p, 6.5, "ink", None, 0))
                if abs(math.cos(2 * math.pi * i / 3.6 + start)) > 0.55:   # the side chains at the edge
                    out += [("line", [p, far], "line", 3), ("circle", *far, 9, "bg", "line", 2.6)]
    best = max(range(1, res - 4), key=lambda i: min(at(i / 3.6)[1], at((i + 4) / 3.6)[1]))
    p, q = at(best / 3.6)[0], at((best + 4) / 3.6)[0]
    out += [("circle", p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 4, "gold", None, 0) for t in
            (0.16, 0.33, 0.5, 0.67, 0.84)]
    return [*out, ("circle", *p, 10, "gold", None, 0), ("circle", *q, 10, "gold", None, 0)]


def _sheet(n: int) -> list:
    """A beta sheet seen from its face: flat arrows that point from the first residue to the last, each against the
    direction of its neighbours, and loops that join them."""
    k = 4 + (n // 2) % 4
    gold = (n // 2) % k
    step = 112 if k < 6 else 540 / k
    wide = step * 0.27
    top, foot = -200, 200
    bend = 0.16 * (1 if n % 4 else -1)
    out = []

    def warp(x, y):                                                # the sheet has the twist of a real one
        return x + bend * y * (x / 300) - 0.12 * y * bend * 6, y + 22 * math.sin(x / 150 + 0.4 * n)
    xs = [step * (i - (k - 1) / 2) for i in range(k)]
    for i in range(k - 1):                                         # the loops, at the ends in turn
        s = -1 if i % 2 == 0 else 1
        y = top if s < 0 else foot
        loop = [(xs[i], y - s * 6), (xs[i] + step * 0.06, y + s * 36), (xs[i] + step / 2, y + s * 56),
                (xs[i + 1] - step * 0.06, y + s * 36), (xs[i + 1], y - s * 6)]
        out.append(("line", [warp(*p) for p in _smooth(loop)], "ink", 5))
    for i, x in enumerate(xs):
        s = -1 if i % 2 == 0 else 1                                # -1: the arrow points up
        role = "gold" if i == gold else "ink"
        tip, tail = s * 200, -s * 200
        neck = tip - s * 62
        ts = [tail + (neck - tail) * j / 12 for j in range(13)]
        edge = [(x - wide, y) for y in ts] + [(x - wide * 1.75, neck), (x, tip), (x + wide * 1.75, neck)]
        edge += [(x + wide, y) for y in reversed(ts)]
        out.append(("poly", [warp(*p) for p in edge], "fill", role, 3))
        for j in range(1, 6):                                      # the pleats
            y = tail + (neck - tail) * j / 6
            out.append(("line", [warp(x - wide, y), warp(x, y - s * 9), warp(x + wide, y)],
                        role if role == "gold" else "faint",
                        2.2))
    a, b = warp(xs[0], foot), warp(xs[-1], foot if k % 2 == 0 else top)
    e = 1 if k % 2 == 0 else -1
    out += [("line", _smooth([a, (a[0] - 14, a[1] + 26), (a[0] - 34, a[1] + 40)]), "ink", 5),
            ("line", _smooth([b, (b[0] + 14, b[1] + e * 26), (b[0] + 34, b[1] + e * 40)]), "ink", 5)]
    return _fit(out, pad=10)


def motif_cells(n: int) -> list:
    """An animal cell with its organelles: the nucleus with its pores, the rough endoplasmic reticulum round it, the
    Golgi stack with its vesicles, lysosomes, two centrioles, and mitochondria, of which one is gold. The number
    changes the outline and the places."""
    cx, cy = _centre()
    rng = Rng(n * 7 + 1)
    ph = [2 * math.pi * rng() for _ in range(3)]
    turn = 2 * math.pi * ((n * 0.381966) % 1)

    def edge(a, k=1.0):
        w = 1 + 0.035 * math.sin(2 * a + ph[0]) + 0.03 * math.sin(3 * a + ph[1]) + 0.018 * math.sin(5 * a + ph[2])
        return cx + 268 * k * w * math.cos(a), cy + 220 * k * w * math.sin(a)
    ring = [2 * math.pi * i / 120 for i in range(120)]
    out = [("poly", [edge(a) for a in ring], "fill", "ink", 3.2),
           ("poly", [edge(a, 0.962) for a in ring], None, "line", 1.8)]
    nx, ny = _pol(cx, cy, 34, turn)
    r = 74
    for i in range(3):                                             # the reticulum: sheets with ribosomes
        rr = r + 24 + 21 * i
        a0, a1 = turn + 0.35 + 0.16 * i, turn + 2.5 - 0.12 * i
        for d in (0, 9):
            out.append(("line", _ell(nx, ny, rr + d, (rr + d) * 0.94, 0, 40, a0, a1), "line", 2.2))
        m = 13 + 2 * i
        out += [("circle", *_ell(nx, ny, rr + 14, (rr + 14) * 0.94, 0, m, a0 + 0.05, a1 - 0.05)[j], 2.4, "ink", None, 0)
                for j in range(m + 1)]
        for a in (a0, a1):                                         # the closed ends of a sheet
            p = _ell(nx, ny, rr, rr * 0.94, 0, 1, a, a + 0.01)[0]
            q = _ell(nx, ny, rr + 9, (rr + 9) * 0.94, 0, 1, a, a + 0.01)[0]
            out.append(("line", [p, q], "line", 2.2))
    out += [("circle", nx, ny, r, "bg", "ink", 3), ("circle", nx, ny, r - 8, None, "line", 1.8)]
    for i in range(12):                                            # pores
        out.append(("line", [_pol(nx, ny, r - 11, 2 * math.pi * i / 12 + ph[0]),
                             _pol(nx, ny, r + 3, 2 * math.pi * i / 12 + ph[0])],
                    "bg", 7))
    out.append(("circle", *_pol(nx, ny, 26, ph[1]), 19, "line", None, 0))
    for i in range(5):                                             # threads of chromatin
        q = _pol(nx, ny, 38, ph[1] + 1.2 + 0.97 * i)
        out.append(("line", _smooth([(q[0] - 15 + 10 * j, q[1] + 6 * math.cos(math.pi * j + i)) for j in range(4)]),
                    "faint", 3))
    taken = [(nx, ny, r + 6)]
    ga = turn + math.pi + 0.55
    gx, gy = _pol(cx, cy, 128, ga)
    for i in range(5):                                             # the Golgi stack
        w = 58 - 6 * abs(i - 1.6)
        arc = [(-24 + 13 * i + 12 * math.cos(math.pi * t), w * (2 * t - 1)) for t in (j / 14 for j in range(15))]
        out += _move([("line", arc, "ink" if i % 2 else "line", 5)], 1, ga + math.pi, gx, gy)
    out += [("circle", *_pol(gx, gy, 52 + 8 * rng(), ga - 1.2 + 0.52 * j), 6 + 2 * rng(), "bg", "line", 2)
            for j in range(5)]
    taken.append((gx, gy, 66))

    def place(size, reach, tries=400):
        for _ in range(tries):
            a, q = 2 * math.pi * rng(), reach * math.sqrt(rng())
            x, y = cx + 268 * q * math.cos(a), cy + 220 * q * math.sin(a)
            u = ((math.atan2(y - ny, x - nx) - turn - 0.2) % (2 * math.pi))
            if u < 2.55 and math.hypot(x - nx, y - ny) < r + 82 + size * 0.8:   # the place of the reticulum
                continue
            if all(math.hypot(x - tx, y - ty) > size + tr for tx, ty, tr in taken):
                taken.append((x, y, size))
                return x, y
        return None
    for i in range(6):
        p = place(42, 0.7)
        if p:
            a = math.pi * rng()
            out += _mitochondrion(*p, 44, 21, a, 5, "gold" if i == 0 else "ink", "gold" if i == 0 else "line", 2.4,
                                  "bg")
    for _ in range(4):
        p = place(17, 0.85)
        if p:
            out += [("circle", *p, 14, "faint", "line", 2), ("circle", p[0] + 3, p[1] - 3, 3, "ink", None, 0),
                    ("circle", p[0] - 5, p[1] + 4, 2.4, "ink", None, 0)]
    p = place(22, 0.75)
    if p:                                                          # two centrioles at a right angle
        out += [_rod(p[0] - 7, p[1], 30, 5, ph[0], "bg", "ink", 2.2),
                _rod(p[0] + 9, p[1] + 8, 24, 5, ph[0] + math.pi / 2, "bg",
                                                                        "ink", 2.2)]
    for _ in range(26):
        p = place(5, 0.9)
        if p:
            out.append(("circle", *p, 2.2, "line", None, 0))
    return out


# The human chromosomes 1 to 22, X and Y: the size, and the place of the centromere, in millions of base pairs.
CHROMOSOMES = ((248, 123), (242, 94), (198, 91), (190, 50), (182, 49), (171, 60), (159, 60), (145, 45), (138, 43),
               (134, 40), (135, 53), (133, 35), (114, 18), (107, 17), (102, 19), (90, 37), (83, 25), (80, 18), (59, 26),
               (64, 28), (47, 12), (51, 15), (156, 61), (57, 10))


def motif_genes(n: int) -> list:
    """Odd numbers: the double helix of B-DNA, right-handed, with 10.5 base pairs in a turn and a wide and a narrow
    groove, and one base pair in gold. Even numbers: a human karyotype with one pair of chromosomes in gold."""
    if n % 2 == 0:
        return _karyotype(n)
    cx, cy = _centre()
    k = n // 2
    tilt = (0.62, -0.62, 0.42, -0.42, 0.8, -0.8)[k % 6]
    r = 86
    ca, sa = math.cos(tilt), math.sin(tilt)
    half = min((290 - r * abs(ca) - 6) / abs(sa), (240 - r * abs(sa) - 6) / ca)
    pitch = 3.4 * r                                                # a turn of 3.4 nm for a radius of 1 nm
    start = 0.9 * k
    minor = 2 * math.pi * 0.36                                     # the angle over the narrow groove

    def at(v, more=0.0):
        th = 2 * math.pi * v / pitch + start + more
        u = r * math.cos(th)
        return (cx + u * ca + v * sa, cy + u * sa - v * ca), -math.sin(th)
    rise = pitch / 10.5
    pairs = [-half + 8 + rise * i for i in range(int((2 * half - 16) / rise) + 1)]
    gold = (5 * k + 6) % len(pairs)
    if abs(at(pairs[gold])[0][0] - at(pairs[gold], minor)[0][0]) < 60:   # a pair that is seen from its side
        gold = max(range(3, len(pairs) - 3), key=lambda i: math.dist(at(pairs[i])[0], at(pairs[i], minor)[0]))
    steps = 260
    runs = {True: [], False: []}
    for more in (0.0, minor):
        cur, was = [], None
        for i in range(steps + 1):
            p, z = at(-half + 2 * half * i / steps, more)
            now = z > 0
            if was is not None and now != was:
                runs[was].append([*cur, p])
                cur = []
            cur.append(p)
            was = now
        runs[was].append(cur)
    out = [("line", c, "line", 5) for c in runs[False] if len(c) > 1]
    for i, v in enumerate(pairs):
        p, q = at(v)[0], at(v, minor)[0]
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        if i == gold:
            out.append(("line", [p, q], "gold", 9))
        else:                                                      # the two bases of a pair
            out += [("line", [p, m], "line", 5), ("line", [m, q], "faint", 5)]
    for c in runs[True]:
        if len(c) > 1:
            out += [("line", c, "bg", 19), ("line", c, "ink", 9)]
    return out


def _karyotype(n: int) -> list:
    """The 23 pairs of human chromosomes, each at its size and with its centromere at its place."""
    out = []
    xx = n % 4 == 0
    pairs = [(c, c) for c in range(22)] + [(22, 22) if xx else (22, 23)]
    gold = (n - 1) % 23
    rows = (range(5), range(5, 12), range(12, 18), range(18, 23))
    base = (268, 392, 494, 602)
    k = 0.5
    for row, y in zip(rows, base, strict=True):
        m = len(row)
        for j, i in enumerate(row):
            x = BOX[0] + (BOX[2] - BOX[0]) * (j + 0.5) / m
            for s, c in zip((-1, 1), pairs[i], strict=True):
                size, cen = CHROMOSOMES[c]
                role = "gold" if i == gold else "ink"
                px = x + s * 14
                bot, mid, top = y, y - (size - cen) * k, y - size * k
                rng = Rng(c * 31 + 5)
                for a, b in ((top, mid - 1.5), (mid + 1.5, bot)):
                    h = max(b - a, 11)
                    a = b - h
                    out.append(_rod(px, (a + b) / 2, h, min(8, h / 2), math.pi / 2, "fill", role, 2))
                    q = a + 7
                    while q < b - 6:                               # the bands, the same on the two of a pair
                        t = 2 + 6 * rng()
                        out.append(("line", [(px - 5, q), (px + 5, q)], role if role == "gold" else "line", min(t, 5)))
                        q += t + 4 + 7 * rng()
    return out


def motif_development(n: int) -> list:
    """The first days of an embryo of a mammal: the zygote, two cells, four cells, eight cells, the morula and the
    blastocyst with its inner cell mass. One stage has gold cells. The number moves the gold and turns the cells."""
    out = []
    gold = (n - 1) % 6
    turn = 0.55 * n
    ring = n % 2 == 0
    cx0, cy0 = _centre()
    r = 86 if ring else 90
    for i in range(6):
        cx, cy = 156 + 194 * (i % 3), 256 + 226 * (i // 3)
        if ring:                                                   # even numbers: the stages in a ring
            cx, cy = _pol(cx0, cy0 + 4, 1, -math.pi / 2 + i * math.pi / 3)
            cx, cy = cx0 + (cx - cx0) * 202, cy0 + (cy - cy0 - 4) * 160
            r = 74
        role = "gold" if i == gold else "ink"
        fill = "fill"
        out += [("circle", cx, cy, r, None, "line", 2), ("circle", cx, cy, r - 7, None, "faint", 1.8)]
        in_r = r - 13
        a = turn + i
        if i == 0:                                                 # the zygote, with the nuclei of the two parents
            out.append(("circle", cx, cy, in_r * 0.9, fill, role, 3))
            out += [("circle", *_pol(cx, cy, 15, a + s), 13, "bg", role, 2.4) for s in (0, math.pi)]
        elif i in (1, 2, 3):
            m = (2, 4, 8)[i - 1]
            rad, dist = ((0.52, 0.46), (0.45, 0.52), (0.37, 0.6))[i - 1]
            cells = []
            if m == 8:                                             # four cells behind, four in front between them
                cells = [(a + math.pi / 4 + q * math.pi / 2, 0.56) for q in range(4)] + [(a + q * math.pi / 2, 0.5)
                                                                                         for q in
                                                                                       range(4)]
            else:
                cells = [(a + q * 2 * math.pi / m, dist) for q in range(m)]
            for q, (b, dd) in enumerate(cells):
                p = _pol(cx, cy, dd * in_r, b)
                back = m == 8 and q < 4
                out.append(("circle", *p, rad * in_r, "bg" if not back else fill,
                            "line" if back and role == "ink" else role, 2.8))
                if not back:
                    out += [("circle", *p, rad * in_r, fill, role, 2.8),
                            ("circle", *p, rad * in_r * 0.32, role if m < 8 else "bg",
                                                                        role, 2)]
        elif i == 4:                                               # the morula, a ball of about 16 cells or more
            pts = [(0.0, 0.0)] + [_pol(0, 0, 0.42, a + q * math.pi / 3) for q in range(6)]
            pts = [_pol(0, 0, 0.72, a + 0.2 + q * 2 * math.pi / 11) for q in range(11)] + pts[1:] + pts[:1]
            for x, y in pts:
                out += [("circle", cx + x * in_r, cy + y * in_r, 0.26 * in_r, "bg", None, 0),
                        ("circle", cx + x * in_r, cy + y * in_r, 0.26 * in_r, fill, role, 2.6)]
        else:                                                      # the blastocyst
            m = 18
            out.append(("circle", cx, cy, in_r * 0.99, None, role, 2.4))
            out.append(("circle", cx, cy, in_r * 0.82, "bg", role, 2.4))
            out += [("line", [_pol(cx, cy, in_r * 0.82, a + 2 * math.pi * q / m),
                              _pol(cx, cy, in_r * 0.99, a + 2 * math.pi * q / m)],
                     role, 2) for q in range(m)]
            for d, b in ((0.63, -0.72), (0.63, -0.36), (0.63, 0), (0.63, 0.36), (0.63, 0.72), (0.36, -0.75), (0.34, 0),
                         (0.36, 0.75)):
                p = _pol(cx, cy, d * in_r, a + b)
                out += [("circle", *p, 0.165 * in_r, "bg", None, 0),
                        ("circle", *p, 0.165 * in_r, "gold" if role == "gold" else "line",
                                                                      role, 2)]
    if ring:                                                       # the way round, from the zygote on
        way = _ell(cx0, cy0, 78, 54, 0, 30, -math.pi / 2, -math.pi / 2 + 5.2)
        out += [("line", way[:-1], "line", 2.4), _arrow(way[-3], way[-1], "line", 2.4, 20)[1]]
    return out


def motif_microbes(n: int) -> list:
    """Odd numbers: a phage with a tail that has landed on a cell, its DNA in gold in the head. Even numbers:
    swimming rods of bacteria with flagella, one with its DNA in gold."""
    cx, cy = _centre()
    if n % 2 == 0:
        rng = Rng(n * 13)
        k = 3 + (n // 2) % 3
        size = {3: 1.36, 4: 1.12, 5: 0.98}[k]
        base = -0.55 + 0.28 * ((n // 2) % 4)
        out = []
        places = {3: [(0.36, 0.2), (0.6, 0.52), (0.42, 0.84)],
                  4: [(0.34, 0.16), (0.74, 0.34), (0.42, 0.6), (0.78, 0.84)],
                  5: [(0.32, 0.14), (0.78, 0.22), (0.5, 0.5), (0.3, 0.84), (0.8, 0.8)]}[k]
        for i, (u, v) in enumerate(places):
            a = base + 0.5 * (rng() - 0.5)
            out += _bacterium(BOX[0] + 580 * u, BOX[1] + 480 * v, size, a, "ink", 3 + i % 2,
                              "gold" if i == (n // 2) % k else "line")
        return _fit(out, pad=4)
    k = n // 2
    tilt = (-0.1, 0.1, -0.2, 0.2, 0.0)[k % 5]
    tail = 170 + 14 * (k % 3)
    w = 62
    out = []
    ground = cy + 176
    skin = [(x, ground + 9 * math.sin(x / 90 + k)) for x in range(BOX[0], BOX[2] + 1, 10)]
    out += [("line", skin, "ink", 3), ("line", [(x, y + 22) for x, y in skin], "ink", 3)]
    for i, (x, y) in enumerate(skin):                              # the two layers of lipids in the membrane
        if i % 2 == 0:
            out += [("circle", x, y, 4.4, "line", None, 0), ("circle", x, y + 22, 4.4, "line", None, 0)]
    ph = []
    y0 = -tail
    ph.append(("poly", [(-15, y0), (15, y0), (15, -10), (-15, -10)], "bg", "ink", 2.8))
    rows = 12
    for i in range(1, rows):                                       # the rings of the sheath
        y = y0 + (tail - 10) * i / rows
        ph.append(("line", [(-15, y + 4), (15, y - 4)], "line", 2.2))
    for s in (-1, 1):                                              # the long fibres, with a knee
        for d, h, w1 in ((178, 88, 96), (118, 104, 66), (54, 84, 38)):
            ph.append(("line", [(s * 18, -14), (s * w1, -h), (s * d, 0)], "ink" if d != 118 else "line", 3))
    ph.append(("poly", [(-30, -14), (30, -14), (24, 0), (-24, 0)], "line", "ink", 2.4))
    ph += [("line", [(s * 14, 0), (s * 16, 9)], "ink", 3) for s in (-1, 0, 1)]
    ph.append(("poly", [(-22, y0 - 7), (22, y0 - 7), (22, y0 + 2), (-22, y0 + 2)], "ink", None, 0))
    top, foot = y0 - 7 - 172, y0 - 7
    head = [(0, top), (w, top + 42), (w, foot - 42), (0, foot), (-w, foot - 42), (-w, top + 42)]
    ph.append(("poly", head, "bg", None, 0))
    for i in range(6):                                             # the DNA, wound in the head
        y = top + 56 + 12 * i
        ph.append(("line", [(-42 + 84 * t, y + 7 * math.sin(2 * math.pi * t + 0.6 * i + k))
                            for t in (j / 20 for j in range(21))],
                   "gold", 3.4))
    ph += [("line", [(-w, top + 42), (0, top + 62), (w, top + 42)], "line", 1.8),
           ("line", [(0, top), (0, top + 62)], "line", 1.8),
           ("line", [(-w, foot - 42), (0, foot - 30), (w, foot - 42)], "line", 1.8),
           ("line", [(0, foot), (0, foot - 30)], "line", 1.8)]
    ph.append(("poly", head, None, "ink", 3.4))
    if tail >= 184:                                                # the thin whiskers of the collar
        ph += [("line", [(s * 22, y0 - 3), (s * 52, y0 + 22)], "line", 2) for s in (-1, 1)]
    x = cx + 60 * ((k % 3) - 1)
    foot_y = ground + 9 * math.sin(x / 90 + k) - 11
    out += _move(ph, 0.98, tilt, x, foot_y)
    return out


GOLDEN = math.pi * (3 - math.sqrt(5))        # the golden angle, 137.5 degrees


def motif_plants(n: int) -> list:
    """Odd numbers: a head of seeds, each at the golden angle from the one before it (the model of Vogel), and one of
    the spirals of the eye in gold. Even numbers: a leaf with its net of veins, and the midrib in gold."""
    cx, cy = _centre()
    k = n // 2
    if n % 2 == 0:
        return _venation(k)
    count = 420 + 40 * (k % 4)
    arms = (21, 34, 13)[k % 3]
    c = 232 / math.sqrt(count)
    way = 1 if k % 2 == 0 else -1
    first = (3 * k) % arms + arms
    out = []
    for i in range(1, count + 1):
        x, y = _pol(cx, cy, c * math.sqrt(i), way * (i * GOLDEN + 0.5 * k))
        size = c * (0.42 + 0.33 * i / count)
        if i >= first and (i - first) % arms == 0:
            out.append(("circle", x, y, size * 1.12, "gold", None, 0))
        else:
            out.append(("circle", x, y, size, "fill" if i % 2 else "faint", "line", 1.8))
    return out


def _venation(k: int) -> list:
    """A leaf from its base on the left to its tip on the right, turned: the midrib, the side veins that curve to
    the tip, and the fine veins that join them."""
    size, veins = 560, 7 + k % 4
    wide = 0.3 + 0.03 * (k % 3)
    teeth = k % 2 == 1

    def half(t):
        return wide * size * math.sin(math.pi * min(1, max(0, t))**0.86)**0.9 * (1 - 0.25 * t)
    ts = [i / 90 for i in range(91)]
    edge = [half(t) * (1 + (0.035 * ((i % 5) / 5 - 0.5) if teeth and 4 < i < 86 else 0)) for i, t in enumerate(ts)]
    rim = [(size * t, -h) for t, h in zip(ts, edge, strict=True)]
    rim += [(size * t, h) for t, h in zip(reversed(ts[1:-1]), reversed(edge[1:-1]), strict=True)]
    out = [("poly", rim, "fill", "ink", 3.2)]

    def vein(t0, s, f):                                            # the point at the part f of a side vein
        t = t0 + 0.2 * f + 0.05 * f * f
        return size * t, s * f * 0.95 * half(min(t, 0.995))
    starts = [0.05 + 0.72 * i / veins for i in range(veins + 1)]
    for s in (-1, 1):
        for i, t0 in enumerate(starts):
            t0 += 0.012 * s
            side = [vein(t0, s, f / 12) for f in range(13)]
            if i < veins:
                for j in range(1, 7):                              # the ladder of fine veins to the next side vein
                    p, q = vein(t0, s, j / 7), vein(starts[i + 1] + 0.012 * s, s, max(0.03, j / 7 - 0.07))
                    m = ((p[0] + q[0]) / 2 + 3, (p[1] + q[1]) / 2 + s * (5 if j % 2 else -5))
                    out.append(("line", _smooth([p, m, q], k=4), "faint", 1.8))
            out.append(("line", side, "line", 2.6))
    out.append(("line", _smooth([(-70, 12), (0, 0), (size * 0.5, -3), (size * 0.985, 0)]), "gold", 4.4))
    return _fit(_move(out, 1, -0.55 - 0.07 * (k % 3) if k % 2 == 0 else math.pi + 0.6), pad=6)


def motif_animals(n: int) -> list:
    """Odd numbers: the shell of a nautilus cut in half, a logarithmic spiral with chambers, and the tube that joins
    the chambers in gold. Even numbers: the bones of one limb of five fingers, as a hand, a wing of a bat or a
    flipper of a whale, with the radius in gold."""
    if n % 2 == 0:
        return _limb(n // 2)
    k = n // 2
    grow = 3.0 + 0.1 * (k % 4)                                     # the growth of the shell in one turn
    b = math.log(grow) / (2 * math.pi)
    turn = 0.45 + 0.5 * k
    turns = 2.9
    end = 2 * math.pi * turns

    def at(th, d=0.0):
        """The wall at the angle th, and with d from 0 to 1 the way to the wall of the turn inside it."""
        return _pol(0, 0, 230 * math.exp(b * (th - end)) * (1 - d * (1 - 1 / grow)), th + turn)
    step = 0.27 + 0.02 * (k % 3)
    mouth = _smooth([at(end), at(end - 0.12, 0.35), at(end - 0.1, 0.7), at(end, 1)])
    out = [("poly", [at(end - 2 * math.pi * i / 90) for i in range(91)] + mouth[::-1], "fill", None, 0)]
    th = end - 2.2                                                 # the animal lives in the last open part
    tube = []
    while th > 2 * math.pi * 0.42:
        inner = [at(th - 0.34 * math.sin(math.pi * d) * (1 - 0.2 * d), d) for d in (i / 12 for i in range(13))]
        out.append(("line", inner, "line", 2.4))
        tube.append(at(th - 0.34 * 0.9, 0.5))
        th -= step
    out.append(("line", _smooth([p for p in tube if math.hypot(*p) > 20], k=6), "gold", 3.6))
    out += [("circle", *p, 4.6, "gold", None, 0) for p in tube if math.hypot(*p) > 62]
    out.append(("line", [at(end * i / 300) for i in range(301)], "ink", 3.6))
    out.append(("line", mouth, "ink", 3.6))
    return _fit(out, pad=6)


def _limb(k: int) -> list:
    """The bones of a limb with five fingers: one bone, two bones, the wrist, the hand and the fingers. The plan is
    the same in the three animals, and the sizes differ."""
    kind = k % 3
    sway = 0.05 * (k % 4) - 0.08
    if kind == 0:                                                  # a human arm
        upper, lower, w = 210, 180, 13
        palm, fingers, spread = [40, 58, 57, 52, 46], [[34, 26], [38, 24, 16], [43, 28, 18], [39, 26, 17],
                                                       [30, 19, 15]], 0.17
        lean, hand = 0.75, 0.0
    elif kind == 1:                                                # a bat: long fingers that hold the wing
        upper, lower, w = 130, 210, 8
        palm, fingers, spread = [14, 170, 186, 172, 160], [[26, 12], [44], [80, 84, 34], [72, 62], [66, 54]], 0.34
        lean, hand = 0.95, 0.28
    else:                                                          # a whale: short arm bones and many finger bones
        upper, lower, w = 92, 118, 23
        palm, fingers, spread = [26, 36, 38, 34, 28], [[20], [30, 27, 24, 21, 18, 15, 12], [30, 27, 24, 21, 18, 14],
                                                       [26, 22, 17, 13],
                                                       [20, 15, 11]], 0.19
        lean, hand = 0.3, 0.1
    out = []
    a = -lean + sway
    sh = (0.0, 0.0)
    el = _pol(*sh, upper, a)
    b = a + (1.55 if kind == 1 else 0.42 if kind == 0 else 0.12) - 2 * (1.0 if kind == 1 else 0.35 if kind == 0 else 0)
    wr = _pol(*el, lower + 12, b)
    nx, ny = -math.sin(b), math.cos(b)                             # across the forearm
    gap = w * (1.15 if kind != 1 else 0.9)
    off = 8
    e0 = _pol(*el, off, b)
    out.append(_bone(sh, el, w * 1.15, width=3))
    ulna = 0.62 if kind == 1 else 1.0                              # the ulna of a bat is thin and short
    out.append(_bone((e0[0] + nx * gap, e0[1] + ny * gap),
                     (e0[0] + (wr[0] - e0[0]) * ulna + nx * gap * (1 if kind != 1 else 0.7),
                      e0[1] + (wr[1] - e0[1]) * ulna + ny * gap * (1 if kind != 1 else 0.7)),
                      w * (0.75 if kind != 1 else 0.4), width=2.8))
    out.append(_bone((e0[0] - nx * gap, e0[1] - ny * gap), (wr[0] - nx * gap, wr[1] - ny * gap), w * 0.8, "gold",
                     "gold", 2.4))
    r = w * 0.62
    for i, m in ((0, 3), (1, 4)):                                  # the wrist
        for j in range(m):
            p = _pol(*wr, r * 1.3 + 2.1 * r * i, b)
            t = (j - (m - 1) / 2) * 2.15 * r
            out.append(("circle", p[0] + nx * t, p[1] + ny * t, r, "fill", "ink", 2.2))
    tips = []
    for j in range(5):                                             # the hand: the thumb is on the side of the radius
        t = j - 2
        p = _pol(*wr, 5.4 * r - (1.4 * r if j == 0 else 0), b)
        p = (p[0] + nx * t * 1.75 * r, p[1] + ny * t * 1.75 * r)
        c = b + hand + t * spread - (0.3 if j == 0 else 0)
        c -= 0.5 if kind == 1 and j == 0 else 0
        for i, size in enumerate([palm[j], *fingers[j]]):
            q = _pol(*p, size, c)
            fat = max(3.4 if kind == 1 else 4, w * (0.42 if kind != 1 else 0.36) - 0.4 * i)
            out.append(_bone(p, q, fat, width=2.3, knob=1.4))
            p = _pol(*q, 4, c)
            c += 0.027 * t + (0.2 if kind == 1 and j > 1 else 0)
        tips.append(p)
    if kind == 1:                                                  # the skin of the wing, behind the bones
        skin = [sh, el, _pol(*wr, 14, b - 1.6), tips[1]]
        for p, q in zip(tips[1:], [*tips[2:], _pol(*sh, 60, b + 2.6)], strict=True):
            skin += [((p[0] + q[0]) / 2 * 0.88 + wr[0] * 0.12, (p[1] + q[1]) / 2 * 0.88 + wr[1] * 0.12), q]
        out.insert(0, ("poly", skin, "fill", "faint", 2.4))
    if kind == 2:                                                  # the outline of the flipper
        ring = [_pol(*sh, 70, b + 2.2), _pol(*sh, 72, b - 2.2), _pol(*wr, 96, b - 1.5), _pol(*tips[0], 40, b - 1.1),
                _pol(*tips[1], 34, b - 1.2), _pol(*tips[2], 34, b), _pol(*tips[3], 36, b + 0.7),
                _pol(*tips[4], 36, b + 1.2), _pol(*wr, 100, b + 1.7)]
        out.insert(0, ("poly", _smooth(ring, True), "fill", "faint", 2.6))
    if k % 2:
        out = [("circle", -s[1], *s[2:]) if s[0] == "circle" else (s[0], [(-x, y) for x, y in s[1]], *s[2:])
               for s in out]
    return _fit(out, pad=8)


def motif_nerves(n: int) -> list:
    """A neuron: the branched dendrites, the cell body, and the axon in its sheath of myelin with the nodes between
    the parts, up to the ends of its branches. The axon is gold. The number grows another tree each time."""
    rng = Rng(n * 101 + 7)
    out, late = [], []

    def grow(p, a, size, w, depth):
        pts = [p]
        for _ in range(4):
            a += 0.34 * (rng() - 0.5)
            pts.append(_pol(*pts[-1], size / 4, a))
        out.append(("line", _smooth(pts, k=4), "ink" if depth > 2 else "line", w))
        if depth == 0:
            return
        for s in (-1, 1):
            if depth < 3 and rng() < 0.12:
                continue
            grow(pts[-1], a + s * (0.3 + 0.34 * rng()), size * (0.68 + 0.2 * rng()), max(1.6, w * 0.66), depth - 1)
    trees = 5 + n % 3
    for i in range(trees):
        a = math.pi + (i - (trees - 1) / 2) * (4.4 / (trees - 1))
        grow(_pol(0, 0, 26, a), a + 0.1 * (rng() - 0.5), 50 + 16 * rng(), 8, 4)
    body = [_pol(0, 0, (40 if i % 2 else 31) + 5 * rng(), 2 * math.pi * i / 10) for i in range(10)]
    axon = [(28, 0), (120, 14 * (rng() - 0.5)), (230, 60 * (rng() - 0.5)), (350, 90 * (rng() - 0.5)),
            (440, 60 * (rng() - 0.5))]
    path = _smooth(axon, k=30)
    late.append(("line", path, "gold", 4.6))
    seg, start = 6, 16
    for i in range(seg):                                           # the parts of the sheath, with nodes between them
        lo = start + (len(path) - start - 4) * i // seg
        hi = start + (len(path) - start - 4) * (i + 1) // seg - 3
        mid = path[lo:hi]
        up, down = [], []
        for j, (x, y) in enumerate(mid):
            h = 13 * min(1, math.sqrt(max(0.0, math.sin(math.pi * (j + 0.4) / len(mid)))) * 1.25)
            up.append((x, y - h))
            down.append((x, y + h))
        late += [("poly", up + down[::-1], "bg", "ink", 2.6), ("line", mid, "gold", 2.4)]

    def ends(p, a, size, depth):
        q = _pol(*p, size, a)
        late.append(("line", _smooth([p, _pol(*p, size * 0.55, a + 0.18 * (rng() - 0.5)), q]), "gold", 3))
        if depth == 0:
            late.append(("circle", *q, 7, "gold", None, 0))
            return
        for s in (-1, 1):
            ends(q, a + s * (0.3 + 0.2 * rng()), size * 0.82, depth - 1)
    last = axon[-1]
    for s in (-0.55, 0.05, 0.6):
        ends(last, s, 40, 2)
    out += [*late, ("poly", _smooth(body, True), "fill", "ink", 3), ("circle", 0, 0, 15, "bg", "ink", 2.6),
            ("circle", 3, -2, 5, "ink", None, 0)]
    tilt = (-0.42, 0.36, -0.2, 0.5, -0.6, 0.16)[n % 6]
    return _fit(_move(out, 1, tilt + (math.pi if n % 4 > 1 else 0)), pad=6)


def _antibody(open_: float, gold=()) -> list:
    """An antibody with its foot at the origin side: two heavy chains and two light chains, each a row of domains.
    The foot points down, and the arms open by the angle open_ from the vertical. `gold` names the arms (-1, 1) that
    hold an antigen."""
    out = []
    for s in (-1, 1):
        a = -math.pi / 2 + s * open_
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy * s, ux * s                                   # across the arm, to the outer side
        hinge = (s * 13, -34)
        cen = [(hinge[0] + ux * d, hinge[1] + uy * d) for d in (44, 112)]
        heavy = [(x - px * 24, y - py * 24) for x, y in cen]
        light = [(x + px * 24, y + py * 24) for x, y in cen]
        foot = [(s * 25, 18 + 66 * i) for i in range(2)]
        out.append(("line", [heavy[1], heavy[0], hinge, *foot], "ink", 3))
        out.append(("line", [light[1], light[0]], "line", 3))
        out.append(("line", [heavy[0], light[0]], "line", 3))
        for x, y in foot:
            out += [_oval(x, y, 23, 33, 0, "bg", None, 0), _oval(x, y, 23, 33, 0, "faint", "ink", 2.8)]
        for chain, fill, role in ((heavy, "faint", "ink"), (light, "fill", "line")):
            out += [_oval(x, y, 33, 22, a, "bg", None, 0) for x, y in chain]
            out += [_oval(x, y, 33, 22, a, fill, role, 2.8) for x, y in chain]
        if s in gold:
            tip = (hinge[0] + ux * 166, hinge[1] + uy * 166)
            out.append(("poly", [_pol(*tip, (25, 20, 27, 22, 26, 19, 24)[i], a + i * 2 * math.pi / 7)
                                 for i in range(7)], "gold", None, 0))
    return [*out, ("line", [(-15, -34), (15, -34)], "ink", 3), ("line", [(-17, -25), (17, -25)], "ink", 3)]


def motif_health(n: int) -> list:
    """Odd numbers: an antibody (IgG), two heavy and two light chains, that holds an antigen in gold. Even numbers:
    the five units of IgM in a star, with one antigen in gold."""
    k = n // 2
    if n % 2:
        out = _antibody((0.95, 1.08, 0.82, 1.2)[k % 4], ((-1,), (1,), (-1, 1))[k % 3])
        rng = Rng(n)
        spots = [_move(out, 1, (0.0, 0.2, -0.2, 0.12, -0.12, 0.3)[k % 6])]
        body = _fit(spots[0], pad=20)
        free = []
        for _ in range(9):                                         # free antigens, faint
            p = (BOX[0] + 20 + 540 * rng(), BOX[1] + 20 + 440 * rng())
            near = min(math.dist(p, s[1:3] if s[0] == "circle" else q) for s in body for q in
                       (s[1] if s[0] != "circle" else [s[1:3]]))
            if near > 50 and all(math.dist(p, x[1][0]) > 60 for x in free):
                free.append(("poly", [_pol(*p, (23, 18, 25, 20, 24, 17, 22)[i], len(free) + i * 2 * math.pi / 7)
                                      for i in range(7)], "fill", "line", 2))
        return free + body
    out = []
    turn = 0.31 * k
    gold = k % 5
    for i in range(5):
        a = turn + 2 * math.pi * i / 5
        unit = _antibody(0.78, ((-1, 1)[k % 2],) if i == gold else ())
        out += _move(unit, 1, a + math.pi / 2, 164 * math.cos(a), 164 * math.sin(a))
    out.append(("circle", 0, 0, 58, None, "line", 3))
    return _fit(out, pad=8)


def motif_evolution(n: int) -> list:
    """A phylogenetic tree, made by joining lineages back in time. The species are at the tips only, and the way
    from the root to one of them is gold. Odd numbers: the tree from left to right. Even numbers: in a ring."""
    rng = Rng(n * 37 + 11)
    ring = n % 2 == 0
    m = (26 if ring else 13) + n % 5
    nodes = [(float(i), 0.0, None) for i in range(m)]              # the place, the age, the two children
    live = list(range(m))
    age = 0.0
    while len(live) > 1:
        age += 0.35 + 1.5 * rng() / math.sqrt(len(live)) + (0.6 if len(live) < 4 else 0)
        i = int(rng() * (len(live) - 1))
        a, b = live[i], live[i + 1]
        nodes.append(((nodes[a][0] + nodes[b][0]) / 2, age, (a, b)))
        live[i:i + 2] = [len(nodes) - 1]
    root = age * 1.08
    tip = int(m * ((n * 0.381966) % 1))
    way = set()
    cur = len(nodes) - 1
    under = {}

    def tips(i):
        if i not in under:
            c = nodes[i][2]
            under[i] = {i} if c is None else tips(c[0]) | tips(c[1])
        return under[i]
    while True:
        way.add(cur)
        if nodes[cur][2] is None:
            break
        a, b = nodes[cur][2]
        cur = a if tip in tips(a) else b
    cx, cy = _centre()
    x0, x1, y0, y1 = BOX[0] + 8, BOX[2] - 22, BOX[1] + 18, BOX[3] - 18

    def at(pos, t):
        if ring:
            return _pol(cx, cy, 214 * (1 - t / root), 2 * math.pi * (pos + 0.5) / m * 0.965 + 0.4 * n)
        return x1 - (x1 - x0) * t / root, y0 + (y1 - y0) * pos / (m - 1)
    gold, rest = [], []
    for i, (pos, t, kids) in enumerate(nodes):
        if kids is None:
            continue
        for c in kids:
            on = c in way and i in way
            p, u, _ = nodes[c]
            k = 1 + int(abs(p - pos) * 6) if ring else 1
            path = [at(pos + (p - pos) * j / k, t) for j in range(k + 1)] + [at(p, u)]
            (gold if on else rest).append(("line", path, "gold" if on else "line", 4.6 if on else 2.6))
    gold.append(("line", [at(nodes[-1][0], root), at(nodes[-1][0], nodes[-1][1])], "gold", 4.6))
    dots = [("circle", *at(i, -root * (0.035 if not ring else 0.045)), 8 if i == tip else 6,
             "gold" if i == tip else "ink", None, 0)
            for i in range(m)]
    return rest + gold + dots


def motif_ecology(n: int) -> list:
    """Odd numbers: the cycles of a prey and its predator in the model of Lotka and Volterra, with one cycle in gold.
    The numbers of prey are on the level axis, and the cycles turn against the clock. Even numbers: a food web in
    four levels, with one chain from a plant to the top predator in gold."""
    if n % 2 == 0:
        return _web(n)
    k = n // 2
    a, c = 1.0, 0.55 + 0.15 * (k % 4)
    x0, y0, x1, y1 = BOX[0] + 24, BOX[3] - 24, BOX[2] - 14, BOX[1] + 14
    starts = [1.35, 1.8, 2.4, 3.1, 3.9]
    gold = (k + 2) % 5
    loops = []
    for s in starts:                                               # x prey, y predators, both 1 at the rest point
        x, y, dt, pts = s, 1.0, 0.004, [(s, 1.0)]

        def f(x, y):
            return a * x * (1 - y), c * y * (x - 1)
        was = 0.0
        for i in range(12000):                                     # Runge and Kutta, up to one full turn
            p1 = f(x, y)
            p2 = f(x + dt * p1[0] / 2, y + dt * p1[1] / 2)
            p3 = f(x + dt * p2[0] / 2, y + dt * p2[1] / 2)
            p4 = f(x + dt * p3[0], y + dt * p3[1])
            x += dt * (p1[0] + 2 * p2[0] + 2 * p3[0] + p4[0]) / 6
            y += dt * (p1[1] + 2 * p2[1] + 2 * p3[1] + p4[1]) / 6
            if i % 20 == 0:
                pts.append((x, y))
            if was < 0 <= y - 1 and x > 1:
                break
            was = y - 1
        loops.append([*pts, pts[0]])
    mx, my = (max(p[i] for p in loops[-1]) * 1.04 for i in (0, 1))

    def at(p):
        return x0 + (x1 - x0) * p[0] / mx, y0 - (y0 - y1) * p[1] / my
    out = [("line", [(x0, at((0, 1))[1]), (x1, at((0, 1))[1])], "faint", 2),
           ("line", [(at((1, 0))[0], y0), (at((1, 0))[0], y1)], "faint", 2)]
    order = [i for i in range(5) if i != gold] + [gold]
    for i in order:
        pts = [at(p) for p in loops[i]]
        role, w = ("gold", 4) if i == gold else ("line", 2.4)
        out.append(("line", pts, role, w))
        for part in (0.1, 0.32) if i == gold else (0.14,):         # the direction of the cycle
            j = max(1, int(len(pts) * part))
            out.append(_arrow(pts[j - 1], pts[j], role, w, 26 if i == gold else 17)[1])
    out += [*_arrow((x0, y0), (x1 + 10, y0), "ink", 2.8, 18), *_arrow((x0, y0), (x0, y1 - 10), "ink", 2.8, 18)]
    return [*out, ("circle", *at((1, 1)), 8, "ink", None, 0)]


def _web(n: int) -> list:
    """A food web: plants below, then plant eaters, small predators and the top predator. A line joins a kind to
    each kind that eats it."""
    rng = Rng(n * 17)
    k = n // 2
    rows = [6 + k % 3, 5 + k % 2, 3 + (k // 2) % 2, 1]
    ys = [572, 440, 306, 172]
    place = []
    for r, m in enumerate(rows):
        wide = (520, 440, 300, 0)[r]
        place.append([(350 + wide * (i / (m - 1) - 0.5 if m > 1 else 0) + 14 * (rng() - 0.5),
                       ys[r] + 26 * (rng() - 0.5))
                      for i in range(m)])
    links = set()
    for r in range(3):
        for j, q in enumerate(place[r + 1]):                       # each eater has two or three near foods
            near = sorted(range(rows[r]), key=lambda i: abs(place[r][i][0] - q[0]))
            links |= {(r, i, r + 1, j) for i in near[:2 + int(rng() * 2)]}
        for i, p in enumerate(place[r]):                           # each food has an eater
            if not any(x[:2] == (r, i) for x in links):
                j = min(range(rows[r + 1]), key=lambda j: abs(place[r + 1][j][0] - p[0]))
                links.add((r, i, r + 1, j))
    if rows[1] > 3:                                                # the top predator also eats a plant eater
        links.add((1, (0, rows[1] - 1)[k % 2], 3, 0))
    chain = [(3, 0)]
    while chain[-1][0] > 0:                                        # one chain, from the top down
        down = sorted(x[:2] for x in links if x[2:] == chain[-1] and x[0] == chain[-1][0] - 1)
        chain.append(down[k % len(down)])
    gold = {(*b, *a) for a, b in zip(chain, chain[1:], strict=False)}
    out = []
    for x in sorted(links, key=lambda x: (x in gold, x)):
        p, q = place[x[0]][x[1]], place[x[2]][x[3]]
        t = math.atan2(q[1] - p[1], q[0] - p[0])
        on = x in gold
        out += _arrow(_pol(*p, 22, t), _pol(*q, -(30 if x[2] < 3 else 40), t),
                      *(("gold", 4, 18) if on else ("line", 2.2, 13)))
    for r, row in enumerate(place):
        for i, (x, y) in enumerate(row):
            role = "gold" if (r, i) in chain else "ink"
            size = (17, 21, 25, 34)[r]
            out.append(("circle", x, y, size, "bg", None, 0))
            out.append(("circle", x, y, size, "fill", role, 3))
            if r == 0:                                             # a small leaf, else a ring for each level
                out += _leaf(x - 8, y + 9, 25, -0.85, role, role, 1.8, None, veins=0)
            else:
                out += [("circle", x, y, size - 6 * j, None, role, 1.8) for j in range(1, r + 1)]
    return out


def motif_systems(n: int) -> list:
    """Odd numbers: a ring of three, five or seven genes, where each gene stops the next one: a ring of an odd number
    can go round as a clock (three of them are the repressilator). Even numbers: a switch of two genes, each of which
    stops the other. A line that ends in a bar means that it stops the gene."""
    cx, cy = _centre()
    k = n // 2
    if n % 2 == 0:
        return _switch(k)
    m = (3, 5, 7)[k % 3]
    r, size = 172, {3: 58, 5: 46, 7: 37}[m]
    turn = -math.pi / 2 + 0.3 * k
    gold = (2 * k) % m
    out = [("circle", cx, cy, 46, None, "faint", 2.4)]
    hand = _pol(cx, cy, 34, turn + 2 * math.pi * gold / m)
    out += _arrow((cx, cy), hand, "line", 3, 15)
    out += [("line", [_pol(cx, cy, 40, turn + math.pi * i / 6), _pol(cx, cy, 46, turn + math.pi * i / 6)], "line", 2)
            for i in range(12)]
    for i in range(m):
        a0, a1 = turn + 2 * math.pi * i / m, turn + 2 * math.pi * (i + 1) / m
        g = (size + 9) / r
        pts = [_pol(cx, cy, r, a0 + g + (a1 - a0 - 2 * g) * j / 14) for j in range(15)]
        out += _tbar(pts, "gold" if i == gold else "ink", 5 if i == gold else 3.4, 19 if m < 7 else 14)
    for i in range(m):
        x, y = _pol(cx, cy, r, turn + 2 * math.pi * i / m)
        role = "gold" if i == gold else "ink"
        out.append(("circle", x, y, size, "fill", role, 3.2))
        w, h = size * 0.56, size * 0.24
        out += [("line", [(x - w * 1.25, y + h * 1.0), (x + w * 1.25, y + h * 1.0)], "line", 2.4),
                ("poly", [(x - w, y), (x + w * 0.4, y), (x + w, y + h), (x + w * 0.4, y + 2 * h), (x - w, y + 2 * h)],
                 "bg", role, 2.6),
                ("line", [(x - w, y), (x - w, y - 2.2 * h), (x - w * 0.3, y - 2.2 * h)], role, 2.4),
                ("poly", [(x - w * 0.3, y - 3 * h), (x + w * 0.12, y - 2.2 * h), (x - w * 0.3, y - 1.4 * h)], role,
                 None, 0)]
    return out


def _switch(k: int) -> list:
    """Two genes that stop each other. Each has a promoter (the bent arrow), the place where the ribosome starts (the
    half disc), one or more genes (the wide arrows) and a terminator (the T)."""
    out = []
    genes = (1, 2, 3)[k % 3]
    gold = k % 2

    def device(role, m):
        part = [("line", [(-262, 4), (262, 4)], "ink", 3), ("line", [(-262, 12), (262, 12)], "line", 3)]
        part += [("line", [(-196, 4), (-196, -58), (-160, -58)], role, 4),
                 ("poly", [(-164, -70), (-138, -58), (-164, -46)], role, None, 0)]
        part.append(("poly", [(-236, -6), (-208, -6), (-208, 22), (-236, 22)], "bg", "line", 2.6))   # the operator
        room = 330 / m
        for i in range(m):
            x = -138 + room * i
            part.append(("poly", _arc(x, x + 26, 4, 15, True, 12), "line", "ink", 2))
            y0, y1, tip = -22, 38, x + room - 8
            neck = tip - min(36, room * 0.3)
            part.append(("poly", [(x + 34, y0), (neck, y0), (neck, y0 - 12), (tip, 8), (neck, y1 + 12), (neck, y1),
                                  (x + 34, y1)],
                         "fill", role if i == 0 else "line", 3))
            out_x = (x + 34 + neck) / 2
            part += [("line", [(out_x - 16 + 10.6 * j, y0 + 15), (out_x - 16 + 10.6 * j, y1 - 15)], "faint", 3)
                     for j in range(4)]
        return [*part, ("line", [(222, 4), (222, -40)], "ink", 4), ("line", [(204, -40), (240, -40)], "ink", 4)]
    top, foot = 250, 490
    roles = ("gold", "ink") if gold == 0 else ("ink", "gold")
    out += _move(device(roles[0], genes), 1, 0, 350, top)
    out += _move(device(roles[1], 1 + (k + 1) % 2), 1, math.pi, 350, foot + 8)
    mid = (top + foot) / 2 + 4
    room = 330 / genes
    a = 350 - 138 + 34 + (room - 42) / 2 - 10
    # from the first gene of each device to the operator of the other
    out += _tbar(_smooth([(a, top + 46), (a + 10, mid - 16), (430, mid), (556, mid + 24), (572, foot - 36)]), roles[0],
                 4, 20)
    b_room = 330 / (1 + (k + 1) % 2)
    b = 350 + 138 - 34 - (b_room - 42) / 2 + 10
    line = _smooth([(b, foot - 40), (b - 10, mid + 20), (270, mid), (144, mid - 20), (128, top + 44)])
    out += [("line", line, "bg", 14), *_tbar(line, roles[1], 4, 20)]
    return out


def motif_frontiers(n: int) -> list:
    """Life on one planet as one web: points spread evenly on a globe, each joined to its nearest ones. The far side
    is faint, and one point with its links is gold. The number changes the points and turns the globe."""
    cx, cy = _centre()
    r = 226
    m = 60 + 14 * (n % 5)
    spin, lean = 0.7 * n, 0.35 + 0.12 * (n % 4)
    rng = Rng(n * 19)
    pts = []
    for i in range(m):                                             # an even spread on the sphere, then a small push
        z = 1 - (2 * i + 1) / m
        a = i * GOLDEN + spin + 0.12 * (rng() - 0.5)
        q = math.sqrt(1 - z * z)
        x, y = q * math.cos(a), q * math.sin(a)
        pts.append((x, y * math.cos(lean) - z * math.sin(lean), y * math.sin(lean) + z * math.cos(lean)))
    links = set()
    for i, p in enumerate(pts):
        near = sorted(range(m), key=lambda j: math.dist(p, pts[j]))[1:5]
        links |= {(min(i, j), max(i, j)) for j in near}

    def at(p):
        return cx + r * p[0], cy + r * p[1]
    hub = min(range(m), key=lambda i: math.hypot(pts[i][0] - 0.34 * math.cos(n), pts[i][1] - 0.34 * math.sin(n))
              - pts[i][2])
    out = [("circle", cx, cy, r + 13, None, "faint", 2.4), ("circle", cx, cy, r, "fill", "line", 2)]

    def seg(i, j, role, w):                                        # the link follows the globe
        a, b = pts[i], pts[j]
        mid = [(u + v) / 2 for u, v in zip(a, b, strict=True)]
        d = math.hypot(*mid)
        return ("line", _smooth([at(a), at([u / d for u in mid]), at(b)], k=4), role, w)
    for i, j in sorted(links):
        if pts[i][2] + pts[j][2] < 0:
            out.append(seg(i, j, "faint", 1.6))
    front = [x for x in sorted(links) if pts[x[0]][2] + pts[x[1]][2] >= 0]
    out += [seg(i, j, "line", 2.2) for i, j in front if hub not in (i, j)]
    size = [4 + 5 * Rng(n * 7 + i)() for i in range(m)]
    out += [("circle", *at(p), size[i] + 1, "ink", None, 0) for i, p in enumerate(pts) if p[2] >= 0 and i != hub]
    out += [seg(i, j, "gold", 4.4) for i, j in front if hub in (i, j)]
    for i, j in front:
        if hub in (i, j):
            out.append(("circle", *at(pts[j if i == hub else i]), 8, "gold", None, 0))
    return [*out, ("circle", *at(pts[hub]), 15, "gold", None, 0)]


MOTIFS = {"S": motif_school, "F": motif_foundations, "M": motif_molecules, "C": motif_cells, "G": motif_genes,
          "D": motif_development, "B": motif_microbes, "P": motif_plants, "A": motif_animals, "N": motif_nerves,
          "H": motif_health, "E": motif_evolution, "L": motif_ecology, "T": motif_systems, "X": motif_frontiers}


def motif(code: str) -> list:
    return MOTIFS.get(shelf_of(code), motif_frontiers)(number_of(code))


# ------------------------------------------------------------------ SVG

def _f(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".")


def _svg_shape(s, pal) -> str:
    kind = s[0]

    def col(role):
        return f"#{pal[role]}" if role else "none"
    if kind == "line":
        _, pts, c, w = s
        d = " ".join(f"{_f(x)},{_f(y)}" for x, y in pts)
        return f'<polyline points="{d}" fill="none" stroke="{col(c)}" stroke-width="{_f(w)}"/>'
    if kind == "circle":
        _, x, y, r, fill, stroke, w = s
        st = f' stroke="{col(stroke)}" stroke-width="{_f(w)}"' if stroke else ""
        return f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r)}" fill="{col(fill)}"{st}/>'
    _, pts, fill, stroke, w = s
    d = " ".join(f"{_f(x)},{_f(y)}" for x, y in pts)
    st = f' stroke="{col(stroke)}" stroke-width="{_f(w)}"' if stroke else ""
    return f'<polygon points="{d}" fill="{col(fill)}"{st}/>'


def art_svg(code: str, title: str = "", source: str = "") -> str:
    """The picture of the cover without type: the cloth and the motif, 700 by 1000. The site sets the type over it in
    HTML. `source` names the file of the volume, for the comment that says where the picture comes from."""
    pal = palette(code)
    body = "\n".join(_svg_shape(s, pal) for s in motif(code))
    where = f" from {source}" if source else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
            f"<!-- The cover of {html.escape(code)} {html.escape(title)}, drawn by {SOURCE}{html.escape(where)}. -->\n"
            f'<rect width="{W}" height="{H}" fill="#{pal["bg"]}"/>\n'
            f'<g stroke-linecap="round" stroke-linejoin="round">\n{body}\n</g>\n</svg>\n')


def cloth_class(code: str) -> str:
    """The class of the cloth of one volume on the site (cloth-S1): shelf_css gives it the colour of the cover."""
    return f"cloth-{code}"


def shelf_css(codes=()) -> str:
    """The colours for the site: .shelf-A { --cloth; --cloth-line } for each shelf, then .cloth-A1 { --cloth } for
    each volume of `codes`, the tint of its cover. A class and not a style attribute: the check of the site allows
    no style attribute outside KaTeX."""
    rows = [f".shelf-{k} {{ --cloth: #{v}; --cloth-line: #{mix(v, CREAM, 0.62)}; }}" for k, v in CLOTH.items()]
    rows += [f".{cloth_class(c)} {{ --cloth: #{cloth(c)}; }}" for c in dict.fromkeys(codes)
             if re.fullmatch(r"[A-Z][A-Z0-9]*", c)]
    return ("/* The cloth of each shelf, from bhb/cover.py of tamnd/biology-agent. Do not edit: bhb site pages writes "
            "it. */\n:root { --cloth-ink: #" + CREAM + "; --cloth-gold: #" + GOLD + "; }\n" + "\n".join(rows) + "\n")


def cover_html(code: str, title: str, level: str, art: str, series: str = "Biology 3.0", author: str = "",
               lang: str = "") -> str:
    """The cover on the web: the picture, and the type in HTML over it. It is decoration next to the title of the
    volume, so the reader of a screen skips it."""
    la = f' lang="{lang}"' if lang else ""
    by = f'<span class="cover-author">{html.escape(author)}</span>' if author else ""
    return (f'<span class="cover shelf-{shelf_of(code)} {cloth_class(code)}" aria-hidden="true"{la}>'
            f'<img src="{art}" alt="" width="{W}" height="{H}" decoding="async">'
            f'<span class="cover-top"><span>{html.escape(series)}</span><span>{html.escape(level)}</span></span>'
            f'<span class="cover-code">{html.escape(code)}</span>'
            f'<span class="cover-title">{html.escape(title)}</span>{by}</span>')


# ------------------------------------------------------------------ PNG

def _draw_shapes(d, shapes, pal, k: float):
    def col(role):
        return "#" + pal[role] if role else None
    for s in shapes:
        kind = s[0]
        if kind == "line":
            _, pts, c, w = s
            d.line([(x * k, y * k) for x, y in pts], fill=col(c), width=max(1, round(w * k)), joint="curve")
            for x, y in (pts[0], pts[-1]):     # round caps
                r = w * k / 2
                d.ellipse([x * k - r, y * k - r, x * k + r, y * k + r], fill=col(c))
        elif kind == "circle":
            _, x, y, r, fill, stroke, w = s
            d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=col(fill), outline=col(stroke),
                      width=max(1, round(w * k)) if stroke else 0)
        else:
            _, pts, fill, stroke, w = s
            d.polygon([(x * k, y * k) for x, y in pts], fill=col(fill))
            if stroke:
                d.line([(x * k, y * k) for x, y in pts + pts[:1]], fill=col(stroke), width=max(1, round(w * k)),
                       joint="curve")


# The sizes of the title on the cover: the size of the type, the most characters of a line, and the most lines, so
# that the last line keeps a clear gap above the author (the baselines from y 780 to y 880; the author is at 932).
TITLE_SIZES = ((54, 17, 2), (44, 21, 3), (36, 26, 3))


def balance(words: list[str], n: int) -> list[str]:
    """The words in n lines, in order, so that the longest line is as short as possible, and of those the lines are
    the most even. A greedy wrap fills the first lines and can leave one word alone on the last line ("Quang hợp và
    hô" and "hấp"); this gives "Quang hợp" and "và hô hấp"."""
    if n >= len(words):
        return list(words)
    best: tuple | None = None

    def go(i: int, left: int, acc: list[str]):
        nonlocal best
        if left == 1:
            lines = acc + [" ".join(words[i:])]
            key = (max(map(len, lines)), sum(len(x) ** 2 for x in lines))
            if best is None or key < best[0]:
                best = (key, lines)
            return
        for j in range(i + 1, len(words) - left + 2):
            go(j, left - 1, acc + [" ".join(words[i:j])])

    go(0, n, [])
    return best[1] if best else [" ".join(words)]


def title_lines(title: str) -> tuple[int, list[str]]:
    """The size of the title on the cover and its lines: the largest size of TITLE_SIZES at which the title fits,
    in the fewest lines, balanced. A word is never cut. A title that fits at no size gets the smallest size and all
    its lines, as a greedy wrap gives them."""
    words = title.split(" ")        # a no-break space (U+00A0) keeps two words on one line, as "tế bào"
    words = [w for w in words if w]
    if not words:
        return TITLE_SIZES[0][0], [""]
    for size, width, most in TITLE_SIZES:
        lines = textwrap.wrap(title, width, break_long_words=False)
        if len(lines) <= most and max(map(len, words)) <= width:
            return size, balance(words, len(lines))
    return size, lines          # too long for a cover: the greedy lines at the smallest size


def level_name(s, vol) -> str:
    """The level of a volume in the language of the book (strings.yaml level.<level>), else as volume.yaml has it."""
    try:
        return s(f"level.{vol.level}") if vol.level else ""
    except KeyError:
        return vol.level


def cover_png(vol, series: str, author: str, volume_line: str, version_line: str, path: str, w: int = 1400,
              h: int = 2000, level: str = "") -> str:
    """Draw the whole cover at 7 by 10 (the page of the PDF) into path: the picture of art_svg and the type."""
    from PIL import Image, ImageDraw, ImageFont

    from .fonts import _find, ensure_fonts
    ensure_fonts()
    pal = palette(vol.code)
    ss = 2                                     # draw at twice the size, then scale down, for smooth lines
    k = w / W * ss
    img = Image.new("RGB", (w * ss, h * ss), "#" + pal["bg"])
    d = ImageDraw.Draw(img)
    _draw_shapes(d, motif(vol.code), pal, k)

    def font(name: str, size: float):
        p = _find(name)
        return ImageFont.truetype(p, round(size * k)) if p else ImageFont.load_default(round(size * k))

    ink, line, gold = "#" + pal["ink"], "#" + pal["line"], "#" + pal["gold"]
    small = font("LibertinusSerif-Regular.otf", 22)
    top = " ".join(series.upper())
    d.text((70 * k, 78 * k), top, font=small, fill=line, anchor="ls")
    lv = (level or getattr(vol, "level", "")).upper()
    if lv:
        if d.textlength(top + "    " + " ".join(lv), font=small) < 560 * k:   # letter spaced when it fits
            lv = " ".join(lv)
        d.text((630 * k, 78 * k), lv, font=small, fill=line, anchor="rs")
    d.text((70 * k, 708 * k), vol.code, font=font("LibertinusSerif-Regular.otf", 88), fill=gold, anchor="ls")
    size, lines = title_lines(vol.title)
    y = 780
    for ln in lines:
        d.text((70 * k, y * k), ln, font=font("LibertinusSerif-Regular.otf", size), fill=ink, anchor="ls")
        y += size * 1.12
    d.text((70 * k, 932 * k), author, font=font("LibertinusSerif-Regular.otf", 26), fill=ink, anchor="ls")
    d.text((630 * k, 932 * k), version_line, font=font("LibertinusSerif-Italic.otf", 20), fill=line, anchor="rs")
    img = img.resize((w, h), Image.LANCZOS)
    img.save(path, dpi=(200, 200))
    return path
