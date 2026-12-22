"""Gallery: the molecule kit, DNA and RNA, proteins and small molecules at true size."""

from bhb.figlib import FULL, WIDE, Canvas, bio, figure, mol

CODE = "C1"
NM = bio.NM


def bar(c, long, gap=0.06):
    """A scale bar under the right end of the drawing."""
    x0, x1, y0, _ = c.bbox()
    bio.scale_bar(c, (x1 - long, y0 - gap * (x1 - x0)), long)


@figure("gallery-dna", size=(FULL, 1.45))
def dna(c):
    """The B form of DNA, three turns. The helix is right-handed: the strands in front fall to the right."""
    p = mol.dna(c, pairs=32, ends=True)
    bar(c, 2 * NM, 0.02)
    bio.callouts(c, {k: v for k, v in p.spots.items() if k != "base pair"}, (FULL, 1.45))


@figure("gallery-dna-levels", size=(FULL, 1.25), panels=3, share=False)
def dna_levels(*panels):
    """The helix with pairs as bars, with its bases, and with all its atoms."""
    for level, c in enumerate(panels, start=1):
        mol.dna(c, pairs=12, level=level)
        bar(c, 1 * NM, 0.04)
        c.caption = f"level {level}"


@figure("gallery-dna-ladder", size=(FULL, 1.45))
def dna_ladder(c):
    """The two strands of DNA side by side: A pairs with T, G pairs with C."""
    mol.dna(c, form="ladder", seq="GATTACAGGCTC", letters=True, ends=True)


@figure("gallery-dna-line", size=(FULL, 0.9))
def dna_line(c):
    """DNA as a line at true thickness, along a path: 150 nm of DNA."""
    path = bio.shape.spline([(0, 0), (22 * NM, 11 * NM), (50 * NM, -4 * NM), (80 * NM, 9 * NM), (108 * NM, -3 * NM),
                             (138 * NM, 5 * NM)])
    mol.dna(c, form="line", path=path)
    bar(c, 20 * NM, 0.03)


@figure("gallery-dna-rna", size=(FULL, 2.6))
def dna_rna(c):
    """The B form of DNA and the A form of double-stranded RNA, 21 pairs each, at one scale."""
    a = mol.dna(c, pairs=21)
    b = mol.rna(c, at=(0, -3.2 * NM), form="helix", pairs=21)
    for p, name in ((a, "DNA"), (b, "RNA")):
        c.text((a.box[0] - 0.2 * NM, (p.box[2] + p.box[3]) / 2), name, pos="left")
    bio.scale_bar(c, (a.box[1] - 1 * NM, b.box[2]), 1 * NM)


@figure("gallery-rna", size=(FULL, 2.6))
def rna(c):
    """One strand of RNA, and a hairpin that a strand makes with itself."""
    mol.rna(c, seq="AUGGCUACGUUAGC", letters=True, ends=True)
    mol.rna(c, form="ladder", at=(0, -3.0 * NM), letters=True, ends=True)


@figure("gallery-proteins", size=(FULL, 3.3))
def proteins(c):
    """Ten proteins at one scale, among them an antibody, rubisco, a nucleosome and a piece of an actin filament."""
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


WORD = {"green fluorescent protein": "GFP"}


@figure("gallery-antibody", size=(WIDE, 2.2))
def antibody(c):
    """An antibody of the class IgG: two heavy and two light chains."""
    p = mol.protein(c, "antibody", level=3)
    bar(c, 5 * NM)
    bio.callouts(c, p, (WIDE, 2.2))


@figure("gallery-ribbons", size=(FULL, 2.0), panels=3, share=False)
def ribbons(*panels):
    """The course of the chain: lysozyme, green fluorescent protein and one domain of an antibody."""
    for c, name in zip(panels, ("lysozyme", "green fluorescent protein", "antibody domain"), strict=True):
        mol.ribbon(c, name)
        bar(c, 1 * NM)
        c.caption = name


@figure("gallery-folds", size=(FULL, 1.5), panels=2, ratios=(1.5, 1), share=False)
def folds(helix, sheet):
    """An ideal alpha helix and an ideal sheet of four strands that run in opposite directions."""
    mol.ribbon(helix, mol.alpha_helix(22))
    bar(helix, 1 * NM)
    helix.caption = "alpha helix"
    mol.ribbon(sheet, mol.beta_sheet(4, 8))
    bar(sheet, 1 * NM)
    sheet.caption = "beta sheet"


@figure("gallery-haemoglobin", size=(WIDE, 2.4))
def haemoglobin(c):
    """Haemoglobin: four chains, each with one haem."""
    p = mol.ribbon(c, "haemoglobin")
    bar(c, 1 * NM)
    bio.callouts(c, p, (WIDE, 2.4))


@figure("gallery-amino-acids", size=(FULL, 3.4), panels=8, cols=4)
def amino_acids(*panels):
    """Eight amino acids at pH 7 with one length of bond. The group that all of them share has a tint."""
    for c, name in zip(panels, ("glycine", "alanine", "serine", "cysteine", "aspartate", "lysine", "phenylalanine",
                                "tryptophan"), strict=True):
        mol.structure(c, name, mark={"carboxyl group": "energy", "amino group": "dna"})
        c.caption = name


@figure("gallery-atp", size=(FULL, 1.6))
def atp(c):
    """ATP: three phosphate groups, the sugar ribose and the base adenine."""
    p = mol.structure(c, "ATP", mark={"phosphate group": "energy", "ribose": "wall"})
    x, y = p.spots["phosphate group"]
    c.text((x - 0.3 * NM, y - 0.36 * NM), "phosphate group", pos="below")
    x, _ = p.spots["ribose"]
    c.text((x, y - 0.40 * NM), "ribose", pos="below")


@figure("gallery-lipids", size=(FULL, 2.8))
def lipids(c):
    """A fatty acid, a phospholipid and cholesterol, with one length of bond."""
    for name, x, y, to in (("palmitate", 0, 0, 0), ("phosphatidylcholine", 0, -0.75, 0.2),
                           ("cholesterol", 3, -1.45, 0)):
        box = mol.structure(Canvas(), name).box
        p = mol.structure(c, name, at=(x * NM - box[0], y * NM - box[3]))
        c.text(((p.box[0] + p.box[1]) / 2 + to * NM, p.box[2]), name, pos="below")


@figure("gallery-sugars", size=(FULL, 1.9), panels=3, ratios=(1, 1, 1.8))
def sugars(*panels):
    """Sugars as rings: a solid wedge comes toward the reader, a hashed wedge goes away."""
    for c, name in zip(panels, ("glucose", "ribose", "sucrose"), strict=True):
        mol.structure(c, name)
        c.caption = name


@figure("gallery-balls", size=(FULL, 1.9), panels=5, cols=5, share=True)
def balls(*panels):
    """The room that a molecule takes: each atom is a ball of its van der Waals radius."""
    for c, name in zip(panels, ("water", "oxygen", "carbon dioxide", "urea", "glucose"), strict=True):
        mol.balls(c, name, letters=True)
        c.caption = name


@figure("gallery-balls-sticks", size=(FULL, 1.3), panels=4, share=False)
def sticks(*panels):
    """Balls and sticks show the bonds."""
    for c, name in zip(panels, ("water", "methane", "alanine", "glucose"), strict=True):
        mol.balls(c, name, sticks=True)
        c.caption = name
