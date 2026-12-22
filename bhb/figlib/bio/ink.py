"""The hand of the kit: a pen that draws shapes in the colours of things, the record of a part, the scale bar and the
labels with their leader lines.

The unit of a canvas is the micrometre. A part drawn by the kit is at its true size, so two parts on one canvas compare
by eye, and scale_bar() is right for all of them. Panels of a figure that show parts of very different sizes take
share=False, and each panel gets its own scale bar.

A colour is a family of style.BIO: dna, rna, protein, membrane, energy, water, signal, plastid, wall. An area has a
light tint of its family and an outline in the full colour. A rim is a darker band inside the outline, wider on the
lower right side, as if light came from the upper left; it gives an outline some depth without a gradient.
"""

from __future__ import annotations

import json
import os
from contextlib import contextmanager
from dataclasses import dataclass, field

import numpy as np

from ..tikz import FILL, MARK, PT, SIZES, Canvas, tint
from . import shape as sh

RING = 2.6                                        # the radius in points of the ring round a tiny thing
HAIR, FINE, LINE, BOLD = 0.25, 0.4, 0.6, 0.9      # line widths in points
SOLID, STRONG, MID, SOFT, PALE, FAINT = 0.0, 0.35, 0.55, 0.72, 0.84, 0.93      # tints: the share of white


@dataclass
class Part:
    """What a drawing function gives back: the name, the outline, the true size (longest and shortest width, in
    micrometres) and the places that a label can point at, by the English name of the label."""
    name: str
    outline: np.ndarray
    spots: dict[str, np.ndarray] = field(default_factory=dict)
    counts: dict[str, int] = field(default_factory=dict)      # how many of each small part were drawn
    tiny: frozenset[str] = frozenset()      # the spots of things that a dot would hide: callouts puts a ring round them

    @property
    def size(self) -> tuple[float, float]:
        return sh.spans(self.outline)

    @property
    def box(self) -> tuple[float, float, float, float]:
        return sh.box(self.outline)

    @property
    def centre(self) -> np.ndarray:
        x0, x1, y0, y1 = self.box
        return np.array([(x0 + x1) / 2, (y0 + y1) / 2])


