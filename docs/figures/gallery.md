# Gallery of the figure library

Each picture is drawn by the program under it. The programs are in docs/figures/examples/, and `uv run python scripts/gallery.py` draws them again. The rules and the API are in [figures.md](../figures.md).

## basics.py

Gallery: the canvas. Points, segments, marks, axes, number lines, panels and a figure in space.

### gallery-triangle

Points with labels placed by the canvas, marks of angles and equal sides, and a brace.

![gallery-triangle](gallery-triangle.png)

```python
@figure("gallery-triangle", size=(HALF, 1.9))
def triangle(c):
    A, B, C = (0, 0), (4, 0), (1.2, 2.4)
    c.polygon([A, B, C])
    c.region([A, B, C], k=0.9)
    c.points([A, B, C], ["A", "B", "C"])
    c.angle(A, B, C, r"\alpha")
    H = (1.2, 0)
    c.helper(C, H)
    c.right_angle(H, B, C)
    c.brace((4, -0.12), (0, -0.12), "c")
```

### gallery-graph

Axes with nice ticks, the graph of a function, the region under it, and a marked point.

![gallery-graph](gallery-graph.png)

```python
@figure("gallery-graph", size=(HALF, 1.9))
def graph(c):
    f = lambda x: 0.5 * x * x - 1    # noqa: E731
    c.axes(-2.2, 2.2, -1.4, 1.8, grid=True)
    xs = [i / 20 for i in range(-28, 29)]
    c.region([(-1.4142, 0)] + [(x, f(x)) for x in xs] + [(1.4142, 0)], k=0.85)
    c.function(f, -2.2, 2.2, ymax=1.8)
    c.point((2, f(2)), r"(2,\,1)")
```

### gallery-number-line

A number line with a hollow and a full point.

![gallery-number-line](gallery-number-line.png)

```python
@figure("gallery-number-line", size=(WIDE, 0.8))
def line(c):
    c.number_line(-3, 5)
    c.point((-1.5, 0), "-1.5", pos="above", color="accent", hollow=True, r=2.2)
    c.point((math.pi, 0), r"\pi", pos="above", color="accent", r=2.2)
```

### gallery-panels

Three panels at one scale. Each canvas sets its caption; the panel letters come by themselves.

![gallery-panels](gallery-panels.png)

```python
@figure("gallery-panels", size=(FULL, 1.6), panels=3)
def panels(a, b, c):
    for k, p in enumerate((a, b, c), 1):
        p.grid(0, 3, 0, 2)
        p.vector((0, 0), (k, 2 - k / 2), label=rf"\mathbf{{v}}_{k}", color="accent", width=1.2)
        p.caption = f"$k = {k}$"
```

### gallery-space

Two planes in space in depth order, the line where they meet, and the axes.

![gallery-space](gallery-space.png)

```python
@figure("gallery-space", size=(HALF, 2.0), view=(-50, 22))
def space(c):
    from bhb.figlib.geom import plane_patch
    c.polygon3(plane_patch((0, 0, 1), 0, (0, 0, 0), 1.2), fill="accent", k=0.86)
    c.polygon3(plane_patch((1, 0, 0), 0, (0, 0, 0), 1.2), fill="muted", k=0.7)
    c.segment3((0, -1.2, 0), (0, 1.2, 0), color="accent", width=1.4)
    c.axes3(1.6)
    c.point((0, 0, 0), "O")
```

## bodies.py

Gallery: the biology kit, whole bodies at true size, each at three levels of detail.

### gallery-person-levels

A person as a silhouette, as a body and with the main organs.

![gallery-person-levels](gallery-person-levels.png)

```python
@figure("gallery-person-levels", size=(FULL, 2.6), panels=3, share=False)
def person_levels(*panels):
    three(panels, bio.person, 5e5)
```

### gallery-mouse-levels

A house mouse from the side.

![gallery-mouse-levels](gallery-mouse-levels.png)

```python
@figure("gallery-mouse-levels", size=(FULL, 0.9), panels=3, share=False)
def mouse_levels(*panels):
    three(panels, bio.mouse, 2e4)
```

### gallery-fly-levels

A female fruit fly from above.

![gallery-fly-levels](gallery-fly-levels.png)

```python
@figure("gallery-fly-levels", size=(FULL, 1.7), panels=3, share=False)
def fly_levels(*panels):
    three(panels, bio.fly, 1e3)
```

### gallery-worm-levels

The worm Caenorhabditis elegans from the side.

![gallery-worm-levels](gallery-worm-levels.png)

```python
@figure("gallery-worm-levels", size=(FULL, 0.9), panels=3, share=False)
def worm_levels(*panels):
    three(panels, bio.worm, 200)
```

### gallery-fish-levels

A zebrafish from the side.

![gallery-fish-levels](gallery-fish-levels.png)

```python
@figure("gallery-fish-levels", size=(FULL, 0.9), panels=3, share=False)
def fish_levels(*panels):
    three(panels, bio.fish, 5e3)
```

### gallery-frog-levels

The clawed frog Xenopus laevis from above.

![gallery-frog-levels](gallery-frog-levels.png)

```python
@figure("gallery-frog-levels", size=(FULL, 1.8), panels=3, share=False)
def frog_levels(*panels):
    three(panels, bio.frog, 2e4)
```

### gallery-flower-levels

A flower of thale cress, cut open along its middle.

![gallery-flower-levels](gallery-flower-levels.png)

```python
@figure("gallery-flower-levels", size=(FULL, 2.0), panels=3, share=False)
def flower_levels(*panels):
    three(panels, bio.flower, 1e3)
```

### gallery-seed-levels

A bean: whole, and opened to show the young plant on one of its two seed leaves.

![gallery-seed-levels](gallery-seed-levels.png)

```python
@figure("gallery-seed-levels", size=(FULL, 1.4), panels=3, share=False)
def seed_levels(*panels):
    three(panels, bio.seed, 5e3)
```

### gallery-person

A person with the labels of the outer parts.

![gallery-person](gallery-person.png)

```python
@figure("gallery-person", size=(HALF, 3.5))
def person(c):
    plate(c, bio.person(c, level=2), HALF, 3.5, 5e5)
```

### gallery-person-organs

The main organs of a person.

![gallery-person-organs](gallery-person-organs.png)

```python
@figure("gallery-person-organs", size=(FULL, 3.5))
def person_organs(c):
    plate(c, bio.person(c, level=3), FULL, 3.5, 5e5)
```

### gallery-mouse

A mouse with its labels.

![gallery-mouse](gallery-mouse.png)

```python
@figure("gallery-mouse", size=(FULL, 2.0))
def mouse(c):
    plate(c, bio.mouse(c, level=3), FULL, 2.0, 2e4, sides={"front leg": "left"})
```

