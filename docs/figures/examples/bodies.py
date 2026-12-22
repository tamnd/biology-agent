"""Gallery: the biology kit, whole bodies at true size, each at three levels of detail."""

from bhb.figlib import FULL, HALF, Canvas, bio, figure

CODE = "C1"


def three(panels, draw, bars, **kw):
    """One body at the levels 1, 2 and 3, each panel with its scale bar (in micrometres)."""
    for level, c in enumerate(panels, start=1):
        p = draw(c, level=level, **kw)
        long = bars[level - 1] if isinstance(bars, tuple) else bars
        x0, x1, y0, _ = c.bbox()
        bio.scale_bar(c, (x1 - long, y0 - 0.06 * (x1 - x0)), long)
        c.caption = f"level {level}"
        assert p.size[0] > 0


def plate(c, part, width, height, bar, **kw):
    """One body with all its labels and a scale bar."""
    x0, x1, y0, _ = c.bbox()
    bio.scale_bar(c, (x1 - bar, y0 - 0.045 * (x1 - x0)), bar)
    bio.callouts(c, part, (width, height), **kw)


@figure("gallery-person-levels", size=(FULL, 2.6), panels=3, share=False)
def person_levels(*panels):
    """A person as a silhouette, as a body and with the main organs."""
    three(panels, bio.person, 5e5)


@figure("gallery-mouse-levels", size=(FULL, 0.9), panels=3, share=False)
def mouse_levels(*panels):
    """A house mouse from the side."""
    three(panels, bio.mouse, 2e4)


@figure("gallery-fly-levels", size=(FULL, 1.7), panels=3, share=False)
def fly_levels(*panels):
    """A female fruit fly from above."""
    three(panels, bio.fly, 1e3)


@figure("gallery-worm-levels", size=(FULL, 0.9), panels=3, share=False)
def worm_levels(*panels):
    """The worm Caenorhabditis elegans from the side."""
    three(panels, bio.worm, 200)


@figure("gallery-fish-levels", size=(FULL, 0.9), panels=3, share=False)
def fish_levels(*panels):
    """A zebrafish from the side."""
    three(panels, bio.fish, 5e3)


@figure("gallery-frog-levels", size=(FULL, 1.8), panels=3, share=False)
def frog_levels(*panels):
    """The clawed frog Xenopus laevis from above."""
    three(panels, bio.frog, 2e4)


@figure("gallery-flower-levels", size=(FULL, 2.0), panels=3, share=False)
def flower_levels(*panels):
    """A flower of thale cress, cut open along its middle."""
    three(panels, bio.flower, 1e3)


@figure("gallery-seed-levels", size=(FULL, 1.4), panels=3, share=False)
def seed_levels(*panels):
    """A bean: whole, and opened to show the young plant on one of its two seed leaves."""
    three(panels, bio.seed, 5e3)


@figure("gallery-person", size=(HALF, 3.5))
def person(c):
    """A person with the labels of the outer parts."""
    plate(c, bio.person(c, level=2), HALF, 3.5, 5e5)


@figure("gallery-person-organs", size=(FULL, 3.5))
def person_organs(c):
    """The main organs of a person."""
    plate(c, bio.person(c, level=3), FULL, 3.5, 5e5)


@figure("gallery-mouse", size=(FULL, 2.0))
def mouse(c):
    """A mouse with its labels."""
    plate(c, bio.mouse(c, level=3), FULL, 2.0, 2e4, sides={"front leg": "left"})


@figure("gallery-fly", size=(FULL, 2.6))
def fly(c):
    """A fruit fly with its labels."""
    plate(c, bio.fly(c, level=3), FULL, 2.6, 1e3)


@figure("gallery-worm", size=(FULL, 1.8))
def worm(c):
    """A grown worm with its gut, its gonad and its eggs."""
    plate(c, bio.worm(c, level=3), FULL, 1.8, 200)


@figure("gallery-fish", size=(FULL, 1.9))
def fish(c):
    """A zebrafish with its labels."""
    plate(c, bio.fish(c, level=3), FULL, 1.9, 5e3)


@figure("gallery-frog", size=(FULL, 2.6))
def frog(c):
    """A frog with its labels."""
    plate(c, bio.frog(c, level=3), FULL, 2.6, 2e4)


@figure("gallery-flower", size=(FULL, 2.8))
def flower(c):
    """A flower with its labels."""
    plate(c, bio.flower(c, level=3), FULL, 2.8, 1e3)


@figure("gallery-seed", size=(FULL, 1.8))
def seed(c):
    """A bean with its labels."""
    plate(c, bio.seed(c, level=3), FULL, 1.8, 5e3)


@figure("gallery-bodies-one-scale", size=(FULL, 1.7))
def one_scale(c):
    """The bodies of a frog, a mouse, a bean, a zebrafish and a flower at one scale."""
    x = 0.0
    for draw, name in ((bio.frog, "frog"), (bio.mouse, "mouse"), (bio.fish, "zebrafish"), (bio.seed, "bean"),
                       (bio.flower, "flower")):
        x0, x1, y0, _ = draw(Canvas(), level=2).box
        draw(c, (x - x0, -y0), level=2)
        c.text((x + (x1 - x0) / 2, 0), name, pos="below")
        x += x1 - x0 + (1.6e4 if x1 - x0 > 1e5 else 5e4)
    bio.scale_bar(c, (x - 1.4e5, 1e5), 5e4)
