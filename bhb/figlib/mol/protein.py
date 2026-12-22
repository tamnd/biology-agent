"""Proteins at true size: as an outline that was traced from the coordinates, and as a ribbon that follows the chain.

protein() draws the outline: the shape of the whole molecule and of its chains, for a picture where the protein does a
job. ribbon() draws the course of the chain: an alpha helix is a band that winds to the right, a strand of a beta sheet
an arrow from the N end to the C end, the rest a thin tube. The coordinates come from the Protein Data Bank through
scripts/trace_protein.py and scripts/trace_fold.py; source(name) has the entry of each one."""

from __future__ import annotations

import json
import math
import os
from functools import cache

import numpy as np

from ..bio import shape as sh
from ..bio.ink import FINE, HAIR, SOFT, Part, Pen, outlines
from ..tikz import Canvas, tint

A = 1e-4                                # 0.1 nm in micrometres
# what a chain is: the family of its colour and its tint
LOOK: dict[str, dict[str, tuple[str, float]]] = {
    "haemoglobin": {"alpha": ("protein", 0.72), "beta": ("protein", 0.50), "haem": ("energy", 0.15)},
    "insulin": {"A chain": ("protein", 0.50), "B chain": ("protein", 0.76)},
    "antibody": {"heavy": ("protein", 0.55), "light": ("protein", 0.80)},
    "rubisco": {"large": ("protein", 0.74), "small": ("protein", 0.48)},
    "nucleosome": {"DNA": ("dna", 0.45), "H3": ("protein", 0.50), "H4": ("protein", 0.62), "H2A": ("protein", 0.74),
                   "H2B": ("protein", 0.84)},
    "tubulin": {"alpha": ("protein", 0.60), "beta": ("protein", 0.80)},
    "actin": {"1": ("protein", 0.62), "2": ("protein", 0.80), "3": ("protein", 0.62), "4": ("protein", 0.80)},
    "myosin": {"heavy": ("protein", 0.72), "light 1": ("protein", 0.50), "light 2": ("protein", 0.86)},
    "transfer RNA": {"transfer RNA": ("rna", 0.62), "anticodon": ("rna", 0.15), "acceptor end": ("rna", 0.35)},
    "collagen": {"A": ("protein", 0.50), "B": ("protein", 0.68), "C": ("protein", 0.86)},
}
HALF = {"H": 1.35, "E": 1.15, "C": 0.32}      # half the width of a ribbon, in 0.1 nm
ARROW = 2.1                                   # and of the head of a strand


@cache
def folds() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "data", "folds.json"), encoding="utf-8") as f:
        return json.load(f)


def names() -> list[str]:
    """The molecules that protein() can draw."""
    return list(outlines())


def source(name: str) -> str:
    d = outlines().get(name) or folds()[name]
    return f"{d['title']}: {d['source']}"


def protein(c: Canvas, name: str, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, k: float = SOFT) -> Part:
    """The outline of a protein (or of another large molecule of names()) at true size. Level 1 is the outline alone,
    level 2 has its chains, level 3 the hollows too. The spots have the names of the chains."""
    if name not in outlines():
        raise ValueError(f"no outline of {name}; there are {', '.join(names())}")
    pen = Pen(c, at, angle)
    look = LOOK.get(name, {})
    if level == 1 and look:
        k = next(iter(look.values()))[1]
    out = pen.molecule(name, (0, 0), 0, k=k, level=level, colours=look, edge=FINE)
    spots = {}
    for p in outlines()[name]["parts"]:
        if p["outlines"]:
            q = max((np.asarray(o, float) for o in p["outlines"]), key=lambda o: abs(sh.area(o)))
            spots.setdefault(p["name"].rstrip(" 0123456789") or p["name"], pen.put(_heart(q)[None] * A)[0])
    return Part(name, pen.put(out), spots)


