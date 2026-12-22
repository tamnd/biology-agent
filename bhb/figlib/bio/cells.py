"""Whole cells at true size and at three levels of detail: a bacterium, an animal cell, a plant cell and a yeast cell.

Every cell is a section through the middle: it shows what a thin slice holds, so there are fewer parts in it than in the
whole cell. The parts are the drawings of organelles.py at the same scale, so two cells on one canvas
compare by eye.

Level 1 is for a map of sizes or a margin figure, level 2 for a labelled figure, level 3 for a full page width.
"""

from __future__ import annotations

import math

import numpy as np

from ..tikz import Canvas
from . import organelles as org
from . import shape as sh
from .ink import BOLD, FAINT, FINE, HAIR, LINE, MID, PALE, SOFT, Part, Pen
from .shape import NM
from .sizes import size


# ------------------------------------------------------------------------------------------------ the bacterium
def bacterium(
    c: Canvas,
    at=(0.0, 0.0),
    angle: float = 0.0,
    level: int = 2,
    seed: int = 0,
    flagella: int = 0,
    pili: int = -1,
    long: float = 0.0,
    wide: float = 0.0,
) -> Part:
    """Escherichia coli, cut along its axis: the outer membrane, the thin wall of peptidoglycan and the inner membrane,
    the DNA folded in the nucleoid (it has no membrane), and the ribosomes round it. flagella=3 adds flagella at their
    true length, which is three times the length of the cell."""
    pen = Pen(c, at, angle)
    rs = sh.rng("bacterium", seed)
    long, wide = long or size("bacterium length"), wide or size("bacterium width")
    outer = sh.bend(sh.capsule(long, wide, 60) + (long / 2, 0), org.spine(long, 5 + rs.uniform(-3, 3)))
    membrane, gap = size("bacterial membrane"), size("periplasm")
    inner = sh.offset(outer, -(membrane + gap))
    spots, counts = {}, {}
    for i in range(flagella):
        deg = (150, 205, 20, 340, 178)[i % 5] + rs.uniform(-9, 9)
        p = sh.on_outline(outer, deg)
        v = -1 if math.cos(math.radians(deg)) < 0 else 1
        s = np.linspace(0, 1, 60)
        run = size("flagellum length") * 0.86  # the wave is longer than its axis
        amp = size("flagellum helix") / 2 * np.clip(s * 9, 0, 1)
        y = amp * np.sin(sh.TAU * s * run / size("flagellum pitch") + i * 1.9)
        fan = (i % 3 - 1) * 0.16 * run * s**1.3
        q = np.stack([p[0] + v * s * run, p[1] + y + fan], axis=1)
        pen.line(q, "protein", width=FINE, real=size("flagellum width"))
        spots["flagellum"] = q[14]
    hair = {1: 0, 2: 26, 3: 60}[level] if pili < 0 else pili
    if hair:
        ring = sh.resample(outer, n=6 * hair, closed=True)
        pick = np.sort(rs.choice(6 * hair, hair, replace=False))
        out = sh.normals(ring, closed=True)
        q = [
            np.stack([p + n * t + np.array([-n[1], n[0]]) * w * t**2 for t in np.linspace(0, d, 5)])
            for p, n, d, w in zip(
                ring[pick],
                out[pick],
                size("pilus length") * rs.uniform(0.2, 0.45, hair),
                rs.uniform(-0.9, 0.9, hair),
                strict=True,
            )
        ]
        pen.lines(q, "protein", width=HAIR, k=0.3, real=size("pilus width"))
        i = int(np.argmax([v[-1] @ np.array([0.2, 1]) for v in q]))
        spots["pilus"] = q[i][3]
    if level == 1:
        pen.area(outer, "wall", k=SOFT, edge=BOLD, rim=0.09 * wide)
    else:
        pen.area(outer, "membrane", k=0.9 if level > 2 else 0.8, edge=FINE, real=membrane)
        wall = sh.offset(outer, -(membrane + 0.45 * gap))
        pen.line(wall, "wall", width=FINE, real=size("peptidoglycan"), closed=True)
        pen.area(inner, "membrane", k=FAINT, edge=FINE, real=membrane)
        spots |= {"outer membrane": outer[8], "cell wall": wall[len(wall) // 2 + 6], "inner membrane": inner[-9]}
    core = sh.blob(0.31 * long, 0.27 * wide, 0.16, rs, n=40, modes=(2, 7), power=2.5)
    if level == 1:
        pen.area(core, "dna", k=PALE, edge=None)
        pen.line(sh.thread(core, rs, 4.2 * long, 0.11 * wide, turn=0.75), "dna", width=FINE)
    else:
        pen.area(core, "dna", k=0.86, edge=None)
        n = 4 if level == 2 else 5
        for i in range(n):
            start = sh.centroid(core) + np.array([(i / (n - 1) - 0.5) * 0.42 * long, 0])
            pen.line(
                sh.thread(core, rs, (2.6 if level == 2 else 6) * long, 0.052 * wide, turn=0.8, start=start),
                "dna",
                width=HAIR if level == 2 else FINE,
                k=0.15,
                real=2 * NM,
            )
    spots["DNA"] = sh.centroid(core)
    r = size("bacterial ribosome width")
    room = sh.Room(sh.offset(inner, -0.6 * r), 0.006)
    room.take(sh.offset(core, -0.03 * wide))
    if level == 1:
        q = room.scatter(rs, 60, 0.075 * wide)
        pen.dots(q, 0.036 * wide, "rna")
    else:
        q = room.scatter(rs, 260 if level == 2 else 850, 1.12 * r if level > 2 else 1.6 * r)
        if level > 2:
            grains = room.scatter(rs, 2600, 9 * NM)
            pen.dots(grains, 5 * NM, "protein", k=MID, least=0.3)
        pen.dots(q, r, "rna", k=0.0)
        if level > 2:
            pen.dots(q + np.array([-0.18, 0.2]) * r, 0.42 * r, "rna", k=0.5)
    counts["ribosomes"] = len(q)
    spots["ribosome"] = q[int(np.argmax(q @ np.array([1.0, -0.5])))]
    free = q[int(np.argmin(np.hypot(*(q - (-0.40 * long, 0.0)).T)))]
    spots["cytoplasm"] = free + np.array([0.8 * r, 0.8 * r])
    return org.part(pen, "bacterium", outer, spots, counts, tiny=("ribosome",))


# ------------------------------------------------------------------------------------------------ the animal cell
def _organelle(c, pen, kind, level, outline_at, turn, **kw) -> Part:
    p = pen.put([outline_at])[0]
    return getattr(org, kind)(c, p, pen.angle + turn, level, **kw)


def _mitochondria(c, pen, room, rs, n, level, longs=(0.9, 2.6), along=None, seed=0, margin=0.12) -> list:
    """Up to n mitochondria of different lengths in the free room; along(p) gives their direction in degrees."""
    out = []
    for i in range(n):
        long = rs.uniform(*longs)
        line = org.spine(long, rs.uniform(-55, 55), wave=rs.uniform(-20, 20))
        cut = np.linspace(0, long, len(line))
        ends = np.linspace(0.45 * size("mitochondrion width"), long - 0.45 * size("mitochondrion width"), 24)
        axis = np.stack([np.interp(ends, cut, line[:, k]) for k in (0, 1)], axis=1)
        turns: dict[tuple, float] = {}

        def make(p, axis=axis, turns=turns):
            t = (along(p) if along else 0) + rs.normal(0, 28)
            turns[tuple(p)] = t
            turns["last"] = (p, t)
            return sh.place(sh.tube(axis, size("mitochondrion width") * 1.05), p, t)

        q = room.fit(make, rs, tries=120, margin=margin)
        if q is None:
            continue
        p, t = turns["last"]
        with pen.thin(0.6):
            out.append(_organelle(c, pen, "mitochondrion", level, p, t, line=line, seed=f"{seed}-{i}"))
        out[-1].at = p
    return out


def _bag(
    pen, room, rs, n, wide, fam, k, name, spots, level, rim=0.0, spread=0.25, near=None, reach=0.0, margin=0.06, seed=""
):
    """Round bags of about one width at free places."""
    out = []
    for i in range(n):
        r = wide / 2 * rs.uniform(1 - spread, 1 + spread)
        q = room.fit(
            lambda p, r=r, i=i: sh.place(sh.blob(r, r * 0.92, 0.05, sh.rng(name, seed, i), n=20), p),
            rs,
            tries=60,
            margin=margin,
            near=near,
            reach=reach,
        )
        if q is not None:
            out.append(q)
            pen.area(q, fam, k=k, edge=FINE, rim=rim * r)
    if out:
        spots[name] = max((q.mean(axis=0) for q in out), key=lambda p: abs(p[0]))  # near the edge of the cell
    return out


def animal_cell(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0) -> Part:
    """An animal cell, cut through the middle, with the sizes of a HeLa cell: the nucleus, the rough ER round it, the
    Golgi apparatus near the centrosome, mitochondria, lysosomes, vesicles and the cytoskeleton. The bags of the Golgi
    apparatus are drawn 2.6 times too thick, because at the true thickness no page can show them."""
    pen = Pen(c, at, angle)
    rs = sh.rng("animal cell", seed)
    w = size("animal cell width")
    outline = sh.blob(0.56 * w, 0.465 * w, 0.055, rs, n=72, modes=(2, 6), power=2.15)
    wall = size("cell membrane")
    spots, counts = {}, {}
    if level > 2:  # microvilli: thin fingers of the membrane with a bundle of actin
        d = size("microvillus width")
        ring = sh.resample(outline, n=120, closed=True)
        out = sh.normals(ring, closed=True)
        pick = [i for i in range(120) if rs.uniform() < 0.62]
        q = [
            [
                ring[i] - out[i] * 0.1,
                ring[i] + out[i] * 0.25,
                ring[i] + out[i] * rs.uniform(0.4, 0.75) + rs.uniform(-0.12, 0.12, 2),
            ]
            for i in pick
        ]
        pen.lines(q, "membrane", width=0.9, real=d + 0.02)
        pen.area(outline, "membrane", k=0.94, edge=LINE, real=wall)
        pen.lines([[a, (a + b) / 2, b] for a, _, b in q], "membrane", width=0.4, k=0.8, real=d - 0.02)
        spots["microvillus"] = q[len(q) // 3][2]
    else:
        pen.area(outline, "membrane", k=0.93, edge=BOLD, rim=0.02 * w, rim_k=0.86)
    room = sh.Room(sh.offset(outline, -0.25), 0.05)
    nw = size("animal nucleus width")
    na = np.array([-0.085, 0.02]) * w
    shape = sh.place(sh.blob(nw / 2, nw * 0.42, 0.035, rs, n=56, modes=(2, 5)), na, 14)
    inner = sh.offset(outline, -0.45)
    hub = na + np.array([0.60 * nw, -0.02 * nw])  # the centrosome beside the nucleus
    # the net of tubes of the ER, and the microtubules, lie behind the rest
    room.take(shape, 0.12)
    if level > 1:
        pts = sh.Room(inner, 0.08).scatter(rs, 110 if level == 2 else 300, 1.15 if level == 2 else 0.72)
        knots, pairs = sh.mesh(pts, sh.offset(inner, -0.1))
        keep = ~sh.inside(sh.offset(shape, 0.15), knots)
        net = [org.bent(knots[i], knots[j], rs) for i, j in pairs if keep[i] and keep[j]]
        tube = size("ER lumen") + 2 * wall
        pen.tubes(net, tube, wall if level > 2 else 2 * wall, "membrane", k=0.72, edge_k=0.42, least=0.28)
    if level > 1:
        rays = []
        for i in range(12 if level == 2 else 26):
            a = 360 * (i + rs.uniform(-0.3, 0.3)) / (12 if level == 2 else 26)
            end = sh.on_ray(inner, hub, a)
            v = end - hub
            side = np.array([-v[1], v[0]]) * rs.uniform(-0.16, 0.16)
            q = np.stack(
                [hub + v * t + side * math.sin(math.pi * t) for t in np.linspace(0.04, rs.uniform(0.75, 1), 7)]
            )
            if not sh.inside(sh.offset(shape, 0.1), sh.resample(q, n=40)).any():
                rays.append(q)
        pen.lines(rays, "protein", width=0.35, k=0.25, real=size("microtubule width"))
        spots["microtubule"] = max(rays, key=lambda q: q[-1] @ np.array([1.0, -0.7]))[4]
    # the rough ER: sheets that follow the nucleus, on the side away from the centrosome
    sheets, tube = [], size("ER lumen") + 2 * wall
    ring = sh.resample(shape, n=160, closed=True)
    deg = np.degrees(np.arctan2(*(ring - na).T[::-1])) % 360
    m = {1: 2, 2: 3, 3: 4}[level]
    for i in range(m):
        a0, a1 = 95 + rs.uniform(-15, 25) + 8 * i, 268 + rs.uniform(-20, 20) - 8 * i
        cuts = [(a0, a1)] if level == 1 else [(a0, a0 + rs.uniform(50, 80)), (a0 + rs.uniform(88, 96), a1)]
        for u, v in cuts:
            q = ring[(deg > u) & (deg < v)]
            q = q[np.argsort(deg[(deg > u) & (deg < v)])]
            if len(q) < 5:
                continue
            q = sh.offset(sh.resample(q, n=16), 0.34 + i * (0.33 if level > 1 else 0.6), closed=False)
            q = q + sh.normals(q) * 0.05 * np.sin(np.arange(16) * 1.1 + rs.uniform(0, 6))[:, None]
            q = q[sh.inside(sh.offset(outline, -0.35), q)]
            if len(q) > 4:
                sheets.append(q)
    pen.tubes(sheets, tube, wall if level > 2 else 2 * wall, "membrane", k=0.75, least=0.35)
    if level > 1:
        dots = []
        for q in sheets:
            f = sh.resample(sh.spline(q), step=0.075 if level == 2 else 0.05)
            for s in (-1, 1):
                g = sh.offset(f, s * (tube / 2 + 0.018), closed=False)
                dots.append(g[rs.uniform(size=len(g)) < 0.8])
        dots = np.vstack(dots)
        pen.dots(dots, size("ribosome width"), "rna", least=0.6 if level == 2 else 0.5)
        counts["ribosomes on the ER"] = len(dots)
    for q in sheets:
        room.take_line(q, tube + 0.22)
    spots["rough ER"] = min((v for q in sheets for v in q), key=lambda p: p @ np.array([1.0, -0.35]))
    org.nucleus(
        c,
        pen.put([(0, 0)])[0],
        pen.angle,
        level,
        seed=seed,
        wide=nw,
        outline=shape,
        core=na + np.array([0.12, 0.08]) * nw,
    )
    spots["nucleus"] = na + np.array([-0.23, 0.12]) * nw
    if level == 1:
        spots["nucleus"] = na + np.array([-0.2, 0.0]) * nw
    spots["nucleolus"] = na + np.array([0.12, 0.08]) * nw
    # the Golgi apparatus: a row of stacks near the centrosome
    stacks = {1: 1, 2: 3, 3: 5}[level]
    for i in range(stacks):
        a = {1: [35], 2: [58, 14, -38], 3: [74, 44, 12, -24, -58]}[level][i]
        p = hub + sh.polar_point(rs.uniform(1.2, 1.45), a)
        k = 2.0 if level == 1 else 1.35 if level == 2 else 1.2
        with pen.thin(0.5):
            org.golgi(
                c,
                pen.put([p])[0],
                pen.angle + a - 90 + rs.uniform(-12, 12),
                min(level, 2),
                seed=f"{seed}-{i}",
                long=size("Golgi cisterna length") * k,
                vesicles=False,
                number=4,
                swell=2.6,
            )
        room.take(sh.place(sh.blob(0.62 * k * 0.75, 0.42 * k * 0.75), p, a - 90), 0.05)
        if i == stacks // 2:
            spots["Golgi apparatus"] = p
        counts["Golgi stacks"] = i + 1
    if level > 1:  # the centrosome: a pair of centrioles at a right angle
        cw, cl = size("centriole width"), size("centriole length")
        pen.area(sh.place(sh.blob(0.42, 0.36, 0.1, rs), hub), "protein", k=0.82, edge=None)
        rod = np.array([(-cl / 2, -cw / 2), (cl / 2, -cw / 2), (cl / 2, cw / 2), (-cl / 2, cw / 2)])
        pen.area(sh.place(rod, hub + (-0.06, 0.1), 30), "protein", k=0.35, edge=FINE, spline=False)
        pen.area(sh.place(sh.blob(cw / 2, n=18), hub + (0.13, -0.16)), "protein", k=0.35, edge=FINE)
        pen.area(sh.place(sh.blob(cw / 4, n=14), hub + (0.13, -0.16)), "protein", k=0.9, edge=None)
        room.take(sh.place(sh.blob(0.42), hub))
        spots["centrosome"] = hub
    mito = _mitochondria(
        c,
        pen,
        room,
        rs,
        {1: 9, 2: 14, 3: 24}[level],
        min(level, 2),
        along=lambda p: math.degrees(math.atan2(*(p - na)[::-1])) + 70,
        seed=seed,
    )
    counts["mitochondria"] = len(mito)
    spots["mitochondrion"] = max((m.at for m in mito), key=lambda p: p @ np.array([0.6, 1.0]))
    if level > 1:
        k = 1 if level == 2 else 2
        lys = _bag(
            pen, room, rs, 6 * k, size("lysosome width"), "signal", 0.55, "lysosome", spots, level, 0.3, 0.35, seed=seed
        )
        if level > 2:
            grain = np.vstack([sh.Room(sh.offset(q, -0.07), 0.02).scatter(rs, 6, 0.09) for q in lys])
            pen.dots(grain, 0.06, "signal", k=0.1)
            _bag(pen, room, rs, 3, size("endosome width"), "signal", 0.85, "endosome", spots, level, 0, 0.15, seed=seed)
        _bag(
            pen,
            room,
            rs,
            4 * k,
            size("peroxisome width"),
            "plastid",
            0.45,
            "peroxisome",
            spots,
            level,
            0,
            0.1,
            seed=seed,
        )
        ves = _bag(
            pen,
            room,
            rs,
            8 * k,
            size("transport vesicle width") * 1.3,
            "protein",
            0.6,
            "vesicle",
            spots,
            level,
            0,
            0.2,
            near=hub,
            reach=1.7,
            margin=0.04,
            seed=seed,
        )
        counts["vesicles"] = len(ves)
        dots = room.scatter(rs, 260 if level == 2 else 900, 0.17 if level == 2 else 0.1, margin=0.05)
        pen.dots(dots, size("ribosome width"), "rna", k=0.2, least=0.55)
        if level > 2:  # the cortex: a mat of actin under the membrane
            mat = []
            ring = sh.resample(sh.offset(outline, -0.13), n=170, closed=True)
            for i in range(170):
                t = sh.TAU * rs.uniform()
                v = np.array([math.cos(t), math.sin(t)]) * rs.uniform(0.12, 0.3)
                mat.append([ring[i] - v / 2, ring[i] + v / 2])
            cut = pen.within(outline)
            cut.lines(mat, "protein", width=HAIR, k=0.35, real=size("actin filament width"), spline=False)
            spots["actin"] = ring[int(np.argmax(ring @ np.array([1.0, 0.25])))]
        seen = [q[1] for q in net if room.is_free([q[1]])]
        spots["smooth ER"] = max(seen, key=lambda p: p @ np.array([-0.3, 1.0]))
    spots["cell membrane"] = outline[int(np.argmin(outline @ np.array([0.55, 1.0])))]
    return org.part(pen, "animal cell", outline, spots, counts, tiny=("vesicle", "peroxisome"))


# ------------------------------------------------------------------------------------------------ the yeast cell
def yeast(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, bud: float = 0.52) -> Part:
    """Saccharomyces cerevisiae with a bud, cut through the middle: the wall, the nucleus, the vacuole, mitochondria and
    lipid droplets. bud is the width of the bud as a share of the width of the mother cell (0: no bud)."""
    pen = Pen(c, at, angle)
    rs = sh.rng("yeast", seed)
    w, wall = size("yeast width"), size("yeast wall")
    a, b = 0.52 * w, 0.46 * w
    t = np.linspace(0, sh.TAU, 64, endpoint=False)
    mother = np.stack([a * np.cos(t), b * np.sin(t)], axis=1) * (1 + 0.012 * sh.wobble(64, rs))[:, None]
    toward = 28.0
    outer = mother
    neck = None
    if bud:
        r, m = bud * w / 2, 0.11 * w * min(1, 2 * bud)
        ray = np.array([math.cos(math.radians(toward)), math.sin(math.radians(toward))])
        foot = sh.on_ray(mother, (0, 0), toward)
        mid = foot + ray * r * 0.93
        d = (mother - foot) @ np.array([-ray[1], ray[0]])
        front = (mother @ ray) > 0
        keep = ~(front & (np.abs(d) < m * 1.25))
        i = int(np.nonzero(keep & ~np.roll(keep, 1))[0][0])
        body = np.roll(mother, -i, axis=0)[np.roll(keep, -i)]
        g = math.degrees(math.asin(m / r))
        s = np.radians(np.linspace(toward - 180 + g + 6, toward + 180 - g - 6, 34))
        top = mid + np.stack([np.cos(s), np.sin(s)], axis=1) * r * np.array([1.05, 0.97])
        outer = sh.resample(np.vstack([body, top]), n=110, closed=True)
        outer = sh.soften(outer, 2)
        neck = (foot, ray, m, mid, r)
    spots, counts = {}, {}
    inner = sh.offset(outer, -wall)
    if level > 1:  # the scar of an earlier bud: a ring in the wall, cut twice
        scar = sh.on_ray(outer, (0, 0), 200)
        up = scar / np.hypot(*scar)
        side = np.array([-up[1], up[0]])
        for v in (-1, 1):
            q = sh.place(sh.blob(0.17, 0.1, power=1.8, n=20), scar + side * v * 0.42 - up * 0.03, 200 + 90 - 8 * v)
            pen.area(q, "wall", k=0.4 if level > 2 else 0.35, edge=FINE)
        spots["bud scar"] = scar + side * 0.42 + up * 0.03
    if level == 1:
        pen.area(outer, "wall", k=0.45, edge=LINE)
        pen.area(sh.offset(outer, -2 * wall), "membrane", k=0.9, edge=FINE)
    else:
        pen.area(outer, "wall", k=0.4 if level > 2 else 0.35, edge=FINE)
        if level > 2:  # the outer layer of the wall: a fringe of mannoproteins
            ring = sh.resample(outer, step=0.045, closed=True)
            out = sh.normals(ring, closed=True)
            pen.lines(
                [[p, p + n * 0.045] for p, n in zip(ring, out, strict=True)], "wall", width=HAIR, k=0.2, spline=False
            )
        pen.area(inner, "membrane", k=FAINT, edge=FINE, real=size("cell membrane"))
    spots["cell wall"] = sh.offset(outer, -wall / 2)[int(np.argmin(outer @ np.array([0.5, 1.0])))]
    spots["cell membrane"] = inner[int(np.argmin(inner @ np.array([1.0, 0.7])))]
    room = sh.Room(sh.offset(inner, -0.08), 0.02)
    nw = size("yeast nucleus width")
    na = np.array([0.18 * w, 0.12 * w]) if bud else np.array([0.12 * w, 0.1 * w])
    shape = sh.place(sh.blob(nw / 2, nw * 0.46, 0.03, rs, n=40), na, 20)
    vw = size("yeast vacuole width")
    va = np.array([-0.2 * w, -0.09 * w])
    vac = [sh.place(sh.blob(vw / 2, vw * 0.47, 0.04, rs), va, 30)]
    if level > 1:
        vac.append(sh.place(sh.blob(vw * 0.24, vw * 0.21, 0.05, rs), va + sh.polar_point(vw * 0.76, 98)))
    for q in [shape, *vac]:
        room.take(q, 0.05)
    # the ER lies under the membrane and round the nucleus
    if level > 1:
        ring = sh.resample(sh.offset(inner, -0.09), n=200, closed=True)
        arcs = [ring[i : i + k] for i, k in ((8, 22), (62, 26), (100, 24), (132, 14), (160, 30))]
        links = [
            np.array(
                [
                    sh.on_ray(shape, na, d),
                    sh.on_ray(shape, na, d) * 0.5 + 0.5 * sh.on_ray(sh.offset(inner, -0.09), na, d) + (0.05, 0.03),
                    sh.on_ray(sh.offset(inner, -0.09), na, d),
                ]
            )
            for d in (112, 312)
        ]
        tube = size("ER lumen") + 2 * size("cell membrane")
        pen.tubes(
            [sh.resample(q, n=9) for q in arcs] + links,
            tube,
            size("cell membrane") * (1 if level > 2 else 2),
            "membrane",
            k=0.78,
        )
        for q in [*arcs, *links]:
            room.take_line(q, tube + 0.05)
        spots["endoplasmic reticulum"] = arcs[1][13]
    org.nucleus(
        c, pen.put([(0, 0)])[0], pen.angle, level, seed=f"y{seed}", wide=nw, outline=shape, core=na + (0.42, 0.22)
    )
    spots["nucleus"] = na + (-0.35, -0.1)
    for q in vac:
        pen.area(q, "water", k=0.8, edge=FINE if level > 1 else LINE, rim=0.05 * vw, rim_k=0.62)
    if level > 2:
        pen.dots(sh.Room(sh.offset(vac[0], -0.15), 0.03).scatter(rs, 16, 0.25), 0.07, "water", k=0.3)
    spots["vacuole"] = sh.centroid(vac[0])
    mito = _mitochondria(
        c,
        pen,
        room,
        rs,
        {1: 3, 2: 5, 3: 6}[level],
        min(level, 2) if level < 3 else 3,
        longs=(0.9, 1.9),
        along=lambda p: math.degrees(math.atan2(p[1], p[0])) + 90,
        seed=f"y{seed}",
        margin=0.03,
    )
    counts["mitochondria"] = len(mito)
    if mito:
        spots["mitochondrion"] = max((m.at for m in mito), key=lambda p: abs(p[1]))
    _bag(
        pen,
        room,
        rs,
        {1: 3, 2: 5, 3: 6}[level],
        size("lipid droplet width"),
        "membrane",
        0.35,
        "lipid droplet",
        spots,
        level,
        0.35,
        0.25,
        seed=seed,
    )
    if level > 1:
        for i in range(2 if level == 2 else 4):  # pieces of the Golgi apparatus lie alone, not in stacks
            q = room.fit(
                lambda p, i=i: sh.place(sh.tube(org.spine(0.5, 40), 0.12), p, 70 * i + 20), rs, tries=100, margin=0.05
            )
            if q is not None:
                pen.area(q, "protein", k=0.55, edge=FINE)
                spots["Golgi apparatus"] = sh.centroid(q)
        if neck:  # vesicles go through the neck into the bud
            _bag(
                pen,
                room,
                rs,
                12 if level == 2 else 26,
                0.08,
                "protein",
                0.6,
                "vesicle",
                spots,
                level,
                0,
                0.1,
                near=neck[3] + neck[1] * neck[4] * 0.3,
                reach=0.5,
                margin=0.03,
                seed=seed,
            )
        dots = room.scatter(rs, 420 if level == 2 else 2600, 0.085 if level == 2 else 0.042, margin=0.02)
        pen.dots(dots, size("ribosome width"), "rna", k=0.15, least=0.5)
        counts["ribosomes"] = len(dots)
    if neck:
        spots["bud"] = sh.on_ray(outer, neck[3], 60) - (0.02, 0.04)
    return org.part(pen, "yeast cell", outer, spots, counts, tiny=("vesicle",))


# ------------------------------------------------------------------------------------------------ the plant cell
def plant_cell(
    c: Canvas,
    at=(0.0, 0.0),
    angle: float = 0.0,
    level: int = 2,
    seed: int = 0,
    chloroplasts: int = 0,
) -> Part:
    """A cell from the middle of a leaf (mesophyll), cut through the middle: the wall, one large vacuole that fills most
    of the cell, and a thin layer of cytoplasm with the nucleus and the chloroplasts. The section has the area that was
    measured for Arabidopsis; about 100 chloroplasts are in the whole cell, and a section through it cuts far fewer. The
    bags of the Golgi apparatus are drawn 2.6 times too thick."""
    pen = Pen(c, at, angle)
    rs = sh.rng("plant cell", seed)
    corners = np.array(
        [
            (-1.0, -0.42),
            (-0.5, -0.66),
            (0.42, -0.68),
            (0.98, -0.36),
            (1.02, 0.34),
            (0.5, 0.67),
            (-0.44, 0.69),
            (-1.02, 0.4),
        ]
    ) * (1 + rs.uniform(-0.03, 0.03, (8, 2)))
    outer = sh.soften(sh.resample(corners, n=88, closed=True), 14)
    k = math.sqrt(size("plant cell section") / sh.area(outer))
    outer, corners = outer * k, corners * k
    wall = size("plant wall")
    spots, counts = {}, {}
    if level > 2:  # the walls of the neighbour cells, with an air space at each corner
        for p in corners[[0, 2, 3, 5, 6]]:
            v = p / np.hypot(*p)
            tip = sh.on_ray(outer, (0, 0), math.degrees(math.atan2(v[1], v[0])))
            side = np.array([-v[1], v[0]])
            q = [
                np.stack(
                    [
                        tip + s * side * 3.6 + v * -0.45,
                        tip + s * side * 1.5 + v * 0.35,
                        tip + s * side * 0.42 + v * 1.7,
                        tip + s * side * 0.3 + v * 3.6,
                    ]
                )
                for s in (-1, 1)
            ]
            pen.lines(q, "wall", width=LINE, real=wall, k=0.35)
    pen.area(outer, "wall", k=0.3, edge=LINE if level > 1 else BOLD)
    inner = sh.offset(outer, -wall * (1 if level > 1 else 2))
    pen.area(inner, "membrane", k=FAINT, edge=FINE)
    spots["cell wall"] = sh.offset(outer, -wall / 2)[int(np.argmin(outer @ np.array([0.5, 1.0])))]
    spots["cell membrane"] = inner[int(np.argmax(inner @ np.array([-1.0, 0.25])))]
    # places along the wall: the nucleus first, then the chloroplasts
    ring = sh.resample(inner, n=400, closed=True)
    total = sh.length(ring, closed=True)
    norm = sh.normals(ring, closed=True)
    long, wide = size("chloroplast length"), size("chloroplast width")
    nw = size("plant nucleus width")
    depth = np.full(400, 0.62)
    depth = depth + 0.18 * sh.wobble(400, rs, modes=(3, 9))
    where = np.arange(400) * total / 400

    def bulge(s0, half, deep):
        d = np.abs((where - s0 + total / 2) % total - total / 2)
        x = np.clip(1 - (d / half) ** 4, 0, 1)
        return deep * np.sqrt(x)

    home = 0.62 * total  # where the nucleus lies
    depth = np.maximum(depth, bulge(home, 0.82 * nw, 0.95 * nw))
    m = chloroplasts or {1: 8, 2: 13, 3: 15}[level]
    free = total - 1.15 * nw - m * long * 1.04
    gaps = rs.dirichlet(np.full(m + 1, 3.0)) * max(free, 0.0)
    s = home + 0.575 * nw + gaps[0]
    places = []
    for i in range(m):
        s0 = (s + long * 0.52) % total
        places.append(s0)
        depth = np.maximum(depth, bulge(s0, 0.60 * long, wide + (0.75 if level > 1 else 1.0)))
        s += long * 1.04 + gaps[i + 1]
    for _ in range(3):
        depth = (np.roll(depth, 4) + np.roll(depth, -4) + 2 * depth) / 4
    vac = sh.resample(ring - norm * depth[:, None], n=170, closed=True)
    vac = sh.soften(vac, 2)
    pen.area(vac, "water", k=0.84, edge=FINE, rim=0.55 if level > 1 else 0.9, rim_k=0.74)
    spots["vacuole"] = sh.centroid(vac) + (0.05 * long, 0)

    def at_wall(s0, inward):
        i = int(s0 / total * 400) % 400
        return ring[i] - norm[i] * inward, math.degrees(math.atan2(norm[i, 1], norm[i, 0])) + 90

    nv, nt = at_wall(home, 0.50 * nw)
    if level > 2:  # a strand of cytoplasm through the vacuole
        i, j = int(home / total * 400), int((places[m // 2] + 0.62 * long) / total * 400) % 400
        a, b = ring[i] - norm[i] * 0.8 * nw, ring[j] - norm[j] * 0.45
        t = np.linspace(0, 1, 9)[:, None]
        mid = a + (b - a) * t + np.array([-(b - a)[1], (b - a)[0]]) * 0.09 * np.sin(math.pi * t)
        w = 0.55 + 1.7 * np.abs(2 * t[:, 0] - 1) ** 4
        band = np.vstack([sh.offset(mid, w / 2, closed=False), sh.offset(mid, -w / 2, closed=False)[::-1]])
        cut = pen.within(inner)
        cut.area(band, "membrane", k=FAINT, edge=None)
        for v in (0.5, -0.5):
            cut.line(sh.offset(mid, v * w, closed=False), "water", width=FINE)
        spots["strand of cytoplasm"] = mid[5]
    room = sh.Room(sh.offset(inner, -0.12), 0.06)
    room.take(vac, 0.06)
    nuc = sh.place(sh.blob(nw / 2, nw * 0.40, 0.04, rs, n=50), nv, nt)
    room.take(nuc, 0.1)
    org.nucleus(c, pen.put([(0, 0)])[0], pen.angle, level, seed=f"p{seed}", wide=nw, outline=nuc, core=nv + (0.5, 0.35))
    spots["nucleus"] = nv + (-0.25 * nw, -0.05 * nw)
    pick = None
    for i, s0 in enumerate(places):
        p, t = at_wall(s0, wide / 2 + 0.28)
        g = rs.uniform(0.92, 1.04)
        with pen.thin(0.7 if level > 1 else 0.85):
            org.chloroplast(
                c,
                pen.put([p])[0],
                pen.angle + t,
                min(level, 2),
                long=long * g,
                wide=wide * g * rs.uniform(0.9, 1.02),
                seed=f"{seed}-{i}",
            )
        room.take(sh.place(sh.blob(long / 2, wide / 2), p, t), 0.1)
        if pick is None or p[0] + p[1] > pick[0] + pick[1]:
            pick = p
    spots["chloroplast"] = pick
    counts["chloroplasts"] = m
    if level > 1:
        mito = _mitochondria(
            c,
            pen,
            room,
            rs,
            12 if level == 2 else 18,
            1 if level == 2 else 2,
            longs=(0.8, 1.5),
            along=lambda p: at_wall(_near(ring, p) * total / 400, 0)[1],
            seed=f"p{seed}",
        )
        counts["mitochondria"] = len(mito)
        if mito:
            spots["mitochondrion"] = min((v.at for v in mito), key=lambda p: p @ np.array([-0.6, 1.0]))
        for i in range(5 if level == 2 else 9):  # many small Golgi stacks, spread over the cell
            q = room.fit(
                lambda p: sh.place(sh.blob(0.5, 0.26), p, at_wall(_near(ring, p) * total / 400, 0)[1]),
                rs,
                tries=150,
                margin=0.1,
            )
            if q is not None:
                p = q.mean(axis=0)
                with pen.thin(0.5):
                    org.golgi(
                        c,
                        pen.put([p])[0],
                        pen.angle + at_wall(_near(ring, p) * total / 400, 0)[1],
                        2,
                        vesicles=False,
                        seed=f"p{seed}{i}",
                        long=0.95,
                        number=4,
                        swell=2.6,
                    )
                spots["Golgi apparatus"] = p
        dots = room.scatter(rs, 500 if level == 2 else 1800, 0.2 if level == 2 else 0.11, margin=0.06)
        pen.dots(dots, size("ribosome width"), "rna", k=0.2, least=0.5)
    if level > 1:  # plasmodesmata: channels through the wall, in groups
        lines = []
        for g in range(5 if level == 2 else 9):
            i = int((g + rs.uniform(0.2, 0.8)) * 400 / (5 if level == 2 else 9)) % 400
            for u in range(-2, 3):
                j = (i + u) % 400
                lines.append([ring[j] - norm[j] * 0.12, ring[j] + norm[j] * (wall + 0.12)])
        pen.lines(lines, "membrane", width=FINE, real=size("plasmodesma width"), spline=False)
        spots["plasmodesmata"] = max((np.mean(q, axis=0) for q in lines), key=lambda p: p @ np.array([1.0, -0.6]))
    return org.part(pen, "plant cell", outer, spots, counts)


def _near(ring, p) -> int:
    return int(np.argmin(np.hypot(*(ring - p).T)))
