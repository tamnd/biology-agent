"""Small molecules: the structure of a chemist, balls and sticks, and balls of true size.

    mol.structure(c, "ATP", mark={"phosphate group": "energy"})
    mol.balls(c, "water")

The molecules of names() are in data/small.json with their number in PubChem; they have the charges of pH 7. Another
molecule is given by its SMILES, for example structure(c, "CC(=O)Oc1ccccc1C(=O)O"), and needs RDKit
(`uv sync --extra chem`). All bonds have the length BOND, so a molecule stands at true size beside a protein."""

from __future__ import annotations

import json
import math
import os
from functools import cache

import numpy as np

from ..bio import shape as sh
from ..bio.ink import HAIR, Part, Pen
from ..bio.shape import NM
from ..tikz import Canvas, tint

BOND = 0.15 * NM                    # the length of a bond on the drawing, near that of C-C in data/small.json
# the van der Waals radius in 0.1 nm: H from Rowland and Taylor, the others from Bondi, as in doi 10.1021/jp8111556
RADIUS = {"H": 1.1, "C": 1.7, "N": 1.55, "O": 1.52, "S": 1.8, "P": 1.8, "I": 1.98, "Cl": 1.75, "F": 1.47}
# the colours that chemists use for atoms (carbon grey, oxygen red, nitrogen blue), in the colours of the kit
ATOM = {"H": ("ink", 1.0), "C": ("ink", 0.55), "O": ("energy", 0.30), "N": ("dna", 0.35), "P": ("rna", 0.25),
        "S": ("wall", 0.30), "I": ("protein", 0.35)}
WIDTH = 0.7                         # of a bond, in points


@cache
def table() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "data", "small.json"), encoding="utf-8") as f:
        return json.load(f)


def names() -> list[str]:
    return list(table())


def record(name: str, solid: bool = False) -> dict:
    """The molecule of a name or of a SMILES: atoms, bonds, rings, groups, and for a name the formula and the PubChem
    number (cid)."""
    d = table().get(name)
    if d and (not solid or "solid" in d):
        return d
    from .layout import from_smiles
    return from_smiles(d["smiles"] if d else name, solid=solid)


def formula(d: dict) -> dict[str, int]:
    """How many atoms of each element the drawing has, with its hydrogens."""
    out: dict[str, int] = {}
    for el, _, _, _, h in d["atoms"]:
        out[el] = out.get(el, 0) + 1
        if h:
            out["H"] = out.get("H", 0) + h
    return out


def structure(c: Canvas, name: str, at=(0.0, 0.0), angle: float = 0.0, mark=(), bond: float = BOND,
              carbons: bool = False) -> Part:
    """The structure of a molecule: carbon atoms are the corners and the ends of the lines, and their hydrogens are not
    drawn. A solid wedge comes toward the reader, a hashed wedge goes away. mark has names of groups (see the spots of
    the result) that stand on a tint: a list, or a dict from the name to a colour of style.BIO. carbons=True writes the
    CH3 at the ends. bond is the length of a bond in the units of the canvas."""
    d = record(name)
    pen = Pen(c, at, angle)
    xy = np.array([a[1:3] for a in d["atoms"]], float) * bond
    near = [[] for _ in xy]
    for i, j, *_ in d["bonds"]:
        near[i].append(j)
        near[j].append(i)
    words = [_word(a, len(near[i]), carbons) for i, a in enumerate(d["atoms"])]
    mark = mark if isinstance(mark, dict) else dict.fromkeys(mark, "signal")
    for g, fam in mark.items():
        if g not in d["groups"]:
            raise ValueError(f"{name} has no {g}; it has {', '.join(d['groups']) or 'no group with a name'}")
        for ids in d["groups"][g]:
            spots = list(xy[ids])
            for a in ids:
                if words[a] and d["atoms"][a][4]:           # room for the letters of the hydrogens
                    side = _side(pen, xy, near, a, d["atoms"][a][0], True)
                    spots.append(xy[a] + 0.55 * bond * _back(angle) @ WAYS[side])
            q = np.vstack([p + 0.62 * bond * np.array([sh.polar_point(1, 15 * k) for k in range(24)]) for p in spots])
            pen.area(sh.hull(q), fam, k=0.80, edge=None, spline=False)
    for i, j, order, stereo in d["bonds"]:
        _bond(pen, d, xy, near, words, i, j, order, stereo, bond)
    for i, (el, _, _, q, h) in enumerate(d["atoms"]):
        if words[i]:
            _atom(pen, xy, near, i, el, q, h)
    spots = {g: pen.put([xy[m[0]].mean(axis=0)])[0] for g, m in d["groups"].items()}
    q = np.vstack([xy + (dx, dy) for dx in (-0.3 * bond, 0.3 * bond) for dy in (-0.3 * bond, 0.3 * bond)])
    return Part(name, pen.put(sh.hull(q)), spots, {"atoms": len(xy), "bonds": len(d["bonds"])})


