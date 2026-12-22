"""The tree of data/Z0/great-apes: people and the great apes, with a scale of time."""

TIPS = [("bonobo", "bonobo"), ("chimpanzee", "chimpanzee"), ("human", "person"), ("gorilla", "gorilla"),
        ("orangutan", "orangutan")]
FORKS = [2.17, 6.60, 8.30, 16.52]        # million years ago: each fork joins the next tip to all the tips above it
SCALE = 0.45


def tikz():
    out = []
    y = [-0.8 * i for i in range(len(TIPS))]
    x = [-SCALE * t for t in FORKS]
    at, before = y[0], 0.0                                   # the line that comes from the tips above
    for i, xf in enumerate(x):
        out.append(rf"\draw[ink, line width=1pt] ({before:.3f},{at:.3f}) -- ({xf:.3f},{at:.3f}) -- ({xf:.3f},{y[i + 1]:.3f}) -- (0,{y[i + 1]:.3f});")
        at, before = (at + y[i + 1]) / 2, xf
        out.append(rf"\fill[accent] ({xf:.3f},{at:.3f}) circle (0.07);")
        out.append(rf"\node[mutedtext, font=\footnotesize, anchor=south east] at ({xf - 0.02:.3f},{at:.3f}) {{100}};")
    out.append(rf"\draw[ink, line width=1pt] ({before:.3f},{at:.3f}) -- ({before - 0.6:.3f},{at:.3f});")
    for i, (_, name) in enumerate(TIPS):
        out.append(rf"\node[ink, font=\small, anchor=west] at (0.1,{y[i]:.3f}) {{{name}}};")
    base = y[-1] - 0.75
    out.append(rf"\draw[muted] ({-SCALE * 18:.3f},{base}) -- (0,{base});")
    for t in (15, 10, 5, 0):
        out.append(rf"\draw[muted] ({-SCALE * t:.3f},{base}) -- ({-SCALE * t:.3f},{base - 0.1}); "
                   rf"\node[mutedtext, font=\footnotesize, anchor=north] at ({-SCALE * t:.3f},{base - 0.12}) {{{t}}};")
    out.append(rf"\node[mutedtext, font=\small, anchor=north] at ({-SCALE * 9:.3f},{base - 0.5}) {{million years ago}};")
    return "\n".join(out)
