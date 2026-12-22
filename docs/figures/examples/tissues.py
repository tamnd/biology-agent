"""Gallery: the biology kit, tissues, nerve and muscle, blood vessels and blood cells at true size."""

from bhb.figlib import FULL, bio, figure

CODE = "C1"
NM = bio.NM


def three(panels, draw, bars, drop=0.06, **kw):
    """One part at the levels 1, 2 and 3, each panel with its scale bar (in micrometres), which stands lower than the
    part by the share `drop` of its width."""
    for level, c in enumerate(panels, start=1):
        p = draw(c, level=level, **kw)
        long = bars[level - 1] if isinstance(bars, tuple) else bars
        x0, x1, y0, _ = p.box
        bio.scale_bar(c, (x1 - long, y0 - drop * (x1 - x0)), long)
        c.caption = f"level {level}"
        assert p.size[0] > 0


def plate(c, part, height, bar, **kw):
    """One part with all its labels and a scale bar."""
    x0, x1, y0, _ = part.box
    bio.scale_bar(c, (x1 - bar, y0 - 0.045 * (x1 - x0)), bar)
    bio.callouts(c, part, (FULL, height), **kw)


@figure("gallery-epithelium-levels", size=(FULL, 2.0), panels=3, share=False)
def epithelium_levels(*panels):
    """The lining of the small intestine."""
    three(panels, bio.epithelium, 10)


@figure("gallery-neuron-levels", size=(FULL, 1.6), panels=3, share=False)
def neuron_levels(*panels):
    """A motor neuron. The two strokes on the axon say that a piece is left out."""
    three(panels, bio.neuron, 50)


@figure("gallery-synapse-levels", size=(FULL, 1.3), panels=3, share=False)
def synapse_levels(*panels):
    """The end of an axon on a spine of a dendrite."""
    three(panels, bio.synapse, 0.5, drop=0.03)


@figure("gallery-synaptic-cleft-levels", size=(FULL, 1.8), panels=3, share=False)
def synaptic_cleft_levels(*panels):
    """The place where the vesicles open."""
    three(panels, bio.synaptic_cleft, 50 * NM)


@figure("gallery-sarcomere-levels", size=(FULL, 3.3), panels=3, cols=1, share=False)
def sarcomere_levels(*panels):
    """One sarcomere between two Z discs."""
    three(panels, bio.sarcomere, 0.5, drop=0.015)


@figure("gallery-muscle-fibre-levels", size=(FULL, 1.2), panels=3, share=False)
def muscle_fibre_levels(*panels):
    """A fibre of skeletal muscle with its stripes."""
    three(panels, bio.muscle_fibre, 20)


@figure("gallery-vessel-levels", size=(FULL, 1.9), panels=3, share=False)
def vessel_levels(*panels):
    """An artery, cut across."""
    three(panels, bio.vessel, 2e3)


@figure("gallery-capillary-levels", size=(FULL, 1.9), panels=3, share=False)
def capillary_levels(*panels):
    """A capillary with a red blood cell."""
    three(panels, bio.vessel, 5, kind="capillary")


@figure("gallery-blood-cells-levels", size=(FULL, 2.2))
def blood_cells_levels(c):
    """The cells of the blood at one scale, each at three levels of detail."""
    for level in (1, 2, 3):
        y = -12.5 * level
        bio.red_cell(c, (0, y), level=level)
        bio.red_cell(c, (9.5, y), level=level, side=True)
        for i, kind in enumerate(("neutrophil", "eosinophil", "basophil", "lymphocyte", "monocyte")):
            bio.white_cell(c, (20 + 11 * i, y), level=level, kind=kind)
        bio.platelet(c, (73, y), level=level)
        bio.platelet(c, (78, y), level=level, side=True)
    bio.scale_bar(c, (70, -46), 10)


@figure("gallery-epithelium", size=(FULL, 3.0))
def epithelium(c):
    """The lining of the small intestine with all its labels."""
    plate(c, bio.epithelium(c, level=3), 3.0, 10)


@figure("gallery-neuron", size=(FULL, 2.4))
def neuron(c):
    """A motor neuron with its labels."""
    plate(c, bio.neuron(c, level=2), 2.4, 50)


@figure("gallery-synapse", size=(FULL, 2.2))
def synapse(c):
    """A synapse with its labels."""
    plate(c, bio.synapse(c, level=3), 2.2, 0.5)


@figure("gallery-synaptic-cleft", size=(FULL, 2.2))
def synaptic_cleft(c):
    """The transmitter leaves a vesicle and reaches the receptors."""
    plate(c, bio.synaptic_cleft(c, level=3), 2.2, 50 * NM)


@figure("gallery-sarcomere", size=(FULL, 1.3))
def sarcomere(c):
    """The filaments of a sarcomere."""
    plate(c, bio.sarcomere(c, level=3, rows=4), 1.3, 0.5)


@figure("gallery-sliding-filaments", size=(FULL, 2.9), panels=2, cols=1)
def sliding_filaments(a, b):
    """The filaments slide past each other: the I bands get shorter, the A band does not."""
    for c, long, words in ((a, 2.6, "at rest"), (b, 2.1, "shortened")):
        p = bio.sarcomere(c, level=2, long=long, rows=4, bands=True)
        c.caption = words
        assert p.size[0] > long
    bio.scale_bar(b, (1.0, -0.2), 0.5)


@figure("gallery-muscle-fibre", size=(FULL, 1.9))
def muscle_fibre(c):
    """A muscle fibre with a capillary on it."""
    plate(c, bio.muscle_fibre(c, level=3), 1.9, 20)


@figure("gallery-artery", size=(FULL, 2.8))
def artery(c):
    """The wall of an artery."""
    plate(c, bio.vessel(c, level=3), 2.8, 2e3)


@figure("gallery-capillary", size=(FULL, 2.2))
def capillary(c):
    """The wall of a capillary."""
    plate(c, bio.vessel(c, level=3, kind="capillary"), 2.2, 5)


@figure("gallery-artery-vein", size=(FULL, 2.2))
def artery_vein(c):
    """An artery and a vein at one scale."""
    a = bio.vessel(c, level=2)
    v = bio.vessel(c, (9.5e3, 0), level=2, kind="vein")
    for p, name in ((a, "artery"), (v, "vein")):
        c.text((p.centre[0], a.box[2]), name, pos="below")
    bio.scale_bar(c, (a.box[1] - 5e2, a.box[2] - 3e2), 2e3)


@figure("gallery-blood-cells", size=(FULL, 2.1))
def blood_cells(c):
    """The cells of human blood and a red cell of a frog, at one scale."""
    cells = ((bio.red_cell, "red blood cell", {}), (bio.red_cell, "frog red cell", {"kind": "frog"}),
             (bio.platelet, "platelet", {}), (bio.white_cell, "lymphocyte", {"kind": "lymphocyte", "level": 3}),
             *((bio.white_cell, kind, {"kind": kind, "level": 3})
               for kind in ("neutrophil", "eosinophil", "basophil", "monocyte")))
    for i, (draw, name, kw) in enumerate(cells):
        x, y = 25 * (i % 4), -19 * (i // 4)
        p = draw(c, (x, y), **kw)
        c.text((x, y - 11), name, pos="above")
        assert p.size[0] < 20
    bio.scale_bar(c, (75 - 5, -34), 10)
