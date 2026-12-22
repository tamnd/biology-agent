"""Tests of the biology kit of the figure library (bhb.figlib.bio): true sizes, geometry, the same result each time.

    uv run pytest tests/test_figlib_bio.py
"""

from __future__ import annotations

import math
import os
import re

import numpy as np
import pytest

from bhb import figs
from bhb.figlib import bio, i18n, make, style
from bhb.figlib.bio import organelles, words
from bhb.figlib.bio import shape as sh
from bhb.figlib.tikz import Canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(ROOT, "docs", "figures", "examples")

PARTS = [bio.bacterium, bio.animal_cell, bio.yeast, bio.plant_cell, bio.membrane, bio.nucleus, bio.envelope,
         bio.mitochondrion, bio.chloroplast, bio.er, bio.golgi, bio.ribosome, bio.cytoskeleton]
by_name = pytest.mark.parametrize("draw", PARTS, ids=lambda f: f.__name__)


def code(draw, **kw) -> str:
    c = Canvas()
    draw(c, **kw)
    return c.tikz(5, 5)


def load_examples(stem: str) -> dict:
    return figs._load(os.path.join(EXAMPLES, stem + ".py"), "C1")[1]


# ------------------------------------------------------------------------------------------------ the canvas
def test_spline_goes_through_its_points():
    c = Canvas()
    c.spline([(0, 0), (1, 1), (2, 0)], closed=True, fill="dna")
    t = c.tikz(3, 3)
    assert t.count(".. controls") == 3 and "-- cycle" in t


def test_real_width_follows_the_scale():
    def width(inches):
        c = Canvas()
        c.spline([(0, 0), (10, 0)], real=1.0, width=0.1)
        return float(re.search(r"line width=([\d.]+)pt", c.tikz(inches, inches)).group(1))
    assert width(4) / width(2) == pytest.approx(2, rel=0.12)       # the margins do not grow with the picture
    c = Canvas()
    c.spline([(0, 0), (10, 0)], real=1e-6, width=0.3)
    assert "line width=0.3pt" in c.tikz(2, 2)                      # never less than the least width


def test_many_shapes_and_dots_are_few_paths():
    c = Canvas()
    c.shapes([sh.blob(1), sh.place(sh.blob(0.3), (3, 0))], fill="rna")
    c.stipple(np.random.RandomState(1).uniform(0, 5, (900, 2)), 0.1, color="rna")
    assert [it["kind"] for it in c.items] == ["shapes", "stipple", "stipple", "stipple"]
    assert "even odd rule" in c.tikz(3, 3)


def test_clip_gives_one_scope_for_items_in_a_row():
    c = Canvas()
    pen = bio.Pen(c).within([(0, 0), (4, 0), (4, 4), (0, 4)])
    for y in (1, 2, 3):
        pen.line([(-1, y), (5, y)], "dna")
    assert c.tikz(3, 3).count("\\clip") == 1


# ------------------------------------------------------------------------------------------------ shapes
def test_resample_offset_and_area():
    q = sh.blob(2, 1, rough=0)
    assert sh.area(q) == pytest.approx(2 * math.pi, rel=0.02)
    assert np.allclose(np.diff(sh.steps(sh.resample([(0, 0), (3, 0), (3, 4)], n=8))), 1)
    assert sh.length([(0, 0), (3, 0), (3, 4)]) == pytest.approx(7)
    ring = sh.offset(sh.blob(1, 1, rough=0, n=200), 0.1)
    assert np.allclose(np.hypot(*ring.T), 1.1, atol=0.01) or np.allclose(np.hypot(*ring.T), 0.9, atol=0.01)


def test_tube_has_the_given_width():
    x = np.linspace(0, 10, 30)
    q = sh.tube(np.stack([x, 0 * x], axis=1), 0.8)
    _, _, y0, y1 = sh.box(q)
    assert y1 - y0 == pytest.approx(0.8, rel=0.03)


def test_mesh_has_three_ways_at_a_knot():
    rs = sh.rng("test")
    region = sh.blob(5, 5, rough=0)
    knots, pairs = sh.mesh(rs.uniform(-5, 5, (40, 2)), region)
    ways = np.bincount(np.array(pairs).ravel())
    assert ways.max() == 3 and (ways == 3).mean() > 0.5
    assert sh.inside(region, knots).all()