def _word(a, bonds: int, carbons: bool) -> bool:
    """True for an atom that is written: all but carbon, and carbon when it stands alone or has a charge."""
    return a[0] != "C" or bonds == 0 or a[3] != 0 or carbons and bonds == 1


WAYS = {"right": np.array([1.0, 0]), "left": np.array([-1.0, 0]), "above": np.array([0, 1.0]),
        "below": np.array([0, -1.0])}


def _side(pen: Pen, xy, near, i: int, el: str, hydrogens: bool) -> str:
    """The side of an atom on the page that has room for its hydrogens or its charge."""
    if not near[i]:
        return "left" if el in "OS" else "right"            # H2O, but NH3 and CH4
    ways = pen.put([xy[j] - xy[i] for j in near[i]]) - pen.at
    ways = ways / np.linalg.norm(ways, axis=1)[:, None]
    room = {s: float((ways @ v).max()) for s, v in WAYS.items() if hydrogens or s in ("right", "left")}
    return next((s for s in room if room[s] < 0.3), min(room, key=room.get))


def _even(t: str) -> str:
    """Letters with an index, in a box as high as one letter, so that they stand on the line of the element."""
    return rf"\smash{{{t}}}\vphantom{{H}}"


def _atom(pen: Pen, xy, near, i: int, el: str, q: int, h: int):
    """The letters of an atom: the element stands on its place, the hydrogens on the side with room."""
    p = pen.put(xy[i:i + 1])[0]
    pen.c.label(p, rf"\mathrm{{{el}}}", pos="center")
    sign = {1: "+", -1: "-", 2: "2+", -2: "2-"}.get(q, "")
    if sign:
        sign = f"^{{{sign}}}"
    hs = "" if not h else r"\mathrm{H}" + (f"_{h}" if h > 1 else "")
    if not hs and not sign:
        return
    side = _side(pen, xy, near, i, el, bool(hs))
    wide = {"I": 1.6, "O": 3.0, "N": 2.9, "C": 3.0, "S": 2.3, "P": 2.7}.get(el, 3.2)
    if side == "left" and hs:
        pen.c.label(p, _even((rf"{{}}{sign}" if sign else "") + hs), pos="left", gap=wide - (0.7 if h > 1 else 0.2))
    elif side in ("above", "below") and hs:
        pen.c.label(p, hs, pos=side, gap=3.4)
        if sign:
            pen.c.label(p, _even(rf"{{}}{sign}"), pos="right", gap=wide - 0.4)
    elif side == "left":
        pen.c.label(p, _even(rf"{{}}{sign}"), pos="left", gap=wide - 0.4)
    elif not hs and len(near[i]) > 3:                       # four bonds leave a corner free
        ways = pen.put([xy[j] - xy[i] for j in near[i]]) - pen.at
        have = np.degrees(np.arctan2(ways[:, 1], ways[:, 0]))
        free = max((45, 135, -45, -135), key=lambda a: np.abs((have - a + 180) % 360 - 180).min())
        pen.c.label(p, rf"{{}}{sign}", pos=float(free), gap=0.6 if free > 0 else 2.6)
    else:
        pen.c.label(p, _even((hs or "{}") + sign), pos="right", gap=wide - 0.2)


