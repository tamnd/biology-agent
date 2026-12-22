"""The parts of a cell, each at its true size and at three levels of detail.

Level 1 is an icon: the outline and what makes the part known, for a small figure or a map. Level 2 is the drawing for
teaching, with the parts that a label names. Level 3 is a plate for a full page width: small parts at their true size
and number, as far as a source gives them.

Each function draws on a Canvas whose unit is the micrometre, at the place `at`, turned by `angle` degrees, and gives
back a Part with its outline and the spots for labels. The sizes come from sizes.py. A drawing is a model of one part in
one kind of cell; each function says of which. Most drawings are sections: what a thin slice through the part shows.
"""

from __future__ import annotations

import math

import numpy as np

from ..tikz import Canvas
from . import shape as sh
from .ink import (
    BOLD,
    FAINT,
    FINE,
    HAIR,
    LINE,
    MID,
    PALE,
    SOFT,
    SOLID,
    Part,
    Pen,
    outlines,
)
from .shape import NM
from .sizes import size

RIBOSOME = {
    "large subunit, RNA": ("rna", 0.62),
    "large subunit, protein": ("protein", 0.62),
    "small subunit, RNA": ("rna", 0.3),
    "small subunit, protein": ("protein", 0.38),
    "messenger RNA": ("rna", 0.0),
    "transfer RNA A": ("signal", 0.35),
    "transfer RNA P": ("water", 0.35),
    "transfer RNA E": ("energy", 0.45),
    "transfer RNA": ("water", 0.35),
}


# ------------------------------------------------------------------------------------------------ the membrane
FEW = (("sodium pump", -0.27), ("potassium channel", 0.05), ("receptor", 0.33))
MANY = (
    ("aquaporin", -0.395),
    ("sodium pump", -0.2),
    ("potassium channel", 0.02),
    ("receptor", 0.2),
    ("glucose transporter", 0.39),
)


def membrane(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, long: float = 0.0, proteins=None, seed: int = 0
) -> Part:
    """A piece of the membrane of an animal cell, cut across: two layers of lipids with proteins in them. The outside of
    the cell is at the top. The proteins are outlines of real structures, at the true size (data/outlines.json), but
    five kinds do not stand so near to each other in a cell. proteins is a list of (name, place), the place from -0.5
    to 0.5 of the length; () draws the lipids alone."""
    long = long or (76 if level > 2 else 48) * NM
    proteins = (MANY if level > 2 else FEW) if proteins is None else proteins
    pen = Pen(c, at, angle)
    rs = sh.rng("membrane", seed)
    thick = size("cell membrane")
    head = 0.74 * NM
    sag = 1.1 * NM if level > 1 else 0.5 * NM
    f0, f1 = rs.uniform(0, sh.TAU, 2)

    def mid(x):
        t = np.asarray(x, float) / long
        return sag * (np.sin(2.6 * math.pi * t + f0) + 0.45 * np.sin(5.4 * math.pi * t + f1))

    x = np.linspace(-long / 2, long / 2, 70)
    line = np.stack([x, mid(x)], axis=1)
    band = np.vstack(
        [
            sh.offset(line, thick / 2 + head / 2, closed=False),
            sh.offset(line, -thick / 2 - head / 2, closed=False)[::-1],
        ]
    )
    spots, gaps = {}, []
    for name, u in proteins:
        d = outlines()[name]
        q = np.vstack([np.asarray(o) for o in d["silhouette"]]) * 1e-4
        near = q[np.abs(q[:, 1]) < d["half"] * 1e-4]
        gaps.append((u * long + near[:, 0].min() - 0.24 * NM, u * long + near[:, 0].max() + 0.24 * NM))
    if level == 1:
        pen.area(band, "membrane", k=PALE, edge=None, spline=False)
        for s in (1, -1):
            pen.line(sh.offset(line, s * thick / 2, closed=False), "membrane", width=BOLD, real=head, cap="butt")
    else:
        pen.area(band, "membrane", k=FAINT, edge=None, spline=False)
        n = int(long / (0.78 * NM))
        xs = np.linspace(-long / 2 + head / 2, long / 2 - head / 2, n)
        xs = xs[[not any(a < v < b for a, b in gaps) for v in xs]]
        base = np.stack([xs, mid(xs)], axis=1)
        slope = (mid(xs + NM / 9) - mid(xs - NM / 9)) / (NM * 2 / 9)
        up = np.stack([-slope, np.ones(len(xs))], axis=1) / np.hypot(slope, 1)[:, None]
        side = np.stack([up[:, 1], -up[:, 0]], axis=1)
        tails, heads = [], {1: [], -1: []}
        chol = []
        for s in (1, -1):
            for i in range(len(xs)):
                p = base[i] + s * up[i] * (thick / 2)
                if level > 2 and rs.uniform() < 0.22:  # a cholesterol between the lipids
                    chol.append((p - s * up[i] * 0.45 * NM, -s * up[i], side[i]))
                    continue
                heads[s].append(p)
                kink = rs.uniform() < 0.5
                for t in (-1, 1):
                    reach = (thick / 2 - 0.1 * NM) * rs.uniform(0.86, 1.0)
                    u = np.linspace(0.12, 1, 6)
                    w = 0.19 * NM * t + 0.07 * NM * np.sin(u * 9 + rs.uniform(0, 6)) * u
                    if kink and t > 0:  # an unsaturated tail has a bend
                        w = w + 0.28 * NM * np.maximum(u - 0.5, 0)
                    tails.append(p - s * up[i] * (u * reach)[:, None] + side[i] * w[:, None])
        pen.lines(tails, "membrane", width=HAIR, k=0.25, real=0.17 * NM)
        if chol:
            pen.lines([[p, p + d * 1.35 * NM] for p, d, _ in chol], "wall", width=FINE, real=0.34 * NM, spline=False)
            pen.lines(
                [[p + d * 1.35 * NM, p + d * 1.7 * NM + e * 0.12 * NM] for p, d, e in chol],
                "wall",
                width=HAIR,
                real=0.16 * NM,
                spline=False,
            )
            spots["cholesterol"] = chol[len(chol) // 3][0]
        for s in (1, -1):
            q = np.array(heads[s])
            pen.dots(q, head, "membrane", k=SOLID)
            pen.dots(q + np.array([-0.07, 0.07]) * NM, 0.62 * head, "membrane", k=0.42, least=0.2)
        q = np.array(heads[1])
        i = int(np.argmin(np.abs(q[:, 0] - long * 0.18)))
        spots["head of a lipid"] = q[i]
        q = np.array(heads[-1])
        i = int(np.argmin(np.abs(q[:, 0] - long * 0.45)))
        spots["tails of a lipid"] = q[i] + (0, 0.45 * thick)
    for name, u in proteins:
        fam = {"receptor": "signal"}.get(name, "protein")
        k = {"aquaporin": 0.6, "sodium pump": 0.5, "potassium channel": 0.66}.get(name, 0.58)
        y = float(mid(u * long))
        col = (
            {"alpha": (fam, 0.5), "beta": (fam, 0.3), "gamma": (fam, 0.7)} if name == "sodium pump" else {"": (fam, k)}
        )
        o = pen.molecule(
            name, (u * long, y), k=k, level=level, colours=col if name == "sodium pump" else {"~": (fam, k)}, edge=FINE
        )
        spots[
            {
                "aquaporin": "water channel",
                "sodium pump": "ion pump",
                "potassium channel": "ion channel",
                "glucose transporter": "transporter",
            }.get(name, name)
        ] = sh.centroid(o)
        if level > 2 and name in ("sodium pump", "receptor"):  # sugars on the outside of the cell
            top = o[np.argmax(o[:, 1])]
            spots["sugar chain"] = _sugars(pen, top, rs)
    return part(pen, "membrane", band, spots)


def _sugars(pen: Pen, at, rs) -> np.ndarray:
    """A branched chain of sugars (N-glycan) that stands on a protein: small six-sided rings."""
    r = 0.36 * NM
    path = [
        (0, 0.4),
        (0.05, 1.15),
        (0.0, 1.9),
        (-0.55, 2.5),
        (-0.95, 3.15),
        (-0.9, 3.9),
        (0.6, 2.5),
        (1.05, 3.1),
        (1.0, 3.85),
    ]
    a = np.linspace(0, sh.TAU, 6, endpoint=False)
    rings = [np.asarray(at) + np.array(p) * NM + r * np.stack([np.cos(a), np.sin(a)], axis=1) for p in path]
    links = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 7), (7, 8)]
    q = [np.asarray(at) + np.array(p) * NM for p in path]
    pen.lines([[q[i], q[j]] for i, j in links] + [[at, q[0]]], "wall", width=FINE, spline=False)
    pen.many(rings, "wall", k=0.35, edge=HAIR, spline=False)
    return q[7]