### gallery-fly

A fruit fly with its labels.

![gallery-fly](gallery-fly.png)

```python
@figure("gallery-fly", size=(FULL, 2.6))
def fly(c):
    plate(c, bio.fly(c, level=3), FULL, 2.6, 1e3)
```

### gallery-worm

A grown worm with its gut, its gonad and its eggs.

![gallery-worm](gallery-worm.png)

```python
@figure("gallery-worm", size=(FULL, 1.8))
def worm(c):
    plate(c, bio.worm(c, level=3), FULL, 1.8, 200)
```

### gallery-fish

A zebrafish with its labels.

![gallery-fish](gallery-fish.png)

```python
@figure("gallery-fish", size=(FULL, 1.9))
def fish(c):
    plate(c, bio.fish(c, level=3), FULL, 1.9, 5e3)
```

### gallery-frog

A frog with its labels.

![gallery-frog](gallery-frog.png)

```python
@figure("gallery-frog", size=(FULL, 2.6))
def frog(c):
    plate(c, bio.frog(c, level=3), FULL, 2.6, 2e4)
```

### gallery-flower

A flower with its labels.

![gallery-flower](gallery-flower.png)

```python
@figure("gallery-flower", size=(FULL, 2.8))
def flower(c):
    plate(c, bio.flower(c, level=3), FULL, 2.8, 1e3)
```

### gallery-seed

A bean with its labels.

![gallery-seed](gallery-seed.png)

```python
@figure("gallery-seed", size=(FULL, 1.8))
def seed(c):
    plate(c, bio.seed(c, level=3), FULL, 1.8, 5e3)
```

### gallery-bodies-one-scale

The bodies of a frog, a mouse, a bean, a zebrafish and a flower at one scale.

![gallery-bodies-one-scale](gallery-bodies-one-scale.png)

```python
@figure("gallery-bodies-one-scale", size=(FULL, 1.7))
def one_scale(c):
    x = 0.0
    for draw, name in ((bio.frog, "frog"), (bio.mouse, "mouse"), (bio.fish, "zebrafish"), (bio.seed, "bean"),
                       (bio.flower, "flower")):
        x0, x1, y0, _ = draw(Canvas(), level=2).box
        draw(c, (x - x0, -y0), level=2)
        c.text((x + (x1 - x0) / 2, 0), name, pos="below")
        x += x1 - x0 + (1.6e4 if x1 - x0 > 1e5 else 5e4)
    bio.scale_bar(c, (x - 1.4e5, 1e5), 5e4)
```

## cells.py

Gallery: the biology kit, cells and their parts at true size, each at three levels of detail.

### gallery-bacterium-levels

Escherichia coli as an icon, as a drawing for teaching and as a plate.

![gallery-bacterium-levels](gallery-bacterium-levels.png)

```python
@figure("gallery-bacterium-levels", size=(FULL, 1.3), panels=3, share=False)
def bacterium_levels(*panels):
    three(panels, bio.bacterium, 0.5)
```

### gallery-animal-cell-levels

An animal cell with the sizes of a HeLa cell.

![gallery-animal-cell-levels](gallery-animal-cell-levels.png)

```python
@figure("gallery-animal-cell-levels", size=(FULL, 1.9), panels=3, share=False)
def animal_cell_levels(*panels):
    three(panels, bio.animal_cell, 5)
```

### gallery-plant-cell-levels

A cell from the middle of a leaf.

![gallery-plant-cell-levels](gallery-plant-cell-levels.png)

```python
@figure("gallery-plant-cell-levels", size=(FULL, 1.7), panels=3, share=False)
def plant_cell_levels(*panels):
    three(panels, bio.plant_cell, 10)
```

### gallery-yeast-levels

A cell of baker's yeast with a bud.

![gallery-yeast-levels](gallery-yeast-levels.png)

```python
@figure("gallery-yeast-levels", size=(FULL, 1.6), panels=3, share=False)
def yeast_levels(*panels):
    three(panels, bio.yeast, 1)
```

### gallery-membrane-levels

The cell membrane: the proteins have the outlines of their real structures.

![gallery-membrane-levels](gallery-membrane-levels.png)

```python
@figure("gallery-membrane-levels", size=(FULL, 0.9), panels=3, share=False)
def membrane_levels(*panels):
    three(panels, bio.membrane, 10 * NM)
```

### gallery-nucleus-levels

The nucleus of an animal cell.

![gallery-nucleus-levels](gallery-nucleus-levels.png)

```python
@figure("gallery-nucleus-levels", size=(FULL, 1.8), panels=3, share=False)
def nucleus_levels(*panels):
    three(panels, bio.nucleus, 2)
```

### gallery-mitochondrion-levels

A mitochondrion of a human cell.

![gallery-mitochondrion-levels](gallery-mitochondrion-levels.png)

```python
@figure("gallery-mitochondrion-levels", size=(FULL, 1.1), panels=3, share=False)
def mitochondrion_levels(*panels):
    three(panels, bio.mitochondrion, 0.2)
```

### gallery-chloroplast-levels

A chloroplast of a leaf.

![gallery-chloroplast-levels](gallery-chloroplast-levels.png)

```python
@figure("gallery-chloroplast-levels", size=(FULL, 1.3), panels=3, share=False)
def chloroplast_levels(*panels):
    three(panels, bio.chloroplast, 1)
```

### gallery-er-levels

The endoplasmic reticulum: rough sheets on the left, smooth tubes on the right.

![gallery-er-levels](gallery-er-levels.png)

```python
@figure("gallery-er-levels", size=(FULL, 1.4), panels=3, share=False)
def er_levels(*panels):
    three(panels, bio.er, 0.5)
```

### gallery-golgi-levels

One stack of the Golgi apparatus. The bags of level 1 are twice as thick as they are.

![gallery-golgi-levels](gallery-golgi-levels.png)

```python
@figure("gallery-golgi-levels", size=(FULL, 1.4), panels=3, share=False)
def golgi_levels(*panels):
    three(panels, bio.golgi, 0.2)
```

### gallery-ribosome-levels

The ribosome of Escherichia coli from its structure (PDB 7K00); level 3 is cut open.

![gallery-ribosome-levels](gallery-ribosome-levels.png)

```python
@figure("gallery-ribosome-levels", size=(FULL, 1.8), panels=3, share=False)
def ribosome_levels(*panels):
    three(panels, bio.ribosome, 10 * NM)
```

### gallery-cytoskeleton-levels

A microtubule, an intermediate filament and an actin filament at one scale.

![gallery-cytoskeleton-levels](gallery-cytoskeleton-levels.png)