def test_scattered_points_keep_their_distance():
    q = sh.Room(sh.blob(2, 1.5), 0.02).scatter(sh.rng("a"), 80, 0.2)
    d = np.hypot(*(q[:, None] - q[None]).transpose(2, 0, 1)) + 9 * np.eye(len(q))
    assert len(q) > 40 and d.min() >= 0.2 - 1e-9


# ------------------------------------------------------------------------------------------------ sizes
def test_each_size_has_a_source():
    for name, s in bio.SIZES.items():
        assert s.organism and s.value, name
        if s.source == "none":
            assert s.kind == "model" and s.note, name
        else:
            assert re.fullmatch(r"(BNID \d{6}|doi 10\.\d{4,9}/\S+|https://med\.libretexts\.org/\S+)", s.source), name
        if s.low is not None:
            assert s.low <= s.value <= s.high, name


@pytest.mark.parametrize("draw, long, wide", [
    (bio.bacterium, "bacterium length", "bacterium width"),
    (bio.mitochondrion, "mitochondrion length", "mitochondrion width"),
    (bio.chloroplast, "chloroplast length", "chloroplast width"),
], ids=lambda v: v if isinstance(v, str) else v.__name__)
def test_true_length_and_width(draw, long, wide):
    for level in (1, 2, 3):
        a, b = draw(Canvas(), level=level).size
        assert a == pytest.approx(bio.size(long), rel=0.05)
        assert b == pytest.approx(bio.size(wide), rel=0.1)


def test_true_size_of_the_cells():
    cell = bio.animal_cell(Canvas(), level=1)
    assert 13 < math.sqrt(4 * sh.area(cell.outline) / math.pi) < 17                # BNID 108871
    leaf = bio.plant_cell(Canvas(), level=1)
    assert sh.area(leaf.outline) == pytest.approx(bio.size("plant cell section"), rel=0.01)
    assert 4 < bio.yeast(Canvas(), level=1, bud=0.3).size[1] < 6
    # one scale: a bacterium is about as long as the nucleus of the animal cell is wide, divided by four
    assert bio.animal_cell(Canvas(), level=1).size[0] / bio.bacterium(Canvas(), level=1).size[0] > 5


def test_true_size_of_the_ribosomes():
    small, large = bio.ribosome(Canvas(), kind="70S"), bio.ribosome(Canvas(), kind="80S")
    assert 0.020 < small.size[1] < small.size[0] < 0.028
    assert 0.025 < large.size[1] < large.size[0] < 0.035
    assert sh.area(large.outline) > 1.2 * sh.area(small.outline)


def test_nuclear_pores_have_the_density_of_the_table():
    n = bio.nucleus(Canvas(), level=2)
    # a section cuts the pores whose middle is less than half a pore from the plane
    want = sh.length(n.outline, closed=True) * bio.size("nuclear pore width") * bio.size("nuclear pore density")
    assert n.counts["nuclear pores"] == pytest.approx(want, rel=0.25)


def test_place_and_angle_move_the_drawing():
    a = bio.mitochondrion(Canvas())
    b = bio.mitochondrion(Canvas(), at=(5, 2), angle=90)
    assert np.allclose(sh.place(a.outline, (5, 2), 90), b.outline)
    assert np.allclose(b.size, a.size, rtol=1e-6)
    for name, p in a.spots.items():
        assert np.allclose(sh.place([p], (5, 2), 90)[0], b.spots[name]), name


# ------------------------------------------------------------------------------------------------ the polymers
def hand(p) -> float:
    """More than 0 for a right-handed helix, less for a left-handed one: the sign of the triple product of three
    steps in a row (x, y, z, a right-handed frame)."""
    d = np.diff(np.asarray(p, float), axis=0)
    return float(np.sign(np.einsum("ij,ij->i", np.cross(d[:-2], d[1:-1]), d[2:])).mean())


def _apart(a, b) -> np.ndarray:
    return np.abs((np.asarray(a) - b + 180) % 360 - 180)


