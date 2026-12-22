"""Take the course of the chain of a few proteins from their coordinates, for the ribbon drawings of bhb.figlib.mol.

    uv run python scripts/trace_fold.py <folder with the coordinate files>

The files come from the Protein Data Bank (https://files.rcsb.org/download/<code>-assembly1.cif.gz, saved as
<code>-a1.cif.gz). For each residue the result has the place of the alpha carbon and the direction from the carbon to
the oxygen of its peptide bond, which fixes how a ribbon lies, and one letter: H in an alpha helix, E in a strand of a
sheet, C elsewhere. The strands are those of the file. A residue is in a helix when the four alpha carbons from it to
the third next one have the distance and the turn of an alpha helix. Small molecules that belong to the protein keep all
atoms.

The frame is that of the picture: x to the right, y up, z toward the reader, unit 0.1 nm. The result goes to
bhb/figlib/mol/data/folds.json, which is in the repository; a new run gives the same file.
"""

from __future__ import annotations

import gzip
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trace_protein import ROOT, along_cleft, axis, down, middle, principal, read, turn  # noqa: E402

OUT = os.path.join(ROOT, "bhb", "figlib", "mol", "data", "folds.json")


def strands(folder: str, code: str) -> list[tuple[str, int, int]]:
    """The strands of the sheets in the file: chain, first and last residue."""
    text = gzip.open(os.path.join(folder, f"{code}-a1.cif.gz"), "rt").read()
    m = re.search(r"((?:_struct_sheet_range\.\S+\s*\n)+)(.*?)\n#", text, re.S)
    if not m:
        return []
    keys = {k: i for i, k in enumerate(re.findall(r"_struct_sheet_range\.(\S+)", m[1]))}
    rows = [w.split() for w in m[2].split("\n")]
    return [(w[keys["beg_auth_asym_id"]], int(w[keys["beg_auth_seq_id"]]), int(w[keys["end_auth_seq_id"]]))
            for w in rows]


def helices(ca: np.ndarray) -> np.ndarray:
    """True for the residues in an alpha helix, from four alpha carbons in a row: 0.45 to 0.60 nm from the first to the
    last, and a turn of 35 to 70 degrees about the middle bond (positive: right-handed)."""
    out = np.zeros(len(ca), bool)
    good = np.zeros(len(ca), bool)
    for i in range(len(ca) - 3):
        a, b, c = np.diff(ca[i:i + 4], axis=0)
        n, m = np.cross(a, b), np.cross(b, c)
        t = np.degrees(np.arctan2(np.dot(np.cross(n, m), b / np.linalg.norm(b)), np.dot(n, m)))
        good[i] = 4.5 < np.linalg.norm(ca[i + 3] - ca[i]) < 6.0 and 35 < t < 70
    for i in range(len(ca) - 4):
        if good[i] and good[i + 1]:
            out[i:i + 5] = True
    return out


def fold(folder, code, title, source, view, chains, het=(), last=10**6):
    a = read(folder, code)
    sheet = strands(folder, code)
    a.keep(a.num <= last) if last < 10**6 else None
    r = view(a)
    q = a.xyz[np.isin(a.chain, list(chains)) & (a.name == "CA")]
    mid = (q.max(axis=0) + q.min(axis=0)) / 2
    out = {"title": title, "source": source, "chains": [], "small": []}
    for c in chains:
        at = {k: {n: v for n, v in zip(a.num[m], a.xyz[m], strict=True)}
              for k in ("CA", "C", "O") for m in [(a.chain == c) & (a.name == k) & ~np.isin(a.res, het)]}
        nums = [n for n in sorted(at["CA"]) if n in at["C"] and n in at["O"]]
        ca = np.array([at["CA"][n] for n in nums])
        co = np.array([(at["O"][n] - at["C"][n]) / np.linalg.norm(at["O"][n] - at["C"][n]) for n in nums])
        kind = np.where(helices(ca), "H", "C")
        for cc, i, j in sheet:
            if cc == c:
                kind[[k for k, n in enumerate(nums) if i <= n <= j and kind[k] == "C"]] = "E"
        out["chains"].append({"name": c, "first": int(nums[0]), "kind": "".join(kind),
                              "ca": np.round((ca - mid) @ r.T, 1).tolist(), "co": np.round(co @ r.T, 2).tolist()})
    for name in het:
        for c in chains:
            m = (a.res == name) & (a.chain == c)
            xyz = np.round((a.xyz[m] - mid) @ r.T, 1).tolist()
            out["small"].append({"name": name, "atoms": [[e[0] if not e.startswith("FE") else "Fe", *x]
                                                         for e, x in zip(a.name[m], xyz, strict=True)]})
    return out


def upright(a):
    return turn("y", 25) @ turn("z", 90) @ principal(a.xyz)


FOLDS = {
    "lysozyme": dict(code="1LYZ", title="lysozyme of the white of the hen egg", chains="A",
                     source="PDB 1LYZ, doi 10.1016/0022-2836(74)90598-1",
                     view=along_cleft),
    "haemoglobin": dict(code="2HHB", title="human haemoglobin without oxygen, seen along its axis of symmetry",
                        chains="ABCD", het=("HEM",), source="PDB 2HHB, doi 10.1016/0022-2836(84)90472-8",
                        view=lambda a: down(axis(a, "A", "C"), middle(a, "A") - middle(a, "D"))),
    "globin": dict(code="2HHB", title="the beta chain of human haemoglobin with its haem", chains="B", het=("HEM",),
                   source="PDB 2HHB, doi 10.1016/0022-2836(84)90472-8",
                   view=lambda a: principal(a.xyz[a.chain == "B"])),
    "insulin": dict(code="4INS", title="insulin of the pig, one molecule", chains="AB", source="PDB 4INS",
                    view=lambda a: principal(a.xyz)),
    "green fluorescent protein": dict(code="1EMA", chains="A", het=("CRO",), source="PDB 1EMA", view=upright,
                                      title="the green fluorescent protein of the jellyfish Aequorea victoria"),
    "antibody domain": dict(code="1IGT", chains="A", source="PDB 1IGT, doi 10.1021/bi962514+", last=108,
                            title="the variable domain of the light chain of an antibody of the mouse",
                            view=lambda a: turn("z", 90) @ principal(a.xyz[a.chain == "A"])),
}


def main() -> int:
    data = {name: fold(sys.argv[1], **kw) for name, kw in FOLDS.items()}
    with open(OUT, "w") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in data.items())
                + "\n}\n")
    for k, v in data.items():
        print(k, [(c["name"], c["first"], c["kind"]) for c in v["chains"]], [len(s["atoms"]) for s in v["small"]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
