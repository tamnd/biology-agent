"""Shapes with the look of living things: closed outlines that are a little uneven, bent tubes, tangles of thread, and
the packing of parts in the room that is left in a cell.

Everything here is geometry on numpy arrays: a curve is an array of points (n, 2), and a closed outline goes
counterclockwise and does not repeat its first point. The unit is the micrometre, as in the whole kit. An uneven shape
comes from rng(), a random generator with a fixed seed made from words, so the same input gives the same shape on each
computer.
"""

from __future__ import annotations

import math
import zlib

import numpy as np

NM = 1e-3      # a nanometre in the unit of the kit, the micrometre
TAU = 2 * math.pi


def rng(*key) -> np.random.RandomState:
    """A random generator with a seed made from the words of the key: rng("golgi", 3)."""
    return np.random.RandomState(zlib.crc32("|".join(str(k) for k in key).encode()))


# ------------------------------------------------------------------------------------------------ curves
def steps(pts, closed: bool = False) -> np.ndarray:
    """The length along the curve at each point; of a closed curve with the way back to the first point."""
    p = np.asarray(pts, float)
    if closed:
        p = np.vstack([p, p[:1]])
    return np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])


def length(pts, closed: bool = False) -> float:
    return float(steps(pts, closed)[-1])


def resample(pts, n: int = 0, step: float = 0.0, closed: bool = False) -> np.ndarray:
    """n points at equal steps along the curve, or as many as steps of about `step` need."""
    p = np.asarray(pts, float)
    s = steps(p, closed)
    if not n:
        n = max(4, int(round(s[-1] / step)) + (0 if closed else 1))
    t = np.linspace(0, s[-1], n, endpoint=not closed)
    q = np.vstack([p, p[:1]]) if closed else p
    return np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], axis=1)


def tangents(pts, closed: bool = False) -> np.ndarray:
    p = np.asarray(pts, float)
    if closed:
        d = np.roll(p, -1, axis=0) - np.roll(p, 1, axis=0)
    else:
        d = np.gradient(p, axis=0)
    return d / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-12)[:, None]


def normals(pts, closed: bool = False) -> np.ndarray:
    """The unit normals on the right of the curve: out of a closed outline (it goes counterclockwise)."""
    t = tangents(pts, closed)
    return np.stack([t[:, 1], -t[:, 0]], axis=1)


def offset(pts, d, closed: bool = True) -> np.ndarray:
    """The curve moved by d along its normals: d > 0 makes a closed outline larger. d may be an array."""
    p = np.asarray(pts, float)
    return p + normals(p, closed) * np.asarray(d, float).reshape(-1, 1)


def soften(pts, passes: int = 1, closed: bool = True) -> np.ndarray:
    """The curve with its corners worn down: each point moves to the mean of itself and its neighbours."""
    p = np.asarray(pts, float).copy()
    for _ in range(passes):
        q = (np.roll(p, 1, axis=0) + 2 * p + np.roll(p, -1, axis=0)) / 4
        if not closed:
            q[0], q[-1] = p[0], p[-1]
        p = q
    return p


def spline(pts, n: int = 8, closed: bool = False) -> np.ndarray:
    """A smooth curve through the points (Catmull-Rom), n steps between two points."""
    p = np.asarray(pts, float)
    q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    out = np.vstack(out)
    return out if closed else np.vstack([out, p[-1:]])


def place(pts, at=(0.0, 0.0), angle: float = 0.0, scale: float = 1.0, mirror: bool = False) -> np.ndarray:
    """The points mirrored (left to right), scaled, turned by the angle in degrees, and moved to `at`."""
    p = np.asarray(pts, float) * scale
    if mirror:
        p = p * (-1, 1)
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    return np.stack([p[..., 0] * c - p[..., 1] * s, p[..., 0] * s + p[..., 1] * c], axis=-1) + np.asarray(at, float)


# ------------------------------------------------------------------------------------------------ outlines
def wobble(n: int, rs, modes=(2, 6), decay: float = 1.0) -> np.ndarray:
    """A smooth periodic noise at n places, of the size 1 (its largest value)."""
    t = np.linspace(0, TAU, n, endpoint=False)
    y = np.zeros(n)
    for k in range(modes[0], modes[1] + 1):
        y += rs.normal() * np.cos(k * t + rs.uniform(0, TAU)) / k**decay
    return y / max(np.abs(y).max(), 1e-12)