# ------------------------------------------------------------------------------------------------ the nucleus
def nucleus(
    c: Canvas,
    at=(0.0, 0.0),
    angle: float = 0.0,
    level: int = 2,
    wide: float = 0.0,
    seed: int = 0,
    outline=None,
    pores: float = 0.0,
    core=None,
) -> Part:
    """The nucleus of an animal cell (HeLa), cut through the middle: the envelope of two membranes with its pores, dense
    chromatin at the envelope and round the nucleolus, and loose chromatin between. pores is the distance between two
    pores along the section (0: from the density of the source)."""
    pen = Pen(c, at, angle)
    rs = sh.rng("nucleus", seed)
    wide = wide or size("animal nucleus width")
    big = wide > 4
    if outline is None:
        outline = sh.blob(wide / 2, wide * 0.43, 0.035, rs, n=56, modes=(2, 5))
    gap, wall, pore = size("nuclear envelope gap"), size("cell membrane"), size("nuclear pore width")
    thick = gap + 2 * wall
    inner = sh.offset(outline, -thick)
    spots = {}
    core_at = np.array([0.12, 0.06]) * wide if core is None else np.asarray(core, float)
    middle = sh.centroid(outline)
    n0 = 0.17 * wide * (0.8 if not big else 1)
    if level == 1:
        pen.area(outline, "dna", k=SOFT, edge=BOLD, rim=0.05 * wide)
        core = sh.place(sh.blob(n0, n0 * 0.88, 0.05, rs), core_at)
        pen.area(core, "rna", k=MID, edge=FINE, rim=0.02 * wide)
        return part(
            pen, "nucleus", outline, {"nucleolus": sh.centroid(core), "nucleus": middle + (-0.25 * wide, -0.1 * wide)}
        )
    pen.area(inner, "dna", k=PALE, edge=None)
    cut = pen.within(inner)
    # loose chromatin: long threads in a light tint
    region = sh.offset(outline, -0.05 * wide)
    starts = sh.Room(region, 0.02 * wide).scatter(
        rs, 14 if level == 2 else 34, 0.12 * wide if level == 2 else 0.075 * wide
    )
    for p in starts:
        t = sh.thread(region, rs, (0.55 if level == 2 else 0.7) * wide, 0.022 * wide, turn=0.75, start=p)
        cut.line(t, "dna", width=HAIR, k=MID)
    # dense chromatin: patches that lean on the envelope, between the pores
    ring = sh.resample(inner, n=200, closed=True)
    out = sh.normals(ring, closed=True)
    m = max(7, int(9 * min(wide / 9, 1.3) + 3))
    patches = []
    for j in range(m):
        i = int((j + rs.uniform(0.15, 0.85)) * 200 / m) % 200
        a, b = rs.uniform(0.07, 0.13) * wide, rs.uniform(0.028, 0.055) * wide
        t = math.degrees(math.atan2(out[i, 1], out[i, 0])) + 90
        patches.append(sh.place(sh.blob(a, b, 0.22, rs, n=26, modes=(2, 6)), ring[i] - out[i] * b * 0.55, t))
    for _ in range(4 if level == 2 else 6):
        p = middle + sh.polar_point(rs.uniform(0.12, 0.33) * wide, rs.uniform(0, 360))
        if np.hypot(*(p - core_at)) > n0 * 1.25:
            patches.append(
                sh.place(
                    sh.blob(rs.uniform(0.03, 0.055) * wide, rs.uniform(0.02, 0.035) * wide, 0.25, rs, n=22),
                    p,
                    rs.uniform(0, 180),
                )
            )
    for q in patches:
        cut.area(q, "dna", k=0.5, edge=None)
    if level > 2:
        cut2 = [sh.thread(q, rs, 5.5 * sh.length(q, True), 0.011 * wide, turn=0.9) for q in patches]
        cut.lines(cut2, "dna", width=HAIR, k=0.1)
    # the nucleolus with its collar of dense chromatin
    core = sh.place(sh.blob(n0, n0 * 0.86, 0.07, rs, n=36), core_at, 20)
    collar = sh.place(sh.blob(n0 * 0.5, n0 * 0.22, 0.2, rs, n=24), core_at + sh.polar_point(n0 * 0.98, 215), 305)
    pen.area(collar, "dna", k=0.5, edge=None)
    pen.area(core, "rna", k=MID, edge=FINE, rim=0.015 * wide)
    if level > 1:
        for j in range(3 if level == 2 else 5):
            p = core_at + sh.polar_point(n0 * (0.42 if level == 2 else rs.uniform(0.3, 0.6)), 110 * j + 40)
            pen.area(sh.place(sh.blob(n0 * 0.17, n0 * 0.13, 0.12, rs, n=18), p, 40 * j), "rna", k=0.2, edge=None)
            pen.area(sh.place(sh.blob(n0 * 0.08, n0 * 0.06, 0.1, rs, n=14), p, 40 * j), "rna", k=0.75, edge=None)
    if level > 2:  # grains of the nucleolus: young ribosome subunits
        g = sh.Room(core, 0.01 * wide).scatter(rs, 260, 0.013 * wide)
        pen.dots(g, 20 * NM, "rna", k=0.0, least=0.4)
    spots |= {
        "nucleolus": core_at + (0, -0.02 * wide),
        "dense chromatin": sh.centroid(patches[m // 2]),
        "loose chromatin": middle + (-0.2 * wide, 0.04 * wide),
    }
    # the envelope: pieces of a flat bag between the pores, so that its two membranes meet at the edge of each pore
    mid = sh.resample(sh.offset(outline, -thick / 2), step=0.02 * wide / 9 if big else 0.01, closed=True)
    total = sh.length(mid, closed=True)
    pores = pores or 1 / (size("nuclear pore density") * pore)
    k = max(4, int(total / pores))
    where = np.sort((np.arange(k) + rs.uniform(-0.28, 0.28, k)) * total / k % total)
    s = sh.steps(mid, closed=True)
    loop = np.vstack([mid, mid[:1]])

    def cut_out(a, b):
        t = np.linspace(a, b, max(5, int((b - a) / (0.03 * wide))))
        return np.stack([np.interp(t % total, s, loop[:, i]) for i in (0, 1)], axis=1)

    bags = [
        cut_out(a + pore * 0.42, (b if b > a else b + total) - pore * 0.42)
        for a, b in zip(where, np.roll(where, -1), strict=True)
    ]
    pen.tubes([b for b in bags if sh.length(b) > thick], thick, wall if level > 2 else 1.5 * wall, "membrane", k=0.8)
    pts = np.stack([np.interp(where, s, loop[:, i]) for i in (0, 1)], axis=1)
    nr = np.stack([np.interp(where, s, np.append(v, v[0])) for v in sh.normals(mid, closed=True).T], axis=1)
    plugs = []
    for p, nn in zip(pts, nr, strict=True):
        t = np.array([-nn[1], nn[0]])
        for u in (-1, 1):
            plugs.append(np.stack([p + t * u * pore * 0.27 + nn * thick * v for v in (-0.62, 0.62)]))
    pen.lines(plugs, "protein", width=FINE, real=0.2 * pore, spline=False)
    i = int(np.argmax((pts - middle) @ np.array([-0.8, 0.6])))
    spots["nuclear pore"] = pts[i]
    j = (i + len(bags) // 5) % len(bags)
    spots["nuclear envelope"] = bags[j][len(bags[j]) // 2]
    return part(pen, "nucleus", outline, spots, {"nuclear pores": k})


def envelope(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, long: float = 0.62, seed: int = 0) -> Part:
    """A piece of the nuclear envelope, cut across, with the cytosol at the top: two membranes that go over into each
    other at the edge of each pore, the pore complex with its ring, its spokes and its basket, the net of lamin fibres
    and the chromatin on the inside, and ribosomes on the outside. The form of the pore complex is simplified."""
    pen = Pen(c, at, angle)
    rs = sh.rng("envelope", seed)
    gap, wall, pore = size("nuclear envelope gap"), size("cell membrane"), size("nuclear pore width")
    thick = gap + 2 * wall
    where = (-0.27 * long, 0.2 * long) if level > 1 else (0.0,)
    dense = []
    for x0, x1 in ((-0.5, -0.36), (-0.17, 0.09), (0.31, 0.5)) if level > 1 else ((-0.5, -0.14), (0.14, 0.5)):
        x = np.linspace(x0 * long, x1 * long, 9)
        low = -thick / 2 - 0.03 - 0.05 * np.sin(np.pi * np.linspace(0, 1, 9)) ** 0.6 - rs.uniform(0, 0.012, 9)
        dense.append(np.vstack([[(x[0], -thick / 2 - 0.02)], np.stack([x, low], axis=1), [(x[-1], -thick / 2 - 0.02)]]))
    pen.many(dense, "dna", k=0.6, edge=None)
    if level > 1:  # the nucleosomes of the chromatin
        beads = [sh.Room(q, 0.003).scatter(rs, 120 if level > 2 else 60, 12.5 * NM, margin=0.004) for q in dense]
        pen.dots(np.vstack(beads), 11 * NM, "dna", k=0.15)
        x = np.linspace(-long / 2, long / 2, int(long / 0.012))
        hole = np.min([np.abs(x - p) for p in where], axis=0) < pore * 0.62
        for run in np.split(np.arange(len(x)), np.nonzero(np.diff(hole))[0] + 1):
            if not hole[run[0]] and len(run) > 1:
                for s in (0.0, 1.6, 3.2):
                    pen.line(
                        np.stack([x[run], -thick / 2 - 0.012 + 0.0045 * np.sin(x[run] / 0.014 + s * 2)], axis=1),
                        "signal",
                        width=FINE,
                        real=3.5 * NM,
                    )
    cuts = [-long / 2 - 0.1, *[v for p in where for v in (p - pore * 0.36, p + pore * 0.36)], long / 2 + 0.1]
    bags = [
        np.array([(a + thick * 0.5, 0), ((a + b) / 2, 0), (b - thick * 0.5, 0)])
        for a, b in zip(cuts[::2], cuts[1::2], strict=True)
    ]
    frame = np.array([(-long / 2, -thick), (long / 2, -thick), (long / 2, thick), (-long / 2, thick)])
    pen.within(frame).tubes(bags, thick, wall, "membrane", k=0.8)
    for p in where:
        w, h = pore / 2, thick / 2
        if level > 1:
            for s in (-1, 1):  # the filaments on the outside and the basket on the inside
                pen.lines(
                    [
                        [
                            (p + s * w * f, h + 0.008),
                            (p + s * w * (f + 0.18), h + 0.03),
                            (p + s * w * (f - 0.05), h + 0.05),
                        ]
                        for f in (0.45, 0.85)
                    ],
                    "protein",
                    width=FINE,
                    real=3 * NM,
                    k=0.2,
                )
                pen.lines(
                    [[(p + s * w * 0.8, -h - 0.006), (p + s * w * 0.72, -h - 0.04), (p + s * w * 0.3, -h - 0.07)]],
                    "protein",
                    width=FINE,
                    real=4 * NM,
                    k=0.2,
                )
            pen.line(
                [(p - w * 0.34, -h - 0.071), (p + w * 0.34, -h - 0.071)], "protein", width=LINE, real=7 * NM, k=0.1
            )
        for y, k in ((h + 0.004, 0.45), (0.0, 0.3), (-h - 0.004, 0.45)):
            for s in (-1, 1):
                x = p + s * w * (0.62 if y else 0.5)
                pen.area(
                    sh.place(sh.blob(w * (0.34 if y else 0.27), 0.0095 if y else 0.014, power=2.6, n=16), (x, y)),
                    "protein",
                    k=k,
                    edge=FINE,
                )
        if level > 1:  # loose threads fill the canal
            for _ in range(9):
                t = np.linspace(0, 1, 6)
                s = rs.choice([-1, 1])
                y0 = rs.uniform(-0.6, 0.6) * h
                q = np.stack(
                    [p + s * w * (0.36 - 0.42 * t), y0 + 0.012 * np.sin(rs.uniform(4, 9) * t + rs.uniform(0, 6))],
                    axis=1,
                )
                pen.line(q, "protein", width=HAIR, k=0.35)
    spots = {
        "pore complex": (where[0] + pore * 0.31, thick / 2 + 0.004),
        "outer membrane": (0.02 * long, thick / 2 - wall / 2),
        "inner membrane": (0.42 * long, -thick / 2 + wall / 2),
    }
    if level > 1:
        r = size("ribosome width")
        x = np.concatenate(
            [
                np.arange(a + 0.03, b - 0.03, 0.034)
                for a, b in ((-0.5 * long, where[0] - w), (where[0] + w, where[1] - w), (where[1] + w, 0.5 * long))
            ]
        )
        x = x[rs.uniform(size=len(x)) < 0.6]
        q = np.stack([x, np.full(len(x), thick / 2 + 0.44 * r)], axis=1)
        pen.dots(q, r, "rna", k=0.1)
        spots |= {
            "ribosome": q[len(q) // 2],
            "lamina": (0.45 * long, -thick / 2 - 0.013),
            "dense chromatin": (-0.03 * long, -0.075),
            "basket": (where[0], -thick / 2 - 0.071),
        }
    y1 = thick / 2 + (0.05 if level > 1 else 0.014)
    q = np.array([(-long / 2, -0.12), (long / 2, -0.12), (long / 2, y1), (-long / 2, y1)])
    return part(pen, "nuclear envelope", q, spots, {"nuclear pores": len(where)})


# ------------------------------------------------------------------------------------------------ the mitochondrion
def spine(long: float, curve: float, n: int = 40, wave: float = 0.0) -> np.ndarray:
    """A gently bent axis of the given length with its middle at the origin. curve is the turn from end to end in
    degrees; wave adds an S."""
    t = np.linspace(-0.5, 0.5, n)
    a = np.radians(curve) * t + np.radians(wave) * np.sin(2 * math.pi * t)
    p = np.cumsum(np.stack([np.cos(a), np.sin(a)], axis=1), axis=0) * long / n
    return p - p.mean(axis=0)


def mitochondrion(
    c: Canvas,
    at=(0.0, 0.0),
    angle: float = 0.0,
    level: int = 2,
    long: float = 0.0,
    wide: float = 0.0,
    curve: float = 24.0,
    seed: int = 0,
    line=None,
) -> Part:
    """A mitochondrion of a human cell, cut along its axis: a smooth outer membrane and an inner membrane whose folds,
    the cristae, reach into the matrix. The folds are flat plates; most of them open to the space between the membranes
    through a narrow neck. At level 3 the folds have their true distance, and ATP synthase stands on their edges."""
    pen = Pen(c, at, angle)
    rs = sh.rng("mitochondrion", seed)
    long = long or size("mitochondrion length")
    wide = wide or size("mitochondrion width")
    wall, space = size("mitochondrial membrane"), size("intermembrane space")
    line = spine(long, curve, wave=rs.uniform(-10, 10)) if line is None else np.asarray(line, float)
    long = sh.length(line)
    h = wide / 2

    phase = rs.uniform(0, sh.TAU)

    def half(x):  # the half width along the axis: round ends and a slight waist
        u = np.clip(np.abs(2 * np.asarray(x) / long - 1), 0, 1)
        e = min(h * 0.95 / (long / 2), 1)
        body = np.where(u > 1 - e, np.sqrt(np.clip(1 - ((u - 1 + e) / e) ** 2, 0, 1)), 1.0)
        return h * body * (1 + 0.05 * np.sin(2 * math.pi * np.asarray(x) / long * 1.5 + phase))

    t = (1 - np.cos(np.linspace(0, math.pi, 26))) / 2 * long
    shell = np.vstack([np.stack([t, -half(t)], axis=1), np.stack([t[-2:0:-1], half(t[-2:0:-1])], axis=1)])
    outer = sh.soften(sh.bend(shell, line), 1)
    if level == 1:
        pen.area(outer, "energy", k=SOFT, edge=LINE, rim=0.10 * wide)
        zig = []
        m = max(3, int(round(long / (0.34 * wide * 2))))
        xs = np.linspace(0.2 * wide + 0.12 * long, long * 0.88 - 0.2 * wide, m)
        for i, x in enumerate(xs):
            s = 1 if i % 2 else -1
            zig.append(
                sh.bend([(x, s * half(x) * 0.98), (x + 0.02 * wide, s * half(x) * 0.3), (x, -s * half(x) * 0.42)], line)
            )
        pen.lines(zig, "energy", width=LINE, real=0.05 * wide)
        return part(pen, "mitochondrion", outer, {"mitochondrion": sh.centroid(outer)})
    lumen = size("crista lumen") + wall  # between the middles of the two membranes of a crista
    apart = size("crista spacing") * (1 if level > 2 else 1.75)
    d0 = space + wall
    if level == 2:
        lumen, d0 = 1.5 * lumen, 1.3 * d0
    top, bottom, loops, tips = [], [], [], []
    ns = max(3, int((long - 0.5 * wide) / apart))
    for i in range(ns):
        x = 0.25 * wide + (i + 0.5 + rs.uniform(-0.2, 0.2)) * (long - 0.5 * wide) / ns
        s = 1 if (i % 2 == 0) ^ (rs.uniform() < 0.15) else -1
        full = 2 * (float(half(x)) - d0)
        kind = rs.uniform()
        lean = rs.uniform(-0.35, 0.35) * apart
        if kind < 0.13 and full > 0.6 * wide:  # a plate whose neck lies outside of the section
            u = np.linspace(-0.40, 0.40, 9)[:, None] * full
            mid = np.hstack([x + lean * np.sin(2.2 * u / full + 0.4), u])
            loops.append(sh.tube(mid, lumen * (1 + 0.25 * np.cos(np.linspace(0, 9, 9))), taper=1.2))
            continue
        deep = full * rs.uniform(0.58, 0.9)
        (top if s > 0 else bottom).append((x, deep, lean, lumen * rs.uniform(0.9, 1.25)))
        if kind > 0.86 and deep < 0.75 * full:  # a short fold from the other side
            (bottom if s > 0 else top).append((x + 0.12 * apart, 0.62 * (full - deep), -lean, lumen))

    def side(folds, s):
        """One long side of the inner membrane, from the left end to the right end, going round each fold."""
        out, x = [], 0.0
        folds = sorted(folds)
        for x0, deep, lean, w in [*folds, (long + 1, 0, 0, 0)]:
            stop = min(x0 - 0.9 * w, long - 0.02 * wide)
            xs = np.arange(x + (0.05 * wide if x == 0 else 0), stop, 0.07 * wide)
            out += [(v, s * (float(half(v)) - d0)) for v in xs if float(half(v)) > 1.6 * d0]
            if x0 > long:
                break
            b = float(half(x0)) - d0
            neck = 0.42 * w
            u = np.array([0.0, 0.06, 0.2, 0.45, 0.7, 0.92])
            wid = np.array([1.1, neck / w, 0.46, 0.5, 0.52, 0.5]) * w
            mid = x0 + lean * np.sin(u * 2.0)
            y = s * (b - u * deep)
            left = list(zip(mid - wid, y, strict=True))
            right = list(zip(mid + wid, y, strict=True))
            end = x0 + lean * math.sin(2.0)
            tip = (end, s * (b - deep))
            out += [*left, tip, *right[::-1]]
            tips.append(((end, s * (b - deep)), (end, s * (b - 0.5 * deep)), s))
            x = x0 + 1.3 * w
        return out

    low, high = side(bottom, -1), side(top, 1)
    ends = [(long - d0, 0.0), (d0, 0.0)]
    inner = sh.bend(np.array([*low, ends[0], *high[::-1], ends[1]]), line)
    loops = [sh.bend(q, line) for q in loops]
    if level == 2:
        pen.area(outer, "energy", k=0.9, edge=BOLD)
        pen.many([inner, *loops], "energy", k=0.62, edge=LINE)
    else:
        pen.area(outer, "energy", k=0.92, edge=FINE, real=wall)
        pen.many([inner, *loops], "energy", k=0.66, edge=HAIR, real=wall)
    spots = {"outer membrane": outer[8], "matrix": None}
    room = sh.Room(sh.offset(inner, 0), 0.012 * wide / 0.565 if level > 2 else 0.02 * wide)
    for q in loops:
        room.take(q)
    counts = {"cristae": len(top) + len(bottom) + len(loops)}
    k = len(tips) // 2
    spots["crista"] = sh.bend([tips[k][1]], line)[0]
    # the DNA of the mitochondrion: a few nucleoids, each a knot of thread
    nd = size("mitochondrial nucleoid")
    knots = 0
    for _ in range(max(1, int(long / 1.0))):
        q = room.fit(lambda p: sh.place(sh.blob(nd * 0.62, nd * 0.2, 0.0), p, 88), rs, tries=400, margin=0.01)
        if q is not None:
            knots += 1
            pen.line(sh.thread(q, rs, 1.3, 0.011, turn=1.0), "dna", width=FINE, real=2 * NM)
            spots["DNA"] = sh.centroid(q)
    dots = room.scatter(rs, int((26 if level == 2 else 60) * long / 1.5), 0.045, margin=0.016)
    pen.dots(dots, 26 * NM, "rna", k=0.1, least=0.6)
    if len(dots):
        spots["ribosome"] = dots[int(np.argmin(dots @ np.array([0.7, 0.7])))] if level == 2 else dots[len(dots) // 2]
    counts["ribosomes"] = len(dots)
    if level > 2:  # ATP synthase in rows on the edges of the folds: a head of 10 nm on a stalk
        stalk, heads = [], []
        n = sh.normals(inner, closed=True)
        ring = sh.resample(inner, step=13 * NM, closed=True)
        n = sh.normals(ring, closed=True)
        for (tx, ty), *_ in tips:
            tip = sh.bend([(tx, ty)], line)[0]
            for p, v in zip(ring, n, strict=True):
                if np.hypot(*(p - tip)) < 60 * NM:
                    stalk.append([p, p - v * 11 * NM])
                    heads.append(p - v * 14 * NM)
        pen.lines(stalk, "protein", width=HAIR, real=2.5 * NM, spline=False)
        pen.dots(heads, 10 * NM, "protein", k=0.15)
        spots["ATP synthase"] = heads[len(heads) // 3]
        counts["ATP synthases"] = len(heads)
    free = room.scatter(rs, 40, 0.1, margin=0.02)
    spots["matrix"] = free[int(np.argmin(np.hypot(*(free - (0.18 * long, -0.1 * wide)).T)))] if len(free) else (0, 0)
    spots["space between the membranes"] = sh.bend([(0.45 * d0, 0.0)], line)[0]
    spots["inner membrane"] = inner[len(low) + 1]
    return part(pen, "mitochondrion", outer, spots, counts)


# ------------------------------------------------------------------------------------------------ the chloroplast
def chloroplast(
    c: Canvas,
    at=(0.0, 0.0),
    angle: float = 0.0,
    level: int = 2,
    long: float = 0.0,
    wide: float = 0.0,
    seed: int = 0,
    arc: float = 0.12,
) -> Part:
    """A chloroplast of a leaf, cut along its axis: an envelope of two membranes, and in the stroma the thylakoids,
    which lie on each other in stacks (grana) and run as single sheets between the stacks. The distance of two
    thylakoids in a stack is the true one at each level. A section shows about a third of the 40 to 60 grana of a
    chloroplast."""
    pen = Pen(c, at, angle)
    rs = sh.rng("chloroplast", seed)
    k = (long / size("chloroplast length")) if long else 1.0
    a = (long or size("chloroplast length")) / 2
    b = (wide or size("chloroplast width") * k) / 2
    out = sh.blob(a, b, 0.018, rs, n=56, power=2.25, modes=(2, 5))

    def arch(q):  # a chloroplast is flatter on the side of the cell wall
        q = np.array(q, float)
        q[..., 1] = q[..., 1] + arc * b * (0.4 - (q[..., 0] / a) ** 2)
        return q

    outer = arch(out)
    repeat, thick = size("thylakoid repeat"), size("thylakoid width")
    gw = size("granum width") * (1 if not long else k)
    if level == 1:
        pen.area(outer, "plastid", k=SOFT, edge=LINE, rim=0.10 * b)
        g = []
        for x, y in (
            (-0.62, 0.02),
            (-0.3, 0.36),
            (-0.24, -0.34),
            (0.1, 0.05),
            (0.42, 0.38),
            (0.44, -0.32),
            (0.72, 0.03),
        ):
            for j in (-1, 0, 1):
                g.append(np.array([(x * a - 0.09 * a, y * b + j * 0.15 * b), (x * a + 0.09 * a, y * b + j * 0.15 * b)]))
        pen.lines([arch(q) for q in g], "plastid", width=0.8, real=0.085 * b, spline=False)
        return part(pen, "chloroplast", outer, {"chloroplast": sh.centroid(outer)})
    pen.area(outer, "plastid", k=0.9, edge=FINE if level > 2 else LINE)
    env = 22 * NM
    pen.area(sh.offset(outer, -env), "plastid", k=0.76, edge=HAIR if level > 2 else FINE, rim=0.05 * b, rim_k=0.64)
    spots, counts = {}, {}
    inner = sh.offset(out, -0.16 * b)
    room = sh.Room(inner, 0.018 * a)
    # starch first: it takes the room it needs, and the sheets go round it
    grains = []
    for _ in range(1 if level == 2 else 2):
        r = rs.uniform(0.13, 0.17) * a
        q = room.fit(
            lambda p, r=r: sh.place(sh.blob(r * 1.5, r * 0.72, 0.05, sh.rng("starch", seed, len(grains)), n=30), p, 6),
            rs,
            tries=200,
            margin=0.05,
            near=(0.25 * a, -0.3 * b),
            reach=0.5 * a,
        )
        if q is not None:
            grains.append(q)
    rows = [-0.66, -0.36, -0.05, 0.27, 0.58] if level > 2 else [-0.55, -0.02, 0.5]
    prof = lambda x: b * np.clip(1 - np.abs(np.asarray(x) / a) ** 2.3, 0, 1) ** (1 / 2.3)  # noqa: E731
    grana = []
    for r, v in enumerate(rows):
        x = -a * rs.uniform(0.74, 0.86) * (1 - 0.35 * abs(v))
        while x < a * 0.84 * (1 - 0.3 * abs(v)):
            w = gw * rs.uniform(0.8, 1.2)
            n = int(rs.randint(7, 20) * (0.75 if level > 2 else 1.25))
            y = v * float(prof(x)) * 0.95 + rs.uniform(-0.05, 0.05) * b
            tilt = math.degrees(math.atan2(v * (prof(x + 0.05) - prof(x - 0.05)), 0.1)) * 0.7
            hh = n * repeat
            q = sh.place([(-w / 2, -hh / 2), (w / 2, -hh / 2), (w / 2, hh / 2), (-w / 2, hh / 2)], (x, y), tilt)
            if room.is_free(sh.resample(q, step=0.03, closed=True)):
                room.take(q, 0.05)
                grana.append((r, x, y, w, n, tilt))
                x += w + rs.uniform(0.1, 0.26) * a * (0.7 if level > 2 else 1)
            else:
                x += 0.05
    # the single sheets between the stacks
    sheets = []
    for g in grana:
        nxt = [h for h in grana if h[1] > g[1] + 0.5 * (g[3] + h[3]) and abs(h[0] - g[0]) <= 1]
        nxt = sorted(nxt, key=lambda h: (h[1] - g[1]) + 2.2 * abs(h[2] - g[2]))[: 1 if level == 2 else 2]
        for h in nxt:
            for _ in range(2 if level == 2 else rs.randint(2, 5)):
                p = _level(g, rs.randint(1, g[4] - 1), 1, repeat)
                q = _level(h, rs.randint(1, h[4] - 1), -1, repeat)
                t = np.linspace(0, 1, 6)[:, None]
                s = 3 * t**2 - 2 * t**3
                y = p[1] + (q[1] - p[1]) * s[:, 0] + rs.uniform(-0.02, 0.02) * b * np.sin(math.pi * t[:, 0])
                sheets.append(np.stack([p[0] + (q[0] - p[0]) * t[:, 0], y], axis=1))
        if level > 2 and rs.uniform() < 0.8:  # a sheet that ends in the stroma
            for d in (-1, 1):
                p = _level(g, rs.randint(1, g[4] - 1), d, repeat)
                q = p + np.array([d * rs.uniform(0.12, 0.3) * a, rs.uniform(-0.05, 0.05) * b])
                if sh.inside(inner, [q])[0]:
                    sheets.append(np.stack([p, (p + q) / 2 + (0, 0.012 * a), q]))
    sheets = [q for q in sheets if not any(sh.inside(sh.offset(g, 0.03), sh.resample(q, n=24)).any() for g in grains)]
    pen.lines([arch(q) for q in sheets], "plastid", width=FINE, k=0.12, real=thick)
    discs = []
    for g in grana:
        for j in range(g[4]):
            discs.append(np.array([_level(g, j, -1, repeat, 0.45), _level(g, j, 1, repeat, 0.45)]))
        r = np.vstack([_level(g, j, s, repeat, 0.5) for j, s in ((0, -1), (0, 1), (g[4] - 1, 1), (g[4] - 1, -1))])
        pen.area(arch(r), "plastid", k=0.35, edge=None, spline=False)
    pen.lines([arch(q) for q in discs], "plastid", width=0.2, real=thick, spline=False)
    for q in grains:
        pen.area(arch(q), "wall", k=0.88, edge=FINE, rim=0.03 * a, rim_k=0.72)
    # drops of lipid, DNA and ribosomes in the stroma
    drops = room.scatter(rs, 9 if level == 2 else 16, 0.18 * a, margin=0.05)
    pen.dots(arch(drops), 0.09, "membrane", k=0.1)
    room.free &= ~room._grow(~room.free, 0.0)
    for p in drops:
        room.take(sh.place(sh.blob(0.06), p))
    if level > 2:
        for _ in range(4):
            q = room.fit(lambda p: sh.place(sh.blob(0.14, 0.08, 0.1, sh.rng("n", seed)), p), rs, tries=200, margin=0.02)
            if q is not None:
                pen.line(arch(sh.thread(q, rs, 1.8, 0.026, turn=1.0)), "dna", width=FINE)
                spots["DNA"] = sh.centroid(arch(q))
        dots = room.scatter(rs, 420, 0.05, margin=0.025)
        pen.dots(arch(dots), 26 * NM, "rna", k=0.15, least=0.6)
        if len(dots):
            spots["ribosome"] = arch(dots)[int(np.argmax(dots[:, 0]))]
    # the spots for labels
    big = max(grana, key=lambda g: g[4] - 3 * abs(g[1]) / a)
    spots["granum"] = arch(np.array([big[1], big[2]]))
    if sheets:
        q = max(sheets, key=lambda q: sh.length(q) - 0.4 * abs(q[0, 0]))
        spots["stroma thylakoid"] = arch(q[len(q) // 2])
    if grains:
        spots["starch"] = arch(sh.centroid(grains[0]))
    if len(drops):
        spots["lipid droplet"] = arch(drops[int(np.argmin(drops[:, 1]))])
    free = room.scatter(rs, 60, 0.12, margin=0.05)
    if len(free):
        spots["stroma"] = arch(free[int(np.argmax(free @ np.array([-0.75, 0.3])))])
    spots["envelope"] = outer[len(outer) // 6]
    counts |= {"grana": len(grana), "thylakoids in grana": len(discs)}
    return part(pen, "chloroplast", outer, spots, counts)


def _level(g, j: int, side: int, repeat: float, reach: float = 0.5) -> np.ndarray:
    """The end of the thylakoid number j of the granum g = (row, x, y, width, number, tilt) on one side."""
    _, x, y, w, n, tilt = g
    return sh.place([(side * w * reach, (j - (n - 1) / 2) * repeat)], (x, y), tilt)[0]


# ------------------------------------------------------------------------------------------------ the ER
def er(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, long: float = 2.6, sheets: int = 0
) -> Part:
    """The endoplasmic reticulum of an animal cell: flat sheets that lie over each other, with ribosomes on their outer
    faces (the rough part, on the left), and a net of tubes (the smooth part, on the right). One membrane goes round
    all of it, so all the insides are one space. The sheets are cut across; the net of tubes is seen from the side."""
    pen = Pen(c, at, angle)
    rs = sh.rng("er", seed)
    wide, wall = size("ER lumen") + 2 * size("cell membrane"), size("cell membrane")
    gap = size("ER spacing") * 0.82
    n = sheets or {1: 3, 2: 5, 3: 6}[level]
    x0, x1 = -long / 2, long * 0.10
    curves = []
    for i in range(n):
        y = (i - (n - 1) / 2) * gap
        a, b = x0 + rs.uniform(0, 0.10) * long, x1 + rs.uniform(-0.05, 0.05) * long
        x = np.linspace(a, b, 12)
        bow = 0.16 * gap * np.sin(5.2 * (x - x0) / long * 2 + 0.6 * i + rs.uniform(-0.3, 0.3))
        curve = 0.55 * ((x - x0) / long - 0.3) ** 2 * (y * 0.5 + 0.3)
        curves.append(np.stack([x, y + bow + curve], axis=1))
    links = []
    for i in range(n - 1):  # ramps from sheet to sheet, on alternate sides
        p, q = (curves[i][0], curves[i + 1][0]) if i % 2 else (curves[i][-3], curves[i + 1][-3])
        d = -0.5 * gap if i % 2 else 0.0
        links.append(
            np.array([p, (p + q) / 2 + (d, 0), q]) if i % 2 else np.array([p, (p + q) / 2 + (0.2 * gap, 0), q])
        )
    links = links[::2] if level == 2 else links[1::2]
    # the net of tubes on the right
    h = (n - 1) / 2 * gap + 0.12
    field = sh.place(sh.blob(long * 0.27, h * 1.25, 0.06, rs, power=3), (long * 0.35, 0.05))
    m, near = {1: (9, 0.15), 2: (22, 0.1), 3: (30, 0.085)}[level]
    pts = sh.Room(field, 0.02).scatter(rs, m, long * near)
    knots, pairs = sh.mesh(pts, sh.place(field, scale=0.94))
    ends = np.array([q[-1] for q in curves])
    net = [bent(knots[i], knots[j], rs) for i, j in pairs]
    free = np.ones(len(knots), bool)
    for q in curves:  # each sheet goes on in the tubes
        d = np.hypot(*(knots - q[-1]).T) + 9 * ~free
        i = int(np.argmin(d))
        free[i] = False
        if d[i] < 0.3 * long:
            v = (q[-1] - q[-2]) * 0.35
            net.append(np.array([q[-1], q[-1] + v, (q[-1] + v + knots[i]) / 2, knots[i]]))
    nodes = np.vstack([ends, knots])
    if level == 1:
        pen.tubes(curves + net, 1.6 * wide, 3 * wall, k=0.8, least=0.45)
    else:
        pen.tubes(curves + links + net, wide, (1.6 if level == 2 else 1) * wall, k=0.8)
    # the ribosomes, on the outer faces of the sheets
    dots = []
    r = size("ribosome width")
    for q in curves:
        for s in (1, -1):
            f = sh.offset(
                sh.resample(sh.spline(q), step=0.055 if level == 2 else 0.042), s * (wide / 2 + 0.42 * r), closed=False
            )
            f = f[1:-1]
            keep = rs.uniform(size=len(f)) < (0.72 if level > 1 else 0.5)
            keep &= f[:, 0] < x1 - 0.05 * long * rs.uniform(0.4, 1.6, len(f))
            near = np.vstack([sh.resample(l, step=0.02) for l in links]) if links else np.zeros((1, 2)) + 99
            keep &= np.hypot(*(f[:, None] - near[None]).transpose(2, 0, 1)).min(axis=1) > wide / 2 + 0.4 * r
            dots.append(f[keep])
    dots = np.vstack(dots)
    if level < 3:
        pen.dots(dots, r * (1.35 if level == 1 else 1), "rna", least=0.8)
    else:
        for p in dots:
            pen.dots([p], r, "rna", least=0.8)
    hull = np.vstack([np.vstack(curves), nodes])
    x0, x1b, y0, y1 = sh.box(hull)
    w = wide / 2 + r
    outline = np.array([(x0 - w, y0 - w), (x1b + w, y0 - w), (x1b + w, y1 + w), (x0 - w, y1 + w)])
    m = n // 2
    spots = {
        "rough ER": curves[-1][4],
        "ribosome": dots[int(np.argmin(dots @ np.array([1.0, 0.35])))],
        "smooth ER": max((q[1] for q in net), key=lambda p: p[0]) if net else curves[0][-1],
        "lumen": curves[m][3],
    }
    return part(pen, "endoplasmic reticulum", outline, spots, {"ribosomes": len(dots), "sheets": n})


def bent(p, q, rs, most: float = 0.14) -> np.ndarray:
    """The slightly bent line of a tube between two knots."""
    d = np.array([-(q - p)[1], (q - p)[0]])
    return np.array([p, (p + q) / 2 + d * rs.uniform(-most, most), q])


# ------------------------------------------------------------------------------------------------ the Golgi apparatus
def golgi(
    c: Canvas,
    at=(0.0, 0.0),
    angle: float = 0.0,
    level: int = 2,
    seed: int = 0,
    long: float = 0.0,
    number: int = 0,
    vesicles: bool = True,
    swell: float = 0.0,
) -> Part:
    """One stack of the Golgi apparatus of a mammalian cell, cut across. The side that takes in vesicles from the ER
    (the cis side) is at the bottom, the side that sends them out (the trans side) at the top. The flat bags are thin,
    with wider rims that have holes and buds. The bags are too thin to see in a picture of a whole cell: swell=2.5 draws
    them thicker by that factor (level 1 does so by itself), and the caption must say it."""
    pen = Pen(c, at, angle)
    rs = sh.rng("golgi", seed)
    long = long or size("Golgi cisterna length")
    wall = size("Golgi membrane")
    thick, pitch = size("Golgi cisterna lumen") + 2 * wall, size("Golgi cisterna lumen") + 2 * wall + size("Golgi gap")
    n = number or {1: 4, 2: 5, 3: 6}[level]
    k = long / 0.75
    swell = swell or (2.0 if level == 1 else 1.0)
    thick, pitch = swell * thick, swell * pitch
    bags, mids = [], []
    u = np.linspace(-1, 1, 17)
    base = np.stack([u * long / 2, 0.15 * long * np.abs(u) ** 2.2], axis=1)
    lift = sh.normals(base)
    lift = lift * np.sign(lift[:, 1:])
    for i in range(n):
        w = (0.84 + 0.16 * math.sin(math.pi * (i + 0.8) / (n + 0.4))) * rs.uniform(0.95, 1.05)
        row = base + lift * ((i - (n - 1) / 2) * pitch)
        at_u = u * w + rs.uniform(-0.03, 0.03)
        x, y = (
            np.interp(at_u, u, row[:, k]) + (at_u - np.clip(at_u, -1, 1)) * g * long / 2
            for k, g in ((0, 0.95), (1, 0.0))
        )
        y = y + rs.normal(0, 0.03 * pitch, 17)
        t = thick * (
            1 + 0.9 * np.clip(np.abs(u) - 0.72, 0, 1) / 0.28 * rs.uniform(0.7, 1.1) * (0.5 if swell > 1 else 1)
        )
        mid = np.stack([x, y], axis=1)
        mids.append(mid)
        if level > 1 and 0 < i < n - 1 and rs.uniform() < 0.75:  # a hole in the rim: the bag is cut in two
            j = int(rs.choice([3, 13]))
            if j == 3:
                bags += [(i, sh.tube(mid[:4], t[:4])), (i, sh.tube(mid[4:], t[4:]))]
            else:
                bags += [(i, sh.tube(mid[:13], t[:13])), (i, sh.tube(mid[13:], t[13:]))]
        else:
            bags.append((i, sh.tube(mid, t)))
    for i, q in bags:
        f = i / max(n - 1, 1)
        pen.area(q, "protein", k=0.80 - 0.32 * f, edge=LINE if level == 1 else FINE, real=None if level < 3 else wall)
    spots = {"cisterna": mids[n // 2][11]}
    counts = {"cisternae": n}
    ves = []
    dv = size("Golgi vesicle width")
    body = np.vstack([mids[0] + (0, -1.1 * pitch), mids[-1][::-1] + (0, 1.1 * pitch)])
    x0, x1, y0, y1 = sh.box(body)
    if vesicles:
        frame = sh.blob((x1 - x0) / 2 + 0.24 * k, (y1 - y0) / 2 + 0.2 * k, power=2.6)
        room = sh.Room(sh.place(frame, ((x0 + x1) / 2, (y0 + y1) / 2)), 0.008)
        room.take(sh.resample(body, n=60, closed=True), 0.006)
        for _, q in bags:
            room.take(q, 0.012)
        if level > 1:  # the net of tubes on the trans side
            y = mids[-1][:, 1].max() + 1.6 * pitch
            net = []
            for s, l in ((-0.22, 0.2), (0.2, 0.24)):
                t = np.linspace(-1, 1, 6)
                net.append(np.stack([s * long + t * l * long / 1.6, y + 0.02 * long * np.sin(3 * t + s * 9)], axis=1))
            pen.tubes(net, 42 * NM, wall if level > 2 else 1.4 * wall, "protein", k=0.5, least=0.35)
            for q in net:
                room.take(sh.tube(sh.resample(q, n=12), 42 * NM), 0.012)
            spots["trans side"] = net[1][3]
        m = {1: 6, 2: 15, 3: 30}[level]
        for j in range(m):
            r = dv / 2 * rs.uniform(0.85, 1.2) * (1.5 if level == 1 else 1)
            near = [(x0, 0), (x1, 0), (0, y1 + 0.05), (0, y0 - 0.06)][j % 4]
            q = room.fit(lambda p, r=r: sh.place(sh.blob(r, n=12), p), rs, tries=60, margin=0.012, near=near, reach=0.2)
            if q is not None:
                ves.append(q)
        pen.many(ves, "protein", k=0.72, edge=FINE, real=wall if level > 2 else None)
        if level > 2:  # the coat of the vesicles near the rims
            coat = []
            for q in ves[: len(ves) * 2 // 3]:
                m0, r = q.mean(axis=0), np.hypot(*(q[0] - q.mean(axis=0)))
                a = np.linspace(0, sh.TAU, 11, endpoint=False)
                d = np.stack([np.cos(a), np.sin(a)], axis=1)
                coat += [np.array([m0 + v * (r + 3 * NM), m0 + v * (r + 9 * NM)]) for v in d]
            pen.lines(coat, "protein", width=HAIR, real=3 * NM, spline=False)
        if ves:
            spots["vesicle"] = max(ves, key=lambda q: q[:, 0].mean()).mean(axis=0)
            spots["cis side"] = mids[0][7]
    outline = np.vstack([body, *ves]) if ves else body
    a, b, d, e = sh.box(outline)
    return part(
        pen, "Golgi apparatus", np.array([(a, d), (b, d), (b, e), (a, e)]), spots, counts | {"vesicles": len(ves)}
    )


# ------------------------------------------------------------------------------------------------ the ribosome
def ribosome(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, kind: str = "70S") -> Part:
    """A ribosome, the outline of its structure at true size: 70S of Escherichia coli (PDB 7K00) or 80S of a human cell
    (PDB 4UG0). The large subunit is at the top. Level 1 shows the two subunits, level 2 the RNA (orange) and the
    protein (plum) at the surface, and level 3 of a 70S ribosome is cut open: the transfer RNAs stand between the
    subunits, on the messenger RNA."""
    pen = Pen(c, at, angle)
    name = f"ribosome {kind}" + (", cut open" if level > 2 and kind == "70S" else "")
    d = outlines()[name]
    if level == 1:
        big = [np.asarray(o) * 1e-4 for p in d["parts"] if p["name"].startswith("large") for o in p["outlines"]]
        sil = np.asarray(max(d["silhouette"], key=len)) * 1e-4
        y = np.vstack(big)[:, 1].min() + (6 if kind == "70S" else 4) * NM
        a = _side(sil, sil[:, 1] < y - 0.3 * NM)
        b = _side(sil, sil[:, 1] > y + 0.3 * NM)
        pen.area(a, "rna", k=0.42, edge=LINE, rim=1.6 * NM)
        pen.area(b, "rna", k=0.68, edge=LINE, rim=1.6 * NM)
        return part(pen, "ribosome", sil, {"large subunit": sh.centroid(b), "small subunit": sh.centroid(a)})
    sil = pen.molecule(name, k=0.6, level=level, colours=RIBOSOME, edge=FINE)
    y0, y1 = sil[:, 1].min(), sil[:, 1].max()
    spots = {}
    for word, h, f in (("large subunit", 0.45 * y1, 0.16), ("small subunit", 0.6 * y0, 0.86)):
        row = sil[np.abs(sil[:, 1] - h) < 1.5 * NM, 0]
        spots[word] = (row.min() + f * (row.max() - row.min()), h)
    if level > 2 and kind == "70S":
        p = {q["name"]: q["outlines"] for q in d["parts"]}
        ta, tp = (sh.centroid(np.asarray(p[f"transfer RNA {s}"][0]) * 1e-4) for s in "AP")
        foot = min(tp[1], ta[1]) - 4.1 * NM
        x = np.linspace(-15, 15, 13) * NM
        m = np.stack(
            [x + (ta[0] + tp[0]) / 2, foot + 0.5 * NM * np.sin(x / NM * 0.55) + 0.012 * NM * (x / NM) ** 2], axis=1
        )
        pen.line(m, "white", width=BOLD, real=2.0 * NM, k=0)
        pen.line(m, "rna", width=LINE, real=1.1 * NM, k=0.0)
        spots |= {"transfer RNA": tp, "messenger RNA": m[-2]}
        sil = np.vstack([sil, m[:1], m[-1:]])
        sil = _hull(sil)
    return part(pen, "ribosome", sil, spots)


def _side(q, keep) -> np.ndarray:
    """The points of an outline that are kept, from the first one after a gap, as a smooth outline."""
    i = int(np.nonzero(keep & ~np.roll(keep, 1))[0][0])
    r = np.roll(q, -i, axis=0)[np.roll(keep, -i)]
    return sh.soften(sh.resample(r, n=34, closed=True), 1)


def _hull(pts) -> np.ndarray:
    """The convex hull, counterclockwise."""
    p = sorted(map(tuple, np.asarray(pts, float)))

    def half(q):
        out = []
        for v in q:
            while (
                len(out) > 1
                and ((out[-1][0] - out[-2][0]) * (v[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (v[0] - out[-2][0]))
                <= 0
            ):
                out.pop()
            out.append(v)
        return out[:-1]

    return np.array(half(p) + half(p[::-1]))


# ------------------------------------------------------------------------------------------------ the cytoskeleton
def microtubule_points(long: float) -> tuple[np.ndarray, np.ndarray]:
    """The middles (x along the tube, y, z) of the tubulin subunits of a microtubule of 13 protofilaments, and which of
    them are alpha. The rows climb by three subunits in one turn, as a left-handed helix."""
    r = size("microtubule width") / 2 - 2.2 * NM
    rise, n = size("tubulin rise") / 2, int(size("protofilaments"))
    out, kind = [], []
    for p in range(n):
        a = -sh.TAU * p / n
        for i in range(-4, int(long / rise) + 1):
            x = i * rise + 3 * rise * p / n
            if 0 <= x <= long:
                out.append((x, r * math.cos(a), r * math.sin(a)))
                kind.append(i % 2 == 0)
    return np.array(out), np.array(kind)


def actin_points(long: float) -> np.ndarray:
    """The middles (x along the filament, y, z) of the subunits of an actin filament, from the rise and the twist."""
    n = int(long / size("actin rise"))
    a = np.radians(size("actin twist")) * np.arange(n)
    r = 2.0 * NM
    return np.stack([np.arange(n) * size("actin rise"), r * np.cos(a), r * np.sin(a)], axis=1)


def cytoskeleton(
    c: Canvas,
    at=(0.0, 0.0),
    angle: float = 0.0,
    level: int = 2,
    long: float = 110 * NM,
    seed: int = 0,
    apart: float = 0.0,
) -> Part:
    """The three filaments of the cytoskeleton of an animal cell at one scale: a microtubule (top), an intermediate
    filament and an actin filament (bottom). At level 2 and 3 each ball is one subunit, in its place on the helix."""
    pen = Pen(c, at, angle)
    mt, inter, act = (size(f"{s} width") for s in ("microtubule", "intermediate filament", "actin filament"))
    apart = apart or 13 * NM
    y1, y2, y3 = apart + inter / 2 + mt / 2, 0.0, -(apart + inter / 2 + act / 2)
    x0 = -long / 2
    if level == 1:
        e = 0.28 * mt
        t = np.radians(np.linspace(-90, 90, 9))
        pen.area(
            np.vstack(
                [
                    [(x0, y1 - mt / 2), (x0, y1 + mt / 2)],
                    np.stack([-x0 - e + e * np.cos(t), y1 + mt / 2 * np.sin(t)], axis=1)[::-1],
                ]
            ),
            "protein",
            k=0.72,
            edge=LINE,
            spline=False,
        )
        pen.lines(
            [[(x0, y1 + v * mt), (-x0 - e, y1 + v * mt)] for v in (-0.3, -0.1, 0.1, 0.3)], "protein", width=HAIR, k=0.2
        )
        pen.area(sh.place(sh.blob(e, mt / 2, n=20), (-x0 - e, y1)), "protein", k=0.3, edge=LINE)
        pen.area(sh.place(sh.blob(0.62 * e, 0.62 * mt / 2, n=20), (-x0 - e, y1)), "protein", k=0.93, edge=FINE)
        _rope(pen, x0, long, y2, inter, 3)
        x = np.linspace(0, long, int(long / (3 * NM)))
        ph = math.pi * x / (36 * NM)
        for s in (1, -1):  # two strands that cross each 36 nm
            pen.line(
                np.stack([x0 + x, y3 + s * 0.3 * act * np.cos(ph)], axis=1), "protein", width=LINE, real=0.52 * act
            )
            pen.line(
                np.stack([x0 + x, y3 + s * 0.3 * act * np.cos(ph)], axis=1),
                "protein",
                width=HAIR,
                k=0.3 if s > 0 else 0.6,
                real=0.36 * act,
            )
    else:
        q, alpha = microtubule_points(long)
        ball = size("tubulin rise") / 2
        o = np.argsort(q[:, 2], kind="stable")
        cut = 0.0 if level > 2 else -99
        for i in o:  # the back wall shows only at the open end
            x, y, z = q[i]
            if z < -2 * NM and x < long - 16 * NM and cut > -9:
                continue
            if z < -2 * NM and cut < -9:
                continue
            k = (0.42 if alpha[i] else 0.74) + 0.10 * (1 - z / (mt / 2)) * 0.5
            if z < 0:
                k = 0.2 if alpha[i] else 0.45
            _ball(pen, (x0 + x, y1 + y), ball * 0.5, ball * 0.56, k, level)
        _rope(pen, x0, long, y2, inter, 8)
        q = actin_points(long)
        for i in np.argsort(q[:, 2], kind="stable"):
            x, y, z = q[i]
            _ball(pen, (x0 + x + 2.6 * NM, y3 + y * 0.95), 2.7 * NM, 2.5 * NM, 0.5 if z > 0 else 0.3, level)
    hx, hy = -x0, y1 + mt / 2
    outline = np.array([(-hx, y3 - act / 2), (hx, y3 - act / 2), (hx, hy), (-hx, hy)])
    return part(
        pen,
        "cytoskeleton",
        outline,
        {
            "microtubule": (0.44 * long, y1),
            "intermediate filament": (0.44 * long, y2),
            "actin filament": (0.44 * long, y3),
        },
    )


def _rope(pen: Pen, x0: float, long: float, y0: float, wide: float, strands: int):
    """A rope of `strands` threads: the front side, with one turn in 46 nm."""
    r = wide / 2
    box = np.array([(x0, y0 - r), (x0 + long, y0 - r), (x0 + long, y0 + r), (x0, y0 + r)])
    pen.area(box, "protein", k=0.5, edge=None, spline=False)
    cut = pen.within(box)
    turn, u = 46 * NM, np.linspace(-0.25, 0.25, 9)
    for j in range(-strands, int(long / turn * strands) + strands + 1):
        x = x0 + (u + j / strands) * turn
        if x[-1] < x0 or x[0] > x0 + long:
            continue
        q = np.stack([x, y0 + 1.08 * r * np.sin(sh.TAU * u)], axis=1)
        a = q[:, 0]
        gap = 0.5 * turn / strands
        band = np.vstack([np.stack([a - gap, q[:, 1]], axis=1), np.stack([a + gap, q[:, 1]], axis=1)[::-1]])
        cut.area(band, "protein", k=0.62 if j % 2 else 0.46, edge=FINE)
    pen.lines([[box[0], box[1]], [box[2], box[3]]], "protein", width=FINE, spline=False)


def _ball(pen: Pen, at, a: float, b: float, k: float, level: int):
    q = sh.place(sh.blob(a, b, n=10), at)
    pen.area(q, "protein", k=k, edge=HAIR if level > 2 else FINE, edge_k=0.0)
    if level > 2:
        pen.area(
            sh.place(sh.blob(0.5 * a, 0.42 * b, n=8), np.asarray(at) + (-0.2 * a, 0.3 * b)),
            "protein",
            k=min(k + 0.25, 0.95),
            edge=None,
        )


# ------------------------------------------------------------------------------------------------ small parts
def vesicle(c: Canvas, at=(0.0, 0.0), wide: float = 0.0, fam: str = "protein", k: float = SOFT, seed: int = 0) -> Part:
    """A round vesicle of the width of a transport vesicle, or any other width."""
    pen = Pen(c, at)
    r = (wide or size("transport vesicle width")) / 2
    q = sh.blob(r, r * 0.95, 0.03, sh.rng("vesicle", seed), n=16)
    pen.area(q, fam, k=k, edge=FINE)
    return part(pen, "vesicle", q, {"vesicle": (0, 0)})


def part(pen: Pen, name: str, outline, spots: dict, counts: dict | None = None, tiny=()) -> Part:
    spots = {k: pen.put(np.asarray(v, float)) for k, v in spots.items() if v is not None}
    return Part(name, pen.put(outline), spots, counts or {}, frozenset(tiny))