def _bond(pen: Pen, d, xy, near, words, i, j, order, stereo, bond):
    a, b = xy[i], xy[j]
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]])
    a = a + (0.30 * bond * t if words[i] else 0)
    b = b - (0.30 * bond * t if words[j] else 0)

    def line(p, q):
        pen.c.path(pen.put([p, q]), color="ink", width=WIDTH, layer=pen.layer)
    if stereo > 0:
        w = 0.085 * bond
        pen.c.path(pen.put([a, b + w * n, b - w * n]), color="ink", width=HAIR, fill="ink", closed=True,
                   layer=pen.layer)
        return
    if stereo < 0:
        for s in np.linspace(0.1, 1.0, 7):
            w = 0.095 * bond * s
            p = a + s * (b - a)
            line(p + w * n, p - w * n)
        return
    if order == 1:
        line(a, b)
        return
    gap = 0.17 * bond
    if order == 3:
        for s in (-1, 0, 1):
            line(a + s * gap * n, b + s * gap * n)
        return
    ring = next((r for r in sorted(d["rings"], key=len) if i in r and j in r), None)
    if ring:
        side = np.sign((xy[ring].mean(axis=0) - (xy[i] + xy[j]) / 2) @ n)
    else:
        others = [np.sign((xy[k] - xy[i]) @ n) for k in near[i] if k != j] + [np.sign((xy[k] - xy[j]) @ n)
                                                                               for k in near[j] if k != i]
        side = np.sign(sum(others)) if len(near[i]) > 1 and len(near[j]) > 1 else 0
        if side == 0 and len(near[i]) > 1 and len(near[j]) > 1:
            side = 1
    if side == 0:
        line(a + gap / 2 * n, b + gap / 2 * n)
        line(a - gap / 2 * n, b - gap / 2 * n)
        return
    line(a, b)
    cut = 0.13 * bond
    line(a + side * gap * n + (0 if words[i] else cut) * t, b + side * gap * n - (0 if words[j] else cut) * t)


def balls(c: Canvas, name: str, at=(0.0, 0.0), angle: float = 0.0, sticks: bool = False, letters: bool = False,
          turn: float = 0.0) -> Part:
    """A molecule in space at true size, with all its hydrogens. Each atom is a ball of its van der Waals radius: this
    is the room that the molecule takes. sticks=True makes the balls smaller and shows the bonds. turn turns the
    molecule about its long axis, in degrees; letters=True writes the element on each atom that is not carbon or
    hydrogen."""
    d = record(name, solid=True)
    pen = Pen(c, at, angle)
    t = math.radians(turn)
    rot = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
    xyz = np.array([a[1:] for a in d["solid"]], float) @ rot.T * 1e-4
    els = [a[0] for a in d["solid"]]
    r = np.array([RADIUS[e] for e in els]) * 1e-4 * (0.27 if sticks else 1.0)
    todo = [(xyz[i, 2], "ball", i, 1) for i in range(len(els))]
    if sticks:
        todo += [((xyz[i, 2] + xyz[j, 2]) / 2 - 1e-7, "stick", (i, j), k) for i, j, k in d["solid bonds"]]
    top, low = xyz[:, 2].max(), xyz[:, 2].min()
    lit = np.array([sh.polar_point(1, 15 * k) for k in range(24)]) * (0.30, 0.20) + (-0.38, 0.42)
    for z, what, i, order in sorted(todo, key=lambda v: v[0]):
        if what == "stick":
            _stick(pen, xyz, r, *i, order)
            continue
        fam, k = ATOM.get(els[i], ("signal", 0.4))
        far = 0.0 if top - low < 1e-6 else 0.12 * (top - z) / (top - low)
        p, face = xyz[i, :2], tint(fam, min(k + far, 1.0))
        rim = None if sticks else _face(i, xyz, r)
        light = p + r[i] * lit @ _back(angle)
        if rim is None:
            c.circle(pen.put(p[None])[0], float(r[i]), fill=face, color="ink", width=1.6 * HAIR, layer=pen.layer)
        elif len(rim) == 0:
            continue
        else:
            light = _cut(light, rim)
            c.path(pen.put(rim), color="ink", width=1.6 * HAIR, fill=face, closed=True, layer=pen.layer)
        if els[i] != "H" and len(light) > 2:            # the light comes from the upper left
            pen.area(light, fam, k=min(k + far + 0.25 * (1 - k), 1.0), edge=None)
        if letters and els[i] not in "CH" and _seen(i, xyz, r, rim):
            c.text(pen.put(p[None])[0], els[i], color="white")
    out = np.vstack([p + s * np.array([sh.polar_point(1, 20 * m) for m in range(18)])
                     for p, s in zip(xyz[:, :2], r, strict=True)])
    return Part(name, pen.put(sh.hull(out)), {}, {"atoms": len(els)})