def blob(a: float, b: float = 0.0, rough: float = 0.05, rs=None, n: int = 48, modes=(2, 6), power: float = 2.0,
         decay: float = 1.0) -> np.ndarray:
    """An uneven ellipse with the half axes a and b. rough is the depth of the uneven part as a share of the radius.
    power > 2 makes it more like a box with round corners."""
    b = b or a
    t = np.linspace(0, TAU, n, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    r = (np.abs(c / a) ** power + np.abs(s / b) ** power) ** (-1 / power)
    if rough and rs is not None:
        r = r * (1 + rough * wobble(n, rs, modes, decay))
    return np.stack([r * c, r * s], axis=1)


def capsule(long: float, wide: float, n: int = 40) -> np.ndarray:
    """A rod with round ends, with its axis on the x axis."""
    r, h = wide / 2, max(long - wide, 0) / 2
    t = np.linspace(-math.pi / 2, math.pi / 2, max(n // 4, 6))
    right = np.stack([h + r * np.cos(t), r * np.sin(t)], axis=1)
    return resample(np.vstack([right, -right]), n=n, closed=True)


def tube(line, wide, n: int = 0, taper: float = 1.0) -> np.ndarray:
    """The outline of a tube of the width `wide` round the curve, with round ends. wide may be an array along it."""
    p = np.asarray(line, float)
    w = np.broadcast_to(np.asarray(wide, float) / 2, (len(p),)).copy()
    nr = normals(p)
    t = tangents(p)
    a = np.linspace(-math.pi / 2, math.pi / 2, 7)[1:-1]
    end = [p[-1] + w[-1] * (taper * math.cos(x) * t[-1] - math.sin(x) * nr[-1]) for x in a]
    start = [p[0] + w[0] * (-taper * math.cos(x) * t[0] + math.sin(x) * nr[0]) for x in a]
    out = np.vstack([p + nr * w[:, None], end, (p - nr * w[:, None])[::-1], start])
    return resample(out, n=n, closed=True) if n else out


def bend(pts, line) -> np.ndarray:
    """Points drawn along a straight axis (x along it from 0, y across it to the left) put along the curve."""
    line = np.asarray(line, float)
    s = steps(line)
    p = np.asarray(pts, float)
    x = np.clip(p[:, 0], 0, s[-1])
    over = p[:, 0] - x
    c = np.stack([np.interp(x, s, line[:, k]) for k in (0, 1)], axis=1)
    t = tangents(line)
    tx = np.stack([np.interp(x, s, t[:, k]) for k in (0, 1)], axis=1)
    tx /= np.hypot(tx[:, 0], tx[:, 1])[:, None]
    return c + tx * over[:, None] + np.stack([-tx[:, 1], tx[:, 0]], axis=1) * p[:, 1:2]

# ------------------------------------------------------------------------------------------------ joining
def union(outlines, grain: float, blend: float = 2.0, n: int = 0, step: float = 0.0, holes=()) -> np.ndarray:
    """One smooth outline round shapes that overlap: a body and its legs. The shapes go on a grid of squares of the
    size `grain`, the grid is blurred over `blend` squares, and the outline follows the half value, so a sharp corner
    between two shapes becomes a round one. The largest piece counts. holes are outlines that are cut out."""
    from PIL import Image, ImageDraw

    many = [np.asarray(q, float) for q in outlines]
    x0, x1, y0, y1 = box(np.vstack(many))
    pad = int(3 * blend) + 3
    o = np.array([x0, y0]) - pad * grain
    wide, high = int((x1 - x0) / grain) + 2 * pad, int((y1 - y0) / grain) + 2 * pad
    fine = 2      # squares of the mask in one square of the grid, in each direction
    im = Image.new("L", (wide * fine, high * fine))
    pen = ImageDraw.Draw(im)
    for shapes, v in ((many, 255), (holes, 0)):
        for q in shapes:
            q = (np.asarray(q, float) - o) / grain * fine
            pen.polygon([tuple(p) for p in np.round(q, 3).tolist()], fill=v)
    m = (np.array(im) > 0).reshape(high, fine, wide, fine).mean(axis=(1, 3))
    k = np.exp(-0.5 * (np.arange(-pad + 1, pad) / max(blend, 1e-6)) ** 2)
    k /= k.sum()
    for axis in (0, 1):
        m = np.apply_along_axis(np.convolve, axis, m, k, mode="same")
    rings = _level_lines(m, 0.5)
    q = max(rings, key=lambda r: abs(area(r)))
    q = (q + 0.5) * grain + o
    if area(q) < 0:
        q = q[::-1]
    return resample(q, n=n, step=step or 2.5 * grain, closed=True)


def _level_lines(m: np.ndarray, level: float) -> list[np.ndarray]:
    """The closed lines on which a grid of numbers has the value `level` (marching squares), as (x, y)."""
    high, wide = m.shape
    up = m >= level
    edge = {}

    def cut(a, b):      # the place between two knots of the grid
        va, vb = m[a], m[b]
        t = (level - va) / (vb - va)
        return a[1] + (b[1] - a[1]) * t, a[0] + (b[0] - a[0]) * t
    kind = up[:-1, :-1] * 1 + up[:-1, 1:] * 2 + up[1:, 1:] * 4 + up[1:, :-1] * 8
    ways = {1: ((3, 0),), 2: ((0, 1),), 3: ((3, 1),), 4: ((1, 2),), 5: ((3, 2), (1, 0)), 6: ((0, 2),), 7: ((3, 2),),
            8: ((2, 3),), 9: ((2, 0),), 10: ((0, 3), (2, 1)), 11: ((2, 1),), 12: ((1, 3),), 13: ((1, 0),),
            14: ((0, 3),)}
    for i, j in zip(*np.nonzero((kind > 0) & (kind < 15)), strict=True):
        i, j = int(i), int(j)
        # the four sides of the square: bottom, right, top, left, each as a pair of knots with a fixed order
        side = (((i, j), (i, j + 1)), ((i, j + 1), (i + 1, j + 1)), ((i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j)))
        for a, b in ways[int(kind[i, j])]:
            edge[side[a]] = side[b]
    out = []
    while edge:
        first, at = edge.popitem()
        ring = [cut(*first)]
        while at != first and at in edge:
            ring.append(cut(*at))
            at = edge.pop(at)
        if len(ring) > 3:
            out.append(np.array(ring))
    return out


# ------------------------------------------------------------------------------------------------ measures
def area(pts) -> float:
    """The area of a closed outline, positive when it goes counterclockwise."""
    x, y = np.asarray(pts, float).T
    return float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum() / 2)


def hull(pts) -> np.ndarray:
    """The convex hull, counterclockwise."""
    p = sorted(map(tuple, np.asarray(pts, float)))

    def turns(a, b, v):
        return (b[0] - a[0]) * (v[1] - a[1]) - (b[1] - a[1]) * (v[0] - a[0]) > 0

    def half(q):
        out = []
        for v in q:
            while len(out) > 1 and not turns(out[-2], out[-1], v):
                out.pop()
            out.append(v)
        return out[:-1]

    return np.array(half(p) + half(p[::-1]))


def centroid(pts) -> np.ndarray:
    x, y = np.asarray(pts, float).T
    k = x * np.roll(y, -1) - np.roll(x, -1) * y
    return np.array([((x + np.roll(x, -1)) * k).sum(), ((y + np.roll(y, -1)) * k).sum()]) / (3 * k.sum())


def box(pts) -> tuple[float, float, float, float]:
    """(x0, x1, y0, y1)."""
    p = np.asarray(pts, float).reshape(-1, 2)
    return tuple(float(v) for v in (p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()))


def spans(pts) -> tuple[float, float]:
    """The longest and the shortest width of an outline over all directions."""
    p = np.asarray(pts, float)
    t = np.linspace(0, math.pi, 180, endpoint=False)
    w = p @ np.stack([np.cos(t), np.sin(t)])
    w = w.max(axis=0) - w.min(axis=0)
    return float(w.max()), float(w.min())


def inside(poly, pts) -> np.ndarray:
    """Which of the points lie in the closed outline."""
    a = np.asarray(poly, float)
    b = np.roll(a, -1, axis=0)
    p = np.asarray(pts, float).reshape(-1, 2)
    x, y = p[:, :1], p[:, 1:]
    up = (a[:, 1] > y) != (b[:, 1] > y)
    d = np.where(b[:, 1] == a[:, 1], 1e-300, b[:, 1] - a[:, 1])
    return (up & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / d + a[:, 0])).sum(axis=1) % 2 == 1


def polar_point(r: float, deg: float) -> np.ndarray:
    """The point at the distance r from the origin in the direction deg (degrees)."""
    return np.array([r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))])


