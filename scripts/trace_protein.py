"""Trace the outlines of proteins and ribosomes from their coordinates, for bhb.figlib.bio.

    uv run python scripts/trace_protein.py <folder with the coordinate files> [name ...]

The files are not in the repository. For each entry of TRACES, get the mmCIF file from the Protein Data Bank
(https://files.rcsb.org/download/<code>.cif.gz, the data are free for all use, CC0), or for a protein of a membrane the
file of the OPM database (opm-<code>.pdb), whose coordinates are turned so that the membrane lies flat at z = 0. The
result goes to bhb/figlib/bio/data/outlines.json, which is in the repository; a new run gives the same file.

An outline is a fact about the molecule, not a copy of a drawing: each atom is a ball, the balls are seen from one side,
and the edge of the picture of each part (a chain, or a group of chains) becomes a polygon. Three things are kept for a
molecule: the silhouette, the visible region of each part, and the hollows, the regions that lie much deeper than what
is round them. They give a drawing its relief. The unit of the file is 0.1 nm (1 angstrom).
"""

from __future__ import annotations

import gzip
import json
import os
import re
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "bhb", "figlib", "bio", "data", "outlines.json")
TOKEN = re.compile(r"""'(?:[^']|'(?=\S))*'|"[^"]*"|\S+""")


# ------------------------------------------------------------------------------------------------ reading
class Atoms:
    """The heavy atoms of a file: xyz (n, 3), the chain, the entity, the residue name and number, the atom name."""

    def __init__(self, rows):
        self.xyz = np.array([r[0] for r in rows], float)
        self.chain, self.entity, self.res, self.name = (np.array([r[k] for r in rows]) for k in (1, 2, 3, 4))
        self.num = np.array([r[5] for r in rows], int)
        self.half = 0.0         # half the thickness of the membrane, from OPM

    def keep(self, m):
        for k in ("xyz", "chain", "entity", "res", "name", "num"):
            setattr(self, k, getattr(self, k)[m])
        return self


def read(folder: str, code: str) -> Atoms:
    for f in (f"{code}-a1.cif.gz", f"{code}.cif.gz"):
        p = os.path.join(folder, f)
        if os.path.exists(p):
            return read_cif(gzip.open(p, "rt").read())
    return read_pdb(open(os.path.join(folder, f"opm-{code.lower()}.pdb")).read())


def unquote(t: str) -> str:
    """A word of a CIF file without its quotes; the mark of a sugar atom, as in "C1'", stays."""
    return t[1:-1] if len(t) > 1 and t[0] == t[-1] and t[0] in "'\"" else t


def read_cif(text: str) -> Atoms:
    a = text.index("_atom_site.group_PDB")
    head = re.match(r"(?:_atom_site\.\S+\s*\n)+", text[a:]).group(0)
    keys = {k: i for i, k in enumerate(re.findall(r"_atom_site\.(\S+)", head))}
    rows = []
    for line in text[a + len(head):].split("\n"):
        if not line.startswith(("ATOM", "HETATM")):
            break
        w = line.split() if "'" not in line and '"' not in line else [unquote(t) for t in TOKEN.findall(line)]
        if w[keys["type_symbol"]] == "H" or w[keys["label_comp_id"]] in ("HOH", "MG", "K", "ZN", "NA"):
            continue
        if w[keys["label_alt_id"]] not in (".", "?", "A") or w[keys["pdbx_PDB_model_num"]] != "1":
            continue
        num = w[keys["auth_seq_id"]]
        rows.append(([float(w[keys[f"Cartn_{x}"]]) for x in "xyz"], w[keys["auth_asym_id"]],
                     w[keys["label_entity_id"]], w[keys["label_comp_id"]], w[keys["label_atom_id"]], int(num)))
    return Atoms(rows)


def read_pdb(text: str) -> Atoms:
    rows, half = [], 0.0
    for line in text.split("\n"):
        if m := re.search(r"half? ?of bilayer thickness:\s*([\d.]+)|1/2 of bilayer thickness:\s*([\d.]+)", line):
            half = float(m[1] or m[2])
        if line.startswith("ENDMDL"):
            break
        if not line.startswith(("ATOM", "HETATM")) or line[17:20].strip() in ("DUM", "HOH"):
            continue
        if line[76:78].strip() == "H" or line[12:16].strip().startswith("H"):
            continue
        rows.append(([float(line[i:i + 8]) for i in (30, 38, 46)], line[21], line[21], line[17:20].strip(),
                     line[12:16].strip(), int(line[22:26])))
    out = Atoms(rows)
    out.half = half
    return out


