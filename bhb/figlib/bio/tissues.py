"""Tissues and their cells at true size: the lining of the gut, a nerve cell and a synapse, muscle, blood vessels and
blood cells.

A thing that no page can show at its true size next to the rest is drawn larger or shorter, and the text of its function
says so: an axon is cut, with two strokes at each cut, and the cells in the wall of an artery are larger than they are.
A figure with such a part takes the note not_to_scale() when a reader could measure it.
"""

from __future__ import annotations

import math

import numpy as np

from ..tikz import Canvas
from . import shape as sh
from .ink import BOLD, FAINT, FINE, HAIR, LINE, MID, PALE, SOFT, SOLID, Part, Pen
from .organelles import mitochondrion, nucleus, part
from .shape import NM
from .sizes import size


def _oval(a: float, b: float, at=(0.0, 0.0), angle: float = 0.0, rough: float = 0.0, rs=None, n: int = 24):
    """An ellipse with the half axes a and b at a place."""
    return sh.place(sh.blob(a, b, rough, rs, n=n), at, angle)


# ------------------------------------------------------------------------------------------------ the epithelium
def epithelium(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, cells: int = 0
) -> Part:
    """The lining of the small intestine, cut across: one layer of tall cells with a brush border of microvilli, joined
    at their sides, and among them a goblet cell that gives mucus. They stand on a basement membrane, with loose tissue
    under it. `at` is the middle of the basement membrane. The microvilli have their true length, but only a part of
    them is drawn, and the basement membrane is thicker than it is."""
    pen = Pen(c, at, angle)
    rs = sh.rng("epithelium", seed)
    h, w, brush = size("enterocyte height"), size("enterocyte width"), size("brush border")
    n = cells or (6 if level == 2 else 5)
    cup = n // 2 if level > 1 else -1      # the goblet cell
    t = np.linspace(0, 1, 25)

    def swell(m, wide):
        return np.exp(-(((t - m) / wide) ** 2))
    sides = []
    for j in range(n + 1):
        x = (j - n / 2) * w + rs.uniform(-0.25, 0.25) + rs.uniform(0.15, 0.4) * np.sin(
            2 * math.pi * t * rs.uniform(0.7, 1.2) + rs.uniform(0, 6))
        if j in (cup, cup + 1) and cup >= 0:      # wide at the top, narrow at the foot
            s = 1 if j == cup else -1
            x = x + s * (2.0 * swell(0.16, 0.24) - 1.3 * swell(0.74, 0.2))
        sides.append(np.stack([x, t * h], axis=1))
    spots: dict = {}
    deep = {1: 1.6, 2: 8.0, 3: 10.5}[level]
    x0, x1 = -n / 2 * w - 0.4, n / 2 * w + 0.4
    # the loose tissue under the lining
    under = np.array([(x0, -deep), (x1, -deep), (x1, 0), (x0, 0)])
    if level > 1:
        pen.area(under, "membrane", k=FAINT, edge=None, spline=False)
        cut = pen.within(under)
        fibres = []
        for _ in range(16 if level == 2 else 30):
            p = np.array([rs.uniform(x0, x1), rs.uniform(-deep, -1.2)])
            u = np.linspace(-1, 1, 7)
            y = p[1] + 0.35 * np.sin(u * rs.uniform(3, 6) + rs.uniform(0, 6)) + u * rs.uniform(-1, 1)
            fibres.append(np.stack([p[0] + u * rs.uniform(3, 7), y], axis=1))
        cut.lines(fibres, "membrane", width=FINE, k=MID)
        at_cell = np.array([-0.27 * n * w, -0.52 * deep])
        body = sh.tube([at_cell + v for v in np.array([(-7, -0.5), (-3.5, 0.1), (0, 0), (3.5, 0.5), (7, -0.2)])],
                       [0.3, 1.0, 2.7, 1.2, 0.3], n=40)
        cut.area(body, "water", k=SOFT, edge=FINE)
        cut.area(_oval(2.1, 0.75, at_cell), "dna", k=MID, edge=FINE)
        spots["fibroblast"] = at_cell + (4.0, 0.45)
        spots["collagen fibre"] = fibres[int(np.argmin([np.hypot(*(q[3] - (0.12 * n * w, -0.75 * deep)))
                                                        for q in fibres]))][3]
        if level > 2:
            r = size("capillary lumen") / 2
            cap = np.array([0.27 * n * w, -1.0 - r - 0.8])
            _capillary(pen, cap, 30, 1, rs)
            spots["capillary"] = cap + sh.polar_point(r, 200)
    foot = np.array([(x0, -0.35), (0, -0.3), (x1, -0.35)])
    pen.line(foot, "protein", width=BOLD, k=0.4, real=0.5, cap="butt")
    spots["basement membrane"] = np.array([x1 - 1.0, -0.33])
    # the cells
    lids = []
    for j in range(n):
        a, b = sides[j], sides[j + 1]
        u = np.linspace(0, 1, 9)[1:-1, None]
        dome = 0.35 if j != cup else 0.0
        lid = b[-1] + (a[-1] - b[-1]) * u + np.stack([0 * u[:, 0], dome * np.sin(math.pi * u[:, 0])], axis=1)
        sole = a[0] + (b[0] - a[0]) * u
        q = np.vstack([b, lid, a[::-1], sole])
        if j != cup:
            top = np.vstack([b[-1:], lid, a[-1:]])
            lids.append(top)
            _brush(pen, sh.resample(top, n=60), brush, level, rs)
        pen.area(q, "membrane", k=0.9 if level > 1 else PALE, edge=LINE, rim=0.35, rim_k=0.8, spline=False)
        mid = (a + b) / 2
        if j == cup:
            _goblet(pen, a, b, t, level, rs, spots)
        else:
            nl = size("enterocyte nucleus length")
            p = np.array([np.interp(0.27 + rs.uniform(-0.035, 0.035), t, mid[:, 0]),
                          h * (0.27 + rs.uniform(-0.03, 0.03))])
            core = _oval(2.15, nl / 2, p, rs.uniform(-3, 3), 0.03, rs, n=36)
            _nucleus(pen, core, level, p + (0.4, 1.2), 0.85)
            if j == 0:
                spots["nucleus"] = p - (0.6, 1.8)
            if level > 1:
                room = sh.Room(sh.offset(q, -0.45), 0.08)
                room.take(core, 0.35)
                got = _small_mitochondria(pen, room, rs, 5 if level == 2 else 13, level, vertical=True)
                if j == n - 1 and len(got):
                    spots["mitochondrion"] = got[int(np.argmax(got[:, 1]))]
                if level > 2:
                    for p2 in room.scatter(rs, 9, 1.2, margin=0.3):
                        pen.area(_oval(0.2, 0.2, p2, n=10), "signal", k=MID, edge=HAIR)
    # the joints between the cells
    ties, belts, buttons = [], [], []
    for j in range(1, n):
        q = sides[j]

        def on(y, q=q):
            return np.array([np.interp(y, q[:, 1], q[:, 0]), y])
        ties.append(np.array([on(h - 0.1), on(h - 0.55), on(h - 1.0)]))
        belts.append(np.array([on(h - 1.45), on(h - 1.7), on(h - 1.95)]))
        for y in ((0.86, 0.62, 0.42) if level > 2 else (0.84, 0.5)):
            buttons.append(np.array([on(y * h + 0.3), on(y * h), on(y * h - 0.3)]))
    if level > 1:
        pen.lines(ties, "protein", width=1.5, k=SOLID, real=0.28)
        pen.lines(buttons, "rna", width=1.7, k=0.1, real=0.5)
        pen.lines(buttons, "membrane", width=0.4, k=0.5, real=0.08)
        spots["tight junction"] = ties[-1][1]
        spots["desmosome"] = buttons[-1 if level == 2 else -2][1]
        if level > 2:
            pen.lines(belts, "rna", width=1.5, k=0.45, real=0.35)
            spots["belt of actin"] = belts[0][1]
    spots["microvillus"] = lids[0][5] + (0, 0.7 * brush)
    spots["cell membrane"] = sides[-1][9]
    out = np.vstack([under[:2], [(x1, h), (x1, h + brush)], [(x0, h + brush), (x0, h)]])
    return part(pen, "epithelium", out, spots, {"cells": n, "goblet cells": int(cup >= 0)},
                ("tight junction", "desmosome",
                                                                                            "belt of actin"))


def _brush(pen: Pen, top, brush: float, level: int, rs):
    """The microvilli on the top of a cell."""
    out = sh.normals(top)      # the lid goes from right to left, so its normals point up
    if out[:, 1].mean() < 0:
        out = -out
    if level == 1:
        pen.area(np.vstack([top, (top + out * brush)[::-1]])[::-1], "membrane", k=MID, edge=LINE, spline=False)
        return
    m = 17 if level == 2 else 30
    at = np.linspace(1, len(top) - 2, m).round().astype(int)
    rods = [np.stack([top[i] - out[i] * 0.05, top[i] + out[i] * brush * rs.uniform(0.92, 1.0)]) for i in at]
    pen.lines(rods, "membrane", width=0.5, k=0.05, real=0.2 if level == 2 else 0.12, spline=False)


