"""Gallery: the biology kit, cells and their parts at true size, each at three levels of detail."""

from bhb.figlib import FULL, bio, figure

CODE = "C1"
NM = bio.NM


def three(panels, draw, bars, **kw):
    """One part at the levels 1, 2 and 3, each panel with its scale bar (in micrometres)."""
    for level, c in enumerate(panels, start=1):
        p = draw(c, level=level, **kw)
        long = bars[level - 1] if isinstance(bars, tuple) else bars
        x0, x1, y0, _ = c.bbox()
        bio.scale_bar(c, (x1 - long, y0 - 0.06 * (x1 - x0)), long)
        c.caption = f"level {level}"
        assert p.size[0] > 0


def plate(c, part, height, bar, **kw):
    """One part with all its labels and a scale bar."""
    x0, x1, y0, _ = c.bbox()
    bio.scale_bar(c, (x1 - bar, y0 - 0.045 * (x1 - x0)), bar)
    bio.callouts(c, part, (FULL, height), **kw)


@figure("gallery-bacterium-levels", size=(FULL, 1.3), panels=3, share=False)
def bacterium_levels(*panels):
    """Escherichia coli as an icon, as a drawing for teaching and as a plate."""
    three(panels, bio.bacterium, 0.5)


@figure("gallery-animal-cell-levels", size=(FULL, 1.9), panels=3, share=False)
def animal_cell_levels(*panels):
    """An animal cell with the sizes of a HeLa cell."""
    three(panels, bio.animal_cell, 5)


@figure("gallery-plant-cell-levels", size=(FULL, 1.7), panels=3, share=False)
def plant_cell_levels(*panels):
    """A cell from the middle of a leaf."""
    three(panels, bio.plant_cell, 10)


@figure("gallery-yeast-levels", size=(FULL, 1.6), panels=3, share=False)
def yeast_levels(*panels):
    """A cell of baker's yeast with a bud."""
    three(panels, bio.yeast, 1)


@figure("gallery-membrane-levels", size=(FULL, 0.9), panels=3, share=False)
def membrane_levels(*panels):
    """The cell membrane: the proteins have the outlines of their real structures."""
    three(panels, bio.membrane, 10 * NM)


@figure("gallery-nucleus-levels", size=(FULL, 1.8), panels=3, share=False)
def nucleus_levels(*panels):
    """The nucleus of an animal cell."""
    three(panels, bio.nucleus, 2)


@figure("gallery-mitochondrion-levels", size=(FULL, 1.1), panels=3, share=False)
def mitochondrion_levels(*panels):
    """A mitochondrion of a human cell."""
    three(panels, bio.mitochondrion, 0.2)


@figure("gallery-chloroplast-levels", size=(FULL, 1.3), panels=3, share=False)
def chloroplast_levels(*panels):
    """A chloroplast of a leaf."""
    three(panels, bio.chloroplast, 1)


@figure("gallery-er-levels", size=(FULL, 1.4), panels=3, share=False)
def er_levels(*panels):
    """The endoplasmic reticulum: rough sheets on the left, smooth tubes on the right."""
    three(panels, bio.er, 0.5)


@figure("gallery-golgi-levels", size=(FULL, 1.4), panels=3, share=False)
def golgi_levels(*panels):
    """One stack of the Golgi apparatus. The bags of level 1 are twice as thick as they are."""
    three(panels, bio.golgi, 0.2)


@figure("gallery-ribosome-levels", size=(FULL, 1.8), panels=3, share=False)
def ribosome_levels(*panels):
    """The ribosome of Escherichia coli from its structure (PDB 7K00); level 3 is cut open."""
    three(panels, bio.ribosome, 10 * NM)


@figure("gallery-cytoskeleton-levels", size=(FULL, 1.3), panels=3, share=False)
def cytoskeleton_levels(*panels):
    """A microtubule, an intermediate filament and an actin filament at one scale."""
    three(panels, bio.cytoskeleton, 20 * NM)