class Pen:
    """A canvas with a place: shapes are given in the axes of the part, and the pen turns and moves them."""

    def __init__(self, c: Canvas, at=(0.0, 0.0), angle: float = 0.0, mirror: bool = False, layer: int = FILL):
        self.c, self.at, self.angle, self.mirror, self.layer = c, np.asarray(at, float), angle, mirror, layer
        self.clip = None

    def put(self, pts) -> np.ndarray:
        return sh.place(pts, self.at, self.angle, mirror=self.mirror)

    @contextmanager
    def thin(self, weight: float):
        """Within this block all lines on the canvas are thinner by the factor: small parts in a whole cell."""
        old = getattr(self.c, "bio_weight", 1.0)
        self.c.bio_weight = old * weight
        try:
            yield
        finally:
            self.c.bio_weight = old

    def within(self, outline) -> Pen:
        """A pen of the same place whose shapes are cut by the outline."""
        p = Pen(self.c, self.at, self.angle, self.mirror, self.layer)
        p.clip = None if outline is None else self.put(outline)
        return p

    def area(self, pts, fam: str, k: float = SOFT, edge: float | None = LINE, edge_k: float = SOLID,
             real: float | None = None, rim: float = 0.0, rim_k: float | None = None, spline: bool = True):
        """A filled outline. edge is the width of the line in points (None: no line), real its true width in
        micrometres, rim the depth of the shaded band inside the outline in micrometres."""
        ink = None if edge is None else tint(fam, edge_k)
        q = self.put(pts)
        if self.clip is not None and not spline:      # a path cannot be cut, but a set of shapes can
            self.many([pts], fam, k, edge, edge_k, spline=False)
            return
        draw = self.c.spline if spline else self.c.path
        if not rim:
            draw(q, color=ink, width=self._w(edge), closed=True, fill=tint(fam, k), layer=self.layer,
                 **self._cut(), **({"real": real} if spline else {}))
            return
        draw(q, color=None, closed=True, fill=tint(fam, max(k - 0.16, 0) if rim_k is None else rim_k),
             layer=self.layer, **self._cut())
        self.c.spline(self.light(q, rim), color=None, closed=True, fill=tint(fam, k), layer=self.layer, **self._cut())
        if edge is not None:
            draw(q, color=ink, width=self._w(edge), closed=True, layer=self.layer, **self._cut(),
                 **({"real": real} if spline else {}))

    @staticmethod
    def light(q, rim: float) -> np.ndarray:
        """The lit part of an outline: the outline made smaller by the rim and moved a little to the upper left."""
        w, h = np.ptp(q, axis=0)
        n = sh.normals(q, closed=True)
        d = rim * (1 + 0.75 * (n @ np.array([0.707, -0.707])))
        r = q - n * np.minimum(d, 0.3 * min(w, h))[:, None]
        return sh.soften(r, 2)

    def _w(self, width: float | None) -> float:
        """A line width in points, made thinner inside thin()."""
        return (width or 0) * getattr(self.c, "bio_weight", 1.0)

    def _cut(self) -> dict:
        return {} if self.clip is None else {"clip": self.clip}

    def line(self, pts, fam: str, width: float = FINE, k: float = SOLID, real: float | None = None,
             closed: bool = False, **kw):
        self.c.spline(self.put(pts), color=tint(fam, k), width=self._w(width), real=real, closed=closed,
                      layer=self.layer, cap=kw.pop("cap", "round"), **self._cut(), **kw)

    def many(self, outlines, fam: str, k: float = SOFT, edge: float | None = FINE, edge_k: float = SOLID,
             spline: bool = True, real: float | None = None):
        """Many filled outlines of one style, as one path."""
        self.c.shapes([self.put(q) for q in outlines], color=None if edge is None else tint(fam, edge_k),
                      width=self._w(edge), fill=tint(fam, k), layer=self.layer, spline=spline, real=real, **self._cut())

    def lines(self, curves, fam: str, width: float = FINE, k: float = SOLID, real: float | None = None,
              spline: bool = True):
        """Many open curves of one style, as one path."""
        curves = [self.put(q) for q in curves]
        for i in range(0, len(curves), 150):
            self.c.shapes(curves[i:i + 150], color=tint(fam, k), width=self._w(width), closed=False, layer=self.layer,
                          spline=spline, real=real, cap="round", **self._cut())

    def dots(self, pts, size: float, fam: str, k: float = SOLID, least: float = 0.35):
        """Round dots of the true diameter `size` (never less than `least` points on the page)."""
        if len(pts):
            self.c.stipple(self.put(pts), size, color=tint(fam, k), layer=self.layer, least=least, **self._cut())

    def tubes(self, curves, wide: float, wall: float, fam: str = "membrane", k: float = PALE, edge_k: float = SOLID,
              least: float = 0.3):
        """Tubes and sheets of a membrane, seen in section: curves is a list of centre lines, wide the width outside
        and wall the thickness of the membrane. The insides run into each other where two tubes meet, because the
        whole outside is drawn first and the whole inside after it."""
        curves = [np.asarray(q, float) for q in curves]
        self.lines(curves, fam, width=3 * least, k=edge_k, real=wide)
        self.lines(curves, fam, width=least, k=k, real=max(wide - 2 * wall, 0.2 * wide))

    def molecule(self, name: str, at=(0.0, 0.0), angle: float = 0.0, k: float = SOFT, level: int = 2,
                 colours: dict | None = None, edge: float = FINE) -> np.ndarray:
        """A protein or a ribosome from data/outlines.json, at true size. colours maps the start of the name of a
        part to (family, tint). Gives back the outline."""
        d = outlines()[name]

        def f(o):
            q = np.asarray(o, float) * 1e-4
            return sh.place(q, at, angle)
        sil = [f(o) for o in d["silhouette"]]
        fams = list({v[0]: 0 for v in (colours or {}).values()}) or ["protein"]
        self.many(sil, fams[0], k=k, edge=2 * edge if level > 1 else edge)
        if level > 1:
            for i, p in enumerate(d["parts"]):
                fam, kk = next((v for s, v in (colours or {}).items() if p["name"].startswith(s)),
                               (fams[0], k + (0.0, 0.1, -0.08, 0.05)[i % 4]))
                self.many([f(o) for o in p["outlines"]], fam, k=kk, edge=0.7 * edge)
        if level > 2:
            for o in d["hollows"]:
                q = f(o)
                self.c.spline(self.put(q), color=None, closed=True, fill="black", opacity=0.11, layer=self.layer)
        return max(sil, key=lambda q: abs(sh.area(q)))


_DATA: dict[str, dict] = {}


def outlines() -> dict[str, dict]:
    """The outlines that scripts/trace_protein.py made from coordinates; the unit of the file is 0.1 nm."""
    if not _DATA:
        with open(os.path.join(os.path.dirname(__file__), "data", "outlines.json"), encoding="utf-8") as f:
            _DATA.update(json.load(f))
    return _DATA


# ------------------------------------------------------------------------------------------------ scale and labels
def length_text(um: float) -> str:
    """A length in the unit that suits it: 200 nm, 5 µm, 2 mm, 1.7 m."""
    for unit, k in (("m", 1e6), ("cm", 1e4), ("mm", 1e3), ("µm", 1.0)):
        if um >= k * (1 - 1e-9):
            return f"{um / k:g} {unit}"
    return f"{um * 1000:g} nm"


def scale_bar(c: Canvas, at, long: float, pos: str = "below", text: str = "") -> tuple[np.ndarray, np.ndarray]:
    """A scale bar of the length `long` (micrometres) with its left end at `at`, and its length in words, which stands
    below the bar, above it, or on its left or right."""
    p = np.asarray(at, float)
    q = p + (long, 0)
    c.path([p, q], color="ink", width=1.6, layer=MARK)
    foot = {"left": p, "right": q}.get(pos, (p + q) / 2)
    c.label(foot, text or length_text(long), pos=pos, math=False, gap=2.4)
    return p, q