```python
@figure("gallery-cytoskeleton-levels", size=(FULL, 1.3), panels=3, share=False)
def cytoskeleton_levels(*panels):
    three(panels, bio.cytoskeleton, 20 * NM)
```

### gallery-cells-one-scale

The four cells at one scale: this is why the level of detail and the size of a drawing are two things.

![gallery-cells-one-scale](gallery-cells-one-scale.png)

```python
@figure("gallery-cells-one-scale", size=(FULL, 2.6))
def one_scale(c):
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
```

### gallery-bacterium

Escherichia coli with all its labels.

![gallery-bacterium](gallery-bacterium.png)

```python
@figure("gallery-bacterium", size=(FULL, 2.4))
def bacterium(c):
    plate(c, bio.bacterium(c, level=3), 2.4, 0.5)
```

### gallery-animal-cell

An animal cell with all its labels.

![gallery-animal-cell](gallery-animal-cell.png)

```python
@figure("gallery-animal-cell", size=(FULL, 3.4))
def animal_cell(c):
    plate(c, bio.animal_cell(c, level=2), 3.4, 5)
```

### gallery-plant-cell

A plant cell with all its labels.

![gallery-plant-cell](gallery-plant-cell.png)

```python
@figure("gallery-plant-cell", size=(FULL, 2.8))
def plant_cell(c):
    plate(c, bio.plant_cell(c, level=2), 2.8, 10)
```

### gallery-yeast

A yeast cell with all its labels.

![gallery-yeast](gallery-yeast.png)

```python
@figure("gallery-yeast", size=(FULL, 2.7))
def yeast(c):
    plate(c, bio.yeast(c, level=3), 2.7, 1)
```

### gallery-membrane

The membrane of an animal cell, with cholesterol and sugar chains.

![gallery-membrane](gallery-membrane.png)

```python
@figure("gallery-membrane", size=(FULL, 1.8))
def membrane(c):
    plate(c, bio.membrane(c, level=3, long=62 * NM), 1.8, 10 * NM)
```

### gallery-nuclear-envelope

A piece of the nuclear envelope with two pores.

![gallery-nuclear-envelope](gallery-nuclear-envelope.png)

```python
@figure("gallery-nuclear-envelope", size=(FULL, 1.9))
def nuclear_envelope(c):
    plate(c, bio.envelope(c, level=2, long=0.52), 1.9, 0.1)
```

### gallery-mitochondrion

A mitochondrion with all its labels.

![gallery-mitochondrion](gallery-mitochondrion.png)

```python
@figure("gallery-mitochondrion", size=(FULL, 1.9))
def mitochondrion(c):
    plate(c, bio.mitochondrion(c, level=3), 1.9, 0.2)
```

### gallery-chloroplast

A chloroplast with all its labels.

![gallery-chloroplast](gallery-chloroplast.png)

```python
@figure("gallery-chloroplast", size=(FULL, 2.1))
def chloroplast(c):
    plate(c, bio.chloroplast(c, level=3), 2.1, 1)
```

### gallery-er

The endoplasmic reticulum with its labels.

![gallery-er](gallery-er.png)

```python
@figure("gallery-er", size=(FULL, 1.9))
def endoplasmic_reticulum(c):
    plate(c, bio.er(c, level=2), 1.9, 0.5)
```

### gallery-golgi

A Golgi stack with its labels.

![gallery-golgi](gallery-golgi.png)

```python
@figure("gallery-golgi", size=(FULL, 2.2))
def golgi(c):
    plate(c, bio.golgi(c, level=3), 2.2, 0.2)
```

### gallery-ribosomes

A bacterial ribosome, cut open, beside a human one, at one scale.

![gallery-ribosomes](gallery-ribosomes.png)

```python
@figure("gallery-ribosomes", size=(FULL, 2.3))
def ribosomes(c):
    small = bio.ribosome(c, level=3)
    large = bio.ribosome(c, (0.036, 0), level=2, kind="80S")
    assert large.size[0] > small.size[1]
    bio.scale_bar(c, (0.036, large.box[2] - 0.004), 10 * NM)
    bio.callouts(c, small, (FULL, 2.3), sides=dict.fromkeys(small.spots, "left"))
```

### gallery-flagella

The flagella of a bacterium at their true length.

![gallery-flagella](gallery-flagella.png)

```python
@figure("gallery-flagella", size=(FULL, 0.9))
def flagella(c):
    cell = bio.bacterium(c, level=2, flagella=3)
    bio.scale_bar(c, (cell.box[0], cell.box[2] - 0.7), 2, pos="right")
```

## linalg.py

Gallery: the linear algebra kit.

### gallery-vectors

The parallelogram rule, and the combination 2u + v on the grid of u and v.

![gallery-vectors](gallery-vectors.png)

```python
@figure("gallery-vectors", size=(FULL, 1.9), panels=2)
def vectors(a, b):
    la.parallelogram(a, (2.2, 0.4), (0.8, 1.5))
    a.caption = "the sum"
    la.combination(b, (1.0, 0.3), (0.3, 0.8), 2, 1, grid=(-1, 3, -1, 2))
    b.caption = "a combination"
```

### gallery-unit-square

The unit square, and its image under a matrix A with its area det A.

![gallery-unit-square](gallery-unit-square.png)

```python
@figure("gallery-unit-square", size=(FULL, 1.8), panels=2)
def unit_square(a, b):
    a.grid(-0.5, 3.5, -0.5, 2.5)
    la.unit_square(a)
    a.caption = "the unit square"
    b.grid(-0.5, 3.5, -0.5, 2.5)
    la.unit_square(b, [[2, 1], [0.5, 1.5]])
    b.caption = r"its image under $A$"
```

### gallery-planes

Three planes, in depth order, that meet in one point. The kind comes from the ranks, in fractions.

![gallery-planes](gallery-planes.png)

```python
@figure("gallery-planes", size=(HALF, 2.0), view=best_view([r[:3] for r in ROWS]))
def planes(c):
    assert la.planes_meet(c, ROWS, half=1.5, center=(1, 2, 3), point_label="(1,2,3)") == "one"
```

### gallery-row-reduction

The steps of Gauss-Jordan elimination, in exact fractions. TeX sets the table.

![gallery-row-reduction](gallery-row-reduction.png)

```python
@figure("gallery-row-reduction", size=(FULL, 2.6))
def row_reduction(c):
    la.row_reduction(c, [[1, 1, 1, 6], [2, 1, -1, 1], [1, -1, 2, 5]], per_row=3)
```

### gallery-complex

The complex plane with z = 2 + i, its modulus and its argument.

![gallery-complex](gallery-complex.png)

```python
@figure("gallery-complex", size=(HALF, 2.0))
def complex_plane(c):
    la.complex_plane(c, 2 + 1j)
```

## molecules.py

