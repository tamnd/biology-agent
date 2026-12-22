"""The biology kit of the figure library: cells and their parts, tissues and whole bodies, drawn from the sizes of real
ones.

    from bhb.figlib import FULL, figure
    from bhb.figlib import bio

    @figure("c1-animal-cell", size=(FULL, 3.4))
    def animal_cell(c):
        cell = bio.animal_cell(c, level=2)
        bio.scale_bar(c, (cell.box[1] - 4, cell.box[2]), 5)
        bio.callouts(c, cell, (FULL, 3.4))

The unit of the canvas is the micrometre (bio.NM is a nanometre), so all that stands on one canvas has one scale. A
drawing function takes (c, at, angle, level, seed): the place of the middle, the turn in degrees, the level of detail
(1 an icon, 2 for teaching, 3 a plate for a full page width) and the seed of its uneven lines; the same seed gives the
same drawing. It gives back a Part: the outline, the true size, the counts of what it drew and the spots for labels.

Some functions take one more word that says which one to draw: vessel(c, kind="vein"), white_cell(c, kind="monocyte"),
red_cell(c, kind="frog").

The sizes and their sources are in sizes.py: bio.size("chloroplast length"), bio.source("chloroplast length"). The
colours are the families of style.BIO, one for each kind of thing. The labels have their Vietnamese words in words.py.
"""

from .bodies import fish, flower, fly, frog, mouse, person, seed, worm
from .cells import animal_cell, bacterium, plant_cell, yeast
from .ink import Part, Pen, callouts, not_to_scale, outlines, scale_bar
from .organelles import (
    chloroplast,
    cytoskeleton,
    envelope,
    er,
    golgi,
    membrane,
    mitochondrion,
    nucleus,
    ribosome,
    vesicle,
)
from .shape import NM
from .sizes import SIZES, Size, size, source
from .tissues import (
    epithelium,
    muscle_fibre,
    neuron,
    platelet,
    red_cell,
    sarcomere,
    synapse,
    synaptic_cleft,
    vessel,
    white_cell,
)

__all__ = ["NM", "SIZES", "Part", "Pen", "Size", "animal_cell", "bacterium", "callouts", "chloroplast", "cytoskeleton",
           "envelope", "epithelium", "er", "fish", "flower", "fly", "frog", "golgi", "membrane", "mitochondrion",
           "mouse", "muscle_fibre", "neuron", "not_to_scale", "nucleus", "outlines", "person", "plant_cell",
           "platelet", "red_cell", "ribosome", "sarcomere", "scale_bar", "seed", "size", "source", "synapse",
           "synaptic_cleft", "vesicle", "vessel", "white_cell", "worm", "yeast"]
