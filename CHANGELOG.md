# Changelog

All notable changes to biology-agent are in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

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

## [0.1.0] - 2026-12-22

### Added

- `bhb`, a copy of `phb` 0.1.7 of [tamnd/physics3-agent](https://github.com/tamnd/physics3-agent) with new names for the package, the command, the variables, the TeX style and the filters. The rule codes stay the same, so a fault has the same code in Math 3.0, Physics 3.0 and Biology 3.0.
- `bhb roadmap` for the plan of Biology 3.0: 15 shelves, 260 volumes, the subjects, the branches and the paths, and the codes of Math 3.0 and Physics 3.0 that a volume asks for. It gives the same output as the prototype in `docs/plan/roadmap/tools/` of the handbook.
- The covers of the 15 shelves.
- Terms of biology with the word "deep" (deep time, deep sequencing, deep vein and others) that W006 allows.

### Changed

- The blocks of a law, a model, a derivation, an estimate, an experiment, a lab, a simulation, a misconception and a state are the "science blocks" in the texts of `bhb`; `bhb.figlib.physics` keeps its name, because the volumes on the physics of life use it.