Gallery: the molecule kit, DNA and RNA, proteins and small molecules at true size.

### gallery-dna

The B form of DNA, three turns. The helix is right-handed: the strands in front fall to the right.

![gallery-dna](gallery-dna.png)

```python
@figure("gallery-dna", size=(FULL, 1.45))
def dna(c):
    p = mol.dna(c, pairs=32, ends=True)
    bar(c, 2 * NM, 0.02)
    bio.callouts(c, {k: v for k, v in p.spots.items() if k != "base pair"}, (FULL, 1.45))
```

### gallery-dna-levels

The helix with pairs as bars, with its bases, and with all its atoms.

![gallery-dna-levels](gallery-dna-levels.png)

```python
@figure("gallery-dna-levels", size=(FULL, 1.25), panels=3, share=False)
def dna_levels(*panels):
    for level, c in enumerate(panels, start=1):
        mol.dna(c, pairs=12, level=level)
        bar(c, 1 * NM, 0.04)
        c.caption = f"level {level}"
```

### gallery-dna-ladder

The two strands of DNA side by side: A pairs with T, G pairs with C.

![gallery-dna-ladder](gallery-dna-ladder.png)

```python
@figure("gallery-dna-ladder", size=(FULL, 1.45))
def dna_ladder(c):
    mol.dna(c, form="ladder", seq="GATTACAGGCTC", letters=True, ends=True)
```

### gallery-dna-line

DNA as a line at true thickness, along a path: 150 nm of DNA.

![gallery-dna-line](gallery-dna-line.png)

```python
@figure("gallery-dna-line", size=(FULL, 0.9))
def dna_line(c):
    path = bio.shape.spline([(0, 0), (22 * NM, 11 * NM), (50 * NM, -4 * NM), (80 * NM, 9 * NM), (108 * NM, -3 * NM),
                             (138 * NM, 5 * NM)])
    mol.dna(c, form="line", path=path)
    bar(c, 20 * NM, 0.03)
```

### gallery-dna-rna

The B form of DNA and the A form of double-stranded RNA, 21 pairs each, at one scale.

![gallery-dna-rna](gallery-dna-rna.png)

```python
@figure("gallery-dna-rna", size=(FULL, 2.6))
def dna_rna(c):
    a = mol.dna(c, pairs=21)
    b = mol.rna(c, at=(0, -3.2 * NM), form="helix", pairs=21)
    for p, name in ((a, "DNA"), (b, "RNA")):
        c.text((a.box[0] - 0.2 * NM, (p.box[2] + p.box[3]) / 2), name, pos="left")
    bio.scale_bar(c, (a.box[1] - 1 * NM, b.box[2]), 1 * NM)
```

### gallery-rna

One strand of RNA, and a hairpin that a strand makes with itself.

![gallery-rna](gallery-rna.png)

```python
@figure("gallery-rna", size=(FULL, 2.6))
def rna(c):
    mol.rna(c, seq="AUGGCUACGUUAGC", letters=True, ends=True)
    mol.rna(c, form="ladder", at=(0, -3.0 * NM), letters=True, ends=True)
```

### gallery-proteins

Ten proteins at one scale, among them an antibody, rubisco, a nucleosome and a piece of an actin filament.

![gallery-proteins](gallery-proteins.png)

```python
@figure("gallery-proteins", size=(FULL, 3.3))
def proteins(c):
    row = [["antibody", "rubisco", "nucleosome", "haemoglobin"],
           ["myosin", "actin", "tubulin", "lysozyme", "green fluorescent protein", "insulin"]]
    y = 0.0
    for names in row:
        x, low = 0.0, 0.0
        gap = (3.8 if "rubisco" in names else 2.0) * NM
        for name in names:
            box = mol.protein(Canvas(), name).box
            wide, high = box[1] - box[0], box[3] - box[2]
            mol.protein(c, name, at=(x - box[0], y - box[3]))
            c.label((x + wide / 2, y - high - 0.6 * NM), WORD.get(name, name), pos="below", math=False)
            x += wide + gap
            low = max(low, high)
        y -= low + 5 * NM
    bar(c, 5 * NM, 0.02)
```

### gallery-antibody

An antibody of the class IgG: two heavy and two light chains.

![gallery-antibody](gallery-antibody.png)

```python
@figure("gallery-antibody", size=(WIDE, 2.2))
def antibody(c):
    p = mol.protein(c, "antibody", level=3)
    bar(c, 5 * NM)
    bio.callouts(c, p, (WIDE, 2.2))
```

### gallery-ribbons

The course of the chain: lysozyme, green fluorescent protein and one domain of an antibody.

![gallery-ribbons](gallery-ribbons.png)

```python
@figure("gallery-ribbons", size=(FULL, 2.0), panels=3, share=False)
def ribbons(*panels):
    for c, name in zip(panels, ("lysozyme", "green fluorescent protein", "antibody domain"), strict=True):
        mol.ribbon(c, name)
        bar(c, 1 * NM)
        c.caption = name
```

### gallery-folds

An ideal alpha helix and an ideal sheet of four strands that run in opposite directions.

![gallery-folds](gallery-folds.png)

```python
@figure("gallery-folds", size=(FULL, 1.5), panels=2, ratios=(1.5, 1), share=False)
def folds(helix, sheet):
    mol.ribbon(helix, mol.alpha_helix(22))
    bar(helix, 1 * NM)
    helix.caption = "alpha helix"
    mol.ribbon(sheet, mol.beta_sheet(4, 8))
    bar(sheet, 1 * NM)
    sheet.caption = "beta sheet"
```

### gallery-haemoglobin

Haemoglobin: four chains, each with one haem.

![gallery-haemoglobin](gallery-haemoglobin.png)

```python
@figure("gallery-haemoglobin", size=(WIDE, 2.4))
def haemoglobin(c):
    p = mol.ribbon(c, "haemoglobin")
    bar(c, 1 * NM)
    bio.callouts(c, p, (WIDE, 2.4))
```

### gallery-amino-acids

Eight amino acids at pH 7 with one length of bond. The group that all of them share has a tint.

![gallery-amino-acids](gallery-amino-acids.png)

```python
@figure("gallery-amino-acids", size=(FULL, 3.4), panels=8, cols=4)
def amino_acids(*panels):
    for c, name in zip(panels, ("glycine", "alanine", "serine", "cysteine", "aspartate", "lysine", "phenylalanine",
                                "tryptophan"), strict=True):
        mol.structure(c, name, mark={"carboxyl group": "energy", "amino group": "dna"})
        c.caption = name
```

### gallery-atp

ATP: three phosphate groups, the sugar ribose and the base adenine.

![gallery-atp](gallery-atp.png)