def _nucleus(pen: Pen, core, level: int, eye=None, r: float = 0.0):
    """A nucleus in a tissue: chromatin and a nucleolus, without the pores that are too small here."""
    c = pen.c
    if level > 2 and eye is not None:
        with pen.thin(0.7):
            nucleus(c, pen.at, pen.angle, level=1, outline=core, core=eye, wide=max(sh.spans(core)[1], 6 * r))
        return
    pen.area(core, "dna", k=SOFT if level > 1 else MID, edge=LINE, rim=0.09 * sh.spans(core)[1])
    if level > 1 and eye is not None:
        pen.area(_oval(r, 0.9 * r, eye), "rna", k=MID, edge=FINE)


def _small_mitochondria(pen: Pen, room: sh.Room, rs, n: int, level: int, vertical: bool = False, long: float = 1.9,
                        wide: float = 0.0) -> np.ndarray:
    """Mitochondria as seen in a whole tissue: a rod with a few cristae."""
    wide = wide or size("mitochondrion width")
    got = []
    for _ in range(n):
        a = (90 if vertical else 0) + rs.normal() * 14
        a, k = a, long * rs.uniform(0.7, 1.25)
        q = room.fit(lambda p, a=a, k=k: sh.place(sh.capsule(k, wide, n=24), p, a), rs, 60, 0.12 * wide)
        if q is None:
            continue
        p = sh.centroid(q)
        got.append(p)
        pen.area(q, "energy", k=SOFT, edge=FINE)
        if level > 2:
            x = np.arange(-0.32 * k, 0.33 * k, 0.24 * k)
            pen.lines([sh.place([(v, (-1) ** i * 0.42 * wide), (v, -(-1) ** i * 0.15 * wide)], p, a)
                       for i, v in enumerate(x)], "energy", width=HAIR, k=0.1, spline=False)
    return np.array(got).reshape(-1, 2)


def _goblet(pen: Pen, a, b, t, level: int, rs, spots: dict):
    """The inside of a goblet cell between its two sides: the drops of mucus, the nucleus at the foot, and the mucus
    that comes out."""
    h = a[-1, 1]
    y = np.linspace(0.47, 1.0, 14)
    left = np.stack([np.interp(y, t, a[:, 0]) + 0.55, y * h], axis=1)
    right = np.stack([np.interp(y, t, b[:, 0]) - 0.55, y * h], axis=1)
    low = np.array([((left[0, 0] + right[0, 0]) / 2, 0.45 * h - 0.9)])
    cup = np.vstack([low, right, left[::-1]])
    cup = sh.resample(cup, n=60, closed=True)
    pen.area(sh.soften(cup, 2), "signal", k=PALE, edge=FINE)
    r = 0.95 if level == 2 else 0.72
    room = sh.Room(cup, 0.08)
    drops = room.scatter(rs, 60 if level == 2 else 110, 2.02 * r, margin=r)
    pen.many([_oval(r * rs.uniform(0.85, 1.02), r * rs.uniform(0.85, 1.0), p, 0, 0.05, rs, n=12) for p in drops],
             "signal", k=0.58, edge=FINE)
    x0, x1 = left[-1, 0], right[-1, 0]
    m = (x0 + x1) / 2
    cloud = np.array([(x0 + 0.5, h - 0.4), (x0 - 0.3, h + 1.5), (m - 1.4, h + 2.9), (m + 1.0, h + 3.4),
                      (x1 + 0.5, h + 1.9),
                      (x1 - 0.5, h - 0.4)])[::-1]
    pen.area(sh.spline(cloud, 6, closed=True), "signal", k=0.8, edge=FINE, edge_k=0.3)
    p = np.array([(np.interp(0.2, t, a[:, 0]) + np.interp(0.2, t, b[:, 0])) / 2, 0.19 * h])
    core = _oval(1.05, 2.9, p, 0, 0.05, rs)
    _nucleus(pen, core, min(level, 2))
    spots["goblet cell"] = np.array([m, 0.40 * h])
    spots["mucus"] = np.array([m + 0.6, h + 2.2])


# ------------------------------------------------------------------------------------------------ the nerve cell
def _dendrites(rs, level: int) -> tuple[list, list]:
    """The branches of the dendrites as tubes, and the ends of the branches."""
    tubes, ends, full = [], [], []

    def way(p, a, long):
        """A bent way that starts at p in the direction a, and the direction at its end."""
        u = np.linspace(0, 1, 9)
        turn = rs.uniform(-24, 24)
        d = np.radians(a + turn * u + 9 * np.sin(5 * u + rs.uniform(0, 6)))
        q = np.cumsum(np.vstack([[(0, 0)], np.stack([np.cos(d), np.sin(d)], axis=1)[1:] * long / 8]), axis=0)
        return p + q, a + turn

    def grow(p, a, wide, deep, spread=0.0):
        long = {3: 46, 2: 46, 1: 38, 0: 30}[deep]
        best = None
        for _ in range(14):      # of some ways, the one that stays farthest from the branches that are there
            q, end = way(p, a + spread * rs.uniform(0.75, 1.3), long * rs.uniform(0.8, 1.2))
            room = min((float(np.hypot(*(q[5:, None] - f[None]).transpose(2, 0, 1)).min()) for f in full), default=99.0)
            if best is None or min(room, 16) > best[0]:
                best = (min(room, 16), q, end)
        _, q, end = best
        thin = max(0.55 * wide, 1.2)
        tubes.append(sh.tube(sh.spline(q, 3), np.linspace(wide, thin, 3 * 8 + 1)))
        full.append(q[1:])
        if deep == 0:
            ends.append((q[-1], end))
            return
        w = rs.uniform(20, 28)
        away = math.degrees(math.atan2(q[-1][1], q[-1][0]))      # branches turn away from the cell body
        end += 0.65 * ((away - end + 180) % 360 - 180)
        for s in (-1, 1):
            grow(q[-1], end, 0.85 * thin, deep - 1, s * w)
    deep = 1 if level == 1 else 2
    for a, wide in ((58, 9.0), (108, 11), (160, 12), (212, 10.5), (264, 9.5), (311, 7.0)):
        a += rs.uniform(-4, 4)
        grow(np.array(sh.polar_point(21, a)), a, wide, deep if a < 300 else 1)
    return tubes, ends


