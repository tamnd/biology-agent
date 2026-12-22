"""Mitosis and meiosis of a cell with one pair of chromosomes: the nuclei that come out."""


def rod(x, y, colour, double=False):
    if double:
        return (rf"\draw[{colour}, line width=1.6pt, line cap=round] ({x - 0.07},{y - 0.26}) -- ({x - 0.015},{y}) -- ({x - 0.07},{y + 0.26}) "
                rf"({x + 0.07},{y - 0.26}) -- ({x + 0.015},{y}) -- ({x + 0.07},{y + 0.26});")
    return rf"\draw[{colour}, line width=1.6pt, line cap=round] ({x},{y - 0.24}) -- ({x},{y + 0.24});"


def cell(x, y, colours, double=False):
    out = [rf"\draw[ink, line width=0.9pt, fill=accent!5] ({x},{y}) circle (0.55);"]
    d = 0.2 if len(colours) == 2 else 0
    for i, c in enumerate(colours):
        out.append(rod(x + (2 * i - 1) * d, y, c, double))
    return out


def arrow(x0, y0, x1, y1):
    return rf"\draw[muted, -{{Stealth}}] ({x0},{y0}) -- ({x1},{y1});"


def tikz():
    a, b = "ink", "accent"
    out = [r"\node[ink, font=\small\bfseries, anchor=west] at (-0.6,1.55) {mitosis};"]
    out += cell(0, 0, (a, b)) + [arrow(0.7, 0, 1.7, 0)] + cell(2.4, 0, (a, b), True)
    out += [arrow(3.1, 0.15, 6.7, 0.7), arrow(3.1, -0.15, 6.7, -0.7)]
    out += cell(7.4, 0.75, (a, b)) + cell(7.4, -0.75, (a, b))
    out.append(r"\draw[light] (-0.6,-1.65) -- (8,-1.65);")
    y = -4.35
    out.append(rf"\node[ink, font=\small\bfseries, anchor=west] at (-0.6,{y + 2.2}) {{meiosis}};")
    out += cell(0, y, (a, b)) + [arrow(0.7, y, 1.7, y)] + cell(2.4, y, (a, b), True)
    for s, c in ((1, a), (-1, b)):
        out += [arrow(3.1, y + 0.15 * s, 4.3, y + 1.1 * s)] + cell(4.95, y + 1.3 * s, (c,), True)
        for t in (0.65, -0.65):
            out += [arrow(5.6, y + 1.3 * s + 0.15 * (1 if t > 0 else -1), 6.7, y + 1.3 * s + t)]
            out += cell(7.4, y + 1.3 * s + t, (c,))
    return "\n".join(out)