```python
@figure("gallery-atp", size=(FULL, 1.6))
def atp(c):
    p = mol.structure(c, "ATP", mark={"phosphate group": "energy", "ribose": "wall"})
    x, y = p.spots["phosphate group"]
    c.text((x - 0.3 * NM, y - 0.36 * NM), "phosphate group", pos="below")
    x, _ = p.spots["ribose"]
    c.text((x, y - 0.40 * NM), "ribose", pos="below")
```

### gallery-lipids

A fatty acid, a phospholipid and cholesterol, with one length of bond.

![gallery-lipids](gallery-lipids.png)

```python
@figure("gallery-lipids", size=(FULL, 2.8))
def lipids(c):
    for name, x, y, to in (("palmitate", 0, 0, 0), ("phosphatidylcholine", 0, -0.75, 0.2),
                           ("cholesterol", 3, -1.45, 0)):
        box = mol.structure(Canvas(), name).box
        p = mol.structure(c, name, at=(x * NM - box[0], y * NM - box[3]))
        c.text(((p.box[0] + p.box[1]) / 2 + to * NM, p.box[2]), name, pos="below")
```

### gallery-sugars

Sugars as rings: a solid wedge comes toward the reader, a hashed wedge goes away.

![gallery-sugars](gallery-sugars.png)

```python
@figure("gallery-sugars", size=(FULL, 1.9), panels=3, ratios=(1, 1, 1.8))
def sugars(*panels):
    for c, name in zip(panels, ("glucose", "ribose", "sucrose"), strict=True):
        mol.structure(c, name)
        c.caption = name
```

### gallery-balls

The room that a molecule takes: each atom is a ball of its van der Waals radius.

![gallery-balls](gallery-balls.png)

```python
@figure("gallery-balls", size=(FULL, 1.9), panels=5, cols=5, share=True)
def balls(*panels):
    for c, name in zip(panels, ("water", "oxygen", "carbon dioxide", "urea", "glucose"), strict=True):
        mol.balls(c, name, letters=True)
        c.caption = name
```

### gallery-balls-sticks

Balls and sticks show the bonds.

![gallery-balls-sticks](gallery-balls-sticks.png)

```python
@figure("gallery-balls-sticks", size=(FULL, 1.3), panels=4, share=False)
def sticks(*panels):
    for c, name in zip(panels, ("water", "methane", "alanine", "glucose"), strict=True):
        mol.balls(c, name, sticks=True)
        c.caption = name
```

## physics.py

Gallery: the physics kit (forces, set-ups, fields, circuits, data and orbits).

### gallery-vectors-physics

A force with its components, forces tip to tail, and a length marked as in a drawing.

![gallery-vectors-physics](gallery-vectors-physics.png)

```python
@figure("gallery-vectors-physics", size=(FULL, 1.7), panels=3)
def vectors(a, b, c):
    ph.coord_axes(a, (0, 0), 2.4, labels=("x", "y"), color="muted")
    fx, fy = ph.components(a, (0, 0), (2, 1.3), labels=("F_x", "F_y"))
    ph.force(a, (0, 0), (2, 1.3), r"\mathbf{F}")
    a.angle((0, 0), (1, 0), (2, 1.3), r"\alpha", r=14)
    assert math.isclose(fx, 2) and math.isclose(fy, 1.3)
    a.caption = "components"
    s = ph.tip_to_tail(b, (0, 0), [(1.6, 0.3), (0.4, 1.2), (-0.8, 0.5)],
                       [r"\mathbf{F}_1", r"\mathbf{F}_2", r"\mathbf{F}_3"], total=r"\mathbf{F}")
    assert math.isclose(s[0], 1.2) and math.isclose(s[1], 2.0)
    b.caption = "a sum"
    body = ph.block(c, (0, 0.35), 1.4, 0.7, label="m")
    ph.ground(c, -1.2, 1.2)
    ph.dimension(c, body.corner("top left"), body.corner("top right"), r"\ell", offset=0.3)
    c.caption = "a length"
```

### gallery-free-body

Free-body diagrams: a point, a block pulled at an angle, and a ball on a string. The net force comes back.

![gallery-free-body](gallery-free-body.png)

```python
@figure("gallery-free-body", size=(FULL, 1.9), panels=3)
def free_body(a, b, c):
    net = ph.free_body(a, [((0, -1.0), "m g"), ((0, 1.0), "N")], body="point")
    assert abs(net).max() < 1e-12
    a.caption = "at rest"
    t = math.radians(30)
    T, mg, f = 1.5, 1.3, 0.4
    N = mg - T * math.sin(t)
    ph.free_body(b, [((T * math.cos(t), T * math.sin(t)), "T"), ((0, -mg), "m g"), ((0, N), "N"), ((-f, 0), "f")],
                 body="block", size=(0.9, 0.6), net=r"\mathbf{F}_{\mathrm{net}}")
    b.caption = "pulled"
    ph.ceiling(c, -0.6, 0.6, 1.6)
    ph.rope(c, [(0, 1.6), (0, 0.18)])
    ph.free_body(c, [((0, 0.9), "T", (0, 0.18)), ((0, -0.9), "m g", (0, -0.18))], body="ball", size=(0.36, 0.36))
    c.caption = "hanging"
```

### gallery-mechanisms

A block on an incline, a spring to a wall, and an Atwood machine on a pulley.

![gallery-mechanisms](gallery-mechanisms.png)

```python
@figure("gallery-mechanisms", size=(FULL, 2.0), panels=3, ratios=(1.2, 1, 1.1))
def mechanisms(a, b, c):
    s = ph.incline(a, base=3.0, angle=30)
    blk = ph.block_on(a, s, 1.6, 0.7, 0.45, label="m")
    ph.coord_axes(a, blk.side("top") + 0.15 * s.n, 0.6, labels=("x", "y"), angle=s.tilt, color="muted")
    a.caption = "an incline"
    ph.wall(b, 0, 0, 1.0, side="left")
    ph.ground(b, 0, 2.8)
    ph.spring(b, (0, 0.3), (1.6, 0.3), label="k")
    ph.block(b, (1.95, 0.3), 0.7, 0.6, label="m")
    b.caption = "a spring"
    ph.ceiling(c, -0.5, 0.5, 2.4)
    p = ph.pulley(c, (0, 1.9), 0.3, support=(0, 2.4))
    m1, m2 = ph.block(c, (-0.3, 0.6), 0.4, 0.4, label="m_1"), ph.block(c, (0.3, 1.0), 0.4, 0.4, label="m_2")
    L = ph.rope_over(c, p, m1.side("top"), m2.side("top"))
    assert L > 0
    c.caption = "a pulley"
```

### gallery-fields

The field lines and the equipotentials of a dipole, and of two equal charges.

![gallery-fields](gallery-fields.png)

