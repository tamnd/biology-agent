"""Tests of bhb.figlib.mol: the hand and the sizes of the helices, the shapes of proteins, the chemistry of the small
molecules, true scale and the same output for the same input.

    uv run pytest tests/test_figlib_mol.py
"""

from __future__ import annotations

import math
import re
import sys

import numpy as np
import pytest

from bhb.figlib import bio, i18n, make, mol, style
from bhb.figlib.bio.words import WORDS
from bhb.figlib.mol import nucleic, small
from bhb.figlib.mol.protein import TWIST, _runs, folds
from bhb.figlib.tikz import Canvas
from tests.test_figlib_bio import load_examples

NM = bio.NM
DRAWINGS = {
    "DNA helix": lambda c, **kw: mol.dna(c, **kw), "DNA ladder": lambda c, **kw: mol.dna(c, form="ladder", **kw),
    "DNA line": lambda c, **kw: mol.dna(c, form="line", pairs=100, **kw),
    "RNA helix": lambda c, **kw: mol.rna(c, form="helix", **kw), "RNA strand": lambda c, **kw: mol.rna(c, **kw),
    "RNA hairpin": lambda c, **kw: mol.rna(c, form="ladder", **kw),
    **{f"outline of {n}": lambda c, n=n, **kw: mol.protein(c, n, **kw) for n in mol.proteins()},
    **{f"ribbon of {n}": lambda c, n=n, **kw: mol.ribbon(c, n, **kw) for n in mol.ribbons()},
    "ATP": lambda c, **kw: mol.structure(c, "ATP", **kw),
    "glucose in space": lambda c, **kw: mol.balls(c, "glucose", **kw),
}
by_name = pytest.mark.parametrize("draw", list(DRAWINGS.values()), ids=list(DRAWINGS))
of_kind = pytest.mark.parametrize("kind", ["DNA", "RNA"])


def code(draw, **kw) -> str:
    c = Canvas()
    draw(c, **kw)
    return c.tikz(5.3, 3)


def turns_right(p) -> bool:
    """True for a right-handed helix: four points in a row on it span a positive volume. This needs no axis."""
    a, b, c = np.diff(p[:4], axis=0)
    return bool(np.dot(np.cross(a, b), c) > 0)


# ------------------------------------------------------------------------------------------------ the double helix
def test_hand_of_a_known_helix():
    t = np.arange(4) * 0.6
    right = np.stack([np.cos(t), np.sin(t), 0.2 * t], axis=1)
    assert turns_right(right) and turns_right(right[::-1])          # the hand does not depend on the direction
    assert not turns_right(right * (1, 1, -1))                      # a mirror changes it


@of_kind
def test_double_helix_is_right_handed(kind):
    for strand in (1, 2):
        for atom in ("P", "C1'"):
            p = mol.strand_points(kind, strand, range(12), atom)
            assert all(turns_right(p[i:]) for i in range(8))
    # the same from the atoms that level 3 draws
    drawn = mol.atoms("GATTACAGGCTC" if kind == "DNA" else "GAUUACAGGCUC", kind)
    for strand in (1, 2):
        p = np.array([x for _, s, name, x in drawn if s == strand and name == "C1'"])
        # every third pair: C1' is not at quite the same place in each kind of pair
        assert len(p) == 12 and turns_right(p[::3]) and turns_right(p[1::3]) and turns_right(p[2::3])


@of_kind
def test_picture_of_the_helix_is_right_handed(kind):
    """On the page the depth is toward the reader: page x, page y and depth are a right-handed frame, so the picture is
    not a mirror. The strand in front falls to the right on an axis that goes to the right."""
    p = mol.strand_points(kind, 1, np.linspace(0, 12, 200))
    q, depth = nucleic.page(p)
    seen = np.column_stack([q, depth])
    assert turns_right(seen[::10])
    d = np.diff(q, axis=0)
    front = depth[1:] > 0.6 * depth.max()
    assert front.any() and (d[front, 0] > 0).all() and (d[front, 1] < 0).all()


