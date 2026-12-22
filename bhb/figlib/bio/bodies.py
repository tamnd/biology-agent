"""Whole bodies, each at its true size: a person, a mouse, a fly, a worm, a fish, a frog, a flower and a seed.

Each outline is our own work: it is made here from points and tubes that were set by hand, and no picture was copied or
traced. The length of a body has a source in sizes.py. The proportions inside a body are a drawing choice, made to look
like the species, so do not measure a leg on a figure.

Level 1 is a silhouette for a map, a tree or a legend. Level 2 has the outer features that a reader looks for. Level 3
has more of them, and for the person and the worm it shows the organs inside. The animals that are seen from the side
look to the left; mirror=True turns them round.
"""

from __future__ import annotations

import math

import numpy as np

from ..tikz import Canvas
from . import shape as sh
from .ink import BOLD, FINE, HAIR, LINE, MID, SOFT, SOLID, STRONG, Part, Pen
from .organelles import part
from .sizes import size

SKIN = "membrane"      # the brown family: skin, fur, chitin


def _line(*pts, n: int = 12) -> np.ndarray:
    """A smooth curve through a few points set by hand."""
    return sh.spline(np.array(pts, float), n=n)


def _limb(pts, wide, n: int = 10, taper: float = 1.0) -> np.ndarray:
    """A tube through a few points with a width at each of them."""
    p = np.array(pts, float)
    w = np.interp(np.linspace(0, len(p) - 1, (len(p) - 1) * n + 1), np.arange(len(p)), np.asarray(wide, float))
    w = sh.soften(np.stack([w, w], axis=1), 3 * n // 2, closed=False)[:, 0]
    return sh.tube(sh.spline(p, n=n), w, taper=taper)


def _both(half) -> np.ndarray:
    """A closed outline from its right half, given from the top down, as a mirror image on the left."""
    p = np.array(half, float)
    return np.vstack([p, p[::-1] * (-1, 1)])[::-1]


def _round(half) -> np.ndarray:
    """The same with a smooth curve through the points."""
    return sh.spline(_both(half)[:-1], 5, closed=True)


def _flip(q) -> np.ndarray:
    """The mirror image of an outline, still counterclockwise."""
    return (np.asarray(q, float) * (-1, 1))[::-1]


# ------------------------------------------------------------------------------------------------ the person
def person(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, mirror: bool = False, long: float = 0.0
) -> Part:
    """A grown person who stands, seen from the front, 1.7 m tall. Level 3 shows the main organs of the chest and the
    belly and the brain; the heart points to the left side of the person, which is the right side of the picture."""
    s = (long or size("person height")) / 100
    pen = Pen(c, at, angle, mirror)
    head = _both([(0, 100), (2.2, 99.6), (4.0, 98), (4.7, 95.2), (4.75, 92.8), (4.3, 90.2), (3.1, 87.8), (1.5, 86.6),
                  (0, 86.4)])
    ear = sh.place(sh.blob(0.75, 1.55), (4.95, 92.6), -8)
    trunk = _both([(0, 90), (2.6, 88), (2.75, 85), (3.4, 83.6), (6.6, 82.5), (9.6, 81.4), (11.4, 78), (10.6, 74.2),
                   (9.6, 70), (8.7, 65), (8.2, 61), (8.6, 56.5), (9.2, 52), (9.3, 47.5), (8.9, 40), (7.9, 32),
                   (7.2, 28.0), (7.3, 23), (6.9, 17), (5.5, 9), (4.9, 5), (5.4, 3), (6.5, 1.3), (6.3, 0.2), (3.0, 0),
                   (2.3, 1.2), (2.4, 4), (2.3, 8), (1.9, 14), (1.65, 21), (2.05, 27), (1.8, 32), (1.15, 40),
                   (0.45, 46.6), (0, 47.4)])
    arm = _limb([(10.3, 78.6), (12.4, 72), (14.3, 63), (17.0, 55), (18.6, 48.5)], [5.6, 5.0, 4.0, 3.7, 2.5])
    hand = _limb([(18.3, 49.5), (19.6, 45), (20.3, 40.6)], [2.6, 3.9, 1.7])
    thumb = _limb([(18.3, 47), (17.3, 43.6)], [1.7, 1.2])
    right = [arm, hand, thumb, ear]
    grain = 0.22
    outline = sh.union([head, sh.spline(trunk, 4, closed=True), *right, *map(_flip, right)], grain, 1.6, step=0.75)
    spots = {}
    if level == 1:
        pen.area(outline * s, SKIN, k=MID, edge=LINE)
        return part(pen, "person", outline * s, spots)
    pen.area(outline * s, SKIN, k=0.88 if level == 2 else 0.93, edge=LINE, rim=0.9 * s,
             rim_k=0.76 if level == 2 else 0.85)
    hair = _both([(0, 100.5), (2.5, 100.1), (4.5, 98.3), (5.15, 95.4), (5.0, 93.6), (4.5, 93.9), (4.15, 95.6),
                  (2.9, 97.2), (0, 97.7)])
    if level == 2:
        pen.area(hair * s, SKIN, k=0.25, edge=FINE)
        shorts = np.array([(-12, 56.2), (-4, 55.6), (4, 55.6), (12, 56.2), (12, 40.6), (4.9, 39.6), (1.5, 39.9),
                           (0.55, 46.6), (0, 47.4), (-0.55, 46.6), (-1.5, 39.9), (-4.9, 39.6), (-12, 40.6)])[::-1]
        pen.within(outline * s).area(shorts * s, "water", k=0.62, edge=FINE, spline=False)
        pen.line(outline * s, SKIN, width=LINE, closed=True)
        for m in (1, -1):
            f = np.array([m, 1])
            pen.dots(np.array([(1.75, 93.3)]) * f * s, 0.75 * s, "ink", k=0.15)
            pen.line(_line((0.9, 94.7), (1.8, 95.1), (2.7, 94.7)) * f * s, SKIN, width=FINE, k=0.2)
            # collar bone
            pen.line(_line((0.8, 80.2), (4.5, 80.6), (8.2, 81.0)) * f * s, SKIN, width=FINE, k=STRONG)
            pen.line(_line((9.3, 74.6), (9.5, 77), (10.2, 78.6)) * f * s, SKIN, width=FINE, k=STRONG)
            pen.line(_line((6.3, 29.6), (4.7, 28.0), (3.2, 29.4)) * f * s, SKIN, width=FINE, k=STRONG)      # the knee
        pen.line(_line((0.25, 92.6), (0.55, 91.2), (-0.1, 90.9)) * s, SKIN, width=FINE, k=0.2)
        pen.line(_line((-1.3, 89.25), (0, 89.05), (1.3, 89.25)) * s, "energy", width=LINE, k=0.2)
        pen.line(_line((0, 58.3), (0, 57.5)) * s, SKIN, width=LINE, k=STRONG)
        spots = {k: np.array(v) * s for k, v in {
            "head": (-2.6, 96.4), "shoulder": (10.2, 79.2), "arm": (15.0, 61.0), "hand": (19.7, 44.3),
                                                 "chest": (-5, 76),
            "belly": (-3.6, 58), "leg": (-5.6, 37), "knee": (4.8, 28.8), "foot": (-4.6, 1.6)}.items()}
    else:
        _organs(pen, s, spots)
    return part(pen, "person", outline * s, spots)


def _organs(pen: Pen, s: float, spots: dict):
    """The main organs, seen from the front, each in the colour of what it does."""
    def draw(q, fam, k=SOFT, rim=0.35, edge=FINE):
        pen.area(np.asarray(q, float) * s, fam, k=k, edge=edge, rim=rim * s)
    brain = _both([(0, 98.9), (1.9, 98.7), (3.4, 97.5), (3.95, 95.6), (3.7, 94.1), (2.4, 93.2), (0.9, 93.1), (0, 93.5)])
    draw(brain, "dna", 0.75)
    for m in (1, -1):
        f = np.array([m, 1])
        for q in (((0.7, 97.9), (1.6, 97.2), (1.2, 96.2), (2.2, 95.6)), ((2.3, 98.0), (2.6, 97.0), (3.4, 96.5)),
                  ((0.8, 95.2), (1.7, 94.6), (2.9, 94.9)), ((0.7, 94.1), (1.7, 93.8))):
            pen.line(_line(*q) * f * s, "dna", width=HAIR, k=0.1)
    pen.line(np.array([(0, 98.8), (0, 93.6)]) * s, "dna", width=HAIR)
    # the windpipe and its two branches, then the lungs over their ends
    for q in ([(0, 87), (0, 77.4)], [(0, 77.6), (-1.6, 76.2), (-3.4, 75.2)], [(0, 77.6), (1.6, 76.2), (3.4, 75.2)]):
        pen.line(_line(*q) * s, "water", width=FINE, k=SOLID, real=1.35 * s)
        pen.line(_line(*q) * s, "water", width=FINE, k=0.8, real=0.9 * s)
    right = np.array([(-1.5, 79.0), (-2.6, 81.3), (-4.2, 81.4), (-5.9, 79.4), (-7.0, 75.5), (-7.5, 70.5), (-7.3, 68.0),
                      (-5.2, 69.2), (-3.0, 70.0), (-1.7, 70.2), (-1.5, 73)])
    left = np.array([(1.5, 79.0), (1.6, 75.5), (2.3, 73.6), (3.6, 71.6), (3.9, 69.5), (5.6, 68.9), (7.3, 68.0),
                     (7.5, 70.5), (7.0, 75.5), (5.9, 79.4), (4.2, 81.4), (2.6, 81.3)])
    for q in (right, left):
        draw(q, "water", 0.8, 0.5)
    for q in ([(-7.35, 73.2), (-5, 75), (-1.6, 75.6)], [(-6.2, 69.0), (-4.8, 72), (-3.6, 75.3)],
              [(7.4, 72.0), (5.2, 75.4), (1.9, 77.4)]):
        pen.line(_line(*q) * s, "water", width=HAIR, k=0.1)
    # the diaphragm, the liver, the stomach and the gut
    for m in (1, -1):      # the kidneys lie behind the gut
        q = np.array([(5.0, 63.6), (6.0, 63.3), (6.5, 61.6), (6.1, 59.9), (5.1, 59.5), (4.6, 60.4), (4.9, 61.6),
                      (4.5, 62.8)])
        q = (q * (m, 1) - (0, 0.5 if m < 0 else 0))
        draw(q if sh.area(q) > 0 else q[::-1], "energy", 0.5, 0.25)
    big = [(-5.6, 50.8), (-5.9, 54.5), (-5.7, 58.4), (-3.2, 58.9), (0, 58.0), (3.2, 59.0), (5.9, 59.2), (6.1, 55),
           (5.7, 51.4), (3.6, 50.0), (1.2, 50.2), (0, 48.8)]
    small = [(-3.4, 57.0), (-1.2, 56.6), (1.2, 56.4), (3.6, 57.0), (3.8, 55.2), (1.4, 54.8), (-1.2, 55.0), (-3.6, 55.2),
             (-3.6, 53.4), (-1.2, 53.2), (1.2, 53.0), (3.7, 53.4), (3.4, 51.6), (1.2, 51.6), (-1.2, 51.6), (-3.2, 51.4)]
    pen.line(_line(*small) * s, "membrane", width=FINE, k=0.05, real=1.72 * s)
    pen.line(_line(*small) * s, "membrane", width=FINE, k=0.76, real=1.4 * s)
    pen.line(_line(*big) * s, "membrane", width=FINE, k=0.05, real=2.1 * s)
    pen.line(_line(*big) * s, "membrane", width=FINE, k=0.55, real=1.75 * s)
    draw([(1.2, 67.9), (3.0, 68.6), (4.9, 67.8), (5.5, 65.6), (4.6, 63.0), (2.4, 61.2), (0.2, 61.0), (-0.9, 61.8),
          (-0.4, 62.7), (1.6, 63.2), (2.5, 64.6), (1.9, 66.3)][::-1], "rna", 0.62)
    draw([(-7.3, 67.3), (-5.0, 69.0), (-1.8, 69.2), (1.6, 68.6), (3.6, 67.9), (2.4, 66.4), (0.3, 65.0), (-2.6, 63.0),
          (-5.2, 60.9), (-6.9, 60.4), (-7.5, 63.6)][::-1], "energy", 0.32)
    # the heart, a little to the left side of the body
    draw([(-1.6, 75.6), (0.3, 76.4), (2.2, 75.8), (3.4, 73.6), (3.9, 71.0), (3.2, 69.7), (1.2, 70.0), (-0.9, 71.2),
          (-2.0, 73.2)][::-1], "energy", 0.12)
    pen.line(_line((0.1, 76.0), (0.3, 78.2), (1.5, 78.5), (2.0, 76.9)) * s, "energy", width=LINE, k=0.0, real=0.8 * s)
    pen.line(_line((2.4, 75.0), (1.6, 73.2), (2.9, 70.6)) * s, "energy", width=HAIR, k=0.75)
    draw([(-1.0, 47.6), (-1.3, 48.6), (-0.9, 49.6), (0.9, 49.6), (1.3, 48.6), (1.0, 47.6)][::-1], "wall", 0.5, 0.2)
    spots |= {k: np.array(v) * s for k, v in {
        "brain": (-2.4, 96.9), "windpipe": (0, 84), "lung": (-5.2, 77.4), "heart": (0.9, 73), "liver": (-4.6, 65.6),
        "stomach": (4.1, 65.8), "kidney": (6.05, 61.7), "large intestine": (-5.85, 55),
        "small intestine": (1.6, 53.0), "bladder": (0.3, 48.5)}.items()}


# ------------------------------------------------------------------------------------------------ the mouse
def mouse(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, mirror: bool = False, long: float = 0.0
) -> Part:
    """A house mouse from the side, 86 mm from the nose to the root of the tail; the tail is about as long again."""
    s = (long or size("mouse length")) / 86
    pen = Pen(c, at, angle, mirror)
    trunk = np.array([(0, 13.4), (1.0, 15.2), (5, 18.2), (10, 21.4), (15, 24.2), (21, 26.0), (27, 27.0), (34, 30.2),
                      (43, 34.0), (53, 36.0), (63, 35.2), (72, 31.4), (79.5, 25.0), (84.5, 17.6), (86, 12.2), (83, 8.0),
                      (76, 5.6), (66, 5.2), (56, 5.6), (46, 6.4), (37, 7.2), (30, 8.4), (24, 9.8), (17, 10.4),
                      (10, 9.8),
                      (4, 10.4), (0.8, 11.8)])[::-1]
    fore = _limb([(31, 14), (29, 8), (28.6, 3.4), (27.6, 1.7)], [11, 6.4, 3.8, 3.2])
    paw = _limb([(28.8, 1.5), (24.6, 1.2), (22.4, 1.0)], [3.0, 2.6, 1.5])
    thigh = sh.place(sh.blob(13.5, 12), (70, 16.6), -20)
    shank = _limb([(77.5, 11), (78.5, 6.5), (77, 2.6)], [10, 5.4, 3.6])
    foot = _limb([(77.8, 1.9), (68, 1.5), (60.8, 1.2)], [3.2, 3.2, 1.7])
    way = np.array([(82, 12.6), (92, 7.2), (106, 3.4), (122, 2.4), (138, 5.0), (151, 10.6), (160, 13.2)])
    tail = _limb(way, [5.6, 4.2, 3.5, 3.0, 2.5, 1.9, 1.1])
    ear = sh.place(sh.blob(5.8, 7.6, power=2.2), (22.4, 29.0), -16)
    body = sh.union([sh.spline(trunk, 4, closed=True), thigh, fore, paw, shank, foot, ear], 0.45, 2.0, step=1.6)
    outline = sh.union([body, tail], 0.45, 1.4, step=1.6)
    far = [_limb([(38, 11), (37, 5), (35.6, 1.9), (31, 1.5)], [8, 4.4, 3.2, 1.9]),
           _limb([(66, 9), (61, 4.4), (56, 2.2), (47.5, 1.7)], [9, 4.6, 3.4, 1.8])]
    if level == 1:
        pen.area(sh.union([outline, far[1]], 0.45, 1.4, step=1.6) * s, SKIN, k=0.45, edge=LINE)
        return part(pen, "mouse", outline * s, {})
    for q in far:
        pen.area(q * s, SKIN, k=0.55, edge=FINE)
    back_ear = sh.place(sh.blob(4.9, 6.9), (16.9, 28.2), 8)
    pen.area(back_ear * s, SKIN, k=0.55, edge=FINE)
    pen.area(tail * s, "energy", k=0.8, edge=LINE)
    pen.area(body * s, SKIN, k=0.72, edge=LINE, rim=2.6 * s, rim_k=0.56)
    if level > 2:      # rings of scales on the tail, and the lie of the fur
        axis = sh.spline(way, 14)[12:]
        n = sh.normals(axis)
        w = np.interp(np.linspace(0, 1, len(axis)), np.linspace(0, 1, 7), [5.4, 4.2, 3.5, 3.0, 2.5, 1.9, 1.1]) * 0.42
        pen.lines([np.stack([p - v * d, p + v * d]) * s for p, v, d in zip(axis, n, w, strict=True)], "energy",
                  width=HAIR, k=0.35, spline=False)
        rs = sh.rng("mouse", seed)
        room = sh.Room(sh.offset(body, -2.4), 0.5)
        for q, r in (((9.6, 18.0), 4), ((22.4, 29), 9)):
            room.take(sh.place(sh.blob(r), q))
        fur = []
        for p in room.scatter(rs, 260, 2.7):
            a = math.radians(np.interp(p[0], [0, 25, 50, 80], [30, 14, 0, -52]) - 0.5 * (20 - p[1]) + rs.normal(0, 7))
            d = np.array([math.cos(a), math.sin(a)]) * rs.uniform(1.6, 2.6)
            fur.append(np.stack([p - d / 2, p + (0, 0.12), p + d / 2]) * s)
        pen.lines(fur, SKIN, width=HAIR, k=0.28)
    # the near leg, the ear, the eye, the nose and the whiskers
    pen.line(_line((59.2, 9.6), (57.4, 16.6), (61, 24.6), (69, 28.2), (77, 26.2)) * s, SKIN, width=FINE, k=0.2)
    pen.line(_line((36.8, 8.6), (37.6, 12.2), (36.2, 16.0)) * s, SKIN, width=FINE, k=0.2)
    pen.area(ear * s, SKIN, k=0.62, edge=LINE)
    pen.area(sh.place(sh.blob(3.9, 5.7), (22.0, 28.6), -16) * s, "energy", k=0.78, edge=None)
    pen.area(sh.place(sh.blob(1.75, 1.7), (10.4, 18.2)) * s, "ink", k=0.05, edge=FINE)
    pen.dots(np.array([(9.8, 18.8)]) * s, 0.95 * s, "ink", k=1.0)
    pen.area(sh.place(sh.blob(1.35, 1.05), (0.7, 13.7), 30) * s, "energy", k=0.35, edge=FINE)
    pen.line(_line((1.6, 11.7), (4.6, 12.2), (7.0, 11.6)) * s, SKIN, width=FINE, k=0.1)
    hairs = [[(4.4, 13.6), (0.2, 14.2 + dy / 2 + 0.7), (-5.4 + 0.12 * dy, 13.4 + dy)] for dy in (6.4, 2.6, -1.2, -4.8)]
    pen.lines([_line(*q, n=4) * s for q in hairs], "ink", width=HAIR, k=0.35)
    for x, y in ((24.4, 0.8), (26.2, 0.9), (62.6, 0.7), (64.8, 0.8)):
        pen.line(np.array([(x, y - 0.4), (x + 0.5, y + 1.2)]) * s, SKIN, width=FINE, k=0.2)
    spots = {k: np.array(v) * s for k, v in {
        "nose": (0.4, 13.8), "eye": (10.4, 18.0), "ear": (23.0, 31.0), "whiskers": (-3.4, 16.0), "tail": (122, 2.4),
        "front leg": (28.6, 5.6), "hind leg": (69, 17)}.items()}
    return part(pen, "mouse", outline * s, spots)


# ------------------------------------------------------------------------------------------------ the fly
VEINS = {      # the long veins of the wing of a fruit fly, in lengths of the wing: from the hinge to the tip
    "L2": ((0.10, 0.10), (0.35, 0.175), (0.60, 0.20), (0.83, 0.185)),
    "L3": ((0.13, 0.06), (0.35, 0.105), (0.65, 0.105), (0.985, 0.03)),
    "L4": ((0.13, 0.03), (0.35, 0.02), (0.60, 0.00), (0.975, -0.06)),
    "L5": ((0.12, 0.00), (0.30, -0.06), (0.48, -0.115), (0.63, -0.19)),
}
WING = ((0.0, 0.035), (0.10, 0.12), (0.25, 0.185), (0.45, 0.222), (0.65, 0.22), (0.83, 0.18), (0.95, 0.10), (1.0, 0.0),
        (0.965, -0.095), (0.85, -0.18), (0.68, -0.225), (0.48, -0.21), (0.30, -0.155), (0.14, -0.08), (0.03, -0.03))


def fly(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, mirror: bool = False, long: float = 0.0
) -> Part:
    """A female fruit fly, Drosophila melanogaster, from above, 2.5 mm long without the wings. The wings are a little
    open, so that the bands of the abdomen can be seen; at rest they lie one over the other."""
    s = long or size("fly length")
    pen = Pen(c, at, angle, mirror)
    head = _round([(0, 0.995), (0.06, 0.985), (0.115, 0.955), (0.13, 0.905), (0.105, 0.86), (0.05, 0.838), (0, 0.835)])
    thorax = _round([(0, 0.845), (0.07, 0.84), (0.125, 0.79), (0.152, 0.71), (0.15, 0.62), (0.115, 0.545), (0.05, 0.51),
                    (0, 0.505)])
    shield = _round([(0, 0.545), (0.06, 0.538), (0.07, 0.51), (0.045, 0.475), (0, 0.463)])
    belly = _round([(0, 0.52), (0.08, 0.50), (0.145, 0.43), (0.17, 0.33), (0.158, 0.22), (0.115, 0.115), (0.055, 0.03),
                   (0, 0.0)])
    legs = [      # hip, knee, end of the shin, foot
        ([(0.09, 0.79), (0.23, 0.87), (0.285, 0.99), (0.30, 1.10)], [0.045, 0.038, 0.02, 0.012]),
        ([(0.13, 0.68), (0.32, 0.72), (0.45, 0.61), (0.545, 0.53)], [0.045, 0.036, 0.02, 0.012]),
        ([(0.11, 0.57), (0.30, 0.50), (0.375, 0.285), (0.43, 0.12)], [0.045, 0.038, 0.02, 0.012]),
    ]
    legs = [_limb(p, w, n=8) for p, w in legs]
    wing = np.array(WING, float)
    hinge, turn, wl = np.array([0.115, 0.675]), -62, size("fly wing length") / size("fly length")

    def on_wing(q):
        return sh.place(np.array(q, float) * wl * (1, 1.0), hinge, turn)
    wings = [on_wing(wing), _flip(on_wing(wing))]
    outline = sh.union([head, thorax, shield, belly, *legs, *map(_flip, legs), *wings], 0.004, 1.2, step=0.016)
    spots = {}
    if level == 1:
        for q in (*legs, *map(_flip, legs)):
            pen.area(q * s, SKIN, k=0.2, edge=FINE)
        body = sh.union([head, thorax, shield, belly], 0.004, 1.2, step=0.016)
        pen.area(body * s, SKIN, k=0.3, edge=LINE)
        for q in wings:
            pen.area(q * s, "water", k=0.75, edge=FINE)
        for m in (1, -1):
            pen.area(sh.place(sh.blob(0.044, 0.066), (0.103 * m, 0.912), 12 * m) * s, "energy", k=0.1, edge=None)
        return part(pen, "fly", outline * s, spots)
    for q in (*legs, *map(_flip, legs)):
        pen.area(q * s, SKIN, k=0.42, edge=FINE)
    pen.area(belly * s, SKIN, k=0.68, edge=LINE, rim=0.02 * s)
    inside = pen.within(belly * s)
    for i, y in enumerate((0.40, 0.315, 0.232, 0.155, 0.088)):      # the dark hind edge of each ring
        h = 0.018 + 0.003 * i
        x = np.linspace(-0.2, 0.2, 13)
        low = np.stack([x, y - 0.035 * (1 - (x / 0.2) ** 2)], axis=1)
        inside.area(np.vstack([low, (low + (0, h))[::-1]]) * s, SKIN, k=0.12, edge=None, spline=False)
    pen.area(shield * s, SKIN, k=0.5, edge=FINE)
    pen.area(thorax * s, SKIN, k=0.55, edge=LINE, rim=0.018 * s)
    if level > 2:
        rs = sh.rng("fly", seed)
        for x in (-0.065, -0.022, 0.022, 0.065):
            pen.line(_line((x * 0.9, 0.80), (x * 1.05, 0.68), (x * 0.95, 0.56)) * s, SKIN, width=HAIR, k=0.2)
        hair = [((0.045, 0.60), 0.075), ((0.05, 0.665), 0.06), ((0.105, 0.60), 0.06), ((0.04, 0.485), 0.085),
                ((0.02, 0.47), 0.08), ((0.115, 0.75), 0.045)]
        pen.lines([_line((m * x, y), (m * (x + 0.10 * d), y - 0.55 * d), (m * (x + 0.02 * d), y - d), n=3) * s
                   for (x, y), d in hair for m in (1, -1)], "ink", width=FINE, k=0.1)
        fine = sh.Room(sh.offset(belly, -0.015), 0.004).scatter(rs, 130, 0.022)
        pen.lines([np.stack([p, p - (0, 0.016)]) * s for p in fine], "ink", width=HAIR, k=0.3, spline=False)
    pen.area(head * s, SKIN, k=0.6, edge=LINE)
    for m in (1, -1):
        eye = sh.place(sh.blob(0.044, 0.068, power=2.2), (0.103 * m, 0.912), 12 * m)
        pen.area(eye * s, "energy", k=0.12, edge=FINE, rim=0.012 * s, rim_k=0.0)
        if level > 2:
            dots = sh.Room(sh.offset(eye, -0.006), 0.002).scatter(sh.rng("eye", m), 90, 0.0105)
            pen.dots(dots * s, 0.0055 * s, "energy", k=0.55, least=0.2)
        pen.area(sh.place(sh.blob(0.013, 0.022), (0.026 * m, 0.995), -14 * m) * s, SKIN, k=0.4, edge=FINE)
        pen.line(_line((0.03 * m, 1.01), (0.06 * m, 1.045), (0.105 * m, 1.06)) * s, "ink", width=FINE, k=0.1)
        if level > 2:
            pen.lines([np.array([(m * x, y), (m * (x + u), y + v)]) * s for x, y, u, v in
                       ((0.055, 1.04, 0.0, 0.03), (0.072, 1.049, 0.008, 0.028), (0.088, 1.055, 0.01, 0.024),
                        (0.07, 1.047, 0.016, -0.018), (0.086, 1.054, 0.018, -0.016))], "ink", width=HAIR, k=0.1,
                      spline=False)
    pen.dots(np.array([(0, 0.915), (-0.014, 0.893), (0.014, 0.893)]) * s, 0.014 * s, "energy", k=0.1, least=0.5)
    for k, q in enumerate(wings):
        def side(p, k=k):
            p = on_wing(p)
            return p * (-1, 1) if k else p
        pen.c.spline(pen.put(q * s), color=None, closed=True, fill="water!22", opacity=0.72, layer=pen.layer)
        pen.line(q * s, "water", width=LINE, k=0.0, closed=True)
        pen.lines([side(_line(*v)) * s for v in VEINS.values()], "water", width=FINE, k=0.05)
        cross = [((0.40, 0.106), (0.405, 0.016)), ((0.66, -0.006), (0.60, -0.172))]
        pen.lines([side(v) * s for v in cross], "water", width=FINE, k=0.05, spline=False)
    spots = {k: np.array(v) * s for k, v in {
        "eye": (-0.11, 0.93), "antenna": (0.075, 1.052), "head": (0.035, 0.94), "thorax": (-0.05, 0.74),
        "abdomen": (0.0, 0.27), "leg": (0.40, 0.655)}.items()}
    spots["wing"] = on_wing([(0.72, 0.05)])[0] * s
    return part(pen, "fly", outline * s, spots, {"legs": 6, "wings": 2})


# ------------------------------------------------------------------------------------------------ the worm
def worm(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, mirror: bool = False, long: float = 0.0
) -> Part:
    """Caenorhabditis elegans, a grown hermaphrodite, from the side: 1.05 mm long and 62 um wide, with the head on the
    left. The body is clear, so the gut and the eggs show from outside."""
    size_l = long or size("worm length")
    wide = size("worm width") * size_l / size("worm length")
    pen = Pen(c, at, angle, mirror)
    t = np.linspace(0, 1, 90)
    a = np.array([26, -34, 40, -30, 8])      # the way of the body, in degrees, at five places
    way = np.interp(t, np.linspace(0, 1, 5), a)
    way = sh.soften(np.stack([way, way], axis=1), 60, closed=False)[:, 0]
    d = np.stack([np.cos(np.radians(way)), np.sin(np.radians(way))], axis=1) * size_l / 89
    axis = np.vstack([[0, 0], np.cumsum(d[:-1], axis=0)])
    axis -= (axis.max(axis=0) + axis.min(axis=0)) / 2
    girth = np.interp(t, [0, 0.012, 0.05, 0.12, 0.25, 0.42, 0.55, 0.70, 0.82, 0.90, 0.95, 1.0],
                      [0.16, 0.30, 0.47, 0.64, 0.84, 0.98, 1.0, 0.93, 0.74, 0.44, 0.2, 0.025]) * wide
    girth = sh.soften(np.stack([girth, girth], axis=1), 8, closed=False)[:, 0]

    def on(x, y=0.0):
        """The point at the share x of the length, y (in half widths) towards the back."""
        x = np.atleast_1d(np.asarray(x, float))
        y = np.broadcast_to(np.asarray(y, float), x.shape)
        q = np.stack([x * size_l, y * np.interp(x, t, girth) / 2], axis=1)
        return sh.bend(q, axis)

    def inner(x0, x1, half, mid=0.0, n=40, wave=0.0):
        """A closed shape along the body between two shares of the length; half is its half width, a function."""
        x = np.linspace(x0, x1, n)
        h = np.array([half(v) for v in np.linspace(0, 1, n)])
        m = mid + wave * np.sin(np.linspace(0, 5 * math.pi, n))
        return np.vstack([on(x, m - h), on(x[::-1], (m + h)[::-1])])
    outline = sh.tube(axis, girth)
    spots = {}
    if level == 1:
        pen.area(outline, SKIN, k=MID, edge=LINE)
        return part(pen, "worm", outline, spots)
    pen.area(outline, SKIN, k=0.9, edge=LINE)

    def lens(u):
        return 0.62 * min(1.0, 4 * u + 0.35, 7 * (1 - u) + 0.1)
    pen.area(inner(0.15, 0.905, lens, 0.12, wave=0.05), SKIN, k=0.6, edge=FINE, edge_k=0.3)      # the gut
    if level > 2:
        rs = sh.rng("worm", seed)
        x = rs.uniform(0.16, 0.89, 900)
        pen.dots(on(x, 0.12 + rs.uniform(-0.5, 0.5, 900) * np.interp(x, [0.16, 0.24, 0.84, 0.89], [0.5, 1, 1, 0.6])),
                 2.2, SKIN, k=0.1, least=0.28)
        pen.line(on(np.linspace(0.16, 0.93, 60), 0.12 + 0.1 * np.sin(np.linspace(0, 30, 60))), SKIN, width=FINE, k=0.85)
    # the feeding tube: a cylinder, the first bulb, a narrow part, the end bulb with its grinder
    u = np.linspace(0, 1, 60)
    tube = np.interp(u, [0, 0.08, 0.42, 0.50, 0.58, 0.66, 0.78, 0.85, 0.92, 1.0],
                     [0.3, 0.42, 0.42, 0.66, 0.62, 0.28, 0.28, 0.72, 0.72, 0.3])
    tube = sh.soften(np.stack([tube, tube], axis=1), 4, closed=False)[:, 0]
    x = 0.01 + 0.135 * u
    tube *= np.interp(x, [0, 0.05, 0.15], [1.25, 1.0, 0.86])
    pen.area(np.vstack([on(x, -tube), on(x[::-1], tube[::-1])]), "energy", k=0.62, edge=FINE)
    pen.line(on(0.01 + 0.13 * np.linspace(0, 1, 12)), "energy", width=FINE, k=0.0)
    pen.dots(on(0.129), 0.13 * wide, "energy", k=0.0, least=0.8)
    eggs = 5 if level == 2 else 8
    xs = np.linspace(0.415, 0.60, eggs)
    egg_l, egg_w = 0.75 * wide * 0.92, 0.46 * wide * 0.92
    for i, x in enumerate(xs):
        p, q = on(x, -0.36 if i % 2 else -0.22)[0], on(x + 0.01, -0.3)[0]
        turn = math.degrees(math.atan2(*(q - on(x, -0.3)[0])[::-1]))
        pen.area(sh.place(sh.blob(egg_l / 2, egg_w / 2, 0.02, sh.rng("egg", i)), p, turn + (9 if i % 2 else -9)),
                 "rna", k=0.7, edge=FINE)
        if level > 2:
            pen.dots(sh.place(np.array([(-0.17, 0), (0.17, 0)]) * egg_l, p, turn), 0.13 * wide, "dna", k=0.2)
    if level > 2:      # the two arms of the gonad, with their nuclei
        for x0, x1, m in ((0.24, 0.405, -1), (0.61, 0.79, -1)):
            pen.area(inner(x0, x1, lambda u: 0.24 * min(1, 6 * u + 0.4, 6 * (1 - u) + 0.4), 0.52 * m), "dna", k=0.82,
                     edge=FINE)
            g = np.linspace(x0 + 0.008, x1 - 0.008, 22)
            pen.dots(np.vstack([on(g, 0.52 * m + 0.11), on(g + 0.004, 0.52 * m - 0.11)]), 0.055 * wide, "dna", k=0.1,
                     least=0.6)
        spots["gonad"] = on(0.70, -0.52)[0]
    vulva = on(0.505, [-1.0])[0]
    pen.line(np.vstack([on(0.505, [-1.04]), on(0.507, [-0.72])]), SKIN, width=BOLD, k=0.0)
    spots |= {"mouth": on(0.004)[0], "pharynx": on(0.07)[0], "intestine": on(0.325, 0.3)[0], "egg": on(xs[1], -0.36)[0],
              "vulva": vulva, "tail": on(0.955)[0]}
    return part(pen, "worm", outline, spots, {"eggs": eggs})


# ------------------------------------------------------------------------------------------------ the fish
def _fin(base, tip, rays: int, curl: float = 0.0) -> tuple[np.ndarray, list[np.ndarray]]:
    """A fin between the curve of its root and the curve of its free edge, with its rays."""
    a, b = sh.resample(_line(*base), n=rays), sh.resample(_line(*tip), n=rays)
    side = np.stack([-(b - a)[:, 1], (b - a)[:, 0]], axis=1) * curl
    return np.vstack([a, b[::-1]]), [np.stack([p, (p + q) / 2 + v, q]) for p, q, v in zip(a, b, side, strict=True)]


def fish(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, mirror: bool = False, long: float = 0.0
) -> Part:
    """A zebrafish, Danio rerio, from the side, 25 mm from the snout to the root of the tail fin."""
    s = (long or size("fish length")) / 100
    pen = Pen(c, at, angle, mirror)
    trunk = np.array([(0, 2.6), (3, 5.0), (9, 8.0), (17, 10.4), (27, 12.3), (38, 13.3), (49, 13.2), (60, 11.4),
                      (72, 8.4),
                      (84, 6.1), (93, 5.5), (99, 6.2), (101.4, 3.5), (101.8, 0.2), (101.4, -3.1), (99, -5.4),
                      (93, -4.7),
                      (84, -5.2), (73, -7.6), (62, -10.6), (50, -12.6), (38, -12.8), (27, -11.4), (16, -8.6), (7, -4.4),
                      (1.6, -0.6), (-0.2, 0.8)])[::-1]
    body = sh.spline(trunk, 6, closed=True)
    back, back_rays = _fin([(56, 11.8), (64, 10.2), (71, 8.4)], [(62.5, 24.0), (71, 21.6), (78.5, 14.6)], 9, 0.05)
    vent, vent_rays = _fin([(57, -11.4), (68, -8.8), (81, -5.6)], [(62, -23.4), (74, -19.4), (87.4, -9.6)], 13, -0.05)
    tail, tail_rays = _fin([(100.5, 5.0), (101.5, 2.4), (101.8, 0), (101.5, -2.2), (100.5, -4.2)],
                           [(126.5, 14.4), (121.6, 7.6), (115.6, 0.4), (121.6, -7.0), (126.5, -14.0)], 15, 0.0)
    hip, hip_rays = _fin([(44, -12.4), (48.4, -12.2)], [(50.4, -20.2), (56.4, -16.2)], 6, 0.05)
    fins = [(back, back_rays), (vent, vent_rays), (tail, tail_rays), (hip, hip_rays)]
    outline = sh.union([body, *(q for q, _ in fins)], 0.32, 1.3, step=1.2)
    if level == 1:
        pen.area(outline * s, "dna", k=0.45, edge=LINE)
        pen.area(sh.place(sh.blob(2.5), (8.6, 3.2)) * s, "dna", k=0.95, edge=None)
        return part(pen, "fish", outline * s, {})
    for q, rays in fins:
        pen.area(q * s, "membrane", k=0.86, edge=FINE)
        if level > 2 or q is not hip:
            pen.lines([r * s for r in (rays[1:-1] if level > 2 else rays[1:-1:2])], "membrane", width=HAIR, k=0.35)
    # the stripes run on into the tail fin and the fin of the belly
    for y0, y1 in ((5.0, 12.4), (0.6, 1.6), (-3.4, -9.6)):
        q = np.array([(100.5, y0 * 0.7 + 0.5), (111, (y0 + y1) / 2 * 0.95 + 0.2),
                      (121.0, y1 * 0.95)][:3 if y0 != 0.6 else 2])
        pen.within(tail * s).line(sh.spline(q) * s, "dna", width=LINE, k=0.25, real=1.9 * s)
    for k in (0.33, 0.68):
        a, b = _line((57, -11.4), (68, -8.8), (81, -5.6)), _line((62, -23.4), (74, -19.4), (87.4, -9.6))
        pen.within(vent * s).line((a * (1 - k) + b * k) * s, "dna", width=LINE, k=0.25, real=1.7 * s)
    pen.area(body * s, "membrane", k=0.88, edge=None, rim=1.4 * s, rim_k=0.7)
    cut = pen.within(body * s)
    x = np.linspace(0, 1, 30)
    top = np.interp(26 + 76 * x, *trunk[trunk[:, 1] > 3][::-1].T)
    low = np.interp(26 + 76 * x, *trunk[(trunk[:, 1] < 0) & (trunk[:, 0] > 1)].T)
    lane = 26 + 76 * x
    for i, u in enumerate((0.95, 0.735, 0.50, 0.275, 0.10)):
        start = (0, 2, 0, 5, 14)[i]
        mid = low + (top - low) * (u + (0.02 * (1 - x) if i == 2 else 0))
        wide = np.interp(x, [0, 0.08, 0.5, 1], [0.35, 0.95, 1, 0.55]) * (1.55, 2.5, 2.7, 2.4, 1.3)[i]
        q = np.stack([lane, mid], axis=1)[start:]
        cut.area(sh.tube(q, wide[start:]) * s, "dna", k=0.12, edge=None)
    if level > 2:      # scales
        rows = []
        for i in range(9):
            for j in range(26):
                p = np.array([31 + 2.6 * j + 1.3 * (i % 2), -10.4 + 2.6 * i])
                if sh.inside(sh.offset(body, -1.6), p)[0]:
                    rows.append((p + np.array([(0.2, 1.25), (1.15, 0.0), (0.2, -1.25)])) * s)
        pen.lines(rows, "membrane", width=HAIR, k=0.3)
    pen.line(body * s, SKIN, width=LINE, closed=True)
    pen.line(_line((21.4, 8.9), (24.4, 3.6), (24.0, -2.4), (20.0, -7.6), (15.4, -8.2)) * s, SKIN, width=FINE, k=0.05)
    chest, chest_rays = _fin([(25.2, -2.2), (25.0, -5.6)], [(39.0, -4.2), (34.4, -11.2)], 6, 0.03)
    pen.area(chest * s, "membrane", k=0.93, edge=FINE)
    pen.lines([r * s for r in chest_rays[1:-1]], "membrane", width=HAIR, k=0.35)
    pen.area(sh.place(sh.blob(3.5), (9.6, 3.0)) * s, "rna", k=0.72, edge=FINE)
    pen.area(sh.place(sh.blob(2.0), (9.6, 3.0)) * s, "ink", k=0.05, edge=None)
    pen.dots(np.array([(8.9, 3.7)]) * s, 0.95 * s, "ink", k=1.0)
    pen.line(_line((0.0, 1.5), (2.4, 0.6), (4.2, -1.0)) * s, SKIN, width=FINE, k=0.05)
    if level > 2:
        pen.lines([_line((1.6, -0.6), (1.4, -4.0), (3.4, -6.4)) * s, _line((3.4, -2.0), (4.4, -6.2), (8.2, -9.6)) * s],
                  SKIN, width=FINE, k=0.05)
    spots = {k: np.array(v, float) * s for k, v in {
        "eye": (9.6, 3.0), "mouth": (0.4, 1.4), "gill cover": (21.6, 1.0), "scale": (45.0, 2.4), "stripe": (52.0, 7.2),
        "back fin": (67.5, 17.2), "tail fin": (116.5, 5.0), "anal fin": (70.6, -15.8), "belly fin": (50.6, -16.0),
        "chest fin": (32.6, -6.2)}.items()}
    return part(pen, "fish", outline * s, spots, {"stripes": 5})


# ------------------------------------------------------------------------------------------------ the frog
def frog(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, mirror: bool = False, long: float = 0.0
) -> Part:
    """The clawed frog Xenopus laevis from above, 105 mm from the snout to the vent. Its eyes look up, its fingers have
    no web and its long toes have one."""
    s = long or size("frog length")
    pen = Pen(c, at, angle, mirror)
    trunk = _round([(0, 1.0), (0.075, 0.99), (0.14, 0.95), (0.19, 0.87), (0.215, 0.79), (0.245, 0.69), (0.295, 0.56),
                    (0.325, 0.42), (0.315, 0.28), (0.25, 0.14), (0.14, 0.035), (0.05, 0.0), (0, -0.005)])
    arm = _limb([(0.19, 0.69), (0.36, 0.655), (0.42, 0.80), (0.385, 0.875)], [0.115, 0.085, 0.06, 0.055])
    fingers = [_limb([(0.39, 0.86), (0.39 + 0.12 * u, 0.86 + 0.12 * v), (0.39 + 0.19 * u, 0.86 + 0.19 * v)],
                     [0.032, 0.024, 0.014]) for u, v in ((-0.86, 0.45), (-0.42, 0.9), (0.12, 1.0), (0.62, 0.72))]
    thigh = _limb([(0.12, 0.12), (0.36, 0.17), (0.585, 0.30)], [0.24, 0.235, 0.15])
    shank = _limb([(0.575, 0.305), (0.575, 0.08), (0.475, -0.13)], [0.14, 0.165, 0.075])
    heel = np.array([0.475, -0.12])
    sole = _limb([heel, (0.56, -0.22), (0.63, -0.31)], [0.075, 0.062, 0.075])
    root = np.array([0.625, -0.30])
    toes = [root + np.array(v) for v in ((0.265, 0.105), (0.335, -0.035), (0.335, -0.185), (0.235, -0.31),
                                         (0.09, -0.325))]
    toe = [_limb([root, root * 0.5 + t * 0.5 + (0.004, 0.006), t], [0.045, 0.03, 0.016]) for t in toes]
    web = [root + (-0.012, 0.025)]
    for i, t in enumerate(toes):
        web.append(root + 0.94 * (t - root))
        if i < 4:
            web.append(root + 0.74 * ((t + toes[i + 1]) / 2 - root))
    web = np.array([*web, root + (-0.03, -0.02)])[::-1]
    right = [arm, *fingers, thigh, shank, sole, *toe, web]
    outline = sh.union([trunk, *right, *map(_flip, right)], 0.0045, 1.3, step=0.016)
    spots = {}
    if level == 1:
        pen.area(outline * s, "wall", k=0.3, edge=LINE)
        return part(pen, "frog", outline * s, spots)
    for m in (1, -1):
        def put(q, m=m):
            return (np.asarray(q, float) if m > 0 else _flip(q)) * s
        pen.area(put(web), "wall", k=0.82, edge=FINE, spline=False)
        for q in toe:
            pen.area(put(q), "wall", k=0.6, edge=FINE)
        if level > 2:      # the claws on the three inner toes
            for t in toes[2:]:
                d = (t - root) / np.hypot(*(t - root))
                n = np.array([-d[1], d[0]]) * 0.011
                pen.area(put(np.array([t - 0.035 * d - n, t + 0.012 * d, t - 0.035 * d + n])), "ink", k=0.15, edge=None,
                         spline=False)
        leg = sh.union([thigh, shank, sole], 0.0045, 1.5, step=0.016)
        pen.area(put(leg), "wall", k=0.55, edge=LINE, rim=0.018 * s, rim_k=0.4)
        hand = sh.union([arm, *fingers], 0.004, 1.1, step=0.012)
        pen.area(put(hand), "wall", k=0.55, edge=LINE)
        fold = _line((0.60, 0.225), (0.52, 0.155), (0.425, 0.12), n=6)
        pen.line(put(fold)[:: m] if m > 0 else fold * (-s, s), "wall", width=FINE, k=0.0)
    pen.area(trunk * s, "wall", k=0.6, edge=LINE, rim=0.022 * s, rim_k=0.42)
    rs = sh.rng("frog", seed)
    room = sh.Room(sh.offset(trunk, -0.035), 0.004)
    for m in (1, -1):
        room.take(sh.place(sh.blob(0.06), (0.09 * m, 0.875)))
    blots = []
    for i in range(16 if level == 2 else 26):
        q = room.fit(lambda p, i=i: sh.place(sh.blob(0.042 - 0.0009 * i, 0.032 - 0.0006 * i, 0.22, sh.rng("blot", i)),
                                             p,
                                             37 * i), rs, margin=0.022)
        if q is not None:
            blots.append(q * s)
    pen.many(blots, "wall", k=0.12, edge=None)
    if level > 2:
        pen.dots(room.scatter(rs, 260, 0.02) * s, 0.0055 * s, "wall", k=0.05, least=0.3)
        for m in (1, -1):      # the line organ: short stitches along the side
            way = sh.resample(_line((0.145 * m, 0.80), (0.20 * m, 0.62), (0.255 * m, 0.42), (0.20 * m, 0.17)), n=19)
            n = sh.normals(way)
            pen.lines([np.stack([p - 0.012 * v, p + 0.012 * v]) * s for p, v in zip(way, n, strict=True)], "ink",
                      width=FINE, k=0.35, spline=False)
        spots["line organ"] = np.array([0.255, 0.42]) * s
    for m in (1, -1):
        pen.area(sh.place(sh.blob(0.040, 0.044), (0.088 * m, 0.88), 0) * s, "rna", k=0.6, edge=FINE)
        pen.area(sh.place(sh.blob(0.021), (0.088 * m, 0.885)) * s, "ink", k=0.05, edge=None)
        pen.dots(np.array([(0.080 * m, 0.893)]) * s, 0.010 * s, "ink", k=1.0)
        pen.dots(np.array([(0.026 * m, 0.968)]) * s, 0.010 * s, "ink", k=0.1, least=0.7)
    spots |= {k: np.array(v) * s for k, v in {
        "eye": (0.088, 0.88), "nostril": (-0.026, 0.968), "front leg": (0.385, 0.69), "finger": (-0.36, 1.0),
        "hind leg": (-0.56, 0.12), "toe": (0.80, -0.32), "web": (-0.79, -0.43), "skin": (0.03, 0.44)}.items()}
    return part(pen, "frog", outline * s, spots, {"fingers": 8, "toes": 10})


# ------------------------------------------------------------------------------------------------ the flower
def flower(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, mirror: bool = False, long: float = 0.0
) -> Part:
    """An open flower of thale cress, Arabidopsis thaliana, cut lengthwise: about 4 mm long without its stalk. The
    whole flower has four sepals, four petals and six stamens; the cut shows two sepals, three petals and, of the
    stamens, the four that stand behind the cut, or all six at level 3."""
    s = (long or size("flower length")) / 100
    pen = Pen(c, at, angle, mirror)
    stalk = _limb([(0, -34), (0.6, -18), (0, -3), (0, 3)], [6.4, 6.6, 9, 15])
    petal = np.array([(3.5, 1), (8.5, 14), (15, 34), (24, 54), (33, 70), (44, 83), (55, 88), (62, 84.5), (62.5, 76),
                      (56, 65), (45, 53), (34, 40), (23, 24), (13, 9), (7.5, -0.5)])
    petal = petal if sh.area(petal) > 0 else petal[::-1]
    sepal = np.array([(6.2, -2), (13.5, 5), (21, 17), (27, 32), (30, 46), (28.5, 53.5), (24.5, 50), (19.5, 37),
                      (13, 21),
                      (6, 6)])
    sepal = sepal if sh.area(sepal) > 0 else sepal[::-1]
    back = _both([(0, 98), (9, 97.4), (17, 92), (19.5, 82), (16.5, 66), (11, 45), (6, 24), (3.4, 6), (0, 4)])
    pistil = _both([(0, 78), (3.4, 77.8), (5.2, 75.4), (4.7, 72.6), (3.0, 70.8), (2.9, 66.6), (4.9, 63), (6.2, 55),
                    (6.5, 38), (6.2, 20), (5.1, 9), (4.2, 3), (0, 1)])
    base = _both([(0, 5), (6, 4), (8.2, 0.5), (7.4, -4), (4.6, -8), (0, -9.4)])
    stamens = [((4.6, 3), (10.6, 26), (11.4, 48), (10.8, 72), 0), ((5.2, 2.5), (14.6, 26), (18.4, 46), (20.0, 64.5),
                                                                   -8)]
    if level > 2:
        stamens[1:] = [((5.2, 2.5), (13.6, 26), (16.6, 46), (17.2, 68.5), -6),
                       ((5.8, 1), (14, 15), (21.0, 30), (24.2, 45), -16)]
    both = [petal, sepal]
    outline = sh.union([stalk, back, sh.spline(pistil, 4, closed=True), base, *both, *map(_flip, both)], 0.5, 1.4,
                       step=1.9)
    spots = {}
    pen.area(stalk * s, "plastid", k=0.5, edge=LINE)
    pen.area(back * s, "signal", k=0.86, edge=FINE)
    if level > 1:
        pen.lines([_line((0, 6), (x * 0.35, 40), (x * 0.8, 70), (x, 90)) * s for x in (-10, -5, 0, 5, 10)], "signal",
                  width=HAIR, k=0.4)
    for m in (1, -1):
        def put(q, m=m):
            return (np.asarray(q, float) if m > 0 else _flip(q)) * s
        pen.area(put(petal), "signal", k=0.84, edge=LINE, rim=2.2 * s, rim_k=0.7)
        if level > 1:
            for v in (((7, 3), (22, 30), (38, 55), (57, 80)), ((22, 30), (30, 50), (42, 72), (50, 83)),
                      ((22, 30), (36, 46), (50, 64), (60, 74)))[: 1 if level == 2 else 3]:
                pen.line(put(_line(*v)), "signal", width=HAIR, k=0.35)
        pen.area(put(sepal), "plastid", k=0.45, edge=LINE, rim=1.6 * s, rim_k=0.28)
        if level > 2:
            pen.line(put(_line((8, 1), (17, 17), (24, 34), (28, 50))), "plastid", width=HAIR, k=0.0)
        for i, (*way, turn) in enumerate(stamens):
            pen.line(put(_line(*way)), "plastid", width=FINE, k=0.0, real=2.1 * s)
            pen.line(put(_line(*way)), "plastid", width=FINE, k=0.78, real=1.4 * s)
            top = np.array(way[-1])
            for u in (-1, 1):
                q = sh.place(sh.blob(1.75, 5.4, power=2.4), top + sh.place([(1.65 * u, 1.5)], angle=turn)[0], turn)
                pen.area(put(q), "rna", k=0.42, edge=FINE)
            if level > 2 and i < 2:
                rs = sh.rng("pollen", seed, i)
                grain = top + sh.place(np.stack([rs.normal(0, 3.4, 26), rs.normal(2, 4.6, 26)], axis=1), angle=turn)
                pen.dots(put(grain) if m > 0 else grain * (-s, s), 0.95 * s, "rna", k=0.0, least=0.6)
        if level > 2:
            pen.area(put(sh.place(sh.blob(1.9, 1.5), (7.3, 2.4))), "wall", k=0.3, edge=FINE)
    pen.area(base * s, "plastid", k=0.5, edge=LINE)
    pen.area(pistil * s, "plastid", k=0.66, edge=LINE)
    if level == 1:
        return part(pen, "flower", outline * s, spots, {"petals": 3, "sepals": 2, "stamens": 2 * len(stamens)})
    room = _both([(0, 62.4), (2.6, 61.6), (4.3, 55), (4.7, 38), (4.4, 21), (3.2, 11), (0, 9.4)])
    pen.area(room * s, "plastid", k=0.92, edge=FINE)
    n = 9 if level == 2 else 14
    ys = np.linspace(14, 58.5, n)
    r = 0.37 * (ys[1] - ys[0])
    for m in (1, -1):
        for y in ys + (0 if m > 0 else 0):
            pen.line(np.array([(0.5 * m, y + r * 0.4), (2.4 * m, y)]) * s, "plastid", width=HAIR, k=0.1)
            pen.area(sh.place(sh.blob(min(1.75, 1.15 * r), r), (2.5 * m, y)) * s, "wall", k=0.25, edge=FINE)
    pen.line(np.array([(0, 10), (0, 62)]) * s, "plastid", width=LINE, k=0.2, real=0.95 * s)
    hairs = [[(x, 77.4 - 0.10 * x * x), (x * 1.28, 80.2 - 0.12 * x * x)]
             for x in np.linspace(-4.6, 4.6, 9 if level == 2 else 15)]
    pen.lines([np.array(h) * s for h in hairs], "plastid", width=FINE, k=0.1, spline=False)
    way = stamens[1]
    spots |= {k: np.array(v, float) * s for k, v in {
        "petal": (50, 76), "sepal": (-24.5, 38), "anther": np.array(way[3]) + (1.4, 1), "filament": way[2],
                                                     "stigma": (-1.6, 78),
        "style": (-1.4, 68.4), "ovary": (-5.5, 30), "ovule": (2.5, ys[3 * n // 7]), "flower stalk": (0.4, -20)}.items()}
    if level > 2:
        spots["pollen"] = np.array([-(stamens[0][3][0]), 79.0]) * s
        spots["nectary"] = np.array([-7.3, 2.4]) * s
    return part(pen, "flower", outline * s, spots,
                {"petals": 3, "sepals": 2, "stamens": 2 * len(stamens), "ovules": 2 * n})


# ------------------------------------------------------------------------------------------------ the seed
def seed(
    c: Canvas, at=(0.0, 0.0), angle: float = 0.0, level: int = 2, seed: int = 0, mirror: bool = False, long: float = 0.0
) -> Part:
    """A kidney bean, 14 mm long. Level 1 shows it closed, with the scar of its stalk. Levels 2 and 3 show it opened:
    one of the two seed leaves, full of starch and protein, with the young plant on it."""
    s = (long or size("seed length")) / 100
    pen = Pen(c, at, angle, mirror)
    high = size("seed width") / size("seed length") * 100 / 2
    q = np.array([(50, 2), (47.5, 17), (37, 29.5), (20, 34), (0, 34.6), (-20, 33.6), (-37, 28.5), (-47.5, 16), (-50, 0),
                  (-46, -16), (-35, -27), (-22, -30.5), (-10, -28.4), (0, -26.8), (10, -28.6), (23, -31.4), (36, -28),
                  (46, -15)])
    skin = sh.spline(q, 5, closed=True)
    x0, x1, y0, y1 = sh.box(skin)
    skin = (skin - ((x0 + x1) / 2, (y0 + y1) / 2)) * (100 / (x1 - x0), 2 * high / (y1 - y0))
    outline = skin
    dip = skin[np.argmin(np.where(skin[:, 1] < 0, np.abs(skin[:, 0]), 99))]
    spots = {}
    if level == 1:
        pen.area(skin * s, "energy", k=0.3, edge=BOLD, rim=4.6 * s)
        pen.area(sh.place(sh.blob(7, 2.6), dip + (0, 3.0)) * s, "energy", k=0.86, edge=LINE)
        pen.dots((dip + (-10.4, 2.6)).reshape(1, 2) * s, 1.8 * s, "energy", k=0.0)
        return part(pen, "seed", outline * s, spots)
    pen.area(skin * s, "energy", k=0.35, edge=LINE)
    leaf = sh.offset(skin, -3.0)
    pen.area(leaf * s, "rna", k=0.84, edge=FINE, rim=3.4 * s, rim_k=0.74)
    if level > 2:      # cells with grains of starch
        rs = sh.rng("seed", seed)
        room = sh.Room(sh.offset(leaf, -2.2), 0.4)
        room.take_line(_line((8, -19), (-14, -18), (-24, -5), (-14, 6), (4, 12)), 15)
        grain = room.scatter(rs, 420, 3.1)
        pen.many([sh.place(sh.blob(0.95, 0.72, n=10), p, rs.uniform(0, 180)) * s for p in grain], "wall", k=0.45,
                 edge=HAIR, edge_k=0.2)
        spots["starch"] = grain[int(np.argmin(np.hypot(*(grain - (32, 4)).T)))] * s
        for v in (((-9, 6), (8, 20), (30, 22)), ((-9, 6), (16, 10), (38, 6)), ((-20, 0), (-30, 14), (-20, 26))):
            pen.line(_line(*v) * s, "rna", width=FINE, k=0.35)
    # the young plant: the root points to the scar, the first two leaves lie inside
    axis = _line((4.0, -22.6), (-6, -20.8), (-15.6, -15.6), (-19.2, -7.0), (-15.4, 0.4), n=10)
    wide = np.interp(np.linspace(0, 1, len(axis)), [0, 0.12, 0.35, 0.8, 1], [2.6, 6.0, 7.6, 6.2, 5.0])
    young = sh.tube(axis, wide)
    blade = np.array([(0, -2.0), (6, -5.6), (15, -6.6), (25, -3.4), (31, 1.6), (24, 4.0), (13, 4.6), (4, 2.6)])
    leaves = [sh.place(blade, (-15.8, -0.6), t) for t in (52, 24)]
    pen.area(leaves[0] * s, "plastid", k=0.45, edge=FINE)
    pen.area(leaves[1] * s, "plastid", k=0.62, edge=LINE)
    rib = sh.place([(1.5, -0.2), (12, -1.6), (22, -1.0), (30, 1.4)], (-15.8, -0.6), 24)
    pen.line(rib * s, "plastid", width=FINE, k=0.1)
    if level > 2:
        for u, v in (((8, -1.2), (14, -5.4)), ((14, -1.6), (21, -4.0)), ((7, -1.0), (12, 3.2)),
                     ((14, -1.6), (20, 2.8))):
            pen.line(sh.place([u, v], (-15.8, -0.6), 24) * s, "plastid", width=HAIR, k=0.1)
    pen.area(young * s, "plastid", k=0.72, edge=LINE, rim=1.0 * s)
    pen.line(_line((-22.4, -8.6), (-19.2, -10.2), (-15.4, -10.0)) * s, "plastid", width=FINE, k=0.1)
    pen.area(sh.place(sh.blob(7, 1.8), dip + (0, 1.3)) * s, "energy", k=0.0, edge=None)
    spots |= {k: np.array(v, float) * s for k, v in {
        "seed coat": skin[np.argmax(skin @ (0.75, 0.6))] - (1.1, 0.9), "cotyledon": (24, 15.0),
                                                     "first leaves": (-1.0, 5.4),
        "young stem": (-18.8, -7.4), "young root": (-4, -21.2), "scar of the stalk": dip + (4.0, 1.2)}.items()}
    return part(pen, "seed", outline * s, spots)