```python
@figure("gallery-fields", size=(FULL, 2.2), panels=2)
def fields(a, b):
    dip = [(1, (-1, 0)), (-1, (1, 0))]
    box = (-2.6, 2.6, -1.8, 1.8)
    ph.equipotentials(a, dip, [-1.2, -0.6, -0.25, 0.25, 0.6, 1.2], box=box)
    ph.field_lines(a, dip, n=12, box=box)
    a.caption = "a dipole"
    two = [(1, (-1, 0)), (1, (1, 0))]
    ph.equipotentials(b, two, [1.6, 2.2, 3.0], box=box)
    ph.field_lines(b, two, n=12, box=box)
    b.caption = "two equal charges"
```

### gallery-circuit

A circuit: battery, switch, resistor, lamp, capacitor, inductor, two meters and the current.

![gallery-circuit](gallery-circuit.png)

```python
@figure("gallery-circuit", size=(WIDE, 2.2))
def circuit(c):
    ph.battery(c, (0, 0), (0, 2), r"\mathcal{E}", side=1)
    ph.switch(c, (0, 2), (1.5, 2), "S", side=1)
    ph.resistor(c, (1.5, 2), (3, 2), "R")
    ph.meter(c, (3, 2), (4.5, 2), "A")
    ph.inductor(c, (4.5, 2), (4.5, 0), "L", side=-1)
    ph.capacitor(c, (4.5, 0), (3, 0), "C")
    ph.lamp(c, (3, 0), (1.5, 0))
    ph.resistor(c, (1.5, 0), (0, 0), "R_2", iec=True)
    ph.junction(c, (1.5, 2))
    ph.junction(c, (3, 2))
    ph.wire(c, [(1.5, 2), (1.5, 2.8), (2.25, 2.8)])
    ph.meter(c, (2.25, 2.8), (3, 2.8), "V", r=0.18, label=None)
    ph.wire(c, [(3, 2.8), (3, 2)])
    ph.current(c, (4.5, 2), (4.5, 0), "I", t=0.2)
```

### gallery-data

A plot of data with error bars and a weighted fit, and a plot of computed values in a frame with units.

![gallery-data](gallery-data.png)

```python
@figure("gallery-data", size=(FULL, 2.2), panels=2, aspect="auto", share=False)
def data(a, b):
    t = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
    v = [1.05, 1.92, 3.01, 3.88, 4.95, 5.93]
    dv = [0.2, 0.2, 0.25, 0.25, 0.3, 0.3]
    fit = ph.linear_fit(t, v, dv)
    assert abs(fit.slope - 9.8) < 0.3 and fit.dof == 4
    ph.plot_frame(a, 0, 0.7, 0, 7, x="t", xunit="s", y="v", yunit="m/s", xticks=[0, 0.2, 0.4, 0.6],
                  yticks=[0, 2, 4, 6])
    ph.fit_line(a, fit, 0, 0.68)
    ph.errorbars(a, t, v, dv)
    a.caption = "data and a fit"
    ts = [i * 0.02 for i in range(51)]
    ph.plot_frame(b, 0, 1, -1.2, 1.2, x="t", xunit="s", y="x", yunit="m", yticks=[-1, 0, 1])
    b.curve([(s, math.exp(-1.5 * s) * math.cos(2 * math.pi * 2 * s)) for s in ts])
    b.caption = "a damped oscillator"
```

### gallery-orbits

A Kepler orbit with its foci, apsides and semi-axes, and equal areas swept in equal times.

![gallery-orbits](gallery-orbits.png)

```python
@figure("gallery-orbits", size=(FULL, 2.0), panels=2, ratios=(1.25, 1))
def orbits(a, b):
    o = ph.orbit(a, a=1.5, e=0.6, sun="S", labels={"peri": "P", "apo": "A", "focus": "F'"})
    ph.semi_axes(a, o)
    a.caption = "an ellipse"
    o2 = ph.orbit(b, a=1.5, e=0.6, sun=None, foci=False)
    b.circle(o2.focus, 0.07, color="accent", fill="accent!40")
    areas = []
    for f0 in (0.0, 0.45):
        p0, p1 = o2.at_time(f0), o2.at_time(f0 + 0.1)
        nu0 = math.degrees(math.atan2(*(p0 - o2.focus)[::-1]))
        nu1 = math.degrees(math.atan2(*(p1 - o2.focus)[::-1]))
        areas.append(ph.swept_area(b, o2, nu0 - 0.0, nu1))
    assert abs(areas[0] - areas[1]) < 0.01 * areas[0]
    b.caption = "equal times"
```

### gallery-incline-forces

A free-body diagram on an incline, with the weight split along and across the slope.

![gallery-incline-forces](gallery-incline-forces.png)

```python
@figure("gallery-incline-forces", size=(HALF, 1.9))
def incline_forces(c):
    s = ph.incline(c, base=3.6, angle=25)
    blk = ph.block_on(c, s, 2.2, 0.7, 0.45)
    th = math.radians(25)
    g = 1.6
    ph.components(c, blk.center, (0, -g), labels=(r"m g \sin\theta", r"m g \cos\theta"), axis=s.tilt,
                  pos=("auto", "auto"))
    ph.force(c, blk.center, (0, -g), "m g")
    ph.force(c, blk.side("bottom"), g * math.cos(th) * s.n, "N")
    ph.force(c, blk.side("bottom") + 0.2 * s.u, g * math.sin(th) * s.u, "f")
```

### gallery-cart-graph

A push on a cart, a graph of its speed in a frame beside it, and energy bars, all on one canvas.

![gallery-cart-graph](gallery-cart-graph.png)

```python
@figure("gallery-cart-graph", size=(FULL, 2.0))
def cart_graph(c):
    ph.ground(c, -0.5, 2.4)
    hand = ph.person(c, (0, 0), h=1.4, arm=-40, lean=0.1)
    cart = ph.cart(c, (hand[0] + 0.6, 0), w=1.2, h=0.7, r=0.12, label="m")
    ph.force(c, cart.corner("top left") + (0, 0.2), (0.8, 0), "F", kind="push")
    ph.cm_mark(c, cart.center + (0.35, -0.12), r=0.08)
    f = ph.Frame(c, (0, 4), (0, 2), box=(3.2, 0.1, 5.8, 1.6))
    f.axes("t", "v", "s", "m/s", xticks=range(5), yticks=(0, 1, 2))
    f.curve(lambda t: 0.45 * t, 0, 4, label="v = a t", at=0.9)
    f.errorbars([0.5, 1.5, 2.5, 3.5], [0.25, 0.66, 1.15, 1.55], yerr=0.1)
    ph.energy_bars(c, (7.0, 0.1), [0.5, 1.0], labels=["K", "U"], colors=["accent", "muted"], total=1.5,
                   total_label="E")
```

