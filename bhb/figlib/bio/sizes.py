"""The sizes of the parts of the biology kit, each with its source: the one table that the drawings read.

A drawing never holds a size of its own: it asks size("chloroplast length"), in micrometres. An entry has the value that
the drawing uses, the range that the source gives when it has one, the organism with the condition, and the source: a
BioNumbers number (BNID, https://bionumbers.hms.harvard.edu), a DOI or a stable page. `kind` says how sure it is:
"measured" is a measurement in the source, "typical" is a round value of a review or a textbook, and "model" is a choice
of the drawing that has no source of its own (the note says why).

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
    source: str                     # "BNID 100001", "doi 10.1242/jcs.01113" or a stable page
    low: float | None = None
    high: float | None = None
    kind: str = "measured"          # measured, typical or model
    note: str = ""


# LibreTexts, Human Anatomy (Lange and others), 18.2: a table of the typical vessels
VESSELS = "https://med.libretexts.org/@go/page/63484"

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
    # ---------------------------------------------------------------- whole bodies
    "person height": Size(1.7, "m", "human, men of Germany born from 1865 to 1975", "doi 10.1002/ajhb.70085", 1.658,
                          1.801,
                          note="the means of the first and the last years are the range; 1.7 m is a round value in it"),
    "mouse length": Size(86, "mm", "house mouse C57BL/6J, 10 weeks, from the nose to the root of the tail",
                         "doi 10.1097/OPX.0000000000001036"),
    "fly length": Size(2.5, "mm", "Drosophila melanogaster, adult", "BNID 100750"),
    "fly wing length": Size(2.2, "mm", "Drosophila melanogaster, adult female", "none", kind="model",
                            note="no measurement was opened; the wing is a little shorter than the body"),
    "worm length": Size(1051, "um", "Caenorhabditis elegans N2, hermaphrodite, first day as an adult",
                        "doi 10.17912/micropub.biology.001299", 970, 1133),
    "worm width": Size(61.5, "um", "Caenorhabditis elegans N2, hermaphrodite, first day as an adult",
                       "doi 10.17912/micropub.biology.001299", 58.9, 64.1),
    "fish length": Size(25, "mm", "zebrafish, adult, without the tail fin", "doi 10.1089/zeb.2014.0976",
                        kind="model", note="the source says that an adult is longer than 18 mm; 25 mm is our choice"),
    "frog length": Size(105, "mm", "Xenopus laevis, adult female, from the snout to the vent",
                        "doi 10.3390/ani16233836",
                        80, 130, note="the middle of the range of the source"),
    "flower length": Size(4, "mm", "Arabidopsis thaliana, open flower without its stalk", "none", kind="model",
                          note="no measurement was opened; the parts have the proportions of the look of the flower"),
    "seed length": Size(14.2, "mm", "kidney bean (Phaseolus vulgaris), dry seed", "doi 10.1038/s41598-025-29392-6"),
    "seed width": Size(9.55, "mm", "kidney bean (Phaseolus vulgaris), dry seed", "doi 10.1038/s41598-025-29392-6"),
    # ---------------------------------------------------------------- tissues
    "enterocyte height": Size(30.3, "um", "rat, jejunum, control animals", "doi 10.1590/s0100-879x2004001100006",
                              28, 32.6),
    "enterocyte volume": Size(1400, "um3", "human, small intestine", "BNID 111216"),
    "enterocyte width": Size(6.8, "um", "human, small intestine", "BNID 111216", kind="model",
                             note="from the volume of the source and the height of 30.3 um, as a square column"),
    "enterocyte nucleus length": Size(8.5, "um", "human, small intestine", "none", kind="model",
                                      note="drawn from the look of the cell in micrographs; no source was opened"),
    "brush border": Size(1, "um", "small intestine, the length of a microvillus", "BNID 111734"),
    "brush border microvilli": Size(3000, "1", "small intestine, for each cell, the largest number", "BNID 111733"),
    "neuron body width": Size(57.6, "um", "cat, alpha motor neuron of the spinal cord", "BNID 112111"),
    "axon width": Size(6.7, "um", "cat, axon of an alpha motor neuron", "BNID 112111"),
    "axon to fibre ratio": Size(0.6, "1", "myelinated axons, the width of the axon as a share of the width with the"
                                          " myelin", "BNID 110610"),
    "node length": Size(1, "um", "large myelinated axons of nerves", "doi 10.1152/jn.00338.2015", kind="typical"),
    "internode length": Size(1, "mm", "large myelinated axons of nerves", "doi 10.1152/jn.00338.2015", kind="typical"),
    "axon terminal width": Size(1.24, "um", "turtle, visual cortex", "BNID 115068", kind="model",
                                note="a sphere of the median volume of the source, 1 um3 (0.05 to 10.1 um3)"),
    "synaptic cleft": Size(25, "nm", "chemical synapses", "BNID 112017", 20, 40, note="the range is of BNID 100721"),
    "synaptic vesicle width": Size(45, "nm", "human brain", "BNID 102706", 40, 50),
    "postsynaptic density thickness": Size(30, "nm", "rat brain", "BNID 114331"),
    "postsynaptic density length": Size(300, "nm", "rat brain", "BNID 114331"),
    "spine head width": Size(0.551, "um", "human cortex", "doi 10.3389/fncom.2026.1862383"),
    "spine neck width": Size(0.148, "um", "human cortex", "doi 10.3389/fncom.2026.1862383"),
    "spine neck length": Size(1.272, "um", "human cortex", "doi 10.3389/fncom.2026.1862383"),
    "dendrite width": Size(0.8, "um", "thin branch of a dendrite", "none", kind="model",
                           note="no source was opened"),
    "sarcomere length": Size(2.6, "um", "human skeletal muscle", "doi 10.1002/ana.24654", kind="model",
                             note="the source says that the filaments overlap best up to about this length"),
    "thick filament length": Size(1.6, "um", "human skeletal muscle", "doi 10.1002/ana.24654"),
    "thin filament length": Size(1.2, "um", "human skeletal muscle", "doi 10.1002/ana.24654", 1.1, 1.3),
    "thick filament width": Size(15, "nm", "vertebrate skeletal muscle", "none", kind="model",
                                 note="no source was opened"),
    "thick filament spacing": Size(43, "nm", "vertebrate skeletal muscle", "none", kind="model",
                                   note="no source was opened; it falls when the sarcomere gets longer"),
    "thick filament crown": Size(14.3, "nm", "vertebrate skeletal muscle, between two rows of heads", "none",
                                 kind="model", note="no source was opened"),
    "myofibril width": Size(1, "um", "vertebrate skeletal muscle", "none", kind="model", note="no source was opened"),
    "muscle fibre width": Size(50, "um", "human skeletal muscle", "none", kind="model",
                               note="no source was opened for human muscle; a fibre of a mouse is 17 um wide"
                                    " (BNID 101974)"),
    "artery lumen": Size(6, "mm", "human, muscular artery", VESSELS, kind="typical"),
    "artery wall": Size(1, "mm", "human, muscular artery", VESSELS, kind="typical"),
    "vein lumen": Size(5, "mm", "human", VESSELS, kind="typical"),
    "vein wall": Size(0.5, "mm", "human", VESSELS, kind="typical"),
    "capillary lumen": Size(9, "um", "human", VESSELS, kind="typical"),
    "capillary wall": Size(0.5, "um", "human", VESSELS, kind="typical"),
    # ---------------------------------------------------------------- blood cells
    "red cell width": Size(7.7, "um", "human", "BNID 108239"),
    "red cell thickness": Size(2, "um", "human, at the rim", "BNID 100799"),
    "frog red cell length": Size(17.8, "um", "Xenopus laevis", "BNID 102924", 16, 19.7,
                                 note="the middle of the range of the source"),
    "frog red cell width": Size(11.5, "um", "Xenopus laevis", "BNID 102924", 9.5, 13.6,
                                note="the middle of the range of the source"),
    "neutrophil width": Size(8.4, "um", "human, not spread on glass", "BNID 100510", 7.3, 9.7),
    "lymphocyte width": Size(7.3, "um", "human, not spread on glass", "BNID 100507", 6.8, 7.8),
    "monocyte width": Size(8.8, "um", "human, not spread on glass", "BNID 100508", 7.72, 9.99),
    "eosinophil width": Size(9, "um", "human, not spread on glass", "BNID 115184", kind="model",
                             note="the source gives a membrane of 324 um2, so a smooth sphere can be 10.2 um at most"),
    "basophil width": Size(8.5, "um", "human, not spread on glass", "doi 10.1016/j.mex.2025.103722", kind="model",
                           note="the source gives 12 to 15 um for a cell that is spread on glass"),
    "platelet width": Size(3, "um", "human, at rest", "doi 10.3390/ijms27041976", 2, 4),
    "platelet thickness": Size(0.5, "um", "human, at rest", "doi 10.3390/ijms27041976"),
}


def size(name: str) -> float:
    """The size in micrometres (an area in um2, a volume in um3; a count or an angle as it is)."""
    s = SIZES[name]
    return s.value * UNIT[s.unit]


def source(name: str) -> str:
    return SIZES[name].source