def on_outline(poly, direction: float) -> np.ndarray:
    """The point of the outline that is farthest in the direction (degrees)."""
    p = np.asarray(poly, float)
    a = math.radians(direction)
    return p[int(np.argmax(p @ np.array([math.cos(a), math.sin(a)])))]


# ------------------------------------------------------------------------------------------------ packing
def on_ray(poly, start, direction: float) -> np.ndarray:
    """The farthest point of the outline on the ray from `start` in the direction (degrees)."""
    a = np.asarray(poly, float) - np.asarray(start, float)
    b = np.roll(a, -1, axis=0)
    v = polar_point(1.0, direction)
    n = np.array([-v[1], v[0]])
    p, q = a @ n, b @ n
    hit = np.nonzero((p <= 0) != (q <= 0))[0]
    far = max((float((a[i] + (b[i] - a[i]) * p[i] / (p[i] - q[i])) @ v) for i in hit), default=0.0)
    return np.asarray(start, float) + v * far


class Room:
    """The free room in an outline, on a grid of small squares. fit() finds a place for a shape and takes it."""

    def __init__(self, outline, cell: float, margin: float = 0.0):
        self.cell = cell
        x0, x1, y0, y1 = box(outline)
        self.o = np.array([x0, y0]) - 2 * cell
        self.shape = (int((y1 - y0) / cell) + 5, int((x1 - x0) / cell) + 5)
        self.free = self._mask(outline)
        if margin:
            self.free = ~self._grow(~self.free, margin)

    def _mask(self, outline) -> np.ndarray:
        """The squares inside an outline."""
        from PIL import Image, ImageDraw

        im = Image.new("1", (self.shape[1], self.shape[0]))
        q = (np.asarray(outline, float) - self.o) / self.cell
        ImageDraw.Draw(im).polygon([tuple(v) for v in np.round(q, 3).tolist()], fill=1, outline=1)
        return np.array(im, dtype=bool)

    def _grow(self, m, r: float) -> np.ndarray:
        """The mask with r added all round."""
        k = int(math.ceil(r / self.cell))
        out = m.copy()
        for dy in range(-k, k + 1):
            dx = int(math.sqrt(max(k * k - dy * dy, 0)))
            row = np.zeros_like(m)
            y0, y1 = max(dy, 0), m.shape[0] + min(dy, 0)
            row[y0:y1] = m[y0 - dy:y1 - dy]
            c = np.cumsum(np.pad(row, ((0, 0), (dx + 1, dx)))[:, :].astype(np.int32), axis=1)
            out |= (c[:, 2 * dx + 1:] - c[:, :-2 * dx - 1]) > 0
        return out

    def index(self, pts) -> tuple[np.ndarray, np.ndarray]:
        q = np.floor((np.asarray(pts, float).reshape(-1, 2) - self.o) / self.cell).astype(int)
        return np.clip(q[:, 1], 0, self.shape[0] - 1), np.clip(q[:, 0], 0, self.shape[1] - 1)

    def take(self, outline, margin: float = 0.0):
        """Mark the outline, with a margin, as full."""
        m = self._mask(outline)
        self.free &= ~(self._grow(m, margin) if margin else m)

    def take_line(self, line, wide: float):
        """Mark a tube round a curve as full."""
        q = resample(line, step=self.cell)
        m = np.zeros(self.shape, bool)
        m[self.index(q)] = True
        self.free &= ~self._grow(m, wide / 2)

    def is_free(self, pts) -> bool:
        return bool(self.free[self.index(pts)].all())

    def spots(self, rs, n: int, near=None, reach: float = 0.0) -> np.ndarray:
        """n places in the free room at random, about `reach` round the point `near` when it is given."""
        ys, xs = np.nonzero(self.free)
        if not len(ys):
            return np.empty((0, 2))
        if near is not None:
            p = np.stack([xs, ys], axis=1) * self.cell + self.o
            w = np.exp(-((p - np.asarray(near, float)) ** 2).sum(axis=1) / (2 * reach**2))
            k = np.searchsorted(np.cumsum(w), rs.uniform(0, w.sum(), n))
        else:
            k = rs.randint(0, len(ys), n)
        k = np.minimum(k, len(ys) - 1)
        return np.stack([xs[k], ys[k]], axis=1) * self.cell + self.o + rs.uniform(0, self.cell, (n, 2))

    def fit(self, make, rs, tries: int = 60, margin: float = 0.0, near=None, reach: float = 0.0):
        """Put a shape in the free room: make(at) gives its outline at a place. The outline, or None when no try
        fits. The room it takes, with the margin, is full afterwards."""
        for at in self.spots(rs, tries, near, reach):
            q = make(at)
            if self.is_free(resample(q, step=self.cell, closed=True)):
                self.take(q, margin)
                return q
        return None

    def scatter(self, rs, n: int, apart: float, margin: float = 0.0) -> np.ndarray:
        """Up to n points in the free room, no two nearer than `apart`."""
        free = ~self._grow(~self.free, margin) if margin else self.free
        ys, xs = np.nonzero(free)
        if not len(ys):
            return np.empty((0, 2))
        seen: dict[tuple[int, int], list] = {}
        out = []
        for k in rs.randint(0, len(ys), 6 * n):
            p = np.array([xs[k], ys[k]]) * self.cell + self.o + rs.uniform(0, self.cell, 2)
            i, j = int(p[0] // apart), int(p[1] // apart)
            if all(abs(p[0] - q[0]) ** 2 + abs(p[1] - q[1]) ** 2 >= apart * apart
                   for u in (-1, 0, 1) for v in (-1, 0, 1) for q in seen.get((i + u, j + v), ())):
                seen.setdefault((i, j), []).append(p)
                out.append(p)
                if len(out) >= n:
                    break
        return np.array(out).reshape(-1, 2)


# ------------------------------------------------------------------------------------------------ threads
def thread(region, rs, total: float, step: float, turn: float = 0.55, start=None) -> np.ndarray:
    """A thread of the length `total` that wanders in the region and turns back at its edge: DNA in a nucleoid. turn
    is the size of the bend at each step in radians; the bends follow each other, so the thread makes loops."""
    region = np.asarray(region, float)
    p = np.array(centroid(region) if start is None else start, float)
    a, w = rs.uniform(0, TAU), 0.0
    out = [p.copy()]
    for _ in range(int(total / step)):
        w = 0.86 * w + rs.normal() * turn * 0.5
        for back in range(24):
            b = a + w + (back + 1) // 2 * (0.3 if back % 2 else -0.3)
            q = p + step * np.array([math.cos(b), math.sin(b)])
            if inside(region, q + 1.5 * step * np.array([math.cos(b), math.sin(b)]))[0]:
                break
        else:
            b = math.atan2(*(centroid(region) - p)[::-1])
            q = p + step * np.array([math.cos(b), math.sin(b)])
        w += 0.25 * (b - a - w)
        a, p = b, q
        out.append(p.copy())
    return np.array(out)


def mesh(pts, region) -> tuple[np.ndarray, list[tuple[int, int]]]:
    """A net of polygons with three ways at each knot, as the tubes of the ER have it: the borders between the points
    of `pts` (their Voronoi cells), as far as they are inside the region. Gives (knots, pairs of knots)."""
    p = np.asarray(pts, float)
    c = p.mean(axis=0)
    r = 40 * np.ptp(p, axis=0).max()
    q = np.vstack([p, c + (-r, -r), c + (r, -r), c + (0, r)])
    n = len(p)
    tri = {(n, n + 1, n + 2)}

    def circle(t):
        a, b, d = q[list(t)] - c
        m = 2 * np.array([b - a, d - a])
        v = np.linalg.solve(m, [b @ b - a @ a, d @ d - a @ a])
        return v + c, float(np.hypot(*(v - a)))
    rings = {t: circle(t) for t in tri}
    for i in range(n):
        bad = [t for t in tri if np.hypot(*(q[i] - rings[t][0])) < rings[t][1]]
        sides: dict[tuple[int, int], int] = {}
        for t in bad:
            for e in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2])):
                sides[e] = sides.get(e, 0) + 1
            tri.discard(t)
        for e, k in sorted(sides.items()):
            if k == 1:
                t = tuple(sorted((*e, i)))
                tri.add(t)
                rings[t] = circle(t)
    tris = sorted(tri)
    knots = np.array([rings[t][0] for t in tris])
    good = inside(region, knots)
    by: dict[tuple[int, int], list[int]] = {}
    for k, t in enumerate(tris):
        for e in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2])):
            by.setdefault(e, []).append(k)
    pairs = [tuple(v) for v in by.values() if len(v) == 2 and good[v[0]] and good[v[1]]]
    used = sorted({k for v in pairs for k in v})
    new = {k: i for i, k in enumerate(used)}
    return knots[used], sorted((new[a], new[b]) for a, b in pairs)