### gallery-conics

Orbits r = p / (1 + e cos nu) for four eccentricities, and the paths of a ball thrown at three angles.

![gallery-conics](gallery-conics.png)

```python
@figure("gallery-conics", size=(FULL, 2.0), panels=2, ratios=(1, 1.3))
def conics(a, b):
    a.circle((0, 0), 0.07, color="accent", fill="accent!40")
    # Each label goes where its curve is alone: the periapsis of the circle, the apoapsis of the ellipse and the far
    # ends of the open orbits. All four meet at (0, 1) and (0, -1), where r = p.
    for e, dash, at, pos in ((0.0, "solid", 180, "right"), (0.5, "solid", 0, "left"), (1.0, "dashed", -1, "above"),
                             (1.6, "dotted", 0, "below")):
        pts = ph.conic(1.0, e, rmax=2.6)
        col = "accent" if e == 0.5 else "ink"
        a.path(pts, color=col, width=1.0, dash=dash)
        a.label(pts[at], f"e = {e:g}", pos=pos, color=col)
    a.caption = "conics"
    ph.ground(b, -0.4, 10.8)
    for deg in (30, 45, 60):
        path = ph.projectile(10.0, deg)
        b.path(path, color="accent" if deg == 45 else "ink", width=1.0)
        b.label(path[len(path) // 2], f"{deg}^\\circ", pos="above")
    b.caption = "projectiles"
```

## school.py

Gallery: the school kit. Every drawing comes from numbers, so a change of a number changes the picture.

### gallery-counting

Counters in a dice pattern, a die, a ten frame for 7, and tally marks for 7.

![gallery-counting](gallery-counting.png)

```python
@figure("gallery-counting", size=(FULL, 1.3), panels=4, ratios=(1.2, 1, 1.5, 0.8))
def counting(a, b, c, d):
    for p in (a, b, c, d):
        s.kid(p)
    s.dots(a, 6, how="dice")
    a.caption = "counters"
    s.die(b, 5)
    b.caption = "a die"
    s.ten_frame(c, 7)
    c.caption = "a ten frame"
    s.tally(d, 7)
    d.caption = "tally marks"
```

### gallery-base-ten

Base ten blocks for 134: one hundred, three tens and four ones.

![gallery-base-ten](gallery-base-ten.png)

```python
@figure("gallery-base-ten", size=(WIDE, 1.2))
def base_ten(c):
    s.kid(c)
    s.base_ten(c, 1, 3, 4)
```

### gallery-tracks

A number track with jumps of 3, and a part of the hundred square.

![gallery-tracks](gallery-tracks.png)

```python
@figure("gallery-tracks", size=(FULL, 1.9), panels=2, ratios=(1.4, 1), share=False)
def tracks(a, b):
    s.kid(a)
    pos = s.number_track(a, 0, 10, marked=(3, 6, 9))
    s.jumps(a, [pos[k][0] for k in (0, 3, 6, 9)], y=pos[0][1] + 0.35, labels=["+3"] * 3)
    a.caption = "jumps of 3"
    s.kid(b)
    s.hundred_square(b, marked=range(5, 51, 5))
    b.caption = "multiples of 5"
```

### gallery-bars

A bar model of 3 + 5 = 8, and two bars compared.

![gallery-bars](gallery-bars.png)

```python
@figure("gallery-bars", size=(FULL, 1.5), panels=2)
def bars(a, b):
    s.kid(a)
    s.bar(a, [3, 5], ["3", "5"], unit=0.6, total="8")
    a.caption = "parts and whole"
    s.kid(b)
    s.compare_bars(b, 7, 4, "7", "4", names=("Ana", "Ben"), unit=0.6)
    b.caption = "compare"
```

### gallery-balance-machine

A balance scale for 2x + 1 = 7, and a function machine for 3n + 2.

![gallery-balance-machine](gallery-balance-machine.png)

```python
@figure("gallery-balance-machine", size=(FULL, 1.6), panels=2)
def balance_machine(a, b):
    s.kid(a)
    s.balance(a, ["x", "x", "1"], ["7"])
    a.caption = "a balance"
    s.kid(b, "normalsize")
    s.machine(b, [r"\times 3", r"+\,2"], ["n", "3n", "3n + 2"], under=["5", "15", "17"])
    b.caption = "a machine"
```

### gallery-arrays-fractions

An array of 3 rows of 4, a fraction strip for 3/5, and a fraction circle for 3/8.

![gallery-arrays-fractions](gallery-arrays-fractions.png)

```python
@figure("gallery-arrays-fractions", size=(FULL, 1.5), panels=3, ratios=(1, 1.6, 0.8))
def arrays_fractions(a, b, c):
    for p in (a, b, c):
        s.kid(p)
    s.array(a, 3, 4)
    a.caption = r"$3 \times 4$"
    s.fraction_strip(b, 5, 3)
    b.caption = "a strip"
    s.fraction_circle(c, 8, 3)
    c.caption = "a circle"
```

### gallery-grid-icons

A coordinate grid with a point, and the icons: car, apple and coin.

![gallery-grid-icons](gallery-grid-icons.png)

```python
@figure("gallery-grid-icons", size=(FULL, 1.6), panels=2, ratios=(1, 1.4), share=False)
def grid_icons(a, b):
    s.kid(a, "normalsize")
    s.coordinate_grid(a, 0, 5, 0, 3)
    a.point((3, 2), r"(3,\,2)", color="accent", r=2.2)
    a.caption = "a grid"
    s.kid(b)
    s.road(b, -0.2, 3.2, -0.05, width=1.0)
    s.car(b, (1.4, 0), s=1.2)
    s.apple(b, (4.2, 0.2), s=1.0)
    s.coin(b, (5.6, 0.2), s=1.0, value="5")
    b.caption = "icons"
```

## tissues.py

Gallery: the biology kit, tissues, nerve and muscle, blood vessels and blood cells at true size.

### gallery-epithelium-levels

The lining of the small intestine.

![gallery-epithelium-levels](gallery-epithelium-levels.png)

```python
@figure("gallery-epithelium-levels", size=(FULL, 2.0), panels=3, share=False)
def epithelium_levels(*panels):
    three(panels, bio.epithelium, 10)
```

### gallery-neuron-levels

A motor neuron. The two strokes on the axon say that a piece is left out.

![gallery-neuron-levels](gallery-neuron-levels.png)

```python
@figure("gallery-neuron-levels", size=(FULL, 1.6), panels=3, share=False)
def neuron_levels(*panels):
    three(panels, bio.neuron, 50)
```

### gallery-synapse-levels

The end of an axon on a spine of a dendrite.

