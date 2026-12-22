"""The layout of a small molecule from its SMILES, made by RDKit.

RDKit is not needed to draw the molecules of data/small.json, only for a molecule that is not there and for
scripts/layout_molecules.py, which makes that file. `uv sync --extra chem` installs it."""

from __future__ import annotations

import math

import numpy as np

# the groups that a drawing can mark, as SMARTS; the first atom list that fits wins
GROUPS = {
    "carboxyl group": "[CX3](=O)[OX1-,OX2H1]",
    "amino group": "[NX4H3+,NX3H2;!$(N[#6]=[O,N]);!$(N[#6]=[#7+])]",
    "phosphate group": "[PX4](=O)([O;X1,X2])([O;X1,X2])[O;X1,X2]",
    "hydroxyl group": "[OX2H1;$(O[#6]);!$(OC=O)]",
    "thiol group": "[SX2H1]",
    "carbonyl group": "[$([CX3](=O)([#6])[#6]),$([CX3H1](=O)[#6])]=O",
    "peptide bond": "[CX3](=O)([#6])[NX3H1]",
    "methyl group": "[CH3;$([CH3][#6])]",
    "ribose": "[C;R;r5]1[C;R;r5][C;R;r5][C;R;r5][O;r5]1",
    "ring of glucose": "[C;r6]1[C;r6][C;r6][C;r6][C;r6][O;r6]1",
}
# the usual place of a skeleton on the page: SMARTS and the places of its atoms, in lengths of a bond
C3, C5 = 0.866, 0.5
RIBOSE = [(0, 0.851), (0.809, 0.263), (0.5, -0.688), (-0.5, -0.688), (-0.809, 0.263)]


def _phosphates(n: int) -> tuple[str, list]:
    """A nucleotide with n phosphate groups in a straight row on the left of the sugar."""
    y = 1.072
    smarts = "[O;r5]1[C;r5][C;r5][C;r5][C;r5]1[CH2][OX2]" + "P(=O)([O-])O" * (n - 1) + "P(=O)([O-])[O-]"
    places = [*RIBOSE, (-1.397, y), (-2.397, y)]
    for i in range(n):
        x = -3.397 - 2 * i
        places += [(x, y), (x, y + 1), (x, y - 1), (x - 1, y)]
    return smarts, places


TEMPLATES = (
    *(_phosphates(n) for n in (3, 2, 1)),
    # an amino acid: the amino group on the left, the carboxyl group on the right, the side chain up
    ("[NX4H3+][CX4;H1,H2][CX3](=O)[O-]", [(-C3, -C5), (0, 0), (C3, -C5), (C3, -1.5), (2 * C3, 0)]),
    # a steroid: ring A on the left, ring D on the upper right
    ("[#6]1~[#6]~[#6]~[#6]~[#6]2~[#6]~1~[#6]1~[#6]~[#6]~[#6]3~[#6]~[#6]~[#6]~[#6]~3~[#6]~1~[#6]~[#6]~2",
     [(0, 1), (-C3, C5), (-C3, -C5), (0, -1), (C3, -C5), (C3, C5), (2 * C3, 1), (2 * C3, 2), (3 * C3, 2.5), (4 * C3, 2),
      (4 * C3 + 0.951, 2.309), (4 * C3 + 1.539, 1.5), (4 * C3 + 0.951, 0.691), (4 * C3, 1), (3 * C3, C5), (3 * C3, -C5),
      (2 * C3, -1)]),
    # ribose: the oxygen up, carbon 1 on the right, carbon 5 on the left
    ("[O;r5]1[C;r5][C;r5][C;r5][C;r5;$(C[CH2;!r5])]1", RIBOSE),
    # glucose and its like: the oxygen on the upper right, carbon 1 on the right, carbon 6 on the upper left
    ("[O;r6]1[C;r6][C;r6][C;r6][C;r6][C;r6;$(C[CH2;!r6])]1", [(C5, C3), (1, 0), (C5, -C3), (-C5, -C3), (-1, 0),
                                                                (-C5, C3)]),
)
ACIDS = ("[CX3](=O)[OX2H1:1]", "[PX4](=O)[OX2H1:1]")
AMINES = ("[NX3H2,NX3H1,NX3H0;!$(N[#6]=[O,N,S]);!$(N-c);!$(N-C=C);!$(N~[!#6]);!$([N;R]1C(=O)*1);+0:1]",)
ARGININE = "[NX3H2][CX3](=[NX2;H0,H1:1])[NX3]"
BOND = 1.5                              # the length of a bond in RDKit