def neuron(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, sheaths: int = 3) -> Part:
    """A motor neuron: the cell body with its branched dendrites, and the axon with its sheath of myelin, the nodes
    between the pieces of the sheath, and its ends. `at` is the middle of the cell body. The cell body, the axon and the
    sheath have their true width. The length is not true: a piece of the sheath is about 1 mm long, so each piece is cut
    (the two strokes), the nodes are longer than their 1 um, and the ends of the axon and the dendrites are near."""
    pen = Pen(c, at, angle)
    rs = sh.rng("neuron", seed)
    wide, ax = size("neuron body width"), size("axon width")
    fibre = ax / size("axon to fibre ratio")
    long, node, first = 58.0, 5.0, 34.0
    r = wide / 2
    start = r + first
    end = start + sheaths * (long + node) - node
    x = np.linspace(0, end + 14, 60)
    line = np.stack([x, 5.0 * np.sin(x / 62 + 3.3) * np.clip((x - r) / 40, 0, 1)], axis=1)
    s0 = sh.steps(line)

    def along(a, b, n=14):
        return np.stack([np.interp(np.linspace(a, b, n), s0, line[:, k]) for k in (0, 1)], axis=1)
    soma = sh.blob(r, 0.44 * wide, 0.06, rs, n=40)
    hill = np.array([(0.55 * r, 0.30 * wide), (r + 2, ax * 0.85), (r + 13, ax / 2 + 0.3), (r + 13, -ax / 2 - 0.3),
                     (r + 2, -ax * 0.85), (0.55 * r, -0.30 * wide)])[::-1]
    branches, tips = _dendrites(rs, level)
    tail = along(r, end + 10, 50)
    twigs, knobs = [], []
    root = tail[-1]
    m = 4 if level > 1 else 3
    for i in range(m):
        a = (i - (m - 1) / 2) * (26 if m == 4 else 34)
        q = root + np.array([(0, 0), sh.polar_point(11, 0.6 * a), sh.polar_point(27, a), sh.polar_point(44, 1.05 * a)])
        q = sh.spline(q, 6)
        twigs.append(sh.tube(q, np.linspace(3.6, 2.2, len(q))))
        knobs.append((_oval(4.2, 3.4, q[-1] + sh.polar_point(3, a), a, n=20), q[-1] + sh.polar_point(3, a)))
    body = sh.union([soma, hill, *branches, sh.tube(tail, ax), *twigs, *(k for k, _ in knobs)], 0.8, 1.3, step=1.6)
    pen.area(body, "water", k=MID if level == 1 else 0.8, edge=LINE, rim=0 if level == 1 else 0.9, rim_k=0.66)
    spots: dict = {}
    cut = pen.within(body)
    if level > 2:
        threads = []
        for y in (-0.28, 0.0, 0.28):
            threads.append(sh.offset(along(r - 8, end + 6, 50), y * ax, closed=False))
        cut.lines(threads, "protein", width=HAIR, k=0.35)
    if level > 1:      # the rough ER of a nerve cell lies in patches
        room = sh.Room(sh.offset(soma, -2.0), 0.5)
        core0 = _oval(9.6, 9.2, (-2, 0.5))
        room.take(core0, 1.5)
        spots_er = []
        for _ in range(18 if level == 2 else 26):
            a, b = rs.uniform(2.0, 3.4), rs.uniform(1.0, 1.6)
            t = rs.uniform(0, 180)
            q = room.fit(lambda p, a=a, b=b, t=t: sh.place(sh.blob(a, b, 0.0), p, t), rs, 40, 0.7)
            if q is not None:
                p = sh.centroid(q)
                spots_er.append(p)
                pen.area(sh.place(sh.blob(a, b, 0.2, rs, n=16), p, t), "rna", k=0.62, edge=None)
        spots["rough ER"] = max(spots_er, key=lambda p: p @ np.array([-0.4, -1.0]))
        if level > 2:
            _small_mitochondria(pen, room, rs, 26, 2, long=2.6, wide=0.8)
    core = _oval(9.6, 9.2, (-2, 0.5), 0, 0.03, rs, n=36)
    _nucleus(pen, core, max(level, 1), np.array([-0.5, 1.5]), 3.0)
    if level == 1:
        pen.area(_oval(2.8, 2.8, (-1.5, 1)), "rna", k=MID, edge=FINE)
    # the sheath: the axon stays visible in the middle of each piece
    mid_piece = None
    for i in range(sheaths):
        a = start + i * (long + node)
        halves = ((a, a + 0.5 * long - 1.7), (a + 0.5 * long + 1.7, a + long))
        for k, (u, v) in enumerate(halves):
            q = along(u, v)
            w = np.full(14, fibre)
            fade = (0, 1, 2) if k == 0 else (13, 12, 11)
            w[list(fade)] = fibre * np.array([0.72, 0.93, 0.99])
            shell = np.vstack([q + sh.normals(q) * w[:, None] / 2, (q - sh.normals(q) * w[:, None] / 2)[::-1]])
            pen.area(shell, "membrane", k=0.35 if level > 1 else 0.3, edge=LINE, spline=False)
            if level > 1:
                pen.line(q, "water", width=1, k=0.8, real=ax, cap="butt")
                for s in (-1, 1):
                    e = sh.offset(q, s * ax / 2, closed=False)
                    pen.line(e, "membrane", width=FINE, k=0.0, cap="butt")
                    if level > 2:
                        lay = (fibre - ax) / 2
                        for f in (0.33, 0.66):
                            pen.line(sh.offset(q, s * (ax / 2 + f * lay), closed=False), "membrane", width=HAIR, k=0.75,
                                     cap="butt")
        for d in (-1.7, 1.7):      # the two strokes of a cut
            p = along(a + 0.5 * long + d - 0.5, a + 0.5 * long + d + 0.5, 3)
            nr = sh.normals(p)[1]
            tg = np.array([-nr[1], nr[0]])
            pen.line(np.stack([p[1] + nr * 0.72 * fibre - tg * 1.6, p[1] - nr * 0.72 * fibre + tg * 1.6]), "ink",
                     width=LINE)
        if level > 1:      # the nucleus of the cell that makes the sheath
            p = along(a + 0.24 * long - 0.5, a + 0.24 * long + 0.5, 3)
            nr = -sh.normals(p)[1] * (1 if i % 2 == 0 else -1)
            t = math.degrees(math.atan2(-nr[0], nr[1]))
            hump = sh.place(np.array([(-9, 0.0), (-5, 1.7), (0, 2.6), (5, 1.7), (9, 0.0), (0, -0.8)])[::-1],
                            p[1] + nr * fibre / 2, t)
            pen.area(sh.spline(hump, 5, closed=True), "membrane", k=0.75, edge=FINE)
            pen.area(_oval(3.7, 1.1, p[1] + nr * (fibre / 2 + 0.9), t), "dna", k=MID, edge=FINE)
            if i == sheaths - 1:
                spots["Schwann cell"] = p[1] + nr * (fibre / 2 + 0.9)
        if i == min(1, sheaths - 1):
            mid_piece = along(a + 0.76 * long - 0.5, a + 0.76 * long + 0.5, 3)
    if level > 2:      # ends of other nerve cells on the dendrites and on the cell body
        ring = sh.resample(body, step=1.0, closed=True)
        nr = sh.normals(ring, closed=True)
        pick = [i for i in range(len(ring)) if ring[i, 0] < 0.8 * r and i % 9 == 0 and rs.uniform() < 0.5]
        buttons = [_oval(1.9, 1.4, ring[i] + nr[i] * 1.5, math.degrees(math.atan2(-nr[i, 0], nr[i, 1])), n=12)
                   for i in pick]
        pen.many(buttons, "signal", k=MID, edge=FINE)
        spots["synapse"] = sh.centroid(min(buttons, key=lambda q: np.hypot(*(sh.centroid(q) - (-60, 70)))))
    cone = along(r + 5, r + 6, 2)[0]
    spots |= {
        "dendrite": _middle_of(branches, (-70, 40)),
        "cell body": np.array([-6, -0.27 * wide]) if level == 1 else np.array([16.5, 9.0]),
        "nucleus": np.array([-6.5, -2.5]),
        "axon hillock": cone,
        "axon": along(start - 9, start - 8, 2)[0],
        "myelin sheath": mid_piece[1] + sh.normals(mid_piece)[1] * 0.41 * fibre,
        "node of Ranvier": along(start + long + node / 2, start + long + node / 2 + 1, 2)[0],
        "axon terminal": knobs[-1][1],
    }
    if level > 1:
        spots["nucleolus"] = np.array([-0.5, 1.5])
    if level == 1:
        spots.pop("axon hillock")
    return part(pen, "neuron", body, spots, {"sheaths": sheaths, "axon ends": m, "tips of dendrites": len(tips)})


def _middle_of(shapes, near) -> np.ndarray:
    """The middle of the shape that is nearest to a place."""
    mids = [sh.centroid(q) for q in shapes]
    return min(mids, key=lambda p: float(np.hypot(*(p - np.asarray(near, float)))))


