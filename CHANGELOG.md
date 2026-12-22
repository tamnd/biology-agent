# Changelog

All notable changes to biology-agent are in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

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
