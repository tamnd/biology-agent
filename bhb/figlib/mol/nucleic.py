"""DNA and RNA as a line, as a ladder and as a double helix, at true size.

The helix is computed, not drawn by hand. scripts/fit_helix.py found the axis of a real duplex (PDB 1BNA for DNA, PDB
1QC0 for RNA) and wrote the atoms of one pair of each kind in the frame of the axis to data/helix.json. One screw motion
puts pair i in its place: a turn of 360 degrees / (pairs in one turn) and a rise, both from sizes.py. The turn is
positive about the direction of the rise, so the helix is right-handed. On the page the axis goes to the right, x goes
up and y comes toward the reader: that is a rotation, so the picture keeps the hand of the molecule."""

from __future__ import annotations

import json
import math
import os
from functools import cache

import numpy as np

from ..bio import shape as sh
from ..bio.ink import FINE, HAIR, LINE, Part, Pen
from ..bio.shape import NM
from ..bio.sizes import size
from ..tikz import Canvas, tint

PAIR = {"DNA": {"A": "T", "T": "A", "G": "C", "C": "G"}, "RNA": {"A": "U", "U": "A", "G": "C", "C": "G"}}
FAMILY = {"DNA": "dna", "RNA": "rna"}
TINT = {"G": 0.40, "A": 0.56, "C": 0.74, "T": 0.88, "U": 0.88}      # purines are darker than pyrimidines
STRAND = (0.10, 0.52)                   # the tints of strand 1 and strand 2
RADIUS = {"C": 1.7, "N": 1.55, "O": 1.52, "P": 1.8}      # van der Waals radii in 0.1 nm (doi 10.1021/jp8111556)
HEAD, RAIL = 0.42 * NM, 0.13 * NM          # the length of the head of an arrow, half the width of a rail
RIBBON = 0.27 * NM                      # half the width of the ribbon of a backbone, along the axis
SAMPLE = "CGCGAATTCGCGTATACGCTGACTTGCA"


@cache
def data() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "data", "helix.json"), encoding="utf-8") as f:
        return json.load(f)


def complement(seq: str, kind: str = "DNA") -> str:
    """The other strand of a duplex, pair by pair (so it reads 3' to 5')."""
    return "".join(PAIR[kind][b] for b in seq)


def screw(kind: str) -> tuple[float, float]:
    """The turn (radians) and the rise (micrometres) from one pair to the next."""
    return math.tau / size(f"{kind} turn"), size(f"{kind} rise")


def strand_points(kind: str = "DNA", strand: int = 1, at=(0,), atom: str = "P", phase: float = 0.0) -> np.ndarray:
    """The places (x, y, z), in micrometres, of an atom (P or C1') of one strand at the pairs `at`, which may be
    fractions. z is the axis, in the direction 5' to 3' of strand 1; x, y, z are a right-handed frame."""
    r, t0, z0 = data()[kind]["strands"][atom]
    s = 1 if strand == 1 else -1
    turn, rise = screw(kind)
    i = np.asarray(at, float)
    t = math.radians(phase) + s * math.radians(t0) + turn * i
    return np.stack([r * 1e-4 * np.cos(t), r * 1e-4 * np.sin(t), s * z0 * 1e-4 + rise * i], axis=1)


def atoms(seq: str, kind: str = "DNA", phase: float = 0.0) -> list[tuple[int, int, str, np.ndarray]]:
    """All atoms of a duplex: (pair, strand, name, place)."""
    return [a for i, b in enumerate(seq) for a in _pair(kind, b, i, phase)]


def page(p) -> tuple[np.ndarray, np.ndarray]:
    """The place on the page (axis to the right, x up) and the depth (toward the reader) of points in space."""
    p = np.atleast_2d(p)
    return p[:, [2, 0]], p[:, 1]