# ------------------------------------------------------------------------------------------------ the synapse
def synapse(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0) -> Part:
    """The end of an axon (left) on a spine of a dendrite (right), cut through the middle, with the cleft of 25 nm
    between them; `at` is the middle of the cleft. The vesicles, the cleft, the spine and the dense layer behind its
    membrane have their true sizes. angle=-90 puts the axon at the top."""
    pen = Pen(c, at, angle)
    rs = sh.rng("synapse", seed)
    gap, d = size("synaptic cleft"), size("axon terminal width")
    head, neck, reach = size("spine head width"), size("spine neck width"), size("spine neck length")
    shaft = size("dendrite width")
    grain = 0.012
    a, b = d / 2, 0.44 * d
    q = _oval(a, b, (-gap / 2 - a + 0.05, 0), 0, 0.03, rs, n=160)
    q[:, 0] = np.minimum(q[:, 0], -gap / 2)
    axon = sh.tube(sh.spline([(-2.3, 0.52), (-1.8, 0.40), (-1.25, 0.16), (-0.9, 0.05)], 8), 0.24)
    end = sh.union([q, axon], grain, 1.6, step=0.03)
    p = _oval(head / 2, head / 2, (gap / 2 + head / 2 - 0.045, 0), n=160)
    p[:, 0] = np.maximum(p[:, 0], gap / 2)
    x1 = gap / 2 + head - 0.045 + reach
    stem = sh.tube(sh.spline([(gap / 2 + 0.75 * head, 0), (0.95, 0.03), (1.4, -0.03), (x1 + 0.1, 0.02)], 8), neck)
    tall = 0.86
    trunk = sh.tube([(x1 + shaft / 2 - 0.02, -tall - 0.3), (x1 + shaft / 2 + 0.02, 0), (x1 + shaft / 2, tall + 0.3)],
                    shaft)
    spine = sh.union([p, stem, trunk], grain, 1.6, step=0.03)
    frame = np.array([(-1.95, -tall), (x1 + shaft + 0.1, -tall), (x1 + shaft + 0.1, tall), (-1.95, tall)])
    cut = pen.within(frame)
    edge = LINE if level < 3 else FINE
    wall = size("cell membrane")
    for shape, fam in ((spine, "plastid"), (end, "water")):
        cut.area(shape, fam, k=0.8 if level > 1 else SOFT, edge=edge, real=wall, rim=0.02 if level > 1 else 0,
                 rim_k=0.7)
    spots: dict = {}
    dense = size("postsynaptic density thickness")
    half = size("postsynaptic density length") / 2
    y = np.linspace(-half, half, 9)
    psd = np.vstack([np.stack([np.full(9, gap / 2 + 0.004), y], axis=1),
                     np.stack([gap / 2 + dense * (1 + 0.12 * np.sin(y * 60)), y], axis=1)[::-1]])[::-1]
    pen.area(psd, "protein", k=0.25, edge=None, spline=False)
    room = sh.Room(sh.offset(end, -0.02), 0.01)
    v = size("synaptic vesicle width")
    if level > 1:
        mito = np.array([-0.83, -0.16])
        with pen.thin(0.8):
            m = mitochondrion(c, pen.put([mito])[0], angle + 18, level=level - 1, long=0.62, wide=0.27, seed=seed)
        room.take(sh.place(m.outline - pen.at, angle=-angle), 0.02)
        spots["mitochondrion"] = mito
        tubes = [sh.offset(sh.spline([(-2.3, 0.52), (-1.8, 0.40), (-1.25, 0.18), (-1.02, 0.2)], 8), s, closed=False)
                 for s in (-0.05, 0.02)]
        tubes += [np.array([(x1 + shaft * f, -tall - 0.1), (x1 + shaft * (f + 0.03), 0), (x1 + shaft * f, tall + 0.1)])
                  for f in ((0.3, 0.45) if level == 2 else (0.22, 0.32, 0.45))]
        cut.lines(tubes, "protein", width=FINE, k=0.35, real=size("microtubule width"))
        spots["microtubule"] = np.array([x1 + shaft * 0.47, -0.45])
        with pen.thin(0.8):
            mitochondrion(c, pen.put([(x1 + 0.7 * shaft, 0.22)])[0], angle + 86, level=level - 1, long=0.95, wide=0.27,
                          seed=seed + 1)
    # the vesicles: a crowd near the cleft, and a row that touches the membrane
    docked = [np.array([-gap / 2 - v / 2 - 0.006, y]) for y in
              (np.linspace(-0.13, 0.13, 5 if level > 1 else 3) + rs.uniform(-0.008, 0.008, 5 if level > 1 else 3))]
    for p in docked:
        room.take(_oval(v / 2, v / 2, p, n=12), 0.012)
    size_v = v if level > 1 else 1.8 * v
    found = []
    for p in room.spots(rs, 5200 if level > 1 else 900, near=(-0.16, 0), reach=0.30 if level > 1 else 0.26):
        o = _oval(size_v / 2, size_v / 2, p, n=10)
        if len(found) < {1: 9, 2: 90, 3: 150}[level] and room.is_free(o) and p[0] < -0.05:
            room.take(o, 0.005 if level > 1 else 0.03)
            found.append(p)
    pts = np.array([*(docked if level > 1 else []), *found])
    pen.many([_oval(size_v / 2, size_v / 2, p, n=10) for p in pts], "signal", k=0.5, edge=HAIR if level > 1 else FINE)
    # the receptors in the membrane of the spine and the transmitter in the cleft
    n = {1: 5, 2: 9, 3: 13}[level]
    ys = np.linspace(-half * 0.9, half * 0.9, n)
    pen.lines([[(gap / 2 - 0.008, u), (gap / 2 + 0.008, u)] for u in ys], "energy", width=0.8, k=SOLID,
              real=0.011 if level > 1 else 0.02, spline=False)
    if level > 1:
        drops = np.stack([rs.uniform(-gap / 2 + 0.004, gap / 2 - 0.009, 40), rs.uniform(-half, half, 40)], axis=1)
        pen.dots(drops, 0.7 * NM, "signal", k=0.0, least=0.42)
        spots["transmitter"] = drops[int(np.argmin(np.abs(drops[:, 1] + 0.1)))]
    if level > 2:      # actin in the spine, and a piece of the smooth ER
        for i in range(9):
            u = rs.uniform(-0.17, 0.17)
            cut.line(sh.spline([(gap / 2 + dense + 0.03, u), (0.26, 0.7 * u + rs.uniform(-0.05, 0.05)),
                                (0.48, 0.25 * u), (0.8, 0.2 * u + 0.02)], 6), "rna", width=HAIR, k=0.25,
                     real=size("actin filament width"))
            if i == 0:
                spots["actin filament"] = np.array([0.5, 0.25 * u])
        pen.tubes([sh.spline([(0.62, 0.0), (0.95, 0.045), (1.4, 0.0), (x1 + 0.12, 0.03), (x1 + 0.16, 0.5)], 8)], 0.045,
                  0.007, "membrane", k=0.75)
        spots["smooth ER"] = np.array([1.18, 0.028])
    spots |= {
        "axon terminal": np.array([-0.72, 0.36]),
        "synaptic vesicle": max(found, key=lambda p: p @ np.array([-0.3, 1.0]) - 2 * max(0, p[1] - 0.3)),
        "synaptic cleft": np.array([0, 0.2]),
        "dendritic spine": np.array([0.40, 0.14]),
        "dendrite": np.array([x1 + 0.12 * shaft, 0.6]),
        "receptor": np.array([gap / 2, ys[1]]),
    }
    if level > 1:
        spots |= {"postsynaptic density": np.array([gap / 2 + dense * 0.8, -half * 0.45]),
                  "axon": np.array([-1.7, 0.36])}
    return part(pen, "synapse", frame, spots, {"vesicles": len(pts), "receptors": n}, ("receptor", "transmitter"))


def synaptic_cleft(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0,
                   long: float = 0.36) -> Part:
    """The place where a synapse works, with the axon at the top: vesicles full of transmitter, one of them open to the
    cleft, the calcium channels that start it, the receptors on the other side and the dense layer of protein that holds
    them. `at` is the middle of the cleft. The molecules of the transmitter are dots that are larger than they are."""
    pen = Pen(c, at, angle)
    rs = sh.rng("synaptic cleft", seed)
    gap, wall, v = size("synaptic cleft"), size("cell membrane"), size("synaptic vesicle width")
    dense = size("postsynaptic density thickness")
    w, up, down = long / 2, 0.135, 0.085
    y0 = gap / 2
    frame = np.array([(-w, -down), (w, -down), (w, up), (-w, up)])
    cut = pen.within(frame)
    x_open = 0.02 * long
    r, neck = v / 2, 0.011
    # the upper membrane goes round the vesicle that is open: down from the left, round the pocket, and on to the right
    lift = y0 + wall / 2
    a = np.radians(np.linspace(-90 - 24, -90 - 336, 30))
    pocket = np.stack([x_open + r * np.cos(a), lift + r * 1.05 + r * np.sin(a)], axis=1)
    top = np.vstack([[(-w - 0.02, lift), (-0.5 * w, lift), (x_open - neck - 0.016, lift)], pocket,
                     [(x_open + neck + 0.016, lift), (0.55 * w, lift), (w + 0.02, lift)]])
    top = sh.soften(top, 1, closed=False)
    low = np.array([(-w - 0.02, -lift), (0, -lift), (w + 0.02, -lift)])
    pen.area(frame, "water", k=FAINT + 0.03, edge=None, spline=False)
    cut.area(np.vstack([top, [(w + 0.02, up + 0.02), (-w - 0.02, up + 0.02)]]), "water", k=0.8, edge=None, spline=False)
    cut.area(np.array([(-w - 0.02, -down - 0.02), (w + 0.02, -down - 0.02), (w + 0.02, -lift), (-w - 0.02, -lift)]),
             "plastid", k=0.8, edge=None, spline=False)
    spots: dict = {}
    # the dense layer behind the lower membrane
    half = min(size("postsynaptic density length") / 2, 0.9 * w)
    x = np.linspace(-half, half, 60)
    psd = np.vstack([np.stack([x, np.full(60, -lift)], axis=1)[::-1],
                     np.stack([x, -lift - dense * (0.94 + 0.06 * np.sin(x * 140))
                               * np.clip((half - np.abs(x)) / 0.012, 0, 1) ** 0.4], axis=1)])
    cut.area(psd, "protein", k=0.68, edge=None, spline=False)
    if level > 1:
        grain = sh.Room(psd, 0.002).scatter(rs, 120 if level == 2 else 260, 0.0055, margin=0.002)
        cut.dots(grain, 5 * NM, "protein", k=0.35)
    ring = [_oval(r, r, p, n=20) for p in _vesicle_places(level, w, y0 + wall, r, x_open, up)]
    for q in ring:
        cut.area(q, "signal", k=PALE, edge=None)
        cut.line(sh.offset(q, -wall / 2), "membrane", width=FINE, k=0.15, real=wall, closed=True)
    cut.line(top, "membrane", width=FINE, k=0.15, real=wall)
    cut.line(low, "membrane", width=FINE, k=0.15, real=wall)
    # the transmitter: in the vesicles, in the pocket, and in the cleft under it
    dots = [sh.Room(sh.offset(q, -wall), 0.0015).scatter(rs, 26 if level > 2 else 15, 0.0052, margin=0.002)
            for q in ring]
    fan = []
    for _ in range(34 if level > 2 else 20):
        t = rs.uniform(0, 1)
        fan.append((x_open + rs.normal() * (0.006 + 0.075 * t), y0 - t * gap * 0.86))
    inside = [(x_open + rs.uniform(-0.6, 0.6) * r, lift + r * rs.uniform(0.5, 1.6)) for _ in range(8)]
    cut.dots(np.vstack([*dots, fan, inside]), 2 * NM, "signal", k=0.0, least=0.6)
    # the channels for calcium, on both sides of the open vesicle, and the ions
    gates = (x_open - 0.043, x_open + 0.047) if level > 1 else (x_open + 0.047,)
    for x0 in gates:
        for s in (-1, 1):
            pen.area(_oval(0.0032, 0.0066, (x0 + s * 0.0042, lift), n=14), "rna", k=0.4, edge=FINE)
    ions = np.array([(x0 + rs.normal() * 0.006, lift + rs.uniform(0.008, 0.024)) for x0 in gates for _ in range(5)]
                    + [(x0 + rs.normal() * 0.004, lift - rs.uniform(0.009, 0.016)) for x0 in gates for _ in range(3)])
    if level > 1:
        pen.dots(ions, 1.4 * NM, "rna", k=0.0, least=0.55)
        spots["calcium ion"] = ions[5]
    # the receptors: four at level 1, more at the levels above
    places = np.linspace(-0.78 * w, 0.78 * w, {1: 4, 2: 8, 3: 10}[level])
    for i, x0 in enumerate(places):
        lit = abs(x0 - x_open) < 0.06
        for s in (-1, 1):
            lean = s * (9 if lit else 0)
            pen.area(sh.place(sh.blob(0.0036, 0.0098, 0, n=18, power=2.4),
                              (x0 + s * (0.0052 if lit else 0.0037), -lift + 0.003),
                              lean), "energy", k=0.35 if lit else 0.6, edge=FINE)
        if level > 2:
            pen.line([(x0, -lift - 0.007), (x0 + 0.002, -lift - 0.014), (x0 - 0.001, -lift - 0.021)], "protein",
                     width=FINE,
                     k=0.1, real=2.5 * NM)
        if i == len(places) - 1:
            spots["receptor"] = np.array([x0, -lift + 0.004])
    if level > 2:      # threads that hold the vesicles
        for q in ring[2:]:
            p = sh.centroid(q)
            cut.line([p + (r * 0.8, r * 0.6), p + (r * 1.25, r * 0.95), p + (r * 1.8, r * 0.75)], "protein", width=HAIR,
                     k=0.25, real=3 * NM)
    spots |= {
        "synaptic vesicle": sh.centroid(ring[0]) + (-0.3 * r, 0.3 * r),
        "open vesicle": np.array([x_open + 0.35 * r, lift + 1.5 * r]),
        "synaptic cleft": np.array([-0.72 * w, 0.001]),
        "transmitter": np.asarray(min(fan, key=lambda p: abs(p[0] - x_open - 0.05) + abs(p[1]))),
        "postsynaptic density": np.array([-0.5 * w, -lift - 0.6 * dense]),
        "cell membrane": np.array([-0.9 * w, lift]),
    }
    if level > 1:
        spots["calcium channel"] = np.array([gates[-1] + 0.004, lift])
    return part(pen, "synaptic cleft", frame, spots, {"receptors": len(places), "vesicles": len(ring) + 1},
                ("transmitter", "calcium ion"))


