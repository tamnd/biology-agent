"""The molecule kit of the figure library: DNA and RNA, proteins, and small molecules, all at true size.

    from bhb.figlib import FULL, bio, figure, mol

    @figure("c1-dna", size=(FULL, 1.4))
    def dna(c):
        helix = mol.dna(c, pairs=32)
        bio.scale_bar(c, (helix.box[1] - 2 * bio.NM, helix.box[2]), 2 * bio.NM)
        bio.callouts(c, helix, (FULL, 1.4))

The unit of the canvas is the micrometre, as in the biology kit, so a molecule can stand in a membrane or beside a
ribosome. Each function takes the canvas, `at` and `angle`, and gives back a bio.Part with the spots for labels.

- dna and rna draw a double helix (right-handed, computed from the turn and the rise), a ladder of pairs, or a line.
- protein draws the outline of a molecule from its coordinates, ribbon the course of its chain. alpha_helix and
  beta_sheet give the chains of an ideal helix and of an ideal sheet to ribbon.
- structure draws the lines and letters of a chemist, balls the atoms in space, both for a name of small_molecules()
  or for a SMILES; a SMILES needs RDKit (`uv sync --extra chem`).
"""

from .nucleic import atoms, complement, dna, rna, strand_points
from .protein import alpha_helix, beta_sheet, protein, ribbon, source
from .protein import folds as _folds
from .protein import names as proteins
from .small import balls, formula, record, structure
from .small import names as small_molecules


def ribbons() -> list[str]:
    """The proteins that ribbon() can draw by name."""
    return list(_folds())


__all__ = ["alpha_helix", "atoms", "balls", "beta_sheet", "complement", "dna", "formula", "protein", "proteins",
           "record", "ribbon", "ribbons", "rna", "small_molecules", "source", "strand_points", "structure"]