def dna(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, form: str = "helix", pairs: int = 21,
        seq: str = "", path=None, phase: float = -72.0, letters: bool = False, ends: bool = False) -> Part:
    """Double-stranded DNA. form is "helix" (the B form), "ladder" (the pairs side by side in one plane) or "line".
    seq is strand 1 from 5' to 3'; without it a sequence of `pairs` pairs is made. A helix or a line can follow a
    curve: path is its axis. phase turns the helix about its axis, in degrees.

    Level 1 of a helix has the two backbones and the pairs as bars, level 2 the bases as plates, level 3 all atoms as
    balls. A ladder shows the bases as shapes that fit: the long purines A and G and the short pyrimidines T and C,
    with 2 bonds between A and T, and 3 between G and C. letters=True writes them, ends=True marks 5' and 3'."""
    return _draw(c, "DNA", at, angle, level, form, pairs, seq, path, phase, letters, ends)


def rna(c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, form: str = "line", pairs: int = 21,
        seq: str = "", path=None, phase: float = 90.0, letters: bool = False, ends: bool = False,
        loop: int = 0, tail: int = 0) -> Part:
    """RNA. form is "line" (one strand with its bases), "ladder" (a hairpin: a stem of pairs, a loop and a tail) or
    "helix" (the A form of double-stranded RNA). In a ladder seq is the whole strand from 5' to 3', loop the number of
    bases in the loop and tail the number of unpaired bases at the 3' end."""
    if form == "ladder":
        return _hairpin(c, at, angle, level, seq or "GGCAGAUCUUCGGAUCUGCCAAA", loop or 4, tail or (0 if seq else 3),
                        letters, ends)
    if form == "line" and level > 1:
        return _strand(c, at, angle, level, seq, pairs, path, letters, ends)
    return _draw(c, "RNA", at, angle, level, form, pairs, seq, path, phase, letters, ends)