@figure("gallery-cells-one-scale", size=(FULL, 2.6))
def one_scale(c):
    """The four cells at one scale: this is why the level of detail and the size of a drawing are two things."""
    plant = bio.plant_cell(c, level=2)
    x = plant.box[1] + 3
    animal = bio.animal_cell(c, (x + 8.5, 2.5), level=2)
    yeast = bio.yeast(c, (x + 4, -11), level=1)
    cell = bio.bacterium(c, (x + 13, -11.5), 20, level=1)
    for p, name in ((animal, "animal cell"), (yeast, "yeast cell"), (cell, "bacterium")):
        c.text((p.centre[0], p.box[2]), name, pos="below")
    c.text((plant.centre[0], plant.box[2]), "plant cell", pos="below")
    bio.scale_bar(c, (plant.box[0], plant.box[2] - 2.5), 10, pos="right")
    assert plant.size[0] > 2.5 * animal.size[0] > 4 * yeast.size[0] > 9 * cell.size[0]


@figure("gallery-bacterium", size=(FULL, 2.4))
def bacterium(c):
    """Escherichia coli with all its labels."""
    plate(c, bio.bacterium(c, level=3), 2.4, 0.5)


@figure("gallery-animal-cell", size=(FULL, 3.4))
def animal_cell(c):
    """An animal cell with all its labels."""
    plate(c, bio.animal_cell(c, level=2), 3.4, 5)


@figure("gallery-plant-cell", size=(FULL, 2.8))
def plant_cell(c):
    """A plant cell with all its labels."""
    plate(c, bio.plant_cell(c, level=2), 2.8, 10)


@figure("gallery-yeast", size=(FULL, 2.7))
def yeast(c):
    """A yeast cell with all its labels."""
    plate(c, bio.yeast(c, level=3), 2.7, 1)


@figure("gallery-membrane", size=(FULL, 1.8))
def membrane(c):
    """The membrane of an animal cell, with cholesterol and sugar chains."""
    plate(c, bio.membrane(c, level=3, long=62 * NM), 1.8, 10 * NM)


@figure("gallery-nuclear-envelope", size=(FULL, 1.9))
def nuclear_envelope(c):
    """A piece of the nuclear envelope with two pores."""
    plate(c, bio.envelope(c, level=2, long=0.52), 1.9, 0.1)


@figure("gallery-mitochondrion", size=(FULL, 1.9))
def mitochondrion(c):
    """A mitochondrion with all its labels."""
    plate(c, bio.mitochondrion(c, level=3), 1.9, 0.2)


@figure("gallery-chloroplast", size=(FULL, 2.1))
def chloroplast(c):
    """A chloroplast with all its labels."""
    plate(c, bio.chloroplast(c, level=3), 2.1, 1)


@figure("gallery-er", size=(FULL, 1.9))
def endoplasmic_reticulum(c):
    """The endoplasmic reticulum with its labels."""
    plate(c, bio.er(c, level=2), 1.9, 0.5)


@figure("gallery-golgi", size=(FULL, 2.2))
def golgi(c):
    """A Golgi stack with its labels."""
    plate(c, bio.golgi(c, level=3), 2.2, 0.2)


@figure("gallery-ribosomes", size=(FULL, 2.3))
def ribosomes(c):
    """A bacterial ribosome, cut open, beside a human one, at one scale."""
    small = bio.ribosome(c, level=3)
    large = bio.ribosome(c, (0.036, 0), level=2, kind="80S")
    assert large.size[0] > small.size[1]
    bio.scale_bar(c, (0.036, large.box[2] - 0.004), 10 * NM)
    bio.callouts(c, small, (FULL, 2.3), sides=dict.fromkeys(small.spots, "left"))


@figure("gallery-flagella", size=(FULL, 0.9))
def flagella(c):
    """The flagella of a bacterium at their true length."""
    cell = bio.bacterium(c, level=2, flagella=3)
    bio.scale_bar(c, (cell.box[0], cell.box[2] - 0.7), 2, pos="right")