![gallery-synapse-levels](gallery-synapse-levels.png)

```python
@figure("gallery-synapse-levels", size=(FULL, 1.3), panels=3, share=False)
def synapse_levels(*panels):
    three(panels, bio.synapse, 0.5, drop=0.03)
```

### gallery-synaptic-cleft-levels

The place where the vesicles open.

![gallery-synaptic-cleft-levels](gallery-synaptic-cleft-levels.png)

```python
@figure("gallery-synaptic-cleft-levels", size=(FULL, 1.8), panels=3, share=False)
def synaptic_cleft_levels(*panels):
    three(panels, bio.synaptic_cleft, 50 * NM)
```

### gallery-sarcomere-levels

One sarcomere between two Z discs.

![gallery-sarcomere-levels](gallery-sarcomere-levels.png)

```python
@figure("gallery-sarcomere-levels", size=(FULL, 3.3), panels=3, cols=1, share=False)
def sarcomere_levels(*panels):
    three(panels, bio.sarcomere, 0.5, drop=0.015)
```

### gallery-muscle-fibre-levels

A fibre of skeletal muscle with its stripes.

![gallery-muscle-fibre-levels](gallery-muscle-fibre-levels.png)

```python
@figure("gallery-muscle-fibre-levels", size=(FULL, 1.2), panels=3, share=False)
def muscle_fibre_levels(*panels):
    three(panels, bio.muscle_fibre, 20)
```

### gallery-vessel-levels

An artery, cut across.

![gallery-vessel-levels](gallery-vessel-levels.png)

```python
@figure("gallery-vessel-levels", size=(FULL, 1.9), panels=3, share=False)
def vessel_levels(*panels):
    three(panels, bio.vessel, 2e3)
```

### gallery-capillary-levels

A capillary with a red blood cell.

![gallery-capillary-levels](gallery-capillary-levels.png)

```python
@figure("gallery-capillary-levels", size=(FULL, 1.9), panels=3, share=False)
def capillary_levels(*panels):
    three(panels, bio.vessel, 5, kind="capillary")
```

### gallery-blood-cells-levels

The cells of the blood at one scale, each at three levels of detail.

![gallery-blood-cells-levels](gallery-blood-cells-levels.png)

```python
@figure("gallery-blood-cells-levels", size=(FULL, 2.2))
def blood_cells_levels(c):
    for level in (1, 2, 3):
        y = -12.5 * level
        bio.red_cell(c, (0, y), level=level)
        bio.red_cell(c, (9.5, y), level=level, side=True)
        for i, kind in enumerate(("neutrophil", "eosinophil", "basophil", "lymphocyte", "monocyte")):
            bio.white_cell(c, (20 + 11 * i, y), level=level, kind=kind)
        bio.platelet(c, (73, y), level=level)
        bio.platelet(c, (78, y), level=level, side=True)
    bio.scale_bar(c, (70, -46), 10)
```

### gallery-epithelium

The lining of the small intestine with all its labels.

![gallery-epithelium](gallery-epithelium.png)

```python
@figure("gallery-epithelium", size=(FULL, 3.0))
def epithelium(c):
    plate(c, bio.epithelium(c, level=3), 3.0, 10)
```

### gallery-neuron

A motor neuron with its labels.

![gallery-neuron](gallery-neuron.png)

```python
@figure("gallery-neuron", size=(FULL, 2.4))
def neuron(c):
    plate(c, bio.neuron(c, level=2), 2.4, 50)
```

### gallery-synapse

A synapse with its labels.

![gallery-synapse](gallery-synapse.png)

```python
@figure("gallery-synapse", size=(FULL, 2.2))
def synapse(c):
    plate(c, bio.synapse(c, level=3), 2.2, 0.5)
```

### gallery-synaptic-cleft

The transmitter leaves a vesicle and reaches the receptors.

![gallery-synaptic-cleft](gallery-synaptic-cleft.png)

```python
@figure("gallery-synaptic-cleft", size=(FULL, 2.2))
def synaptic_cleft(c):
    plate(c, bio.synaptic_cleft(c, level=3), 2.2, 50 * NM)
```

### gallery-sarcomere

The filaments of a sarcomere.

![gallery-sarcomere](gallery-sarcomere.png)

```python
@figure("gallery-sarcomere", size=(FULL, 1.3))
def sarcomere(c):
    plate(c, bio.sarcomere(c, level=3, rows=4), 1.3, 0.5)
```

### gallery-sliding-filaments

The filaments slide past each other: the I bands get shorter, the A band does not.

![gallery-sliding-filaments](gallery-sliding-filaments.png)

```python
@figure("gallery-sliding-filaments", size=(FULL, 2.9), panels=2, cols=1)
def sliding_filaments(a, b):
    for c, long, words in ((a, 2.6, "at rest"), (b, 2.1, "shortened")):
        p = bio.sarcomere(c, level=2, long=long, rows=4, bands=True)
        c.caption = words
        assert p.size[0] > long
    bio.scale_bar(b, (1.0, -0.2), 0.5)
```

### gallery-muscle-fibre

A muscle fibre with a capillary on it.

![gallery-muscle-fibre](gallery-muscle-fibre.png)

```python
@figure("gallery-muscle-fibre", size=(FULL, 1.9))
def muscle_fibre(c):
    plate(c, bio.muscle_fibre(c, level=3), 1.9, 20)
```

### gallery-artery

The wall of an artery.

![gallery-artery](gallery-artery.png)

```python
@figure("gallery-artery", size=(FULL, 2.8))
def artery(c):
    plate(c, bio.vessel(c, level=3), 2.8, 2e3)
```

### gallery-capillary

The wall of a capillary.

![gallery-capillary](gallery-capillary.png)

```python
@figure("gallery-capillary", size=(FULL, 2.2))
def capillary(c):
    plate(c, bio.vessel(c, level=3, kind="capillary"), 2.2, 5)
```

### gallery-artery-vein

An artery and a vein at one scale.

![gallery-artery-vein](gallery-artery-vein.png)

```python
@figure("gallery-artery-vein", size=(FULL, 2.2))
def artery_vein(c):
    a = bio.vessel(c, level=2)
    v = bio.vessel(c, (9.5e3, 0), level=2, kind="vein")
    for p, name in ((a, "artery"), (v, "vein")):
        c.text((p.centre[0], a.box[2]), name, pos="below")
    bio.scale_bar(c, (a.box[1] - 5e2, a.box[2] - 3e2), 2e3)
```

### gallery-blood-cells

The cells of human blood and a red cell of a frog, at one scale.

![gallery-blood-cells](gallery-blood-cells.png)

```python
@figure("gallery-blood-cells", size=(FULL, 2.1))
def blood_cells(c):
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
```