def _heart(q) -> np.ndarray:
    """A place well inside an outline, even when the outline is bent."""
    q = np.asarray(q, float)
    x, y = (np.linspace(a.min(), a.max(), 26)[1:-1] for a in q.T)
    p = np.stack(np.meshgrid(x, y), axis=-1).reshape(-1, 2)
    p = p[sh.inside(q, p)]
    if not len(p):
        return sh.centroid(q)
    edge = sh.resample(q, n=160, closed=True)
    room = np.linalg.norm(p[:, None] - edge, axis=2).min(axis=1)
    return p[np.argmax(room - 0.05 * np.linalg.norm(p - q.mean(0), axis=1))]


# ------------------------------------------------------------------------------------------------ the ribbon
def alpha_helix(n: int = 18) -> dict:
    """The chain of an ideal alpha helix along x, right-handed: 3.6 residues in one turn, a rise of 0.15 nm for each
    residue, the alpha carbons 0.23 nm from the axis. These are the medians of the long helices of haemoglobin (PDB
    2HHB) and lysozyme (PDB 1LYZ) in data/folds.json."""
    i = np.arange(n)
    t = math.tau * i / 3.6
    ca = np.stack([1.5 * (i - (n - 1) / 2), 2.3 * np.cos(t), 2.3 * np.sin(t)], axis=1)
    return {"title": "an ideal alpha helix", "source": "", "small": [],
            "chains": [{"name": "A", "first": 1, "kind": "H" * n, "ca": ca, "co": np.tile([1.0, 0, 0], (n, 1))}]}


TWIST, TIP = -18.0, 24.0      # degrees: the turn of a strand against the one before it, and how far the sheet leans


def beta_sheet(strands: int = 4, n: int = 8, parallel: bool = False) -> dict:
    """A sheet of strands 0.46 nm apart, 0.34 nm for each residue, with the twist of a real sheet, seen from above and a
    little from the side. The distances are the medians of green fluorescent protein (PDB 1EMA) and of the antibody
    domain (PDB 1IGT) in data/folds.json."""
    chains = []
    tip = np.radians(TIP)
    for s in range(strands):
        x, y = 3.4 * (np.arange(n) - (n - 1) / 2), 4.6 * (s - (strands - 1) / 2)
        a = -math.radians(TWIST) * (s - (strands - 1) / 2)       # each strand is turned against the one before it
        p = np.stack([x * math.cos(a), y + 0 * x, x * math.sin(a)], axis=1)
        d = np.stack([0 * x, 1 + 0 * x, x * math.radians(TWIST) / 4.6], axis=1)
        if s % 2 and not parallel:
            p, d = p[::-1], d[::-1]
        r = np.array([[1, 0, 0], [0, math.cos(tip), -math.sin(tip)], [0, math.sin(tip), math.cos(tip)]])
        chains.append({"name": str(s + 1), "first": 1, "kind": "E" * n, "ca": p @ r.T,
                       "co": d @ r.T / np.linalg.norm(d, axis=1)[:, None]})
    return {"title": "a beta sheet", "source": "", "small": [], "chains": chains}


