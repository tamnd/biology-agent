"""Fit the double helix of DNA and of RNA to a crystal structure, for bhb.figlib.mol.

    uv run python scripts/fit_helix.py <folder with 1BNA.cif.gz and 1QC0.cif.gz>

Get the files from the Protein Data Bank (https://files.rcsb.org/download/<code>.cif.gz, CC0). The result goes to
bhb/figlib/mol/data/helix.json, which is in the repository; a new run gives the same file.

The axis of a duplex is the line that is equally far from all phosphates, and from all C1' atoms of the sugars. Each
base pair is then turned and moved along the axis to the place of pair 0. For each kind of pair (AT, TA, GC, CG) the
file keeps the atoms of one real pair in this frame: z along the axis in the direction 5' to 3' of strand 1, and x
through the middle of the pair. `strands` has the radius, the angle and the height of the P and C1' of strand 1 at pair
0; those of strand 2 have the angle and the height with the other sign. A helix of any length and sequence is made from
them by one screw motion, with the twist and the rise of bhb/figlib/bio/sizes.py. The unit of the file is 0.1 nm (1
angstrom).
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np
from trace_protein import ROOT, read

OUT = os.path.join(ROOT, "bhb", "figlib", "mol", "data", "helix.json")
DUPLEXES = {
    "DNA": ("1BNA", "PDB 1BNA, doi 10.1073/pnas.78.4.2179", [("A", i) for i in range(1, 13)],
            [("B", 25 - i) for i in range(1, 13)]),
    "RNA": ("1QC0", "PDB 1QC0, doi 10.1021/bi9912793", [("C", 100 + i) for i in range(1, 20)],
            [("D", 139 - i) for i in range(1, 20)]),
}


def axis(groups) -> tuple[np.ndarray, np.ndarray, float]:
    """The point, the direction and the error of the axis: the line for which the distances of the points of each
    group are as equal as they can be."""
    q = np.vstack(groups)
    o = q.mean(axis=0)
    v = np.linalg.svd(groups[-1] - groups[-1].mean(axis=0))[2][0]
    e1 = np.cross(v, [0.0, 0.6, 0.8])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(v, e1)

    def line(x):
        w = v + x[0] * e1 + x[1] * e2
        return o + x[2] * e1 + x[3] * e2, w / np.linalg.norm(w)

    def off(x):
        c, w = line(x)
        out = []
        for g in groups:
            d = g - c
            r = np.linalg.norm(d - np.outer(d @ w, w), axis=1)
            out.append(r - r.mean())
        return np.concatenate(out)

    x = np.zeros(4)
    for _ in range(80):
        r = off(x)
        jac = np.array([(off(x + 1e-5 * u) - r) / 1e-5 for u in np.eye(4)]).T
        x -= 0.7 * np.linalg.lstsq(jac, r, rcond=None)[0]
    return *line(x), float(np.sqrt((off(x) ** 2).mean()))


def fit(folder: str, code: str, source: str, one, two) -> dict:
    a = read(folder, code)

    def atom(chain, num, name):
        m = (a.chain == chain) & (a.num == num) & (a.name == name)
        return a.xyz[m][0] if m.any() else np.full(3, np.nan)

    p = [np.array([atom(*s, "P") for s in t]) for t in (one, two)]
    c = [np.array([atom(*s, "C1'") for s in t]) for t in (one, two)]
    o, w, err = axis([np.vstack([q[~np.isnan(q[:, 0])] for q in g]) for g in (p, c)])
    if (c[0][-1] - c[0][0]) @ w < 0:
        w = -w
    e1 = np.cross(w, [0.3, 1.0, 0.1])
    e1 /= np.linalg.norm(e1)
    turn = np.stack([e1, np.cross(w, e1), w])           # a rotation: the hand of the molecule stays

    def helix(q):
        """The radius, the angle and the height at pair 0, and the twist and the rise of one strand of atoms."""
        i = np.nonzero(~np.isnan(q[:, 0]))[0]
        x, y, z = turn @ (q[i] - o).T
        t = np.degrees(np.unwrap(np.arctan2(y, x)))
        (dt, t0), (dz, z0) = np.polyfit(i, t, 1), np.polyfit(i, z, 1)
        return float(np.hypot(x, y).mean()), t0, z0, dt, dz

    hs = {(name, k): helix(q[k]) for name, q in (("P", p), ("C1'", c)) for k in (0, 1)}
    twist, rise = (float(np.mean([h[k] for h in hs.values()])) for k in (3, 4))
    mid = (len(one) - 1) / 2
    # the axis of symmetry of a pair
    turned = np.radians(np.mean([hs["C1'", k][1] + mid * hs["C1'", k][3] for k in (0, 1)]))
    height = float(np.mean([hs["C1'", k][2] + mid * hs["C1'", k][4] for k in (0, 1)]))
    pairs: dict[str, tuple[float, list]] = {}
    for i, (s, t) in enumerate(zip(one, two, strict=True)):
        t0 = np.radians((i - mid) * twist) + turned
        rot = np.array([[np.cos(t0), np.sin(t0), 0], [-np.sin(t0), np.cos(t0), 0], [0, 0, 1]])
        atoms, kind = [], ""
        for k, (chain, num) in enumerate((s, t)):
            m = (a.chain == chain) & (a.num == num)
            kind += str(a.res[m][0])[-1]
            q = (a.xyz[m] - o) @ turn.T @ rot.T - (0, 0, height + (i - mid) * rise)
            atoms += [[k, str(n), *np.round(x, 2).tolist()] for n, x in zip(a.name[m], q, strict=True)]
        if any(np.isnan(atom(*x, "P")).any() for x in (s, t)):
            continue
        far = abs(i - mid)              # the pair of each kind that is nearest to the middle of the duplex
        if kind not in pairs or far < pairs[kind][0]:
            pairs[kind] = (far, atoms)
    ends = {}
    for name in ("P", "C1'"):       # the two strands are equal: strand 2 is strand 1 turned by 180 degrees round x
        r, t0, z0, dt, dz = zip(*(hs[name, k] for k in (0, 1)), strict=True)
        t = [(t0[k] + mid * dt[k] - np.degrees(turned) + 180) % 360 - 180 for k in (0, 1)]
        z = [z0[k] + mid * dz[k] - height for k in (0, 1)]
        ends[name] = [round(float(np.mean(r)), 2), round(float(t[0] - t[1]) / 2, 1), round(float(z[0] - z[1]) / 2, 2)]
    print(f"{code}: twist {twist:.2f} degrees, rise {rise:.3f}, error of the axis {err:.2f}, {ends}")
    return {"source": source, "twist": round(twist, 2), "rise": round(rise, 3), "strands": ends,
            "pairs": {k: pairs[k][1] for k in sorted(pairs)}}


def main() -> int:
    data = {k: fit(sys.argv[1], *v) for k, v in DUPLEXES.items()}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in data.items())
                + "\n}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