def _vesicle_places(level: int, w: float, base: float, r: float, x_open: float, up: float) -> list[tuple[float, float]]:
    """Places of the closed vesicles: two or three on the membrane, the rest in rows above it."""
    touch = base + r + 0.003
    out = [(-0.62 * w, touch), (0.68 * w, touch)]
    if level > 1:
        out += [(-0.86 * w, touch + 2.3 * r), (-0.33 * w, touch + 2.2 * r), (0.44 * w, touch + 2.35 * r),
                (0.93 * w, touch + 2.1 * r), (0.05 * w, touch + 3.0 * r), (-0.6 * w, touch + 4.2 * r),
                (0.72 * w, touch + 4.3 * r)]
    if level > 2:
        out += [(0.33 * w, touch + 4.6 * r), (-0.15 * w, touch + 4.9 * r)]
    return [p for p in out if p[1] - r < up]


# ------------------------------------------------------------------------------------------------ muscle
def sarcomere(
    c: Canvas,
    at=(0.0, 0.0),
    angle: float = 0.0,
    level: int = 2,
    seed: int = 0,
    long: float = 0.0,
    rows: int = 0,
    bands: bool = False,
) -> Part:
    """One sarcomere of skeletal muscle, from one Z disc to the next: thin filaments of actin that slide between thick
    filaments of myosin. The filaments keep their length when `long` changes, so two calls with 2.6 and 2.1 show
    a muscle before and after it gets shorter. rows is the number of thick filaments; bands=True names the bands above
    it. Level 3 adds the heads of myosin and the springs of titin."""
    pen = Pen(c, at, angle)
    long = long or size("sarcomere length")
    thick, thin = size("thick filament length"), size("thin filament length")
    d, wide = size("thick filament spacing"), size("thick filament width")
    slim = size("actin filament width")
    rows = rows or {1: 4, 2: 6, 3: 5}[level]
    h = rows * d / 2
    z = long / 2
    y_thick = (np.arange(rows) - (rows - 1) / 2) * d
    y_thin = (np.arange(rows + 1) - rows / 2) * d
    ends = z + 0.12      # a piece of the next sarcomere on each side
    frame = np.array([(-ends, -h - 0.35 * d), (ends, -h - 0.35 * d), (ends, h + 0.35 * d), (-ends, h + 0.35 * d)])
    pen.area(frame, "energy", k=0.95, edge=None, spline=False)
    pen.area(np.array([(-thick / 2, frame[0, 1]), (thick / 2, frame[0, 1]), (thick / 2, frame[2, 1]),
                       (-thick / 2, frame[2, 1])]),
             "energy", k=0.86, edge=None, spline=False)
    cut = pen.within(frame)
    spots: dict = {}
    if level > 2:      # titin: a thread along the thick filament, and a spring from its end to the Z disc
        coils = []
        for y in y_thick:
            for s in (-1, 1):
                x = np.linspace(thick / 2 - 0.02, z, 34)
                amp = 0.0085 * np.sin(np.linspace(0, math.pi, 34)) ** 0.4
                coils.append(np.stack([s * x, y + amp * np.sin(np.linspace(0, 13 * math.pi, 34))], axis=1))
        pen.lines(coils, "water", width=LINE, k=0.0, real=4 * NM)
        spots["titin"] = coils[-1][17]
    # the thin filaments, on both sides of each Z disc
    rods = []
    aside = 0.1 * d if thin > z else 0.0      # the ends of the two sides pass each other when the sarcomere is short
    for y in y_thin:
        for s in (-1, 1):
            rods.append([(s * z, y + s * aside), (s * (z - thin), y + s * aside)])
            rods.append([(s * z, y), (s * (ends + 0.02), y)])
    cut.lines(rods, "rna", width=0.8, k=0.12, real=slim, spline=False)
    if level > 2:      # the pairs of actin subunits show as a chain
        for y in y_thin:
            for s in (-1, 1):
                x = np.arange(0.02, thin, 0.0365)
                cut.lines([[(s * (z - u), y + s * aside - 0.4 * slim),
                            (s * (z - u - 0.012), y + s * aside + 0.4 * slim)]
                           for u in x], "rna",
                          width=HAIR, k=0.7, spline=False)
    # the thick filaments, with a bare part in the middle
    bare = 0.08
    if level > 1:
        step = size("thick filament crown") * (1 if level > 2 else 3)
        heads, necks = [], []
        for y in y_thick:
            for s in (-1, 1):
                for i, x in enumerate(np.arange(bare, thick / 2 - 0.008, step)):
                    v = (1, -1)[i % 2]
                    p = np.array([s * (x + 0.007), y + v * (wide / 2 + (0.007 if level > 2 else 0.005))])
                    necks.append([(s * (x - 0.004), y + v * wide * 0.3), p])
                    heads.append(sh.place(sh.blob(0.0078, 0.0036, n=12), p, 38 * s * v))
        pen.lines(necks, "protein", width=FINE, k=0.2, spline=False)
        pen.many(heads, "protein", k=0.35, edge=HAIR)
        spots["myosin head"] = sh.centroid(heads[-3])
    shape = [sh.place(np.array([(-thick / 2, 0), (-thick / 2 + 0.05, -wide / 2), (thick / 2 - 0.05, -wide / 2),
                                (thick / 2, 0),
                                (thick / 2 - 0.05, wide / 2), (-thick / 2 + 0.05, wide / 2)]), (0, y)) for y in y_thick]
    pen.many(shape, "protein", k=0.3, edge=FINE, spline=False)
    # the M line and the Z discs
    if level > 1:
        pen.lines([[(x, frame[0, 1]), (x, frame[2, 1])] for x in ((0,) if level == 2 else (-0.022, 0, 0.022))],
                  "signal",
                  width=LINE, k=0.1, real=6 * NM, spline=False)
        spots["M line"] = np.array([0, h + 0.1 * d])
    for s in (-1, 1):
        y = np.arange(-2 * rows - 2, 2 * rows + 3) * d / 4
        zig = np.stack([s * z + 0.017 * np.where(np.arange(len(y)) % 2, 1, -1), y], axis=1)
        cut.line(zig if level > 1 else [(s * z, y[0]), (s * z, y[-1])], "dna", width=BOLD, real=12 * NM
                 if level > 1 else 0.03)
    spots |= {
        "Z disc": np.array([-z, y_thin[-1] - 0.5 * d]),
        "thick filament": np.array([0.42 * thick, y_thick[-1 if level < 3 else -2]]),
        "thin filament": np.array([-(z - 0.12), y_thin[1]]),
    }
    if bands:
        _bands(pen, frame[2, 1] + 0.3 * d, z, thick / 2, max(z - thin, 0.0))
    return part(pen, "sarcomere", frame, spots, {"thick filaments": rows, "thin filaments": 2 * (rows + 1)})


