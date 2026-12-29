# Changelog

All notable changes to biology-agent are in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- `bhb check` is faster. It reads YAML with libyaml, it looks for the first word of a scientific name before it tries the pattern of all names, and it tries a word of the style lists only on a line that has the word. The faults and the warnings are the same.

## [0.2.2] - 2026-12-29

### Added

- `\qtyrange{5}{10}{cm}` prints a range, as 5 to 10 cm, with the word of the language, and `\ang{137.5}` prints an angle in degrees. The page printed both as they were.
- S013 also finds a command in the text outside math that is no macro of bhb, as `\SIrange{5.8}{6.6}{cm}`. The page printed such a command as it was, and no check found it.
- C003 also finds a reference that is not the id of a concept, as `[[Chapter 2>]]` or `[[motor protein>]]`. The page printed the brackets, and no check found them.

### Fixed

- I007 leaves fenced code alone. It took the unit words in the comments of a program and in its printed output for prose.

## [0.2.1] - 2026-12-22

### Added

- `bhb.figlib.bio`, the biology kit: a bacterium, an animal cell, a plant cell, a yeast cell, the membrane, the nucleus and its envelope, the mitochondrion, the chloroplast, the endoplasmic reticulum, the Golgi apparatus, the ribosome and the cytoskeleton, each at three levels of detail and at true size. The sizes are in one table with their sources. The labels have Vietnamese names in the library.
- Tissues in the biology kit: an epithelium, a neuron, a synapse and its cleft, a sarcomere, a muscle fibre, an artery, a vein and a capillary, and the cells of the blood. Bodies: a person with the organs, a mouse, a fly, a worm, a zebrafish, a frog, a flower and a seed. All are drawn by programs from their measured lengths.
- `bhb.figlib.mol`, the molecule kit: DNA and RNA as a helix, a ladder or a line, the outlines of 22 proteins and ribosomes and the ribbons of six, and 83 small molecules as a structure or as balls. A molecule that is not in the table is drawn from its SMILES with RDKit, the new extra `chem`.
- `style.BIO`, the colours of the biology kit, one for each kind of thing, checked for colour-blind readers.
- `Canvas.spline`, `Canvas.shapes` and `Canvas.stipple` for organic shapes, with a line thickness in the units of the drawing and a clip.
- `scripts/gallery.py` takes the names of example files, and `--sheet DIR` writes a contact sheet.
- `scripts/trace_protein.py`, which traces the outlines of proteins and ribosomes from their coordinates, and `scripts/fit_helix.py`, `scripts/trace_fold.py` and `scripts/layout_molecules.py`, which make the data of the molecule kit.

### Changed

- `scripts/gallery.py` keeps the exact colours of the paper and the text in the PNGs, and chooses the other colours better.
- The hash of the figure library covers its subpackages and their data, so each figure of `bhb.figlib` is drawn again once.

## [0.2.0] - 2026-12-22

### Added

- `organisms.yaml`, the registry of the species. A species in italics prints in full at its first use in a chapter and short after it, with its common name in the language of the page. The codes T001 to T005 check the file and the names in the text.
- `molecules.yaml`, the registry of genes, proteins and small molecules, with the style of the gene symbols of each species and links to UniProt, HGNC and PubChem. The codes M001 to M005 check the file and the names in the text.
- `numbers.yaml`, the registry of measured numbers, and `\num{id}`, `\num[range]{id}` and `\num[full]{id}`, which print a number with its unit and the decimal mark of the language in the PDF, the EPUB and the web pages. The codes Q001 to Q003 check them; a number with no source is a fault.
- `bhb pins`, which writes the pinned extracts of the public databases in `data/pins/`. `bhb check` compares the registries with them and never uses the network.
- The units M, bp, nt, aa, kb, Mb, Gb and cM in `\qty`.
- The eight block kinds of biology: `principle`, `mechanism`, `evidence`, `organism`, `case`, `field`, `tree` and `compare`. They have numbers, references, English and Vietnamese words, and a form in the PDF, the EPUB and the web reader.
- The rules K010 to K017 for these blocks. Evidence with no control or no source, and a principle with no scope, are faults.
- The attributes `hazard`, `minutes`, `days`, `replicates`, `control` and `people` of a lab, which are printed under its title.
- Two chapters of biology in the test volume Z0, in English and in Vietnamese: one on the copying of DNA, and one on chromosomes and the great apes.

### Changed

- The rules H001 to H003 also check a field activity, and a safety block can be in it.
- A list of authors in `refs/` can end with `others`: the entry then reads "and others", with one "and".

## [0.1.0] - 2026-12-22

### Added

- `bhb`, a copy of `phb` 0.1.7 of [tamnd/physics3-agent](https://github.com/tamnd/physics3-agent) with new names for the package, the command, the variables, the TeX style and the filters. The rule codes stay the same, so a fault has the same code in Math 3.0, Physics 3.0 and Biology 3.0.
- `bhb roadmap` for the plan of Biology 3.0: 15 shelves, 260 volumes, the subjects, the branches and the paths, and the codes of Math 3.0 and Physics 3.0 that a volume asks for. It gives the same output as the prototype in `docs/plan/roadmap/tools/` of the handbook.
- The covers of the 15 shelves.
- Terms of biology with the word "deep" (deep time, deep sequencing, deep vein and others) that W006 allows.

### Changed

- The blocks of a law, a model, a derivation, an estimate, an experiment, a lab, a simulation, a misconception and a state are the "science blocks" in the texts of `bhb`; `bhb.figlib.physics` keeps its name, because the volumes on the physics of life use it.
