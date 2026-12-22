"""The sizes of the parts of the biology kit, each with its source: the one table that the drawings read.

A drawing never holds a size of its own: it asks size("chloroplast length"), in micrometres. An entry has the value that
the drawing uses, the range that the source gives when it has one, the organism with the condition, and the source: a
BioNumbers number (BNID, https://bionumbers.hms.harvard.edu) or a DOI. `kind` says how sure it is: "measured" is a
measurement in the source, "typical" is a round value of a review or a textbook, and "model" is a choice of the drawing
that has no source of its own (the note says why).

Each source was opened on 2026-12-22. The table has the form of numbers.yaml of the handbook, so its entries can move
there when that registry takes them.
"""

from __future__ import annotations

from dataclasses import dataclass

UNIT = {"nm": 1e-3, "um": 1.0, "mm": 1e3, "cm": 1e4, "m": 1e6, "um2": 1.0, "um3": 1.0, "deg": 1.0, "1": 1.0}


@dataclass(frozen=True)
class Size:
    value: float
    unit: str
    organism: str
    source: str                     # "BNID 100001" or "doi 10.1242/jcs.01113"
    low: float | None = None
    high: float | None = None
    kind: str = "measured"          # measured, typical or model
    note: str = ""


SIZES: dict[str, Size] = {
    # ---------------------------------------------------------------- the bacterium
    "bacterium length": Size(2.4, "um", "Escherichia coli B/r, the length grows with the growth rate", "BNID 100001",
                             1.94, 2.72),
    "bacterium width": Size(0.9, "um", "Escherichia coli, by strain and medium", "BNID 111686", 0.73, 1.5,
                            note="0.73 um in BNID 111686 and 1.0 to 1.5 um in BNID 106576; the drawing takes a value"
                                 " between them"),
    "periplasm": Size(14, "nm", "Escherichia coli", "BNID 109174", 11, 16),
    "peptidoglycan": Size(6.35, "nm", "Escherichia coli", "BNID 105385", 5.8, 6.9),
    "bacterial membrane": Size(4.5, "nm", "Caulobacter crescentus, the inner and the outer membrane", "BNID 104912"),
    "flagellum length": Size(7, "um", "Escherichia coli", "BNID 100095", 5, 10),
    "flagellum width": Size(20, "nm", "Escherichia coli", "BNID 100095"),
    "flagellum pitch": Size(2.5, "um", "Escherichia coli, a left-handed helix", "BNID 109341"),
    "flagellum helix": Size(0.5, "um", "Escherichia coli, the diameter of the helix", "BNID 109341"),
    "pilus width": Size(7, "nm", "Escherichia coli, type 1 pili", "BNID 103337", 6, 8),
    "pilus length": Size(0.8, "um", "Escherichia coli", "BNID 103337", kind="model",
                         note="the source gives the width only"),
    "bacterial ribosomes": Size(24000, "1", "Escherichia coli, for each cell", "BNID 101441", 6800, 72000,
                                note="the range goes from slow to fast growth; 24000 is the value of BNID 114935"),
    # ---------------------------------------------------------------- the animal cell
    "animal cell width": Size(15, "um", "HeLa cell, human", "BNID 108871", 13, 17),
    "animal cell volume": Size(2425, "um3", "HeLa cell, human", "BNID 103725", 1198, 4290),
    "animal nucleus width": Size(9, "um", "HeLa cell, human", "BNID 104990", 7.5, 11,
                                 note="7.5 um from the volume 0.22 pl of BNID 104990 and 11 um from the 690 um3 of"
                                      " BNID 104716, both as spheres"),
    "microvillus width": Size(100, "nm", "HeLa cell, human", "BNID 103717"),
    "nucleolus width": Size(3, "um", "eukaryotic cells, from the ratio 0.9 to 2.6 of the radii of nucleolus and"
                                     " nucleus", "BNID 113849", kind="typical"),
    "nuclear pore width": Size(120, "nm", "vertebrates", "BNID 103695"),
    "nuclear pore density": Size(7, "1", "MDCK cell, dog, pores on 1 um2", "BNID 110698"),
    "nuclear envelope gap": Size(40, "nm", "animal cells, between the two membranes", "doi 10.1083/jcb.201405081",
                                 30, 50),
    "cell membrane": Size(4, "nm", "fluid lipid bilayers", "BNID 105298", 3.4, 4.4),
    "lipid area": Size(0.5, "1", "nm2 of membrane for each lipid", "BNID 106993", 0.4, 0.66, kind="typical"),
    "ER lumen": Size(47, "nm", "sheets and tubes in mammalian cells", "doi 10.1016/j.cell.2010.11.007", 45, 50),
    "ER spacing": Size(270, "nm", "stacked sheets in a nerve cell of a mouse, between their surfaces",
                       "doi 10.1016/j.cell.2013.06.031", 204, 420),
    "Golgi cisterna length": Size(0.75, "um", "HeLa and other mammalian cells", "doi 10.1111/j.1600-0854.2012.01343.x",
                                  0.45, 1.1, note="0.445 um in HeLa cells (the DOI), 0.7 to 1.1 um in other organisms"
                                                  " (doi 10.1101/cshperspect.a005181)"),
    "Golgi cisterna lumen": Size(15, "nm", "mammalian cells", "doi 10.1038/s41467-017-00570-z", 10, 20, kind="typical"),
    "Golgi gap": Size(16, "nm", "rat kidney cell (NRK), between two cisternae", "doi 10.1083/jcb.144.6.1135", 10, 20),
    "Golgi vesicle width": Size(60, "nm", "rat kidney cell (NRK)", "doi 10.1083/jcb.144.6.1135", 50, 80),
    "Golgi membrane": Size(4, "nm", "rat liver cell", "BNID 105820"),
    "mitochondrion width": Size(0.565, "um", "human cell line U2OS", "doi 10.1038/s41556-025-01620-1"),
    "mitochondrion length": Size(1.5, "um", "human cell line U2OS", "doi 10.1038/s41556-025-01620-1"),
    "mitochondrial membrane": Size(5, "nm", "human cell line U2OS", "doi 10.1038/s41556-025-01620-1"),
    "intermembrane space": Size(10, "nm", "human cell line U2OS", "doi 10.1038/s41556-025-01620-1"),
    "crista lumen": Size(10, "nm", "human cell line U2OS", "doi 10.1038/s41556-025-01620-1", 6, 17),
    "crista spacing": Size(94, "nm", "human cell line U2OS", "doi 10.1038/s41556-025-01620-1", 79, 94),
    "mitochondrial nucleoid": Size(100, "nm", "mammalian cells", "BNID 116453"),
    "lysosome width": Size(0.5, "um", "mammalian cells", "BNID 106072", 0.1, 1.2),
    "peroxisome width": Size(0.2, "um", "animal cells", "BNID 113108", 0.1, 0.2),
    "endosome width": Size(0.76, "um", "HeLa cell, late endosomes", "BNID 104378"),
    "transport vesicle width": Size(50, "nm", "eukaryotic cells", "BNID 101799"),
    "centriole length": Size(0.5, "um", "animal cells", "BNID 105741"),
    "centriole width": Size(0.2, "um", "animal cells", "BNID 105741"),
    "ribosome width": Size(30, "nm", "eukaryotic cells, round value", "BNID 100483", kind="typical"),
    "bacterial ribosome width": Size(26, "nm", "Escherichia coli", "BNID 100121"),
    "microtubule width": Size(23, "nm", "eukaryotic cells", "BNID 109237", 23, 25),
    "tubulin rise": Size(8.17, "nm", "brain microtubule, the length of one dimer along the tube",
                         "doi 10.1038/s41594-026-01787-7"),
    "protofilaments": Size(13, "1", "microtubules in cells", "BNID 110104", 12, 17),
    "actin filament width": Size(7, "nm", "eukaryotic cells", "BNID 106124", 5, 9),
    "actin rise": Size(2.73, "nm", "rabbit muscle actin, for each subunit", "doi 10.1073/pnas.1807028115"),
    "actin twist": Size(-166.5, "deg", "rabbit muscle actin, for each subunit", "doi 10.1073/pnas.1807028115"),
    "intermediate filament width": Size(10, "nm", "animal cells", "BNID 106125", 8, 10),
    # ---------------------------------------------------------------- nucleic acids
    "DNA rise": Size(0.34, "nm", "B-DNA, for each base pair", "BNID 100667"),
    "DNA turn": Size(10.5, "1", "B-DNA, base pairs in one turn, right-handed", "BNID 100668"),
    "DNA width": Size(2.04, "nm", "B-DNA, fibre diffraction", "BNID 105243"),
    "DNA minor groove": Size(0.6, "nm", "B-DNA", "BNID 109585", 0.59, 0.61),
    "DNA major groove": Size(1.125, "nm", "B-DNA", "BNID 109584", 1.12, 1.13),
    "RNA rise": Size(0.28, "nm", "A-form double-stranded RNA, for each base pair", "doi 10.1371/journal.pone.0256070"),
    "RNA turn": Size(11, "1", "A-form double-stranded RNA, base pairs in one turn, right-handed",
                     "doi 10.1371/journal.pone.0256070"),
    "RNA width": Size(2.4, "nm", "A-form double-stranded RNA", "doi 10.1371/journal.pone.0256070"),
    "RNA stretch": Size(0.59, "nm", "single-stranded RNA, the length for each nucleotide when it is stretched",
                        "doi 10.1002/advs.202522779"),
    # ---------------------------------------------------------------- the yeast cell
    "yeast width": Size(5, "um", "Saccharomyces cerevisiae", "BNID 100451", 3, 6),
    "yeast wall": Size(70, "nm", "Saccharomyces cerevisiae", "BNID 108266", 55, 85),
    "yeast nucleus width": Size(2.2, "um", "Saccharomyces cerevisiae", "BNID 106356", 1.85, 2.7,
                                note="spheres of 10.3 um3 (the BNID) and 3.3 um3 (BNID 101396)"),
    "yeast vacuole width": Size(1.9, "um", "Saccharomyces cerevisiae", "none", kind="model",
                                note="drawn from the look of the cell in micrographs; no source was opened"),
    "lipid droplet width": Size(0.45, "um", "Saccharomyces cerevisiae", "BNID 113111", 0.3, 1.0),
    # ---------------------------------------------------------------- the plant cell
    "plant cell section": Size(1335, "um2", "Arabidopsis thaliana, the section of a mesophyll cell", "BNID 100825"),
    "plant vacuole share": Size(0.79, "1", "spinach, mesophyll cell, share of the volume", "BNID 104368"),
    "chloroplasts": Size(100, "1", "Arabidopsis thaliana, for each mesophyll cell", "BNID 109053", 80, 120),
    "plant wall": Size(100, "nm", "onion, primary wall", "BNID 106007"),
    "plasmodesma width": Size(50, "nm", "plants", "BNID 100594"),
    "plant nucleus width": Size(6, "um", "mesophyll cell", "none", kind="model",
                                note="no source was opened for a mesophyll cell"),
    "chloroplast length": Size(5, "um", "higher plants", "BNID 107012"),
    "chloroplast width": Size(2.5, "um", "higher plants", "BNID 107012"),
    "granum width": Size(0.44, "um", "higher plants", "BNID 107143", 0.3, 0.6),
    "grana": Size(50, "1", "higher plants, for each chloroplast", "BNID 107013", 40, 60),
    "thylakoid repeat": Size(17.0, "nm", "Arabidopsis thaliana, stacked, in the dark", "doi 10.1002/pld3.280",
                             16.3, 17.2),
    "thylakoid width": Size(12.7, "nm", "Arabidopsis thaliana, two membranes and the lumen", "doi 10.1002/pld3.280",
                            12.2, 13.2),
    "thylakoid membrane": Size(4.9, "nm", "Chlamydomonas reinhardtii", "BNID 111325"),
}


def size(name: str) -> float:
    """The size in micrometres (an area in um2, a volume in um3; a count or an angle as it is)."""
    s = SIZES[name]
    return s.value * UNIT[s.unit]


def source(name: str) -> str:
    return SIZES[name].source