def _bands(pen: Pen, y: float, z: float, a: float, h: float):
    """The names of the bands above a sarcomere: the I band, the A band and in its middle the H zone."""
    c = pen.c

    def bar(x0, x1, at, text):
        p, q = pen.put([(x0 + 0.012, at), (x1 - 0.012, at)])
        c.path([p, q], color="ink", width=0.9)
        c.label((p + q) / 2, text, pos="above", math=False, gap=2)
    bar(-a, a, y, "A band")
    for s in (-1, 1):
        bar(*sorted((s * a, s * (2 * z - a) if 2 * z - a < z + 0.12 else s * (z + 0.12))), y, "I band")
    if h > 0.02:
        p, q = pen.put([(-h, -y), (h, -y)])
        c.path([p, q], color="ink", width=0.9)
        c.label((p + q) / 2, "H zone", pos="below", math=False, gap=2)


def muscle_fibre(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0,
                 long: float = 130.0) -> Part:
    """A piece of a fibre of skeletal muscle, one long cell with many nuclei under its membrane. The stripes are the
    sarcomeres, at their true distance at the levels 2 and 3. The right end is cut to show the myofibrils, which are
    drawn 3.4 times (level 2) or 2.4 times (level 3) as wide as they are, and some of them come out of it."""
    pen = Pen(c, at, angle)
    rs = sh.rng("muscle fibre", seed)
    r = size("muscle fibre width") / 2
    rx = 0.30 * r
    x0, x1 = -long / 2, long / 2
    t = np.radians(np.linspace(-90, 90, 25))
    arc = np.stack([-rx * np.cos(t), r * np.sin(t)], axis=1)      # the side that we see bends away from the cut end
    body = np.vstack([arc * (-1, 1) + (x1, 0), (arc + (x0, 0))[::-1]])
    pen.area(body, "energy", k=0.82, edge=None, spline=False)
    cut = pen.within(body)
    pitch = size("sarcomere length") * (3 if level == 1 else 1)
    band = pitch * size("thick filament length") / size("sarcomere length")
    stripes = [arc + (x, 0) for x in np.arange(x0 + 0.5 * pitch, x1 + rx, pitch)]
    wide = 0.72 * band
    cut.many([np.vstack([q[::2] + (wide / 2, 0), (q[::2] - (wide / 2, 0))[::-1]]) for q in stripes], "energy", k=0.5,
             edge=None, spline=False)
    # the shade on the lower side
    shade = np.array([(x0 - rx, -r - 1), (x1 + rx, -r - 1), (x1 + rx, -0.62 * r), (x0 - rx, -0.62 * r)])
    c.shapes([pen.put(shade)], color=None, fill="black", spline=False, clip=pen.put(body), layer=pen.layer,
             opacity=0.08)
    pen.line(arc + (x0, 0), "energy", width=LINE)
    pen.lines([[(x0, y), (x1, y)] for y in (-r, r)], "energy", width=LINE, spline=False)
    spots: dict = {}
    # the nuclei lie flat under the membrane
    cores = [(-0.36, 0.55), (0.02, -0.42), (0.27, 0.62)] if level < 3 else [(-0.42, 0.6), (-0.2, -0.5), (0.05, 0.48),
                                                                            (0.28, -0.62), (0.37, 0.74)]
    for fx, fy in cores:
        p = np.array([fx * long, fy * r])
        core = _oval(5.6, 2.1 * math.sqrt(1 - 0.6 * fy * fy), p, rs.uniform(-4, 4), 0.03, rs)
        _nucleus(pen, core, min(level, 2), p + (1.0, 0.1) if level > 1 else None, 0.65)
    spots["nucleus"] = np.array([cores[0][0] * long - 2.0, cores[0][1] * r])
    if level > 2:      # a capillary runs along the fibre, with its red cells
        x = np.linspace(x0 - 6, x1 - 8, 30)
        way = np.stack([x, 0.10 * r + 3.2 * np.sin(x / 19.0)], axis=1)
        wide = size("capillary lumen")
        pen.line(way, "water", width=FINE, k=0.0, real=wide + 1, cap="butt")
        pen.line(way, "energy", width=FINE, k=0.9, real=wide, cap="butt")
        for i in np.linspace(2, 27, 9).astype(int):
            a = math.degrees(math.atan2(*(way[i + 1] - way[i])[::-1]))
            pen.area(sh.place(sh.blob(1.5, 3.7, n=20), way[i], a), "energy", k=0.25, edge=FINE, rim=0.5)
        spots["capillary"] = way[4] + (3.6, 1.5)
        spots["red blood cell"] = way[np.linspace(2, 27, 9).astype(int)[6]]
    # the cut end
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    face = np.stack([x1 + rx * np.cos(a), r * np.sin(a)], axis=1)
    pen.area(face, "energy", k=0.93, edge=None)
    d = size("myofibril width") * {1: 7, 2: 3.4, 3: 2.4}[level]
    disc = _oval(1, 1, n=60)
    pts = sh.Room(disc, 0.004).scatter(rs, 1500, 1.09 * d / r, margin=0.55 * d / r)
    pen.many([_oval(rx * d / r / 2, d / 2, (x1 + p[0] * rx, p[1] * r), n=12) for p in pts], "energy", k=0.45, edge=HAIR)
    pen.line(face, "energy", width=LINE, closed=True)
    if level > 1:      # some myofibrils come out
        out = [(0.1, 0.52, 34), (0.25, 0.12, 42), (0.05, -0.3, 30)]
        for u, v, reach in sorted(out, key=lambda o: -o[1]):
            p = np.array([x1 + u * rx, v * r])
            y = np.linspace(0, 1, 12)
            way = p + np.stack([reach * y, (v * 9) * y**2], axis=1)
            w = 1.7 * d if level == 2 else 2.2 * d
            pen.line(way, "energy", width=BOLD, k=0.0, real=w + 0.7, cap="butt")
            pen.line(way, "energy", width=BOLD, k=0.86, real=w, cap="butt")
            nr, tg = sh.normals(way), sh.tangents(way)
            s = sh.steps(way)
            marks, thin = [], []
            for x in np.arange(1.6, s[-1] - 0.8, size("sarcomere length")):
                m = np.array([np.interp(x, s, way[:, k]) for k in (0, 1)])
                n1 = np.array([np.interp(x, s, nr[:, k]) for k in (0, 1)])
                t1 = np.array([np.interp(x, s, tg[:, k]) for k in (0, 1)])
                marks.append([m - n1 * w / 2, m + t1 * 0.4, m + n1 * w / 2])
                thin.append([m - n1 * w / 2 + t1 * 1.2, m + t1 * 1.6, m + n1 * w / 2 + t1 * 1.2])
            pen.lines(marks, "energy", width=0.5, k=0.42, real=band * 0.72)
            pen.lines(thin, "dna", width=HAIR, k=0.1, real=0.12)
            if v < 0:
                spots["myofibril"] = way[8]
        spots["stripe"] = stripes[int(0.45 * len(stripes))][5]
    spots["cell membrane"] = np.array([0.18 * long, r])
    return part(pen, "muscle fibre", body, spots, {"nuclei": len(cores), "myofibrils": len(pts)})


# ------------------------------------------------------------------------------------------------ blood vessels
def _biconcave(d: float, thick: float, dip: float = 0.5, n: int = 40) -> np.ndarray:
    """A red blood cell from the side: a disc with a dent on each face. dip is the thickness of the middle as a share of
    the thickness of the rim."""
    x = np.sin(np.linspace(-math.pi / 2, math.pi / 2, n))
    y = np.sqrt(np.clip(1 - x * x, 0, 1)) * (dip + 2.6 * x**2 - 1.45 * x**4)
    y = y / y.max() * thick / 2
    return np.vstack([np.stack([x * d / 2, -y], axis=1), np.stack([x * d / 2, y], axis=1)[::-1][1:-1]])


def _capillary(pen: Pen, at, angle: float, level: int, rs) -> dict:
    """A capillary, cut across: one or two flat cells make the wall, with a basement membrane outside."""
    r, wall = size("capillary lumen") / 2, size("capillary wall")
    at = np.asarray(at, float)
    a = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    deg = np.degrees(a)
    bump = 1.6 * np.exp(-((((deg - 215 + 180) % 360 - 180) / 29) ** 2))
    outer = np.stack([(r + wall) * np.cos(a), (r + wall) * np.sin(a)], axis=1)
    inner = np.stack([(r - bump) * np.cos(a), (r - bump) * np.sin(a)], axis=1)

    def f(q):
        return sh.place(q, at, angle)
    if level > 1:
        pen.line(f(sh.offset(outer, 0.24)), "protein", width=LINE, k=0.45, real=0.14, closed=True)
    pen.area(f(outer), "signal", k=0.6, edge=LINE)
    pen.area(f(inner), "energy", k=FAINT, edge=FINE, edge_k=0.0) if level > 1 else pen.area(f(inner), "energy", k=0.9,
                                                                                           edge=FINE)
    t = np.linspace(-24, 24, 17)
    mid = np.array([sh.polar_point(r - 0.52 + 0.25 * (u / 24) ** 2, 215 + u) for u in t])
    core = sh.soften(sh.tube(mid, 1.3 * np.sqrt(np.clip(1 - (t / 25) ** 2, 0.02, 1)), n=40), 2)
    pen.area(f(core), "dna", k=MID, edge=FINE)
    disc = sh.place(_biconcave(size("red cell width") * 0.92, size("red cell thickness")), (0.75, 0.8), -52)
    pen.area(f(disc), "energy", k=0.25, edge=FINE, rim=0.22 if level > 1 else 0)
    spots = {"nucleus": f([mid[8]])[0], "red blood cell": f([sh.place([(2.6, 0)], (0.75, 0.8), -52)[0]])[0]}
    if level > 1:
        joints = [np.array([sh.polar_point(r - 0.04, g - 3), sh.polar_point(r + wall / 2, g),
                            sh.polar_point(r + wall, g + 4)])
                  for g in (62, 318)]
        pen.lines([f(q) for q in joints], "ink", width=LINE, k=0.0)
        spots["cell joint"] = f([joints[0][1]])[0]
        spots["endothelium"] = f([sh.polar_point(r + wall / 2, 120)])[0]
        spots["basement membrane"] = f([sh.polar_point(r + wall + 0.24, 345)])[0]
    return spots