class NoRDKit(ImportError):
    pass


def chem():
    try:
        from rdkit import Chem, RDLogger
    except ImportError as e:
        raise NoRDKit("this molecule is not in the table of bhb.figlib.mol, and RDKit is not installed: "
                      "uv sync --extra chem") from e
    RDLogger.DisableLog("rdApp.*")
    return Chem


def charge(mol):
    """The form of a molecule in water at pH 7: acids without their hydrogen, amines and guanidine with one more. It is
    a rule for groups, not a calculation: a group with a pKa near 7, such as the ring of histidine, stays neutral."""
    Chem = chem()
    mol = Chem.RWMol(mol)
    for smarts, q in [(s, -1) for s in ACIDS] + [(s, 1) for s in AMINES] + [(ARGININE, 1)]:
        pat = Chem.MolFromSmarts(smarts)
        k = next(a.GetIdx() for a in pat.GetAtoms() if a.GetAtomMapNum())
        for i in dict.fromkeys(m[k] for m in mol.GetSubstructMatches(pat, maxMatches=2000)):
            a = mol.GetAtomWithIdx(i)
            if a.GetFormalCharge() == 0:
                h = a.GetTotalNumHs()
                a.SetFormalCharge(q)
                a.SetNoImplicit(True)
                a.SetNumExplicitHs(h + q)
    Chem.SanitizeMol(mol)
    return mol.GetMol()


def lay_out(mol, angle: float = 0.0, mirror: bool = False, solid: bool = False) -> dict:
    """The drawing of a molecule: atoms [element, x, y, charge, hydrogens], bonds [i, j, order, stereo] with stereo 1
    for a solid wedge from i and -1 for a hashed one, rings, groups. The unit is the length of a bond. angle turns the
    drawing, and mirror looks at it from behind. A skeleton of TEMPLATES stands as it stands in most books. solid=True
    adds the places in space of all atoms, hydrogens too (unit 0.1 nm)."""
    Chem = chem()
    from rdkit.Chem import AllChem, rdDepictor
    from rdkit.Geometry import Point2D, Point3D
    mol = Chem.Mol(mol)
    Chem.Kekulize(mol, clearAromaticFlags=False)
    rdDepictor.SetPreferCoordGen(False)
    if fat := _fat(Chem, mol):
        rdDepictor.Compute2DCoords(mol, coordMap={i: Point2D(BOND * x, BOND * y) for i, (x, y) in fat.items()})
    for smarts, places in TEMPLATES:
        if fat:
            break
        if m := mol.GetSubstructMatch(Chem.MolFromSmarts(smarts)):
            rdDepictor.Compute2DCoords(mol, coordMap={i: Point2D(BOND * x, BOND * y)
                                                      for i, (x, y) in zip(m, places, strict=True)})
            break
    else:
        rdDepictor.Compute2DCoords(mol)
        rdDepictor.StraightenDepiction(mol)
    conf = mol.GetConformer()
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for i in range(mol.GetNumAtoms()):
        p = conf.GetAtomPosition(i)
        x = -p.x if mirror else p.x
        conf.SetAtomPosition(i, Point3D(c * x - s * p.y, s * x + c * p.y, 0))
    Chem.WedgeMolBonds(mol, conf)
    seen = Chem.MolFromMolBlock(Chem.MolToMolBlock(mol))
    if Chem.MolToSmiles(seen) != Chem.MolToSmiles(Chem.MolFromSmiles(Chem.MolToSmiles(mol))):
        raise ValueError(f"the drawing shows {Chem.MolToSmiles(seen)}, not {Chem.MolToSmiles(mol)}")
    pos = conf.GetPositions()[:, :2] / BOND
    pos = pos - (pos.max(axis=0) + pos.min(axis=0)) / 2
    atoms = [[a.GetSymbol(), round(float(pos[i][0]), 3), round(float(pos[i][1]), 3), a.GetFormalCharge(),
              a.GetTotalNumHs()] for i, a in enumerate(mol.GetAtoms())]
    kinds = {Chem.BondDir.BEGINWEDGE: 1, Chem.BondDir.BEGINDASH: -1}
    bonds = [[b.GetBeginAtomIdx(), b.GetEndAtomIdx(), int(b.GetBondTypeAsDouble()), kinds.get(b.GetBondDir(), 0)]
             for b in _single_and_double(Chem, mol)]
    out = {"smiles": Chem.MolToSmiles(mol), "atoms": atoms, "bonds": bonds,
           "rings": [list(r) for r in mol.GetRingInfo().AtomRings() if len(r) < 9],
           "groups": {n: [list(m) for m in ms] for n, g in GROUPS.items()
                      if (ms := mol.GetSubstructMatches(Chem.MolFromSmarts(g)))}}
    if solid:
        full = Chem.AddHs(mol)
        if AllChem.EmbedMolecule(full, randomSeed=20) != 0:
            raise ValueError(f"no shape in space for {out['smiles']}")
        if AllChem.MMFFHasAllMoleculeParams(full):
            AllChem.MMFFOptimizeMolecule(full, maxIters=2000)
        q = full.GetConformer().GetPositions()
        q = q - q.mean(axis=0)
        _, _, v = np.linalg.svd(q, full_matrices=True)
        v[2] = np.cross(v[0], v[1])
        out["solid"] = [[a.GetSymbol(), *(round(float(t), 2) for t in v @ q[i])] for i, a in enumerate(full.GetAtoms())]
        out["solid bonds"] = [[b.GetBeginAtomIdx(), b.GetEndAtomIdx(), int(b.GetBondTypeAsDouble())]
                              for b in _single_and_double(Chem, full)]
    return out