# ------------------------------------------------------------------------------------------------ views
def frame(up, right) -> np.ndarray:
    """The rotation whose rows are right, up and toward the reader."""
    u = np.asarray(up, float) / np.linalg.norm(up)
    r = np.asarray(right, float) - np.dot(right, u) * u
    r /= np.linalg.norm(r)
    return np.stack([r, u, np.cross(r, u)])


def principal(xyz) -> np.ndarray:
    """The long axis across the page, the short axis toward the reader."""
    q = xyz - xyz.mean(axis=0)
    w, v = np.linalg.eigh(q.T @ q)
    v = v[:, np.argsort(-w)].T
    v[2] = np.cross(v[0], v[1])
    return v


def turn(axis: str, deg: float) -> np.ndarray:
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


SIDE = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)      # a protein of OPM with the membrane flat on the page


# ------------------------------------------------------------------------------------------------ tracing
def blur(m, s: float) -> np.ndarray:
    k = int(3 * s) + 1
    g = np.exp(-(np.arange(-k, k + 1) ** 2) / (2 * s * s))
    g /= g.sum()
    m = np.apply_along_axis(np.convolve, 0, m, g, "same")
    return np.apply_along_axis(np.convolve, 1, m, g, "same")


def contours(f, level: float = 0.5) -> list[np.ndarray]:
    """The closed lines f = level on the grid (marching squares), in (column, row), with the high side on the left."""
    h, w = f.shape
    f = np.pad(f, 1, constant_values=f.min() - 1 if f.min() >= level else 0.0)
    nxt = {}

    def cross(p, q):
        a, b = f[p], f[q]
        t = (level - a) / (b - a)
        return (p[1] + t * (q[1] - p[1]) - 1, p[0] + t * (q[0] - p[0]) - 1)

    up = f > level
    mixed = up[:-1, :-1].astype(int) + up[1:, :-1] + up[:-1, 1:] + up[1:, 1:]
    for r, c in zip(*np.nonzero((mixed > 0) & (mixed < 4)), strict=True):
        ring = [(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)]
        cuts = [(i, up[ring[i]]) for i in range(4) if up[ring[i]] != up[ring[(i + 1) % 4]]]
        # a line goes in where the edge leaves the high side and out where it comes back
        outs = [i for i, high in cuts if high]
        ins = [i for i, high in cuts if not high]
        for i in outs:
            j = min(ins, key=lambda k, i=i: (i - k) % 4) if len(ins) > 1 else ins[0]
            a, b = tuple(sorted((ring[i], ring[(i + 1) % 4]))), tuple(sorted((ring[j], ring[(j + 1) % 4])))
            nxt.setdefault(a, []).append((b, cross(*a)))
    out = []
    while nxt:
        start = next(iter(nxt))
        line, at = [], start
        while at in nxt:
            b, p = nxt[at].pop()
            if not nxt[at]:
                del nxt[at]
            line.append(p)
            at = b
            if at == start:
                break
        if len(line) > 3:
            out.append(np.array(line))
    return out


def simplify(p, tol: float) -> np.ndarray:
    """Douglas and Peucker on a closed line."""
    k = int(np.argmax(((p - p[0]) ** 2).sum(axis=1)))

    def go(q):
        if len(q) < 3:
            return [q[0]]
        d = q[-1] - q[0]
        n = np.hypot(*d) or 1.0
        e = np.abs(d[0] * (q[:, 1] - q[0, 1]) - d[1] * (q[:, 0] - q[0, 0])) / n
        i = int(np.argmax(e))
        return [q[0]] if e[i] < tol else go(q[:i + 1]) + go(q[i:])
    return np.array(go(p[:k + 1]) + go(np.vstack([p[k:], p[:1]])))