def _draw(c, kind, at, angle, level, form, pairs, seq, path, phase, letters, ends) -> Part:
    pen = Pen(c, at, angle)
    rise = screw(kind)[1]
    if path is not None:
        pairs = max(int(sh.length(path) / rise), 2)
    if not seq:
        s = SAMPLE if kind == "DNA" else SAMPLE.replace("T", "U")
        seq = (s * (pairs // len(s) + 1))[:pairs]
    if bad := set(seq) - set(PAIR[kind]):
        raise ValueError(f"{kind} has no base {', '.join(sorted(bad))}")
    if form == "ladder":
        return _ladder(pen, kind, seq, level, letters, ends)
    if form == "line":
        return _line(pen, kind, len(seq) * rise, path, level)
    if form != "helix":
        raise ValueError(f"form is helix, ladder or line, not {form}")
    return _helix(pen, kind, seq, level, path, phase, ends)


# ------------------------------------------------------------------------------------------------ the helix
def _helix(pen: Pen, kind: str, seq: str, level: int, path, phase: float, ends: bool) -> Part:
    fam, rise, n = FAMILY[kind], screw(kind)[1], len(seq)
    long = n * rise
    shift = (rise / 2 if path is not None else (1 - n) * rise / 2)

    def put(q):
        q = np.asarray(q, float) + (shift, 0)
        return q if path is None else sh.bend(q, path)

    spots = {}
    todo = []           # (depth, draw): what lies between the back and the front of the backbones
    wide = 0.0
    front, back = [], []
    for s in (1, 2):
        i = np.linspace(-0.5, n - 0.5, 14 * n + 1)
        p, depth = page(strand_points(kind, s, i, phase=phase))
        wide = max(wide, float(np.abs(p[:, 1]).max()))
        for run in _runs(depth > 0):
            q = p[run]
            band = np.vstack([q + (RIBBON, 0), q[::-1] - (RIBBON, 0)])
            (front if depth[run].mean() > 0 else back).append((s, put(band), put(q)))
    r = wide + 0.1 * NM
    if level > 2:
        return _balls(pen, kind, seq, put, phase, long, r, spots)
    for i, b in enumerate(seq):
        bar = []
        for s, base in ((1, b), (2, PAIR[kind][b])):
            sugar = strand_points(kind, s, [i], "C1'", phase)
            # the backbone at the height of the sugar
            chain = strand_points(kind, s, [i + (sugar[0, 2] - strand_points(kind, s, [i])[0, 2]) / rise], phase=phase)
            if level == 1:
                bar.append(chain[0])
                continue
            ring = {name: x for _, k, name, x in _pair(kind, b, i, phase) if k == s and _in_base(name)}
            flat, depth = page(list(ring.values()))
            link = page([ring.get("N9", ring["N1"]), sugar[0], chain[0]])
            todo.append((link[1].mean(), "link", base, link[0]))
            plate = sh.hull(np.vstack([flat + (0.05 * NM, 0), flat - (0.05 * NM, 0)]))
            todo.append((depth.mean(), "base", base, plate))
            if i == n // 2 and s == 1:
                spots["base"] = put([flat.mean(axis=0)])[0]
        if bar:
            todo.append((page(bar)[1].mean(), "bar", b, page(bar)[0]))
            if i == n // 2:
                spots["base pair"] = put([page(bar)[0].mean(axis=0)])[0]
    edge = LINE if level == 1 else FINE
    for s, band, _q in back:
        pen.area(band, fam, k=min(STRAND[s - 1] + 0.42, 0.86), edge=edge, edge_k=0.25, spline=False)
    for _, what, base, q in sorted(todo, key=lambda t: t[0]):
        if what == "base":
            pen.area(put(q), fam, k=TINT[base], edge=HAIR, spline=False)
        else:
            pen.line(put(q), fam, width=LINE, k=0.35, real=(0.16 if what == "bar" else 0.11) * NM, cap="butt")
    for s, band, _q in front:
        pen.area(band, fam, k=STRAND[s - 1], edge=edge, edge_k=0.0, spline=False)
    mids = [(q[len(q) // 2], s) for s, _, q in front if len(q) > 20]
    if mids:
        spots["backbone"] = min(mids, key=lambda m: abs(m[0][0] - put([(0.2 * long, 0)])[0][0]))[0]
    a = put([(-rise / 2, -r)])[0], put([(-rise / 2, r)])[0]
    line = put(np.stack([np.linspace(-0.5, n - 0.5, 60) * rise, np.zeros(60)], axis=1))
    out = sh.tube(line, 2 * r) if path is not None else np.array([a[0], (-a[0][0], a[0][1]), (-a[1][0], a[1][1]), a[1]])
    if ends:
        a, b = (page(np.vstack([strand_points(kind, s, [i], phase=phase) for s in (1, 2)]))[0] for i in (-0.5, n - 0.5))
        a, b = put(a - (RIBBON, 0)), put(b + (RIBBON, 0))
        _mark_ends(pen, kind, {1: (a[0], b[0]), 2: (a[1], b[1])})
    return _part(pen, f"{kind} helix", out, spots, {"pairs": n})


def _runs(front: np.ndarray) -> list[slice]:
    """The pieces of a backbone in front of the axis and behind it; each piece begins where the last one ends."""
    cut = [0, *(np.nonzero(front[1:] != front[:-1])[0] + 1).tolist(), len(front) - 1]
    return [slice(a, b + 1) for a, b in zip(cut[:-1], cut[1:], strict=True) if b > a]


def _pair(kind, b, i, phase):
    turn, rise = screw(kind)
    t = turn * i + math.radians(phase)
    rot = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
    return [(i, k + 1, name, rot @ np.array(xyz) * 1e-4 + (0, 0, rise * i))
            for k, name, *xyz in data()[kind]["pairs"][b + PAIR[kind][b]]]


def _in_base(name: str) -> bool:
    return "'" not in name and "P" not in name


def _balls(pen, kind, seq, put, phase, long, r, spots) -> Part:
    """Each atom as a ball of its van der Waals radius, from the back to the front, lighter in front."""
    fam = FAMILY[kind]
    todo = []
    for i, b in enumerate(seq):
        for _, s, name, x in _pair(kind, b, i, phase):
            q, depth = page(x)
            element = name[0]
            base = _in_base(name)
            todo.append((float(depth[0]) + RADIUS[element] * 1e-4, base, s, q[0], RADIUS[element] * 1e-4))
    todo.sort(key=lambda t: t[0])
    top = 1.1 * NM
    for depth, base, s, q, rad in todo:
        near = (depth / top + 1) / 2                    # 0 at the back, 1 in front
        k = (0.80 if base else STRAND[s - 1] + 0.10) + 0.16 * near
        pen.c.circle(pen.put(put(q)[None])[0], rad, fill=tint(fam, min(max(k - 0.10, 0), 0.93)), width=HAIR,
                     color=tint(fam, 0.35 if base else 0.0), layer=pen.layer)
    n = len(seq)
    line = put(np.stack([np.linspace(-0.5, n - 0.5, 60) * long / n, np.zeros(60)], axis=1))
    return _part(pen, f"{kind} helix", sh.tube(line, 2 * r), spots, {"pairs": n, "atoms": len(todo)})


# ------------------------------------------------------------------------------------------------ the ladder
def _ladder(pen: Pen, kind: str, seq: str, level: int, letters: bool, ends: bool) -> Part:
    fam, rise, n = FAMILY[kind], screw(kind)[1], len(seq)
    half = data()[kind]["strands"]["P"][0] * 1e-4
    x = (np.arange(n) - (n - 1) / 2) * rise
    for i, b in enumerate(seq):
        _rung(pen, fam, x[i], half, b, PAIR[kind][b], rise, level, letters)
    a, b = x[0] - 0.55 * rise, x[-1] + 0.55 * rise
    for s, y in ((1, half), (2, -half)):
        _rail(pen, fam, [(a, y), (b, y)] if s == 1 else [(b, y), (a, y)], STRAND[s - 1])
    if ends:
        _mark_ends(pen, kind, {1: ((a, half), (b + HEAD, half)), 2: ((a - HEAD, -half), (b, -half))})
    out = np.array([(a, -half), (b, -half), (b, half), (a, half)])
    spots = {"backbone": (x[n // 3] + rise / 2, half), "base pair": (x[-2], 0.0)}
    return _part(pen, f"{kind} ladder", out, spots, {"pairs": n})


def _rail(pen: Pen, fam: str, q, k: float):
    """A backbone as a band with the head of an arrow at its 3' end."""
    q = np.asarray(q, float)
    t = (q[-1] - q[-2]) / np.hypot(*(q[-1] - q[-2]))
    m = np.array([-t[1], t[0]])
    w = RAIL
    band = np.array([q[0] + w * m, q[1] + w * m, q[1] - w * m, q[0] - w * m])
    if len(q) > 2:
        band = sh.tube(q, 2 * w, taper=0)
    head = np.array([q[-1] + 1.9 * w * m, q[-1] + HEAD * t, q[-1] - 1.9 * w * m])
    pen.area(band, fam, k=k, edge=FINE, spline=False)
    pen.area(head, fam, k=k, edge=FINE, spline=False)


def _rung(pen: Pen, fam: str, x: float, half: float, top: str, low: str, rise: float, level: int, letters: bool,
          turn=None):
    """One base pair across the ladder. The long base is a purine; the ends of A and T fit as a point and a notch, those
    of G and C as a round end and a hollow."""
    put = turn or (lambda q: q)
    w = 0.40 * rise
    inner = half - 0.13 * NM
    gap = 0.13 * NM
    if level == 1:
        for s, b in ((1, top), (-1, low)):
            m = 0.12 * half * (1 if (b in "AG") == (s > 0) else -1) * (-1)
            pen.area(put(np.array([(x - 0.24 * rise, s * inner), (x + 0.24 * rise, s * inner), (x + 0.24 * rise, m),
                                   (x - 0.24 * rise, m)])), fam, k=TINT[b], edge=FINE, spline=False)
        return
    long = top if top in "AG" else low
    s = 1 if top in "AG" else -1            # the side of the purine
    y = -s * 0.13 * half                    # where the two bases meet
    d = 0.30 * rise                         # the depth of the point or of the round end
    u = np.linspace(-1, 1, 11)
    nose = (1 - np.abs(u)) if long == "A" else np.sqrt(np.maximum(1 - u**2, 0))
    tip = np.stack([x + w * u, y - s * d * (nose - 0.5)], axis=1)
    for sign, b, move in ((s, long, s * gap / 2), (-s, low if s > 0 else top, -s * gap / 2)):
        q = np.vstack([tip + (0, move), [(x + w, sign * inner), (x - w, sign * inner)]])
        pen.area(put(q), fam, k=TINT[b], edge=FINE, spline=False)
        if letters:
            _letter(pen, put(np.array([(x, (y + sign * inner) / 2 - (0 if sign == s else sign * 0.1 * d))]))[0], b)
    bonds = 2 if long == "A" else 3
    for v in np.linspace(-0.55, 0.55, bonds):
        yy = y - s * d * (float(np.interp(v, u, nose)) - 0.5)
        pen.line(put(np.array([(x + v * w, yy - gap / 2), (x + v * w, yy + gap / 2)])), fam, width=HAIR, k=0.0)


def _letter(pen: Pen, p, text: str):
    pen.c.text(pen.put(np.asarray([p]))[0], r"\sffamily " + text)


def _mark_ends(pen: Pen, kind: str, ends: dict):
    """5' and 3' beside the ends of the strands; strand 1 runs to the right."""
    for s, (left, right) in ends.items():
        for p, d, word in ((left, 180, "5" if s == 1 else "3"), (right, 0, "3" if s == 1 else "5")):
            pen.c.label(pen.put(np.asarray([p]))[0], f"{word}'", pos=float(d + pen.angle), math=True, gap=3)


# ------------------------------------------------------------------------------------------------ RNA with one strand
def _hairpin(c, at, angle, level, seq, loop, tail, letters, ends) -> Part:
    pen, fam, rise = Pen(c, at, angle), "rna", size("RNA rise")
    half = data()["RNA"]["strands"]["P"][0] * 1e-4
    stem = (len(seq) - loop - tail) // 2
    if stem < 1 or 2 * stem + loop + tail != len(seq):
        raise ValueError(f"a strand of {len(seq)} bases is not two arms, a loop of {loop} and a tail of {tail}")
    for i in range(stem):
        a, b = seq[i], seq[2 * stem + loop - 1 - i]
        if PAIR["RNA"].get(a) != b and {a, b} != {"G", "U"}:
            raise ValueError(f"{a} and {b} at place {i + 1} of the stem do not pair")
    x = (np.arange(stem) - (stem - 1) / 2) * rise
    for i in range(stem):
        _rung(pen, fam, x[i], half, seq[i], seq[2 * stem + loop - 1 - i], rise, level, letters)
    # the loop: an arc through the ends of the stem, with one step of the chain between its bases
    step = 1.9 * rise
    x0 = x[-1] + 0.5 * rise
    r = half * 1.02
    while 2 * (math.pi - math.asin(half / r)) * r < step * (loop + 0.2):
        r *= 1.01
    m = np.array([x0 + math.sqrt(r * r - half * half), 0.0])
    a0 = math.pi - math.asin(half / r)
    t = np.linspace(a0, -a0, loop + 2)[1:-1]
    for a, b in zip(t, seq[stem:stem + loop], strict=True):
        _single(pen, m + r * sh.polar_point(1, math.degrees(a)), math.degrees(a) + 90, b, rise, level, letters)
    y = -half
    xs = x[0] - rise * (1 + 1.35 * np.arange(tail))
    for k, b in enumerate(seq[2 * stem + loop:]):
        _single(pen, (xs[k], y), 0, b, rise, level, letters)
    arc = [m + r * sh.polar_point(1, math.degrees(a)) for a in np.linspace(a0, -a0, 40)]
    left = (xs[-1] if tail else x[0]) - 0.6 * rise
    chain = np.vstack([[(x[0] - 0.55 * rise, half)], [(v, half) for v in x], arc, [(v, y) for v in x[::-1]],
                       [(left, y)]])
    _rail(pen, fam, chain, STRAND[0])
    if ends:
        for p, w in (((x[0] - 0.55 * rise, half), "5'"), ((left - HEAD, y), "3'")):
            pen.c.label(pen.put(np.asarray([p]))[0], w, pos=float(180 + pen.angle), math=True, gap=3)
    out = np.array([(left, -half), (m[0] + r, -half), (m[0] + r, half), (left, half)])
    return _part(pen, "RNA hairpin", out, {"stem": (x[stem // 2], half), "loop": m + (r, 0), "base pair": (x[1], 0)},
                 {"pairs": stem})


def _single(pen: Pen, p, angle: float, b: str, rise: float, level: int, letters: bool):
    """An unpaired base that stands on the chain, toward the inside of the loop or up from the tail."""
    w, h = 0.40 * rise, (0.88 if b in "AG" else 0.62) * NM
    q = [(-w, 0.13 * NM), (w, 0.13 * NM), (w, h), (0.4 * w, h + 0.3 * w), (-0.4 * w, h + 0.3 * w), (-w, h)]
    q = sh.place(q, p, angle)
    pen.area(q, "rna", k=TINT[b], edge=FINE, spline=False)
    if letters and level > 1:
        _letter(pen, sh.place([(0, h / 2 + 0.08 * NM)], p, angle)[0], b)


def _strand(c, at, angle, level, seq, n, path, letters, ends) -> Part:
    """One strand of RNA, stretched: the chain with a base at each step."""
    pen, fam = Pen(c, at, angle), "rna"
    step = size("RNA stretch")
    s = SAMPLE.replace("T", "U")
    if path is not None:
        n = max(int(sh.length(path) / step), 2)
    seq = seq or (s * (n // len(s) + 1))[:n]
    n = len(seq)
    if path is None:
        u = np.linspace(0, n * step, 12 * n)
        path = np.stack([u - n * step / 2, 0.35 * NM * np.sin(math.tau * u / (9 * step))], axis=1)
    knots = np.arange(n) * step + step / 2
    line = np.asarray(path, float)
    for p, q, b in zip(sh.bend(np.stack([knots, 0 * knots], axis=1), line),
                       sh.bend(np.stack([knots, 0 * knots + 0.01 * NM], axis=1), line), seq, strict=True):
        _single(pen, p, math.degrees(math.atan2(*(q - p)[::-1])) - 90, b, 0.45 * NM, level, letters)
    _rail(pen, fam, line, STRAND[0])
    out = sh.tube(sh.resample(line, n=60), 1.0 * NM)
    if ends:
        for p, w, d in ((line[0], "5'", 180), (line[-1] + HEAD * sh.tangents(line)[-1], "3'", 0)):
            pen.c.label(pen.put(np.asarray([p]))[0], w, pos=float(d + pen.angle), math=True, gap=3)
    spots = {"messenger RNA": line[len(line) // 2], "base": sh.bend([(knots[n // 3], 0.4 * NM)], line)[0]}
    return _part(pen, "RNA", out, spots, {"bases": n})


def _line(pen: Pen, kind: str, long: float, path, level: int) -> Part:
    """The molecule as a line of its true thickness: one line, or at level 2 and 3 the two backbones that cross."""
    fam = FAMILY[kind]
    if path is None:
        x = np.linspace(-long / 2, long / 2, 40)
        path = np.stack([x, 0.03 * long * np.sin(math.tau * (x / long + 0.5) * 1.5)], axis=1)
    wide = size(f"{kind} width") if kind == "DNA" else 1.0 * NM
    line = np.asarray(path, float)
    if level == 1:
        pen.line(line, fam, width=LINE, real=wide)
    else:
        turn, rise = screw(kind)
        r = data()[kind]["strands"]["P"][0] * 1e-4
        n = int(sh.length(line) / rise)
        for s in (2, 1):
            p, _ = page(strand_points(kind, s, np.linspace(0, n, max(3 * n, 9))))
            pen.line(sh.bend(p * (1, 0.86), line), fam, width=FINE, k=STRAND[s - 1], real=0.28 * r)
    return _part(pen, f"{kind} line", sh.tube(line, wide), {kind: line[len(line) // 2]}, {})


def _part(pen: Pen, name: str, outline, spots: dict, counts: dict) -> Part:
    spots = {k: pen.put(np.asarray(v, float)) for k, v in spots.items()}
    return Part(name, pen.put(outline), spots, counts)