def not_to_scale(c: Canvas, at, pos: str = "below"):
    """The note that a drawing with parts of a changed size must carry."""
    c.label(at, r"\itshape not to scale", pos=pos, math=False, color="muted")


def callouts(c: Canvas, spots: Part | dict, size: tuple[float, float], sides: dict | None = None, gap: float = 11.0,
             box=None, apart: float = 1.32, scale: float = 0.0, tiny=()):
    """Labels in a column on the left and on the right of the drawing, each with a thin line to its spot. spots is a
    Part, or a dict from the text of a label to its point; the line ends in a dot, or for the names in `tiny` in a
    ring round the thing, which a dot would hide. size is the size in inches of the figure (of the panel) that the
    drawing fills, which fixes how far apart the labels must be. sides={"nucleus": "left"} fixes the side of a label.
    The lines of one side never cross each other. box is the box (x0, x1, y0, y1) that the columns stand beside (all
    that is drawn), and scale (cm for one unit) replaces the scale that the function works out."""
    sides = dict(sides or {})
    if isinstance(spots, Part):
        spots, tiny = spots.spots, spots.tiny
    spots = {k: np.asarray(v, float) for k, v in spots.items() if v is not None}
    x0, x1, y0, y1 = box or c.bbox()
    mid = (x0 + x1) / 2
    free = sorted((k for k in spots if k not in sides), key=lambda k: spots[k][0])
    for k in free:
        sides[k] = "left" if spots[k][0] < mid else "right"
    while free:      # even out the columns with the labels nearest to the middle
        n = {s: [k for k in spots if sides[k] == s] for s in ("left", "right")}
        big, small = ("left", "right") if len(n["left"]) > len(n["right"]) else ("right", "left")
        move = [k for k in free if sides[k] == big]
        if len(n[big]) - len(n[small]) < 2 or not move:
            break
        sides[min(move, key=lambda k: abs(spots[k][0] - mid))] = small
    items = {}
    for k, p in spots.items():
        halo = c.path([p, p], color="white", width=1.5, layer=MARK)
        line = c.path([p, p], color="ink", width=0.45, layer=MARK)
        rings = []
        if k in tiny:
            rings = [c.path([p, p], color=col, width=w, closed=True, layer=MARK) for col, w in (("white", 1.3),
                                                                                                ("ink", 0.45))]
        else:
            c._add(MARK, "dot", p=p, color="white", hollow=False, r=1.6)
            c._add(MARK, "dot", p=p, color="ink", hollow=False, r=1.0)
        c.text(p, k, pos=sides[k], gap=1.5)
        items[k] = (halo, line, c.items[-1], rings)
    for _ in range(5):
        s = scale or c.scale_for(*size)[0]
        for side, x, d in (("left", x0, -1), ("right", x1, 1)):
            keys = sorted((k for k in spots if sides[k] == side), key=lambda k: -spots[k][1])
            if not keys:
                continue
            step = apart * SIZES["small"] * PT / s
            ys = _spread([spots[k][1] for k in keys], step, y0 + step / 2, y1 - step / 2)
            col = x + d * gap * PT / s
            for _ in range(len(keys) ** 2):      # swap two labels whose lines cross
                for i in range(len(keys) - 1):
                    a, b = spots[keys[i]], spots[keys[i + 1]]
                    if _cross((col, ys[i]), a, (col, ys[i + 1]), b):
                        keys[i], keys[i + 1] = keys[i + 1], keys[i]
                        break
                else:
                    break
            for k, y in zip(keys, ys, strict=True):
                halo, line, lab, rings = items[k]
                lab["p"] = np.array([col, y])
                way = spots[k] - (col, y)
                end = spots[k] - way / np.hypot(*way) * (RING * PT / s if rings else 0)
                halo["pts"] = line["pts"] = np.array([[col, y], end])
                for it in rings:
                    it["pts"] = spots[k] + RING * PT / s * np.array([sh.polar_point(1, 15 * a) for a in range(24)])
    return sides


def _spread(want: list[float], step: float, lo: float, hi: float) -> list[float]:
    """Heights as near as they can be to the wanted ones (from the top down), at least `step` apart, in [lo, hi] when
    there is room."""
    n = len(want)
    if (n - 1) * step > hi - lo:
        m = (lo + hi) / 2
        lo, hi = m - (n - 1) * step / 2, m + (n - 1) * step / 2
    groups = []      # (the mean of y + i step, number)
    for i, y in enumerate(want):
        y = min(max(y, lo), hi)
        groups.append([y + i * step, 1])
        while len(groups) > 1 and groups[-2][0] < groups[-1][0]:
            a, b = groups[-2], groups.pop()
            groups[-1] = [(a[0] * a[1] + b[0] * b[1]) / (a[1] + b[1]), a[1] + b[1]]
    out = [g[0] for g in groups for _ in range(g[1])]
    out = [min(max(v, lo + (n - 1) * step), hi) for v in out]
    return [v - i * step for i, v in enumerate(out)]


def _cross(p, q, r, s) -> bool:
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0