def trace(xyz, group, names, px: float, soft: float, tol: float, least: float, ball: float = 2.4,
          deep: float = 6.0) -> dict:
    """The outlines of the view: xyz is (right, up, toward the reader). group is the number of the part of each atom,
    px the size of a pixel, soft the blur, tol the error of the outline, least the least area of a piece, and deep how
    much deeper a hollow is than what is round it."""
    lo = xyz[:, :2].min(axis=0) - 6 * soft - ball
    size = np.ceil((xyz[:, :2].max(axis=0) - lo + 6 * soft + ball) / px).astype(int) + 1
    k = int(np.ceil(ball / px))
    gx, gy = np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1))
    m = gx**2 + gy**2 <= (ball / px) ** 2
    gx, gy = gx[m], gy[m]
    rise = np.sqrt(np.maximum(ball**2 - (gx**2 + gy**2) * px**2, 0))
    col = np.round((xyz[:, 0] - lo[0]) / px).astype(int)
    row = np.round((xyz[:, 1] - lo[1]) / px).astype(int)
    idx = ((row[:, None] + gy) * size[0] + col[:, None] + gx).ravel()
    z = (xyz[:, 2:3] + rise).ravel()
    order = np.argsort(z, kind="stable")
    depth = np.full(size[0] * size[1], np.nan)
    label = np.full(size[0] * size[1], -1)
    depth[idx[order]] = z[order]
    label[idx[order]] = np.repeat(group, len(gx))[order]
    depth, label = depth.reshape(size[::-1]), label.reshape(size[::-1])

    def lines(mask, s=soft, area=least):
        out = []
        for c in contours(blur(mask.astype(float), s / px)):
            c = c * px + lo
            x, y = c.T
            if abs((x * np.roll(y, -1) - np.roll(x, -1) * y).sum() / 2) >= area:
                q = simplify(c, tol)
                if len(q) > 3:
                    out.append(np.round(q, 1 if px > 1.5 else 2).tolist())
        return sorted(out, key=lambda q: -len(q))
    full = label >= 0
    fill = np.where(full, np.nan_to_num(depth), 0)
    s = 5 * soft / px
    mean = blur(fill, s) / np.maximum(blur(full.astype(float), s), 1e-6)
    return {"silhouette": lines(full),
            "parts": [{"name": n, "outlines": lines(label == i)} for i, n in enumerate(names)],
            "hollows": lines(full & (fill < mean - deep), soft * 0.8, least)}


# ------------------------------------------------------------------------------------------------ the list
PROTEIN = set("ALA ARG ASN ASP CYS GLN GLU GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL".split())


def ribosome(code, large, small, rna, title, source, extra):
    """A ribosome with the large subunit at the top and the messenger RNA across the page."""
    def go(folder):
        a = read(folder, code)
        ent = a.entity.astype(int)
        cl = a.xyz[np.isin(ent, large)].mean(axis=0)
        cs = a.xyz[np.isin(ent, small)].mean(axis=0)
        parts = [("large subunit, RNA", np.isin(ent, [e for e in large if e in rna])),
                 ("large subunit, protein", np.isin(ent, [e for e in large if e not in rna])),
                 ("small subunit, RNA", np.isin(ent, [e for e in small if e in rna])),
                 ("small subunit, protein", np.isin(ent, [e for e in small if e not in rna]))]
        parts += [(n, np.isin(ent, e)) for n, e in extra["parts"]]
        g = np.full(len(ent), -1)
        for i, (_, m) in enumerate(parts):
            g[m] = i
        d = extra["across"](a, ent)
        r = frame(cl - cs, d)
        for ax, deg in extra.get("turn", ()):
            r = turn(ax, deg) @ r
        q = (a.xyz - a.xyz.mean(axis=0)) @ r.T
        k = g >= 0
        if "cut" in extra:          # take away what lies in front of the transfer RNA, to look into the ribosome
            k &= (q[:, 2] < q[g == len(parts) - extra["cut"][0], 2].mean() + extra["cut"][1]) | (g >= 4)
            q[g >= 4, 2] += 500     # and show the messenger and the transfer RNAs whole
        out = trace(q[k], g[k], [n for n, _ in parts],
                    px=2.0, soft=3.0, tol=0.7, least=110, ball=3.4, deep=12)
        return {"title": title, "source": source, **out}
    return go