def vessel(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, kind: str = "artery") -> Part:
    """A blood vessel, cut across. kind="artery": a thick wall with much smooth muscle between two elastic layers.
    kind="vein": a wide lumen and a thin wall, a little flat because the pressure is low. kind="capillary": a tube of
    one or two cells, just wide enough for a red blood cell. The lumen and the wall have their true size. The cells in
    the wall of an artery and a vein are drawn much larger than they are, because at true size no eye can see them."""
    if kind not in ("artery", "vein", "capillary"):
        raise ValueError(f"a vessel is an artery, a vein or a capillary, not {kind!r}")
    pen = Pen(c, at, angle)
    rs = sh.rng("vessel", kind, seed)
    if kind == "capillary":
        spots = _capillary(pen, (0, 0), 0, level, rs)
        r = size("capillary lumen") / 2 + size("capillary wall")
        if level > 2:      # a pericyte holds the tube from outside
            t = np.linspace(60, 170, 21)
            mid = np.array([sh.polar_point(r + 0.42 + 0.55 * math.exp(-(((u - 112) / 20) ** 2)), u) for u in t])
            w = 0.35 + 1.5 * np.exp(-(((t - 112) / 24) ** 2))
            pen.area(sh.tube(mid, w, n=60), "plastid", k=0.6, edge=FINE)
            pen.area(sh.tube(mid[7:13], [0.3, 0.8, 0.95, 0.95, 0.8, 0.3], n=24), "dna", k=MID, edge=FINE)
            spots["pericyte"] = mid[15]
            red = size("red cell width")
            assert red < 2 * r
        ring = _oval(r, r, n=72)
        spots["lumen"] = sh.polar_point(0.62 * r, 292)
        return part(pen, "capillary", ring, spots)
    lumen, wall = size(f"{kind} lumen"), size(f"{kind} wall")
    if kind == "artery":
        inner = _oval(lumen / 2, lumen / 2, rough=0.012, rs=rs, n=120)
        split = (0.10, 0.62)      # the shares of the wall where the muscle starts and ends
    else:
        k = 1.27      # an ellipse with the same way round as a circle of the lumen
        inner = _oval(lumen / 2 * k, lumen / 2 * 0.64, angle=8, rough=0.03, rs=rs, n=120)
        split = (0.14, 0.45)
    outer = sh.soften(sh.offset(inner, wall), 3)

    def ring(f):
        return inner + (outer - inner) * f
    pen.area(outer, "membrane", k=0.8, edge=LINE)
    if level > 1:      # the coat: collagen in waves
        waves = []
        for f in np.linspace(split[1] + 0.08, 0.93, 4 if level == 2 else 6):
            q = sh.resample(ring(f), n=240, closed=True)
            nr = sh.normals(q, closed=True)
            q = q + nr * (0.016 * wall * np.sin(np.arange(240) * 2 * math.pi / 8 + 9 * f))[:, None]
            i = int(rs.uniform(0, 240))
            q = np.roll(q, i, axis=0)
            waves += [q[j:j + 40] for j in range(0, 230, 48)]
        pen.lines([q[::2] for q in waves], "membrane", width=FINE, k=0.45)
    pen.area(ring(split[1]), "energy", k=0.72, edge=FINE)
    if level > 1:
        _spindles(pen, ring, split, level, rs, 24 if kind == "artery" else 30, {"artery": 3, "vein": 1}[kind])
    else:
        pen.line(ring((split[0] + split[1]) / 2), "energy", width=LINE, k=0.4, closed=True)
    spots: dict = {}
    pen.area(ring(split[0]), "signal", k=0.8, edge=None)
    waves = 60 if kind == "artery" else 40
    amp = 0.03 * wall if kind == "artery" else 0.02 * wall
    q = sh.resample(ring(split[0]), n=6 * waves, closed=True)
    elastic = q + sh.normals(q, closed=True) * (amp * np.sin(np.arange(6 * waves) * math.pi / 3))[:, None]
    if level > 1:
        pen.line(elastic[::2], "rna", width=0.8, k=0.0, closed=True)
        if kind == "artery":
            q = sh.resample(ring(split[1]), n=6 * waves, closed=True)
            q = q + sh.normals(q, closed=True) * (0.7 * amp * np.sin(np.arange(6 * waves) * math.pi / 3))[:, None]
            pen.line(q[::2], "rna", width=0.7, k=0.1, closed=True)
            spots["outer elastic layer"] = sh.on_outline(q, 335)
        spots["inner elastic layer"] = elastic[int(0.83 * len(elastic))]
    pen.area(inner, "energy", k=FAINT, edge=BOLD if level == 1 else None)
    if level > 1:      # the endothelium: a row of flat cells, each with its nucleus
        m = 40 if level == 2 else 64
        q = sh.resample(ring(0.03), n=m * 6, closed=True)
        pen.line(q[::3], "signal", width=1.1, k=0.15, closed=True)
        nr = sh.normals(q, closed=True)
        cores = [_oval(0.028 * lumen * 40 / m, 0.16 * split[0] * wall + 0.006 * lumen, q[i] - nr[i] * 0.01 * wall,
                       math.degrees(math.atan2(nr[i, 1], nr[i, 0])) + 90, n=12) for i in range(0, m * 6, 6)]
        pen.many(cores, "dna", k=MID, edge=HAIR)
        spots["endothelium"] = q[int(0.40 * len(q))]
        if level > 2:      # small vessels in the coat feed the wall
            for u in (0.09, 0.34, 0.66) if kind == "artery" else (0.2, 0.7):
                i = int(u * 120)
                p = ring(0.8)[i]
                beside = p + 0.2 * wall * sh.tangents(ring(0.8), closed=True)[i]
                pen.area(_oval(0.085 * wall, 0.085 * wall, p, n=16), "energy", k=0.3, edge=LINE)
                pen.area(_oval(0.085 * wall, 0.065 * wall, beside, n=16), "water", k=0.4, edge=LINE)
            spots["small vessel of the wall"] = ring(0.8)[int((0.09 if kind == "artery" else 0.2) * 120)]
    spots |= {
        "lumen": np.array([0.12 * lumen, -0.1 * lumen]),
        "smooth muscle": ring((split[0] + split[1]) / 2)[int(0.62 * 120)],
        "outer coat": ring((split[1] + 1) / 2)[int(0.45 * 120)],
    }
    if level == 1:
        spots["endothelium"] = inner[int(0.9 * 120)]
    return part(pen, kind, outer, spots)


def _spindles(pen: Pen, ring, split, level: int, rs, n: int, rows: int):
    """The smooth muscle cells of a wall: spindles that go round the lumen, each with a long nucleus."""
    if level > 2:
        n, rows = int(1.4 * n), rows + 2 if rows > 2 else rows + 1
    cells, cores = [], []
    for j in range(rows):
        f = split[0] + (split[1] - split[0]) * (j + 0.5) / rows
        q = sh.resample(ring(f), n=720, closed=True)
        q = np.vstack([q, q[:200]])
        deep = (split[1] - split[0]) / rows * np.hypot(*(ring(1.0)[0] - ring(0.0)[0]))
        long = 720 / n
        for i in range(n):
            u0 = (i + 0.5 * (j % 2) + rs.uniform(-0.08, 0.08)) * long
            a = q[np.linspace(max(u0, 0), max(u0, 0) + 1.10 * long, 9).astype(int)]
            w = 0.92 * deep * np.sin(np.linspace(0.12, math.pi - 0.12, 9)) ** 0.8
            cells.append(sh.tube(a, w, n=20))
            cores.append(sh.tube(a[3:6], 0.26 * deep, n=10))
    pen.many(cells, "energy", k=0.62, edge=HAIR, edge_k=0.25)
    pen.many(cores, "dna", k=0.3, edge=None)