def _fat(Chem, mol) -> dict[int, tuple[float, float]]:
    """The places of the atoms of a fat or of a phospholipid: the tails lie side by side to the left of the glycerol,
    and a cis double bond bends a tail."""
    pat = Chem.MolFromSmarts("[CH2;X4]([OX2][CX3]=O)[CH;X4]([OX2][CX3]=O)[CH2;X4][OX2]")
    m = mol.GetSubstructMatch(pat)
    if not m:
        return {}
    c1, o1, a1, d1, c2, o2, a2, d2, c3, o3 = m
    s = C3
    out = {c1: (0, 0), o1: (-s, -C5), a1: (-2 * s, 0), d1: (-2 * s, 1), c2: (s, -C5), o2: (s, -1.5), a2: (s, -2.5),
           d2: (2 * s, -3), c3: (2 * s, 0)}
    tails = [(a1, 210, -60), (a2, 210, -60)]        # the first carbon, the way to the next one, the next change of way
    a3 = [b.GetIdx() for b in mol.GetAtomWithIdx(o3).GetNeighbors() if b.GetSymbol() == "C" and b.GetIdx() != c3]
    if a3:
        out |= {o3: (2 * s, 1), a3[0]: (2 * s, 2)}
        out |= {n.GetIdx(): (3 * s, 2.5) for n in mol.GetAtomWithIdx(a3[0]).GetNeighbors() if n.GetDegree() == 1}
        tails.append((a3[0], 150, 60))
    else:
        p = next(n.GetIdx() for n in mol.GetAtomWithIdx(o3).GetNeighbors() if n.GetIdx() != c3)
        out |= {o3: (3 * s, -C5), p: (4 * s, 0)}
    for i, way, bend in tails:
        while step := [n for n in mol.GetAtomWithIdx(i).GetNeighbors()
                       if n.GetSymbol() == "C" and n.GetIdx() not in out]:
            j = step[0].GetIdx()
            x, y = out[i]
            out[j] = (x + math.cos(math.radians(way)), y + math.sin(math.radians(way)))
            # the way changes to and fro; after a cis double bond it changes to the same side once more
            if mol.GetBondBetweenAtoms(i, j).GetStereo() == Chem.BondStereo.STEREOZ:
                bend = -bend
            way, bend = way + bend, -bend
            i = j
    return out


def _single_and_double(Chem, mol):
    flat = Chem.Mol(mol)
    Chem.Kekulize(flat, clearAromaticFlags=True)
    return list(flat.GetBonds())


def from_smiles(smiles: str, solid: bool = False) -> dict:
    mol = chem().MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"not a SMILES that RDKit can read: {smiles}")
    return lay_out(mol, solid=solid)