def _stick(pen: Pen, xyz, r, i: int, j: int, order: int):
    """The bond between two balls, from skin to skin: two or three thin sticks for a double or triple bond."""
    t = (xyz[j] - xyz[i]) / np.linalg.norm(xyz[j] - xyz[i])
    q = np.array([xyz[i] + 0.9 * r[i] * t, xyz[j] - 0.9 * r[j] * t])[:, :2]
    flat = np.linalg.norm(q[1] - q[0])
    if flat < 1e-9:
        return
    n = np.array([-(q[1] - q[0])[1], (q[1] - q[0])[0]]) / flat
    wide = 0.26e-4 if order == 1 else 0.15e-4
    for s in range(order):
        shift = (s - (order - 1) / 2) * 0.23e-4 * n
        a, b = q + shift
        pen.area([a + wide / 2 * n, b + wide / 2 * n, b - wide / 2 * n, a - wide / 2 * n], "ink", k=0.72, spline=False)


RIM = 3                             # degrees between the points of the edge of a ball


def _face(i: int, xyz, r):
    """The edge of the part of ball i that the balls behind it leave free, None for the whole circle, or an empty list
    for a ball inside the others. Two balls meet in a plane, and the points of ball i past this plane are inside the
    other ball. Seen from above, the free part is convex, so one ray from a point inside finds each point of its
    edge."""
    v = xyz - xyz[i]
    d = np.linalg.norm(v, axis=1)
    near = [j for j in range(len(r)) if j != i and d[j] < r[i] + r[j] and v[j, 2] <= 1e-9]
    if not near:
        return None
    v = v[near] / d[near][:, None]
    plane = (d[near] ** 2 + r[i] ** 2 - r[near] ** 2) / (2 * d[near] * r[i])

    def past(q):
        """How far the points q of the disc of radius 1 are past the worst plane."""
        up = np.sqrt(np.clip(1 - (q ** 2).sum(axis=1), 0, None))
        return (q @ v[:, :2].T + up[:, None] * v[:, 2] - plane).max(axis=1)
    g = np.linspace(-0.98, 0.98, 41)
    q = np.stack(np.meshgrid(g, g), axis=-1).reshape(-1, 2)
    q = q[(q ** 2).sum(axis=1) < 0.97]
    mid = q[past(q).argmin()]
    if past(mid[None])[0] > -0.01:
        return []
    a = np.radians(np.arange(0, 360, RIM))
    way = np.stack([np.cos(a), np.sin(a)], axis=1)
    b = way @ mid
    far = -b + np.sqrt(b * b + 1 - mid @ mid)                       # to the edge of the disc
    lo, hi = np.zeros(len(a)), far.copy()
    free = past(mid + way * (far * 0.9999)[:, None]) <= 0
    for _ in range(24):
        t = (lo + hi) / 2
        out = past(mid + way * t[:, None]) > 0
        lo, hi = np.where(out, lo, t), np.where(out, t, hi)
    if free.all():
        return None
    return xyz[i, :2] + r[i] * (mid + way * np.where(free, far, lo)[:, None])


def _cut(q, face):
    """The part of the convex shape q inside the convex shape face."""
    q = list(q)
    for a, b in zip(face, np.roll(face, -1, axis=0), strict=True):
        n = np.array([-(b - a)[1], (b - a)[0]])
        out = []
        for u, w in zip(q, q[1:] + q[:1], strict=True):
            du, dw = (u - a) @ n, (w - a) @ n
            if du >= 0:
                out.append(u)
            if du * dw < 0:
                out.append(u + (w - u) * du / (du - dw))
        q = out
    return np.array(q)


def _back(angle: float) -> np.ndarray:
    """The turn that keeps the light in its place when the molecule is turned on the page."""
    a = math.radians(angle)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


def _seen(i: int, xyz, r, rim) -> bool:
    """True when the middle of ball i has room for a letter."""
    d = np.linalg.norm(xyz[:, :2] - xyz[i, :2], axis=1)
    if rim is not None and len(_cut(xyz[i, :2] + 0.4 * r[i] * np.array([sh.polar_point(1, 45 * k) for k in range(8)]),
                                    rim)) < 8:
        return False
    return not np.any((xyz[:, 2] > xyz[i, 2]) & (d < 0.8 * r))