@of_kind
def test_turn_rise_and_width_of_the_helix(kind):
    turn, rise = nucleic.screw(kind)
    per_turn = round(math.tau / turn * 2) / 2
    a, b = mol.strand_points(kind, 1, [0, 2 * per_turn])
    assert np.allclose(b - a, (0, 0, 2 * per_turn * rise), atol=0.12 * NM)
    p = mol.strand_points(kind, 1, range(20))
    radius = np.hypot(p[:, 0], p[:, 1])
    # the phosphorus lies inside the width by about the size of the oxygens on it
    assert 0.75 * bio.size(f"{kind} width") < 2 * radius.mean() < 1.02 * bio.size(f"{kind} width")


def test_strands_run_in_opposite_directions_and_the_grooves_are_not_equal():
    """The two backbones are each other's image under a half turn about the axis of a pair; the way from one to the
    other along the axis is shorter in the minor groove."""
    i = np.linspace(-20, 20, 4001)
    one, two = (mol.strand_points("DNA", s, i) for s in (1, 2))
    at = one[len(i) // 2]
    way = np.unwrap(np.arctan2(two[:, 1], two[:, 0])) - math.atan2(at[1], at[0])
    way -= math.tau * round(way[len(i) // 2] / math.tau)
    z = np.interp(np.arange(-1, 2) * math.tau, way, two[:, 2]) - at[2]
    up, down = z[z > 0].min(), -z[z < 0].max()
    assert math.isclose(up + down, bio.size("DNA turn") * bio.size("DNA rise"), rel_tol=1e-3)
    minor, major = sorted((up, down))
    assert major > 1.4 * minor
    # the shortest distance between the backbones, less two phosphates of 0.58 nm, is the width of a groove
    near = {}
    for name, lo, hi in (("up", 0.05 * NM, 1e9), ("down", -1e9, -0.05 * NM)):
        ok = (two[:, 2] - at[2] > lo) & (two[:, 2] - at[2] < hi) & (np.abs(two[:, 2] - at[2]) < 3.4 * NM)
        near[name] = np.linalg.norm(two[ok] - at, axis=1).min() - 0.58 * NM
    minor, major = sorted(near.values())
    assert abs(minor - bio.size("DNA minor groove")) < 0.12 * NM
    assert abs(major - bio.size("DNA major groove")) < 0.25 * NM


def test_bases_pair():
    assert mol.complement("GATTACA") == "CTAATGT" and mol.complement("GAUC", "RNA") == "CUAG"
    names = {b: {n for _, s, n, _ in mol.atoms(b) if s == 1} for b in "ACGT"}
    assert {"N9", "N6"} <= names["A"] and {"N9", "O6", "N2"} <= names["G"]
    assert "C7" in names["T"] or "C5M" in names["T"]
    assert "N4" in names["C"]
    # the hydrogen bond in the middle of a pair (N1 of the purine to N3 of the pyrimidine) is 0.27 to 0.31 nm
    for b in "ACGT":
        a = {(s, n): x for _, s, n, x in mol.atoms(b)}
        d = np.linalg.norm(a[(1, "N1")] - a[(2, "N3")]) if b in "AG" else np.linalg.norm(a[(1, "N3")] - a[(2, "N1")])
        assert 0.26 * NM < d < 0.31 * NM
    with pytest.raises(ValueError, match="no base U"):
        mol.dna(Canvas(), seq="GAU")
    with pytest.raises(ValueError, match="helix, ladder or line"):
        mol.dna(Canvas(), form="knot")


def test_ladder_shows_the_letters_and_the_ends():
    c = Canvas()
    p = mol.dna(c, form="ladder", seq="GATC", letters=True, ends=True)
    text = [it["text"] for it in c.items if it["kind"] == "label"]
    assert sorted(t[-1] for t in text if "sffamily" in t) == sorted("GATC" + "CTAG")
    assert sorted(re.sub(r"\W", "", t) for t in text if "sffamily" not in t) == ["3", "3", "5", "5"]
    assert p.counts["pairs"] == 4


def test_hairpin_must_pair():
    assert mol.rna(Canvas(), form="ladder").counts["pairs"] == 8
    with pytest.raises(ValueError, match="do not pair"):
        mol.rna(Canvas(), form="ladder", seq="GGAAAAUUUUCC"[:8] + "AAAA", loop=4)
    with pytest.raises(ValueError, match="two arms"):
        mol.rna(Canvas(), form="ladder", seq="GGAAAC", loop=4, tail=1)


# ------------------------------------------------------------------------------------------------ proteins
def test_alpha_helix_is_right_handed_in_the_model_and_in_the_structures():
    ca = np.array(mol.alpha_helix(20)["chains"][0]["ca"])
    assert all(turns_right(ca[i:]) for i in range(16))
    hands = []
    for name in mol.ribbons():
        for ch in folds()[name]["chains"]:
            ca = np.array(ch["ca"])
            hands += [turns_right(ca[i:]) for i in range(len(ca) - 3) if ch["kind"][i:i + 4] == "HHHH"]
    # the ten that are not lie in haemoglobin where one helix ends and the next begins
    assert len(hands) > 300 and np.mean(hands) > 0.97


def test_alpha_helix_has_the_size_of_the_structures():
    """The numbers in the docstring of alpha_helix are the medians of the long helices of haemoglobin and lysozyme."""
    found = []
    for name in ("haemoglobin", "lysozyme"):
        for ch in folds()[name]["chains"]:
            for a, b, kind in _runs(ch["kind"]):
                if kind == "H" and b - a >= 11:
                    ca = np.array(ch["ca"])[a + 1:b]
                    found += [_screw(ca[i:i + 4]) for i in range(len(ca) - 3)]
    r, turn, rise = np.median(found, axis=0)
    r0, turn0, rise0 = _screw(np.array(mol.alpha_helix(6)["chains"][0]["ca"])[:4])
    assert abs(r - r0) < 0.1 and abs(360 / turn - 360 / turn0) < 0.1 and abs(rise - rise0) < 0.05


def _screw(p) -> tuple[float, float, float]:
    """The radius, the turn in degrees and the rise of the helix through four points at equal steps."""
    u, v = p[0] - 2 * p[1] + p[2], p[1] - 2 * p[2] + p[3]
    t = math.acos(u @ v / np.linalg.norm(u) / np.linalg.norm(v))
    axis = np.cross(u, v) / np.linalg.norm(np.cross(u, v))
    return np.linalg.norm(u) / (2 - 2 * math.cos(t)), math.degrees(t), abs((p[2] - p[1]) @ axis)


def _twists(chains) -> list[float]:
    """The angle in degrees from a strand to the next one beside it, about the line from one to the other."""
    strands = [np.array(ch["ca"])[a:b + 1] for ch in chains for a, b, k in _runs(ch["kind"]) if k == "E"]
    strands = [s for s in strands if len(s) >= 5]
    out = []
    for i, s in enumerate(strands):
        for t in strands[i + 1:]:
            gap = np.linalg.norm(s[:, None] - t, axis=2)
            if np.sort(gap.min(axis=1))[len(s) // 2] > 6:
                continue
            a, b = (np.linalg.svd(q - q.mean(axis=0))[2][0] for q in (s, t))
            b = b if a @ b > 0 else -b
            across = t.mean(axis=0) - s.mean(axis=0)
            across -= across @ (a + b) * (a + b) / ((a + b) @ (a + b))
            out.append(math.degrees(math.atan2(np.cross(a, b) @ across / np.linalg.norm(across), a @ b)))
    return out


def test_beta_sheet_has_the_twist_of_the_structures():
    ideal = _twists(mol.beta_sheet(4, 8)["chains"])
    assert len(ideal) == 3 and np.allclose(ideal, TWIST, atol=2)
    real = _twists(folds()["green fluorescent protein"]["chains"])
    assert len(real) >= 8 and np.mean(np.array(real) < 0) > 0.9
    assert abs(np.median(real) - TWIST) < 12


def test_outlines_have_the_size_of_the_molecules():
    """The long side of the drawing against a distance in the structure that a reader can check: the disc of
    the nucleosome is about 11 nm wide, and the atoms of the dimer of tubulin lie on 9.8 nm of its axis (PDB 1JFF)."""
    for name, long in (("nucleosome", 11), ("tubulin", 9.8), ("lysozyme", 4.5), ("haemoglobin", 6.4)):
        box = mol.protein(Canvas(), name).box
        wide = max(box[1] - box[0], box[3] - box[2])
        assert 0.8 * long * NM < wide < 1.2 * long * NM, name


def test_every_protein_has_a_source():
    for name in mol.proteins() + mol.ribbons():
        assert re.search(r"PDB \w{4}|OPM", mol.source(name)), name
    with pytest.raises(ValueError, match="no outline of kryptonite"):
        mol.protein(Canvas(), "kryptonite")


# ------------------------------------------------------------------------------------------------ small molecules
def atoms_of(formula: str) -> dict[str, int]:
    return {el: int(n or 1) for el, n in re.findall(r"([A-Z][a-z]?)(\d*)", formula.split("+")[0].split("-")[0])}


@pytest.mark.parametrize("name", mol.small_molecules())
def test_small_molecule_has_the_atoms_of_its_formula(name):
    """The atoms are those of PubChem; the hydrogens differ by the charge that the molecule has at pH 7."""
    d = mol.record(name)
    have, want = mol.formula(d), atoms_of(d["formula"])
    sign = re.search(r"([+-])(\d*)$", d["formula"])
    charge0 = 0 if not sign else int(sign[1] + (sign[2] or "1"))
    charge = sum(a[3] for a in d["atoms"])
    assert {k: v for k, v in have.items() if k != "H"} == {k: v for k, v in want.items() if k != "H"}
    assert have.get("H", 0) - want.get("H", 0) == charge - charge0
    if "solid" in d:
        assert len(d["solid"]) == sum(have.values())


@pytest.mark.parametrize("name", mol.small_molecules())
def test_small_molecule_has_good_bonds(name):
    d = mol.record(name)
    need = {"C": 4, "N": 3, "O": 2, "S": 2, "P": 5, "I": 1}
    total = [a[4] for a in d["atoms"]]
    for i, j, order, _ in d["bonds"]:
        total[i] += order
        total[j] += order
        assert math.dist(d["atoms"][i][1:3], d["atoms"][j][1:3]) > 0.55
    for (el, _, _, q, _), n in zip(d["atoms"], total, strict=True):
        if name == "nitric oxide":          # a radical: one electron has no partner
            continue
        assert n == need[el] + (q if el in "NOS" else 0), (el, q, n)
    mol.structure(Canvas(), name)


def test_amino_acids_are_left_handed_in_the_sense_of_fischer():
    """L amino acids have the configuration S; cysteine is R because of its sulphur, and glycine has no centre."""
    from rdkit import Chem

    names = mol.small_molecules()[:20]
    assert len(set(names)) == 20
    for name in names:
        m = Chem.MolFromSmiles(mol.record(name)["smiles"])
        m = Chem.MolFromSmiles(Chem.MolToSmiles(m))
        core = m.GetSubstructMatch(Chem.MolFromSmarts("[NX4,NX3;+][CX4]C(=O)[O-]"))
        assert core, name
        centre = dict(Chem.FindMolChiralCenters(m, useLegacyImplementation=False)).get(core[1])
        assert centre == {"glycine": None, "cysteine": "R"}.get(name, "S"), name


def test_drawing_has_the_hand_of_the_molecule():
    """The wedges of each drawing, read again by RDKit, give the SMILES of the molecule."""
    from rdkit import Chem
    from rdkit.Geometry import Point3D

    kinds = {1: Chem.BondDir.BEGINWEDGE, -1: Chem.BondDir.BEGINDASH, 0: Chem.BondDir.NONE}
    for name in mol.small_molecules():
        d = mol.record(name)
        m = Chem.RWMol()
        conf = Chem.Conformer(len(d["atoms"]))
        for i, (el, x, y, q, h) in enumerate(d["atoms"]):
            a = Chem.Atom(el)
            a.SetFormalCharge(q)
            a.SetNumExplicitHs(h)
            a.SetNoImplicit(True)
            m.AddAtom(a)
            conf.SetAtomPosition(i, Point3D(x, y, 0))
        for i, j, order, _ in d["bonds"]:
            m.AddBond(i, j, {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}[order])
        for b, (*_, stereo) in zip(m.GetBonds(), d["bonds"], strict=True):
            b.SetBondDir(kinds[stereo])
        m.AddConformer(conf)
        m = m.GetMol()
        Chem.SanitizeMol(m)
        Chem.AssignChiralTypesFromBondDirs(m)
        Chem.DetectBondStereochemistry(m)
        Chem.AssignStereochemistry(m, cleanIt=True, force=True)
        assert Chem.MolToSmiles(m) == Chem.MolToSmiles(Chem.MolFromSmiles(d["smiles"])), name


def test_smiles_gives_a_drawing_and_an_error_when_it_is_not_one():
    c = Canvas()
    p = mol.structure(c, "CC(=O)Oc1ccccc1C(=O)O")
    assert p.counts == {"atoms": 13, "bonds": 13} and "carboxyl group" in p.spots
    with pytest.raises(ValueError, match="not a SMILES"):
        mol.structure(Canvas(), "salt of the sea")
    with pytest.raises(ValueError, match="has no thiol group"):
        mol.structure(Canvas(), "glycine", mark=["thiol group"])


def test_without_rdkit_the_message_says_what_to_install(monkeypatch):
    monkeypatch.setitem(sys.modules, "rdkit", None)
    mol.structure(Canvas(), "glucose")              # a name of the table needs no RDKit
    with pytest.raises(Exception, match="--extra chem"):
        mol.structure(Canvas(), "CCO")


def test_faces_of_the_balls():
    """Two equal balls beside each other meet in the straight line half way, and one of them is not cut by a ball in
    front of it."""
    r = np.array([1.0, 1.0])
    xyz = np.array([[0, 0, 0], [1.0, 0, 0]])
    face = small._face(0, xyz, r)
    assert math.isclose(face[:, 0].max(), 0.5, abs_tol=1e-3) and math.isclose(face[:, 0].min(), -1, abs_tol=2e-2)
    assert small._face(0, xyz + [[0, 0, -0.5], [0, 0, 0.5]], r) is None
    assert len(small._face(0, np.array([[0, 0, 0.0], [0.05, 0, -0.01]]), np.array([0.5, 1.0]))) == 0
    p = mol.balls(Canvas(), "oxygen")
    assert math.isclose(p.box[1] - p.box[0], (0.1208 + 2 * 0.152) * NM, rel_tol=0.01)


# ------------------------------------------------------------------------------------------------ all drawings
@by_name
def test_same_input_gives_the_same_drawing(draw):
    assert code(draw) == code(draw)


@by_name
def test_place_and_angle_move_the_drawing(draw):
    a, b = Canvas(), Canvas()
    p, q = draw(a), draw(b, at=(3, 2), angle=90)
    turned = np.asarray(p.outline) @ np.array([[0, 1], [-1, 0]]) + (3, 2)
    assert np.allclose(turned, q.outline, atol=1e-9)
    (x0, x1, y0, y1), (u0, u1, v0, v1) = a.bbox(), b.bbox()
    assert abs((x1 - x0) - (v1 - v0)) < 0.15 * (x1 - x0) and abs((y1 - y0) - (u1 - u0)) < 0.15 * (x1 - x0)


@by_name
def test_spots_have_a_translation_and_colours_are_families(draw):
    c = Canvas()
    p = draw(c)
    x0, x1, y0, y1 = c.bbox()
    for name, (x, y) in p.spots.items():
        assert x0 - 1e-6 <= x <= x1 + 1e-6 and y0 - 1e-6 <= y <= y1 + 1e-6, name
        assert name in WORDS["vi"] or re.fullmatch(r"H|H\d\w?|[A-Z]-?|\d", name), name
    used = {str(v).split("!")[0] for it in c.items for v in (it.get("color"), it.get("fill")) if v is not None}
    assert used <= set(style.BIO) | {"white", "ink", "black"}


def test_helix_has_its_true_size_on_the_canvas():
    box = mol.dna(Canvas(), pairs=30).box
    assert math.isclose(box[1] - box[0], 30 * bio.size("DNA rise"), rel_tol=0.1)
    assert math.isclose(box[3] - box[2], bio.size("DNA width"), rel_tol=0.1)


def test_vietnamese_labels_come_from_the_library():
    c = Canvas()
    bio.callouts(c, mol.ribbon(c, "haemoglobin"), (4.25, 2.4))
    t = i18n.translate(c.tikz(4.25, 2.4), i18n.library("vi"))
    assert "nhân haem" in t and "xoắn alpha" in t


def test_gallery_of_molecules_draws():
    made = load_examples("molecules")
    assert len(made) >= 15
    for name, f in made.items():
        assert "\\path" in make(f), name