# ------------------------------------------------------------------------------------------------ blood cells
def red_cell(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, kind: str = "human", side: bool = False
) -> Part:
    """A red blood cell. kind="human": a disc without a nucleus and with a dent on each face; side=True shows it cut
    through the middle. kind="frog": the oval cell of Xenopus, more than two times as long, which keeps its nucleus."""
    if kind not in ("human", "frog"):
        raise ValueError(f"a red cell is human or frog, not {kind!r}")
    pen = Pen(c, at, angle)
    rs = sh.rng("red cell", kind, seed)
    if kind == "frog":
        a, b = size("frog red cell length") / 2, size("frog red cell width") / 2
        q = _oval(a, b, rough=0.015, rs=rs, n=48)
        pen.area(q, "energy", k=0.45, edge=LINE, rim=0.07 * b if level > 1 else 0)
        core = _oval(0.36 * a, 0.33 * b, rough=0.05, rs=rs)
        pen.area(core, "dna", k=0.45, edge=FINE, rim=0.05 * b if level > 1 else 0)
        if level > 2:
            grain = sh.Room(core, 0.05).scatter(rs, 40, 0.55, margin=0.2)
            pen.dots(grain, 0.42, "dna", k=0.15)
        return part(pen, "frog red cell", q, {"nucleus": (0.4, 0.2), "red blood cell": (0.62 * a, -0.3 * b)})
    d = size("red cell width")
    if side:
        q = _biconcave(d, size("red cell thickness"))
        pen.area(q, "energy", k=0.4, edge=LINE, rim=0.14 if level > 1 else 0)
        return part(pen, "red blood cell", q, {"red blood cell": (0.33 * d, 0)})
    q = _oval(d / 2, d / 2, rough=0.012, rs=rs, n=48)
    pen.area(q, "energy", k=0.4, edge=LINE, rim=0.06 * d if level > 1 else 0)
    if level == 1:
        pen.area(_oval(0.2 * d, 0.2 * d), "energy", k=0.72, edge=None)
    else:      # the middle is thin, so more light goes through it
        for i, f in enumerate((0.31, 0.27, 0.23, 0.19) if level > 2 else (0.29, 0.21)):
            pen.area(_oval(f * d, f * d, (-0.01 * d, 0.01 * d), rough=0.02, rs=rs), "energy",
                     k=0.5 + (0.07 * i if level > 2 else 0.14 * i) + 0.02, edge=None)
    return part(pen, "red blood cell", q, {"red blood cell": (0.36 * d, 0)})


WHITE = ("neutrophil", "eosinophil", "basophil", "lymphocyte", "monocyte")


def white_cell(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, kind: str = "neutrophil"
) -> Part:
    """A white blood cell with its nucleus and its granules, by the look of a stained film but with the width that it
    has in the blood, not spread on glass. kind is neutrophil, eosinophil, basophil, lymphocyte or monocyte."""
    if kind not in WHITE:
        raise ValueError(f"a white cell is one of {', '.join(WHITE)}, not {kind!r}")
    pen = Pen(c, at, angle)
    rs = sh.rng("white cell", kind, seed)
    d = size(f"{kind} width")
    r = d / 2
    q = sh.blob(r, r, 0.03 if kind != "monocyte" else 0.045, rs, n=48)
    fam, k = {"neutrophil": ("signal", 0.9), "eosinophil": ("rna", 0.88), "basophil": ("protein", 0.88),
              "lymphocyte": ("water", 0.72), "monocyte": ("water", 0.86)}[kind]
    edge = {"neutrophil": "signal", "eosinophil": "rna", "basophil": "protein"}.get(kind, "dna")
    pen.area(q, fam, k=k, edge=None, rim=0.05 * d if level > 1 else 0)
    pen.line(q, edge, width=LINE, k=0.2, closed=True)
    # the nucleus
    if kind == "neutrophil":
        way = [(-0.44, 0.30), (-0.40, -0.26), (0.10, -0.42), (0.42, 0.08)]
        lobes = [_oval(0.25 * r, 0.21 * r, np.array(p) * r, a, 0.06, rs) for p, a in
                 zip(way, (75, 125, 10, 70), strict=True)]
        links = [sh.tube([np.array(u) * r, np.array(v) * r], 0.11 * r) for u, v in zip(way, way[1:], strict=False)]
        core = sh.union([*lobes, *links], 0.015 * d, 1.5, step=0.03 * d)
    elif kind == "eosinophil":
        way = [(-0.42, 0.18), (0.36, 0.30)]
        lobes = [_oval(0.33 * r, 0.27 * r, np.array(p) * r, a, 0.05, rs) for p, a in zip(way, (70, 115), strict=True)]
        core = sh.union([*lobes, sh.tube([np.array(way[0]) * r, (0, 0.38 * r), np.array(way[1]) * r], 0.13 * r)],
                        0.015 * d, 1.5,
                        step=0.03 * d)
    elif kind == "basophil":
        core = sh.union([_oval(0.4 * r, 0.3 * r, (-0.22 * r, 0.12 * r), 30),
                         _oval(0.36 * r, 0.27 * r, (0.24 * r, -0.1 * r), -40)],
                        0.015 * d, 2, step=0.03 * d)
    elif kind == "lymphocyte":
        core = _oval(0.80 * r, 0.77 * r, (-0.08 * r, 0.05 * r), 0, 0.03, rs, n=36)
    else:
        kid = np.array([(-0.62, 0.02), (-0.45, 0.50), (0.08, 0.66), (0.58, 0.42), (0.64, -0.02), (0.36, -0.16),
                        (0.10, 0.10),
                        (-0.14, -0.10), (-0.40, -0.30)])[::-1]
        core = sh.spline(kid * r, 6, closed=True)
    grain_first = kind != "basophil"
    room = sh.Room(sh.offset(q, -0.06 * r), 0.02 * r)
    if grain_first:
        room.take(core, 0.05 * r)
    n, wide, gf, gk = {"neutrophil": (70, 0.05, "signal", 0.25), "eosinophil": (75, 0.105, "rna", 0.1),
                       "basophil": (46, 0.13, "protein", 0.05), "lymphocyte": (0, 0.05, "protein", 0.3),
                       "monocyte": (22, 0.045, "signal", 0.35)}[kind]

    def body():
        pen.area(core, "dna", k=0.42, edge=FINE, rim=0.035 * d if level > 1 else 0)
        if level > 2:      # dense chromatin
            inside = sh.Room(sh.offset(core, -0.03 * d), 0.01 * d).scatter(rs, 16, 0.13 * d, margin=0.03 * d)
            cut = pen.within(core)
            for p in inside:
                cut.area(sh.place(sh.blob(0.07 * d, 0.045 * d, 0.25, rs, n=16), p, rs.uniform(0, 180)), "dna", k=0.18,
                         edge=None)
    if kind == "basophil":
        body()
    spots = {"nucleus": min(sh.resample(core, n=40, closed=True) * 0.72 + sh.centroid(core) * 0.28,
                            key=lambda p: -p @ np.array([-0.6, 0.8]))}
    if kind == "neutrophil":
        spots["nucleus"] = np.array(way[1]) * r
    elif kind == "eosinophil":
        spots["nucleus"] = np.array(way[0]) * r
    if level > 1 and n:
        m = n if level > 2 else int(0.75 * n)
        dots = room.scatter(rs, m, 2.15 * wide * r, margin=wide * r)
        if kind in ("eosinophil", "basophil"):
            pen.many([_oval(wide * r, wide * r * 0.9, p, rs.uniform(0, 180), n=10) for p in dots], gf, k=gk + 0.2,
                     edge=HAIR)
        else:
            pen.dots(dots, 2 * wide * r, gf, k=gk)
        spots["granule"] = dots[int(np.argmax(dots @ np.array([0.5, -0.8])))]
    elif level == 1 and kind in ("eosinophil", "basophil"):
        dots = room.scatter(rs, 16, 3.4 * wide * r, margin=1.4 * wide * r)
        pen.dots(dots, 2.6 * wide * r, gf, k=gk + 0.1)
    if kind != "basophil":
        body()
    if level > 2 and kind in ("monocyte", "lymphocyte"):
        free = sh.Room(sh.offset(q, -0.04 * d), 0.01 * d)
        free.take(core, 0.02 * d)
        got = _small_mitochondria(pen, free, rs, 9 if kind == "monocyte" else 5, 2, long=0.8, wide=0.32)
        if len(got):
            spots["mitochondrion"] = got[0]
    spots["cytoplasm"] = sh.polar_point(0.86 * r, 250)
    return part(pen, kind, q, spots)


def platelet(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, side: bool = False) -> Part:
    """A blood platelet at rest: a small flat disc with granules and no nucleus. side=True shows it from the side."""
    pen = Pen(c, at, angle)
    rs = sh.rng("platelet", seed)
    d = size("platelet width")
    if side:
        q = sh.blob(d / 2, size("platelet thickness") / 2, 0.02, rs, n=40, power=2.5)
        pen.area(q, "protein", k=0.72, edge=LINE)
        return part(pen, "platelet", q, {"platelet": (0.3 * d, 0)})
    q = sh.blob(d / 2, 0.45 * d, 0.05, rs, n=36)
    pen.area(q, "protein", k=0.82, edge=LINE, rim=0.05 * d if level > 1 else 0)
    spots = {"platelet": (0.28 * d, 0.1 * d)}
    if level > 1:
        room = sh.Room(sh.offset(q, -0.07 * d), 0.02)
        pen.many([_oval(0.12, 0.11, p, n=10) for p in room.scatter(rs, 12 if level == 2 else 26, 0.36, margin=0.12)],
                 "protein", k=0.3, edge=HAIR)
    return part(pen, "platelet", q, spots)
