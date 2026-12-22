"""Tests of the bodies and the tissues of the biology kit (bhb.figlib.bio): true sizes, counts, the same output.

    uv run pytest tests/test_figlib_bodies.py
"""

from __future__ import annotations

import functools
import math
import os

import numpy as np
import pytest

from bhb import figs
from bhb.figlib import bio, i18n, make, style
from bhb.figlib.bio import shape as sh
from bhb.figlib.bio import words
from bhb.figlib.tikz import Canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(ROOT, "docs", "figures", "examples")

BODIES = [bio.person, bio.mouse, bio.fly, bio.worm, bio.fish, bio.frog, bio.flower, bio.seed]
WHITE = ("neutrophil", "eosinophil", "basophil", "lymphocyte", "monocyte")
kind = functools.partial
PARTS = {f.__name__: f for f in [*BODIES, bio.epithelium, bio.neuron, bio.synapse, bio.synaptic_cleft, bio.sarcomere,
                                 bio.muscle_fibre, bio.red_cell, bio.platelet]}
PARTS |= {k: kind(bio.vessel, kind=k) for k in ("artery", "vein", "capillary")}
PARTS |= {k: kind(bio.white_cell, kind=k) for k in WHITE}
PARTS |= {"frog red cell": kind(bio.red_cell, kind="frog"), "red cell from the side": kind(bio.red_cell, side=True),
          "platelet from the side": kind(bio.platelet, side=True)}
by_name = pytest.mark.parametrize("name", PARTS)


@functools.cache
def drawn(name: str, level: int = 2) -> tuple:
    """The part, and the canvas with it: each is drawn once for all the tests."""
    c = Canvas()
    return PARTS[name](c, level=level), c


def code(name: str, level: int = 2) -> str:
    return drawn(name, level)[1].tikz(5, 5)


# ------------------------------------------------------------------------------------------------ the shapes
def test_union_of_two_circles():
    ring = sh.blob(1, 1, rough=0, n=120)
    both = sh.union([ring, ring + (1.2, 0)], 0.02, 1.0)
    lens = 2 * math.acos(0.6) - 0.6 * math.sqrt(4 - 1.44)
    assert sh.area(both) == pytest.approx(2 * math.pi - lens, rel=0.01)
    x0, x1, y0, y1 = sh.box(both)
    assert (x1 - x0, y1 - y0) == (pytest.approx(3.2, abs=0.04), pytest.approx(2, abs=0.04))


def test_union_cuts_out_the_holes():
    ring = sh.blob(1, 1, rough=0, n=120)
    cut = sh.union([ring], 0.02, 1.0, holes=[ring + (1, 0)])
    assert sh.area(cut) == pytest.approx(math.pi - (2 * math.pi / 3 - math.sqrt(3) / 2), rel=0.02)


# ------------------------------------------------------------------------------------------------ true sizes
@pytest.mark.parametrize("level", (1, 2, 3))
@pytest.mark.parametrize("name, side, size, rel", [
    ("person", 0, "person height", 0.01),
    ("seed", 0, "seed length", 0.01),
    ("seed", 1, "seed width", 0.01),
    ("worm", 0, "worm length", 0.05),                   # it is bent, so its ends are nearer than its length
    ("capillary", 0, "capillary lumen", 0.12),          # and two walls of 0.5 um
    ("red_cell", 0, "red cell width", 0.02),
    ("red cell from the side", 1, "red cell thickness", 0.01),
    ("frog red cell", 0, "frog red cell length", 0.01),
    ("frog red cell", 1, "frog red cell width", 0.01),
    ("platelet from the side", 1, "platelet thickness", 0.03),
    ("muscle_fibre", 1, "muscle fibre width", 0.01),
])
def test_true_size(name, side, size, rel, level):
    assert drawn(name, level)[0].size[side] == pytest.approx(bio.size(size), rel=rel)


@pytest.mark.parametrize("name", WHITE)
def test_true_size_of_the_white_cells(name):
    part = drawn(name)[0]
    assert math.sqrt(4 * sh.area(part.outline) / math.pi) == pytest.approx(bio.size(f"{name} width"), rel=0.03)


def test_true_size_of_the_vessels():
    for name in ("artery", "vein"):
        q = drawn(name)[0].outline
        across = bio.size(f"{name} lumen") + 2 * bio.size(f"{name} wall")
        long = sh.length(q, closed=True) / math.pi        # a flat vein keeps the length of its wall
        assert long == pytest.approx(across, rel=0.03), name
    a, v = drawn("artery")[0], drawn("vein")[0]
    assert a.size[1] / a.size[0] > 0.95 and v.size[1] / v.size[0] < 0.7


