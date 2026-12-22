"""The bands of DNA in four tubes: heavy, after one generation, after two generations, light."""

LEVEL = {"heavy": 0.8, "half": 1.7, "light": 2.6}
TUBES = [("heavy DNA", ("heavy",)), ("one generation", ("half",)), ("two generations", ("half", "light")),
         ("light DNA", ("light",))]


def tikz():
    out = []
    for name, y in LEVEL.items():
        out.append(rf"\draw[light, dashed] (-0.2,{y}) -- (9.3,{y});")
    for k, (name, bands) in enumerate(TUBES):
        x = 2.5 * k
        out.append(rf"\draw[ink, line width=0.9pt] ({x},3.6) -- ({x},0.55) arc (180:360:0.55) -- ({x + 1.1},3.6);")
        for b in bands:
            y = LEVEL[b]
            out.append(rf"\fill[accent] ({x + 0.08},{y - 0.1}) rectangle ({x + 1.02},{y + 0.1});")
        out.append(rf"\node[ink, font=\small, anchor=north] at ({x + 0.55},-0.15) {{{name}}};")
    out.append(r"\draw[muted, -{Stealth}] (9.7,3.4) -- (9.7,0.4); \node[mutedtext, font=\small, rotate=90, anchor=south] at (10.2,1.9) {denser};")
    return "\n".join(out)
