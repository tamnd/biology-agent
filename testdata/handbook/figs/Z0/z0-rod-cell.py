"""A cell of Escherichia coli with its DNA ring, drawn as a rod with round ends."""

from math import cos, pi, sin


def tikz():
    out = [r"\draw[ink, line width=1pt, rounded corners=1.5cm, fill=accent!6] (0,0) rectangle (6,3);",
           r"\draw[muted, rounded corners=1.38cm] (0.12,0.12) rectangle (5.88,2.88);"]
    ring = []
    for k in range(120):
        t = 2 * pi * k / 120
        r = 1 + 0.22 * sin(9 * t)
        ring.append(f"({3 + 1.75 * r * cos(t):.3f},{1.5 + 0.72 * r * sin(t):.3f})")
    out.append(r"\draw[accent, line width=1pt] plot[smooth cycle] coordinates {" + " ".join(ring) + "};")
    out.append(r"\draw[ink] (4.4,2.2) -- (6.5,3.1); \node[ink, font=\small, anchor=west] at (6.5,3.1) {DNA};")
    out.append(r"\draw[ink] (5.95,1.2) -- (6.5,1.2); \node[ink, font=\small, anchor=west] at (6.5,1.2) {membrane and wall};")
    out.append(r"\draw[ink, |-|] (0,-0.45) -- (6,-0.45);")
    out.append(r"\node[ink, font=\small, anchor=north] at (3,-0.55) {2 µm};")
    return "\n".join(out)