def membrane_protein(code, title, source, groups=None, px=0.8, soft=1.7, turns=(), keep=None, flip=False, **kw):
    """A protein in a membrane that lies flat on the page, at y = 0. groups maps the name of a part to its chains."""
    def go(folder):
        a = read(folder, code)
        half = a.half
        m = np.isin(a.res, list(PROTEIN))
        if keep is not None:
            m &= keep(a)
        a.keep(m)
        a.half = half
        gs = groups or {c: c for c in sorted(set(a.chain))}
        g = np.full(len(a.chain), -1)
        for i, cs in enumerate(gs.values()):
            g[np.isin(a.chain, list(cs))] = i
        q = a.xyz - [*a.xyz[:, :2].mean(axis=0), 0]
        for ax, deg in turns:
            q = q @ turn(ax, deg).T
        q = q @ SIDE.T
        if flip:
            q = q * (-1, -1, 1)
        k = g >= 0
        return {"title": title, "source": source, "half": round(a.half, 1),
                **trace(q[k], g[k], list(gs), px=px, soft=soft, tol=kw.get("tol", 0.3), least=kw.get("least", 30),
                        ball=2.4, deep=kw.get("deep", 6.0))}
    return go


def protein(code, title, source, groups=None, px=0.8, soft=1.7, turns=(), keep=None, view=None, **kw):
    """A protein in water, with its long axis across the page. groups maps the name of a part to its chains."""
    def go(folder):
        a = read(folder, code)
        a.keep(np.isin(a.res, list(PROTEIN)) if keep is None else keep(a))
        gs = groups or {c: [c] for c in dict.fromkeys(a.chain.tolist())}
        g = np.full(len(a.chain), -1)
        for i, cs in enumerate(gs.values()):
            g[cs(a) if callable(cs) else np.isin(a.chain, list(cs))] = i
        k = g >= 0
        q = a.xyz[k] - a.xyz[k].mean(axis=0)
        r = principal(q) if view is None else view(a)
        for ax, deg in turns:
            r = turn(ax, deg) @ r
        return {"title": title, "source": source,
                **trace(q @ r.T, g[k], list(gs), px=px, soft=soft, tol=kw.get("tol", 0.3), least=kw.get("least", 30),
                        ball=2.4, deep=kw.get("deep", 6.0))}
    return go


def middle(a, chain, *nums, name=None) -> np.ndarray:
    """The middle of some residues of a chain (of the whole chain without numbers)."""
    m = np.isin(a.chain, list(chain)) & (np.isin(a.num, nums) if nums else True)
    if name is not None:
        m = m & (a.name == name)
    return a.xyz[m].mean(axis=0)


def axis(a, one, two) -> np.ndarray:
    """The axis of the turn that puts chain `one` on its copy `two`."""
    p, q = ({(n, t): v for n, t, v in zip(a.num[a.chain == c], a.name[a.chain == c], a.xyz[a.chain == c], strict=True)}
            for c in (one, two))
    keys = [k for k in p if k in q]
    x, y = np.array([p[k] for k in keys]), np.array([q[k] for k in keys])
    u, _, v = np.linalg.svd((x - x.mean(axis=0)).T @ (y - y.mean(axis=0)))
    r = v.T @ np.diag([1, 1, np.linalg.det(v.T @ u.T)]) @ u.T
    w, e = np.linalg.eig(r)
    return np.real(e[:, np.argmin(abs(w - 1))])


def down(n, right) -> np.ndarray:
    """The view with the axis n toward the reader."""
    n = n / np.linalg.norm(n)
    x = right - np.dot(right, n) * n
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(n, x), n])


def with_het(*names):
    return lambda a: np.isin(a.res, [*PROTEIN, *names])


def haem(chains):
    return lambda a: np.isin(a.chain, list(chains)) & (a.res != "HEM")


def along_cleft(a) -> np.ndarray:
    """Lysozyme with the cleft at the top, seen along the cleft: from the place of the first sugar (residue 101) to that
    of the sixth (residue 37)."""
    up = middle(a, "A", 35, 52) - middle(a, "A")
    return frame(up, np.cross(up, middle(a, "A", 101) - middle(a, "A", 37)))


def rubisco_view(a) -> np.ndarray:
    """Along the axis of the turn of 90 degrees: of the turns from one large chain to the others, it is the one that
    keeps the most copies at the same height."""
    mid = {c: middle(a, c) for c in "LBEHKORV"}
    best = min((axis(a, "L", c) for c in "BEHKORV"),
               key=lambda n: np.ptp(np.abs([np.dot(v - a.xyz.mean(axis=0), n) for v in mid.values()])))
    return down(best, mid["L"] - a.xyz.mean(axis=0))


def _mrna(a, ent, e=53):
    q = a.xyz[(ent == e) & (a.name == "P")]
    return q[-1] - q[0]