def test_body_without_its_tail():
    assert 0.9 * bio.size("mouse length") < drawn("mouse")[0].size[0] / 2 < bio.size("mouse length")
    fish = drawn("fish")[0].size[0]
    assert bio.size("fish length") < fish < 1.35 * bio.size("fish length")


def test_the_bodies_are_in_the_right_order():
    long = [max(drawn(k)[0].size) for k in ("worm", "fly", "flower", "seed", "fish", "mouse", "frog", "person")]
    assert long == sorted(long)


def test_sarcomere_keeps_its_filaments():
    """A sarcomere gets shorter with the same filaments, and at 2.1 um the H zone is gone."""
    sizes = {}
    for long in (2.6, 2.1):
        c = Canvas()
        p = bio.sarcomere(c, level=2, long=long, rows=4, bands=True)
        sizes[long] = p.size[0]
        assert p.counts == {"thick filaments": 4, "thin filaments": 10}
        labels = [it["text"] for it in c.items if it["kind"] == "label"]
        assert labels.count("A band") == 1 and labels.count("I band") == 2
        assert ("H zone" in labels) == (long == 2.6)
    assert sizes[2.6] - sizes[2.1] == pytest.approx(0.5, abs=0.02)


# ------------------------------------------------------------------------------------------------ counts
def test_counts_of_the_parts():
    assert drawn("fly")[0].counts == {"legs": 6, "wings": 2}
    assert drawn("frog")[0].counts == {"fingers": 8, "toes": 10}      # four fingers and five toes on each side
    assert drawn("flower", 3)[0].counts["stamens"] == 6
    assert drawn("neuron")[0].counts["sheaths"] == 3
    assert drawn("epithelium")[0].counts["goblet cells"] == 1
    assert bio.epithelium(Canvas(), level=1, cells=3).counts["cells"] == 3
    assert bio.neuron(Canvas(), level=1, sheaths=2).counts["sheaths"] == 2


def test_an_unknown_kind_is_an_error():
    for draw in (bio.vessel, bio.white_cell, bio.red_cell):
        with pytest.raises(ValueError):
            draw(Canvas(), kind="none")


# ------------------------------------------------------------------------------------------------ each part
@by_name
def test_same_input_gives_the_same_drawing(name):
    again = Canvas()
    PARTS[name](again, level=2)
    assert again.tikz(5, 5) == code(name)


@by_name
def test_levels_add_detail(name):
    n = [len(code(name, k)) for k in (1, 2, 3)]
    assert n[0] <= n[1] <= n[2]
    if "side" not in name:
        assert n[0] < n[2]


@by_name
def test_spots_lie_on_the_drawing_and_have_a_translation(name):
    for level in (1, 2, 3):
        part, c = drawn(name, level)
        x0, x1, y0, y1 = c.bbox()
        for spot, (x, y) in part.spots.items():
            assert x0 - 1e-6 <= x <= x1 + 1e-6 and y0 - 1e-6 <= y <= y1 + 1e-6, spot
            assert spot in words.WORDS["vi"], spot
        assert part.spots or level == 1, "no place for a label"


@by_name
def test_place_and_angle_move_the_drawing(name):
    a, b = drawn(name, 1)[0], PARTS[name](Canvas(), at=(5, 2), angle=90, level=1)
    slip = 1e-6 * max(a.size)
    assert np.allclose(sh.place(a.outline, (5, 2), 90), b.outline, atol=slip)
    for spot, p in a.spots.items():
        assert np.allclose(sh.place([p], (5, 2), 90)[0], b.spots[spot], atol=slip), spot


def test_colours_of_the_drawings_are_families_of_the_style():
    used = {str(v).split("!")[0] for name in PARTS for it in drawn(name, 3)[1].items
            for v in (it.get("color"), it.get("fill")) if v is not None}
    assert used <= set(style.BIO) | {"white", "ink", "muted", "black"}


# ------------------------------------------------------------------------------------------------ the gallery
@pytest.mark.parametrize("stem, least", [("bodies", 18), ("tissues", 20)])
def test_gallery_draws(stem, least):
    made = figs._load(os.path.join(EXAMPLES, stem + ".py"), "C1")[1]
    assert len(made) >= least
    for name, f in made.items():
        assert "\\path" in make(f), name


def test_vietnamese_labels_come_from_the_library():
    c = Canvas()
    bio.callouts(c, bio.vessel(c, level=1), (5.3, 3))
    t = i18n.translate(c.tikz(5.3, 3), i18n.library("vi"))
    assert "nội mô" in t and "endothelium" not in t
