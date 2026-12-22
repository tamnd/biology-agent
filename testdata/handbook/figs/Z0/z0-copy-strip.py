"""One helix becomes two, in three panels: the strands part, building blocks find their places, a protein joins them."""

PANELS = 3
OLD, NEW = "ink", "accent"
STEP = 0.42                 # the distance of two bases


def rail(x, y0, y1, colour):
    return rf"\draw[{colour}, line width=2pt, line cap=round] ({x:.2f},{y0:.2f}) -- ({x:.2f},{y1:.2f});"


def tooth(x, y, d, colour):
    return rf"\draw[{colour}, line width=1.2pt] ({x:.2f},{y:.2f}) -- ({x + d:.2f},{y:.2f});"


def helix(x, left, right, n=8):
    """A flat ladder of n bases: the left strand, the right strand and the half rungs of each."""
    top = STEP * n
    out = [rail(x, 0, top, left), rail(x + 0.9, 0, top, right)]
    for i in range(n):
        y = STEP * (i + 0.5)
        out += [tooth(x, y, 0.42, left), tooth(x + 0.9, y, -0.42, right)]
    return out


def fork(x):
    """A ladder that is closed below and open above."""
    out = [rail(x, 0, 1.3, OLD), rail(x + 0.9, 0, 1.3, OLD),
           rf"\draw[{OLD}, line width=2pt, line cap=round] ({x},1.3) .. controls ({x},1.8) .. ({x - 0.55},2.1) -- ({x - 0.55},3.36);",
           rf"\draw[{OLD}, line width=2pt, line cap=round] ({x + 0.9},1.3) .. controls ({x + 0.9},1.8) .. ({x + 1.45},2.1) -- ({x + 1.45},3.36);"]
    for i in range(3):
        y = STEP * (i + 0.5)
        out += [tooth(x, y, 0.42, OLD), tooth(x + 0.9, y, -0.42, OLD)]
    for i in range(3):
        y = 2.25 + STEP * i
        out += [tooth(x - 0.55, y, 0.42, OLD), tooth(x + 1.45, y, -0.42, OLD)]
    return out


def tikz():
    out = []
    for k, title in enumerate(("the strands part", "blocks find their places", "two helices")):
        x = 4.6 * k
        out.append(rf"\draw[muted] ({x},-0.45) rectangle ({x + 4.3},4.75);")
        out.append(rf"\node[circle, draw=accent, text=accent, font=\small\bfseries, inner sep=2pt] at ({x + 0.4},4.32) {{{k + 1}}};")
        out.append(rf"\node[ink, font=\small, anchor=base west] at ({x + 0.72},4.23) {{{title}}};")
    out += fork(1.7)
    out.append(r"\fill[muted!45] (2.15,1.62) circle (0.34);")                 # the protein that opens the helix
    out.append(r"\draw[ink, -{Stealth}] (0.95,2.7) -- (0.4,2.7); \draw[ink, -{Stealth}] (3.35,2.7) -- (3.9,2.7);")
    out += fork(6.3)
    for i in range(3):
        y = 2.25 + STEP * i
        out += [tooth(6.59, y, -0.42, NEW), tooth(6.91, y, 0.42, NEW)]
        out.append(rf"\fill[{NEW}] (6.59,{y:.2f}) circle (0.07); \fill[{NEW}] (6.91,{y:.2f}) circle (0.07);")
    for x, y in ((5.05, 2.9), (5.2, 1.4), (8.4, 1.2), (8.45, 2.7)):           # blocks that have not met a strand
        out.append(rf"\fill[{NEW}] ({x},{y}) circle (0.07); \draw[{NEW}, line width=1.2pt] ({x},{y}) -- ({x + 0.35},{y});")
    out += helix(10.05, OLD, NEW) + helix(11.7, NEW, OLD)
    return "\n".join(out)