def _across_trna(a, ent):
    """For a ribosome with no messenger: from the elbow of the transfer RNA to its tip is up, so across is square to
    that and to the axis of the subunits."""
    q = a.xyz[(ent == 48) & (a.name == "P")]
    d = q[0] - q[len(q) // 2]
    return np.cross(d, [0.3, 0.2, 1.0])


def _ribosome_70s(title, **extra):
    return ribosome("7K00", large=list(range(22, 53)), small=list(range(1, 22)), rna=(1, 22, 23), title=title,
                    source="PDB 7K00, doi 10.7554/eLife.60482",
                    extra={"parts": [("messenger RNA", [53]), ("transfer RNA E", [56]), ("transfer RNA P", [55]),
                                     ("transfer RNA A", [54])], "across": _mrna, **extra})


TRACES = {
    "ribosome 70S": _ribosome_70s("the ribosome of Escherichia coli with messenger RNA and three transfer RNAs"),
    "ribosome 70S, cut open": _ribosome_70s("the ribosome of Escherichia coli without the parts in front of the"
                                            " transfer RNAs, which are drawn whole", cut=(2, 8.0)),
    "ribosome 80S": ribosome(
        "4UG0", large=list(range(1, 47)), small=[47, *range(49, 82)], rna=(1, 2, 3, 47),
        title="the human ribosome with a transfer RNA", source="PDB 4UG0, doi 10.1038/nature14427",
        extra={"parts": [("transfer RNA", [48])], "across": _across_trna}),
    "aquaporin": membrane_protein("1J4N", "aquaporin 1 of cattle, a water channel of four equal chains",
                                  "PDB 1J4N, doi 10.1038/414872a", turns=(("z", 20),)),
    "potassium channel": membrane_protein("1K4C", "the potassium channel KcsA of Streptomyces lividans",
                                          "PDB 1K4C, doi 10.1038/35102009",
                                          keep=lambda a: np.isin(a.chain, ["C", "F", "I", "L"])),
    "sodium pump": membrane_protein("3B8E", "the sodium and potassium pump of the pig", "PDB 3B8E,"
                                    " doi 10.1038/nature06419", groups={"alpha": "A", "beta": "B", "gamma": "G"}),
    "receptor": membrane_protein("1L9H", "rhodopsin of cattle, a receptor with seven helices in the membrane",
                                 "PDB 1L9H, doi 10.1073/pnas.082666399", keep=lambda a: a.chain == "A"),
    "glucose transporter": membrane_protein("4PYP", "the human glucose transporter GLUT1",
                                            "PDB 4PYP, doi 10.1038/nature13306"),
    "ATP synthase": membrane_protein(
        "6ZPO", "the ATP synthase of cattle mitochondria", "PDB 6ZPO, doi 10.1073/pnas.2013998117",
        groups={"alpha": "ABC", "beta": "DEF", "rotor": "GHIKLMNOPQRJ", "stator": "Sbdhaefgjk8"}, px=1.2, soft=2.4,
        tol=0.5, least=60, deep=9, turns=(("z", 150),)),
    # ---------------------------------------------------------------- proteins in water, for bhb.figlib.mol
    "haemoglobin": protein(
        "2HHB", "human haemoglobin without oxygen, seen along its axis of symmetry", "PDB 2HHB, doi"
        " 10.1016/0022-2836(84)90472-8", keep=with_het("HEM"), view=lambda a: down(axis(a, "A", "C"), middle(a, "A")
                                                                                  - middle(a, "D")),
        groups={"alpha 1": haem("A"), "alpha 2": haem("C"), "beta 1": haem("B"), "beta 2": haem("D"),
                "haem": lambda a: a.res == "HEM"}, least=12),
    "insulin": protein("4INS", "insulin of the pig, one molecule", "PDB 4INS", groups={"A chain": "A", "B chain": "B"},
                       px=0.6, soft=1.2, least=12),
    "lysozyme": protein(
        "1LYZ", "lysozyme of the white of the hen egg, with the cleft for the sugar chain at the top", "PDB 1LYZ, doi"
        " 10.1016/0022-2836(74)90598-1", px=0.6, soft=1.2, least=12,
        view=lambda a: along_cleft(a)),
    "antibody": protein("1IGT", "an antibody of the mouse, IgG2a", "PDB 1IGT, doi 10.1021/bi962514+",
                        groups={"heavy": "BD", "light": "AC"},
                        view=lambda a: frame(middle(a, "AC") - middle(a, "BD", *range(250, 474)),
                                             middle(a, "A") - middle(a, "C"))),
    "green fluorescent protein": protein("1EMA", "the green fluorescent protein of the jellyfish Aequorea victoria",
                                         "PDB 1EMA", px=0.6, soft=1.2, least=12, turns=(("z", 90),)),
    "collagen": protein("1CAG", "a piece of a collagen helix, three chains", "PDB 1CAG", px=0.5, soft=0.8, least=5,
                        keep=with_het("HYP")),
    "rubisco": protein(
        "1RCX", "rubisco of spinach, eight large and eight small chains, seen along its axis of symmetry",
        "PDB 1RCX, doi 10.1006/jmbi.1996.0738", px=1.0, soft=2.2, tol=0.5, least=50, view=lambda a: rubisco_view(a),
        groups={**{f"large {i + 1}": c for i, c in enumerate("LBEHKORV")},
                **{f"small {i + 1}": c for i, c in enumerate("SCFIMPTW")}}),
    "nucleosome": protein(
        "1AOI", "a nucleosome: 146 base pairs of DNA round eight histones", "PDB 1AOI, doi 10.1038/38444",
        groups={"DNA": "IJ", "H3": "AE", "H4": "BF", "H2A": "CG", "H2B": "DH"}, px=1.0, soft=1.8, tol=0.5,
        # without the tails of the first H3, which lie on the next nucleosome of the crystal
        keep=lambda a: with_het("DA", "DC", "DG", "DT")(a) & ~(np.isin(a.chain, ["A", "E"]) & (a.num < 38)),
        view=lambda a: down(principal(a.xyz[np.isin(a.chain, ["I", "J"])])[2],
                            np.cross(middle(a, "I", 73) - middle(a, "ABCDEFGH"),
                                     principal(a.xyz[np.isin(a.chain, ["I", "J"])])[2]))),
    "tubulin": protein("1JFF", "tubulin of cattle, a pair of an alpha and a beta chain", "PDB 1JFF, doi"
                       " 10.1006/jmbi.2001.5077", groups={"alpha": "A", "beta": "B"},
                       view=lambda a: frame(principal(a.xyz)[1], middle(a, "B") - middle(a, "A"))),
    "actin": protein("6DJM", "four subunits of an actin filament of the rabbit", "PDB 6DJM, doi"
                     " 10.1073/pnas.1807028115", groups={"1": "A", "2": "B", "3": "C", "4": "D"}),
    "myosin": protein("1B7T", "the head of a myosin of the scallop with its two light chains", "PDB 1B7T, doi"
                      " 10.1016/S0092-8674(00)80756-4", groups={"heavy": "A", "light 1": "Y", "light 2": "Z"}, px=1.0,
                      soft=1.9),
    "transfer RNA": protein(
        "1EHZ", "the transfer RNA for phenylalanine of yeast", "PDB 1EHZ, doi 10.1017/S1355838200000364",
        px=0.6, soft=1.2, least=12,
        keep=lambda a: a.num <= 76, groups={"transfer RNA": lambda a: ~np.isin(a.num, [34, 35, 36, 74, 75, 76]),
                                            "anticodon": lambda a: np.isin(a.num, [34, 35, 36]),
                                            "acceptor end": lambda a: np.isin(a.num, [74, 75, 76])},
        view=lambda a: frame(middle(a, "A", 56) - middle(a, "A", 35), middle(a, "A", 76) - middle(a, "A", 56))),
    "porin": membrane_protein("2OMF", "the porin OmpF of the outer membrane of Escherichia coli",
                              "PDB 2OMF"),
}


def main() -> int:
    folder, only = sys.argv[1], sys.argv[2:]
    data = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for name, go in TRACES.items():
        if only and name not in only:
            continue
        data[name] = go(folder)
        d = data[name]
        q = np.array(d["silhouette"][0])
        n = sum(len(o) for p in d["parts"] for o in p["outlines"])
        print(f"{name}: {np.ptp(q[:, 0]) / 10:.1f} x {np.ptp(q[:, 1]) / 10:.1f} nm, {n} points")
    data = {k: data[k] for k in TRACES if k in data}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in data.items())
                + "\n}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