def test_hand_of_a_known_helix():
    t = np.linspace(0, 9, 40)
    assert hand(np.stack([np.cos(t), np.sin(t), 0.2 * t], axis=1)) == 1
    assert hand(np.stack([np.cos(t), -np.sin(t), 0.2 * t], axis=1)) == -1


def test_microtubule_has_thirteen_protofilaments_and_a_left_handed_start():
    p, alpha = organelles.microtubule_points(0.1)
    a = np.degrees(np.arctan2(p[:, 2], p[:, 1])).round(3) % 360
    assert len(set(a)) == 13
    line = p[np.isclose(a, 0)]
    assert np.allclose(np.diff(line[:, 0]), bio.size("tubulin rise") / 2)
    assert abs(alpha.mean() - 0.5) < 0.05
    step = 3 * bio.size("tubulin rise") / 2 / 13          # the climb from one protofilament to the next
    row = [min(p[_apart(a, -360 * k / 13) < 1], key=lambda q, x=26 * step + k * step: abs(q[0] - x))
           for k in range(13)]
    assert hand(np.array(row)) < 0


def test_actin_filament_repeats_after_thirteen_subunits():
    p = organelles.actin_points(0.1)
    assert np.allclose(np.diff(p[:, 0]), bio.size("actin rise"))
    turn = (13 * bio.size("actin twist")) % 360
    assert min(turn, 360 - turn) < 5
    assert 0.034 < 13 * bio.size("actin rise") < 0.037
    assert hand(p[::2]) > 0         # each of the two long strands is right-handed


# ------------------------------------------------------------------------------------------------ each part
@by_name
def test_same_input_gives_the_same_drawing(draw):
    assert code(draw) == code(draw)


@by_name
def test_levels_add_detail(draw):
    n = [len(code(draw, level=k)) for k in (1, 2, 3)]
    assert n[0] < n[1] <= n[2] * 1.001
    if draw not in (bio.ribosome, bio.cytoskeleton):       # these two are regular, or an outline of a structure
        assert code(draw, seed=1) != code(draw, seed=2)


@by_name
def test_spots_lie_on_the_drawing_and_have_a_translation(draw):
    for level in (1, 2, 3):
        c = Canvas()
        part = draw(c, level=level)
        x0, x1, y0, y1 = c.bbox()
        assert part.spots, "no place for a label"
        for name, (x, y) in part.spots.items():
            assert x0 - 1e-6 <= x <= x1 + 1e-6 and y0 - 1e-6 <= y <= y1 + 1e-6, name
            assert name in words.WORDS["vi"], name


def test_colours_of_the_drawings_are_families_of_the_style():
    style.check_series(list(style.BIO.values()))
    c = Canvas()
    for draw in PARTS:
        draw(c)
    used = {str(v).split("!")[0] for it in c.items for v in (it.get("color"), it.get("fill")) if v is not None}
    assert used <= set(style.BIO) | {"white", "ink", "muted"}


# ------------------------------------------------------------------------------------------------ labels and scale
def test_scale_bar_has_the_true_length_and_its_unit():
    c = Canvas()
    p, q = bio.scale_bar(c, (1, 1), 0.5)
    assert np.allclose(q - p, (0.5, 0))
    assert [it["text"] for it in c.items if it["kind"] == "label"] == ["500 nm"]


def test_callouts_do_not_cross():
    c = Canvas()
    cell = bio.animal_cell(c, level=2)
    bio.callouts(c, cell, (5.3, 3.4))
    assert len([it for it in c.items if it["kind"] == "label"]) >= len(cell.spots)
    made = c.tikz(5.3, 3.4)
    for name in cell.spots:
        assert name in made


def test_vietnamese_labels_come_from_the_library():
    c = Canvas()
    cell = bio.yeast(c, level=2)
    bio.callouts(c, cell, (5.3, 3))
    t = i18n.translate(c.tikz(5.3, 3), i18n.library("vi"))
    assert "không bào" in t and "vacuole" not in t and "nhân" in t


def test_gallery_of_cells_draws():
    made = load_examples("cells")
    assert len(made) >= 25
    for name, f in made.items():
        assert "\\path" in make(f), name