def ribbon(c: Canvas, name: str | dict, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, ends: bool = False,
           turn: float = 0.0, chains: str = "") -> Part:
    """The course of the chain of a protein of folds(), of alpha_helix() or of beta_sheet(), at true size. turn turns
    the molecule about the upright axis of the page before it is drawn, in degrees. Level 1 has no lines round the
    bands, level 3 draws the small molecules as balls. ends=True marks the N and the C end."""
    d = folds()[name] if isinstance(name, str) else name
    pen = Pen(c, at, angle)
    t = math.radians(turn)
    rot = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
    todo, spots, tips = [], {}, []
    every = [ch for ch in d["chains"] if not chains or ch["name"] in chains]
    depth = np.concatenate([(np.asarray(ch["ca"]) @ rot.T)[:, 2] for ch in every])
    near, far = float(depth.max()), float(depth.min())
    for i, ch in enumerate(every):
        ca, co = np.asarray(ch["ca"], float) @ rot.T, np.asarray(ch["co"], float) @ rot.T
        base = 0.66 if i % 2 else 0.42
        todo += _bands(ca, co, ch["kind"], base)
        tips += [(ca[0], "N"), (ca[-1], "C")]
        for kind, word in (("H", "alpha helix"), ("E", "beta strand")):
            runs = [r for r in _runs(ch["kind"]) if r[2] == kind]
            if runs and word not in spots:
                a, b, _ = max(runs, key=lambda r: (r[1] - r[0]) * 1.5 + ca[(r[0] + r[1]) // 2, 2])
                spots[word] = ca[(a + b) // 2, :2]
    for z, q, side, base in sorted(todo, key=lambda v: v[0]):
        k = base + (0.22 if side < 0 else 0.0) + 0.24 * (near - z) / max(near - far, 12.0)
        k = min(k, 0.92)
        body, edges = q
        with_edge = level > 1
        if side == 0:           # a tube
            if with_edge:
                pen.line(body[:, :2] * A, "protein", width=2 * FINE, k=0.05, real=2.7 * HALF["C"] * A, cap="butt")
            pen.line(_longer(body[:, :2], 0.25) * A, "protein", width=FINE, k=k, real=1.7 * HALF["C"] * A, cap="butt")
            continue
        pen.c.path(pen.put(body[:, :2] * A), color=tint("protein", k), width=HAIR, closed=True, fill=tint("protein", k),
                   layer=pen.layer)
        if with_edge:
            for e in edges:
                pen.line(e[:, :2] * A, "protein", width=FINE, k=0.05)
    for s in sorted(d["small"], key=lambda s: (np.array([v[1:] for v in s["atoms"]], float) @ rot.T)[:, 0].mean()):
        _small(pen, s, rot, level)
        xyz = np.array([v[1:] for v in s["atoms"]], float) @ rot.T
        spots.setdefault({"HEM": "haem", "CRO": "chromophore"}.get(s["name"], s["name"]), xyz.mean(axis=0)[:2])
    all_ca = np.concatenate([np.asarray(ch["ca"]) @ rot.T for ch in every])[:, :2]
    if ends:
        mid = all_ca.mean(axis=0)
        for p, w in tips:
            way = p[:2] - mid
            pen.c.label(pen.put(p[None, :2] * A)[0], w, math=False, halo=True, gap=2.5,
                        pos=float(math.degrees(math.atan2(way[1], way[0])) + angle))
    out = sh.offset(sh.resample(sh.hull(all_ca), n=60, closed=True), 1.5) * A
    return Part(str(d["title"]), pen.put(out), {k: pen.put(np.asarray(v)[None] * A)[0] for k, v in spots.items()},
                {"residues": sum(len(ch["kind"]) for ch in every), "chains": len(every)})


def _longer(p, d: float) -> np.ndarray:
    """A line made longer by d at each end, so that two pieces of a tube run into each other."""
    a, b = p[0] - p[1], p[-1] - p[-2]
    return np.vstack([p[:1] + d * a / max(np.hypot(*a), 1e-9), p[1:-1], p[-1:] + d * b / max(np.hypot(*b), 1e-9)])


def _runs(kind: str) -> list[tuple[int, int, str]]:
    """The pieces of a chain: first residue, last residue, letter. A helix or a strand of fewer than 3 is a tube."""
    out = []
    i = 0
    while i < len(kind):
        j = i
        while j + 1 < len(kind) and kind[j + 1] == kind[i]:
            j += 1
        k = kind[i] if j - i >= 2 else "C"
        if out and out[-1][2] == k == "C":
            out[-1] = (out[-1][0], j, k)
        else:
            out.append((i, j, k))
        i = j + 1
    return out


def _bands(ca, co, kind: str, base: float) -> list:
    """The pieces of the picture of one chain: (depth, (outline, its lines), side, tint). side is +1 for the face of a
    band, -1 for its back, 0 for a tube."""
    n = len(ca)
    guide = co.copy()
    line = ca.copy()
    for a, b, k in _runs(kind):
        if k == "E":                                   # a strand has pleats; its arrow does not
            for _ in range(2):
                line[a + 1:b] = (line[a:b - 1] + 2 * line[a + 1:b] + line[a + 2:b + 1]) / 4
    for i in range(1, n):                              # the oxygens of a strand point to both sides in turn
        if np.dot(guide[i], guide[i - 1]) < 0:
            guide[i] = -guide[i]
    for a, b, k in _runs(kind):
        if k == "E":
            for _ in range(3):
                guide[a + 1:b] = (guide[a:b - 1] + guide[a + 1:b] + guide[a + 2:b + 1]) / 3
    m = 8
    p, g = _smooth(line, m), _smooth(guide, m)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    g -= (g * t).sum(axis=1)[:, None] * t
    g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
    out = []
    for a, b, k in _runs(kind):
        i, j = a * m, b * m
        if k == "C":
            i, j = max(i - m, 0), min(j + m, len(p) - 1)
            for s in range(i, j, m // 2):
                q = p[s:min(s + m // 2 + 1, j + 1)]
                if len(q) > 1:
                    out.append((q[:, 2].mean(), (q, []), 0, base))
            continue
        w = np.full(j - i + 1, HALF[k])
        if k == "E":
            head = min(int(1.6 * m), j - i)
            w[-head - 1:] = np.linspace(ARROW, 0.05, head + 1)
        else:
            w[:m // 2 + 1] = np.linspace(HALF["C"], HALF["H"], m // 2 + 1)
            w[-m // 2 - 1:] = np.linspace(HALF["H"], HALF["C"], m // 2 + 1)
        left, right = p[i:j + 1] + w[:, None] * g[i:j + 1], p[i:j + 1] - w[:, None] * g[i:j + 1]
        face = np.sign(np.cross(t[i:j + 1], g[i:j + 1])[:, 2])
        face[face == 0] = 1
        cut = [0, *(np.nonzero(face[1:] != face[:-1])[0] + 1).tolist(), len(face) - 1]
        for u, v in zip(cut[:-1], cut[1:], strict=True):
            if v <= u:
                continue
            step = v - u if k == "H" else 2 * m
            for s in range(u, v, step):
                e = min(s + step, v)
                le, ri = left[s:e + 1], right[s:e + 1]
                lines = [le, ri]
                if k == "E" and s <= len(w) - head - 1 <= e:          # the shoulders of the head
                    h = len(w) - head - 1
                    c0 = p[i + h]
                    lines += [np.array([c0 + HALF["E"] * g[i + h], left[h]]),
                              np.array([c0 - HALF["E"] * g[i + h], right[h]])]
                if s == 0:
                    lines.append(np.array([left[0], right[0]]))
                # the outer face of a helix looks away from its axis; it gets the full tint
                out.append((p[i + s:i + e + 1, 2].mean(), (np.vstack([le, ri[::-1]]), lines), int(face[(s + e) // 2]),
                            base))
    return out


def _smooth(p, m: int) -> np.ndarray:
    """A curve through the points, with m steps from one to the next (Catmull and Rom)."""
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, m, endpoint=False)[:, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)
           for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:], strict=True)]
    return np.vstack([*out, p[-1:]])


def _small(pen: Pen, s: dict, rot, level: int):
    """A small molecule in a protein: its bonds as sticks, or its atoms as balls at level 3."""
    fam = {"HEM": "energy", "CRO": "plastid"}.get(s["name"], "signal")
    xyz = np.array([v[1:] for v in s["atoms"]], float) @ rot.T
    if level > 2:
        for i in np.argsort(xyz[:, 2]):
            pen.c.circle(pen.put(xyz[i:i + 1, :2] * A)[0], 1.5 * A, fill=tint(fam, 0.35), color=tint(fam, 0),
                         width=HAIR, layer=pen.layer)
        return
    gap = np.linalg.norm(xyz[:, None] - xyz, axis=2)
    metal = np.array([v[0] == "Fe" for v in s["atoms"]])
    reach = np.where(metal[:, None] | metal, 2.3, 1.75)
    bonds = [xyz[[i, j], :2] * A for i, j in zip(*np.nonzero(np.triu(gap < reach, 1)), strict=True)]
    pen.lines(bonds, fam, width=2 * FINE, real=0.75 * A, spline=False)
    for i in np.nonzero(metal)[0]:
        pen.c.circle(pen.put(xyz[i:i + 1, :2] * A)[0], 1.0 * A, fill=tint(fam, 0.3), color=tint(fam, 0), width=FINE,
                     layer=pen.layer)
