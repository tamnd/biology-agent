#!/usr/bin/env python3
"""Write the computed parts of the pages of the shell (shell/**/*.html).

Each part sits between two markers, <!-- gen:NAME --> and <!-- /gen:NAME -->,
in any page of the shell (the head of volumes and the shelves are on / and
/vi/, Figures 1 and 2 on /about/ and /vi/about/, Table 1 on /map/ and
/vi/map/), and this script replaces the text between them. Each part must be
in some page. Run it after a change to the data below or to bhb/cover.py; it
is safe to run again (the output is the same).

    bhb site gen [--site DIR]            write the parts into the pages of DIR/shell/
    bhb site gen --check [--site DIR]    fail when a page of DIR/shell/ is not current
    python3 gen.py [--check] [DIR]       the same without bhb (DIR defaults to $BIOLOGY_SITE, else .)

Parts (each NAME also has the Vietnamese part NAME-vi):
  volume-head       the picture of the home page: one seed for each volume planned
  shelves           the shelves on the home page, each with its cloth and picture
  seedhead          Figure 1: the seeds of a sunflower head at the golden angle
  growth            Figure 2: the growth of bacteria with and without a limit
  growth-numbers    the numbers of cells under Figure 2
  shelf-map         Table 1: the volumes planned at each level, by shelf

The figures are still pictures: they need no JavaScript, and the styles of
their classes are in shell/css/biology.css of the site. seedhead and growth of
site/figures/ are the same two figures with a slider, for a page that loads
them; tests/test_interactive.py compares them with the functions here.

The shelves need two more things, which this script writes too, from
bhb/cover.py: shell/img/shelf-<letter>.svg, the picture of the first cover of
each shelf, and shell/css/shelves.css, the colours of the shelves.
"""

from __future__ import annotations

import math
import os
import re
import sys
from pathlib import Path

# The checkout of the site: the first argument that is not an option, else $BIOLOGY_SITE, else the current folder.
_ARG = next((a for a in sys.argv[1:] if not a.startswith("-")), "")
ROOT = Path(_ARG or os.environ.get("BIOLOGY_SITE") or ".").resolve()
SHELL = ROOT / "shell"

LANGS = ("en", "vi")


def covers():
    """bhb/cover.py: the colours and the pictures of the shelves. It is next to site/ in a checkout of
    tamnd/biology-agent, and two folders up in the installed package."""
    here = Path(__file__).resolve()
    for up in (here.parents[1], *here.parents[3:4]):
        if (up / "bhb" / "cover.py").exists() and str(up) not in sys.path:
            sys.path.insert(0, str(up))
    from bhb import cover

    return cover


def num(x: float, digits: int, lang: str) -> str:
    """A number with a fixed count of decimals and the decimal mark of the language."""
    s = f"{x:.{digits}f}"
    return s.replace(".", ",") if lang == "vi" else s


# ---------------------------------------------------------------- seed head

# Figure 1. The seeds of a sunflower head in the model of H. Vogel (1979): each
# seed is turned by the golden angle from the one before it, and the seed with
# the number i is at the distance c sqrt(i) from the centre, so that each seed
# has the same room. With these two rules the eye sees spirals: from a seed of
# the outer part, its near neighbours are 21, 34 and 55 numbers away.
GOLDEN = math.pi * (3 - math.sqrt(5))  # the golden angle, 137.5 degrees
SN = 250  # the number of seeds
SC = 8.2  # c, in pixels of the viewBox
SW = 280  # the viewBox, a square
SPIRALS = ((21, "one"), (34, "two"))  # the step from seed to seed of each marked spiral, and its class
SFIRST = {21: 16, 34: 12}  # the first seed of each marked spiral


def seed(i: int, angle: float = GOLDEN) -> tuple[float, float]:
    """The place of the seed with the number i in the viewBox, when each seed is turned by angle (in radians)."""
    r, a = SC * math.sqrt(i), i * angle
    return SW / 2 + r * math.cos(a), SW / 2 - r * math.sin(a)


def spiral(step: int) -> list[int]:
    """The numbers of the seeds of the marked spiral with this step."""
    return list(range(SFIRST[step], SN + 1, step))


def seed_gap(angle: float = GOLDEN) -> float:
    """The shortest distance between two seeds of the head, in units of c."""
    seeds = [seed(i, angle) for i in range(1, SN + 1)]
    return min(math.dist(p, q) for i, p in enumerate(seeds) for q in seeds[:i]) / SC


SEED_TEXT = {
    "en": {
        "title": "Figure 1: the seeds of a sunflower head, each at the golden angle from the one before",
        "desc": (
            "A round head of 250 seeds, drawn as small discs that grow a little to the outer edge. The seeds "
            "lie in spirals that turn both ways. The seeds of one spiral of each kind are marked: the numbers "
            "of the seeds on the first go up in steps of 21, and on the second in steps of 34."
        ),
    },
    "vi": {
        "title": "Hình 1: các hạt trên đĩa hoa hướng dương, mỗi hạt lệch một góc vàng so với hạt trước",
        "desc": (
            "Một đĩa hoa tròn có 250 hạt, vẽ bằng những hình tròn nhỏ, lớn dần một chút ra phía ngoài. Các hạt "
            "nằm trên những đường xoắn ốc quay theo cả hai chiều. Mỗi loại có một đường được đánh dấu: số thứ "
            "tự của các hạt trên đường thứ nhất tăng từng bước 21, trên đường thứ hai tăng từng bước 34."
        ),
    },
}


def seedhead_body(angle: float = GOLDEN) -> str:
    """The seeds at this angle, with the lines of the two marked spirals at the golden angle only."""
    out = []
    marked = {i: name for step, name in SPIRALS for i in spiral(step)}
    for step, name in SPIRALS:
        pts = " ".join("{:.1f},{:.1f}".format(*seed(i, angle)) for i in spiral(step))
        if angle == GOLDEN:
            out.append(f'<polyline class="way {name}" points="{pts}"/>')
    for name in ("", *(name for _, name in SPIRALS)):
        out.append(f'<g class="{("seed " + name).strip()}">')
        for i in range(1, SN + 1):
            if marked.get(i, "") == name:
                x, y = seed(i, angle)
                out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.7 + 2.5 * i / SN:.1f}"/>')
        out.append("</g>")
    return "\n".join(out)


def seedhead_svg(lang: str = "en") -> str:
    t = SEED_TEXT[lang]
    fid = "fig1" if lang == "en" else "fig1vi"
    out = [
        f'<svg class="fig-svg fig-seeds" viewBox="0 0 {SW} {SW}" role="img" aria-labelledby="{fid}-title {fid}-desc">',
        f'<title id="{fid}-title">{t["title"]}</title>',
        f'<desc id="{fid}-desc">{t["desc"]}</desc>',
        seedhead_body(),
        "</svg>",
    ]
    return "\n".join(out)


# ---------------------------------------------------------------- growth

# Figure 2. The growth of bacteria in a flask. With food for all, each cell
# divides once in the time T, and N(t) = N0 2^(t/T). The food is for K cells,
# and in the logistic model dN/dt = r N (1 - N/K), with r = ln 2 / T, so
#     N(t) = K / (1 + (K/N0 - 1) 2^(-t/T)).
# The numbers are of the size of a culture of E. coli in rich medium at 37 C.
GN0 = 1e6  # cells in a millilitre at the start
GK = 1e9  # the most cells in a millilitre
GD = 1 / 3  # T in hours: 20 minutes
GX0, GY0 = 40, 172  # the origin in the viewBox
GS, GU = 38, 118  # pixels of the viewBox for one hour, and for 1e9 cells in a millilitre
GH = 6  # hours
GW, GHT = 300, 208  # the viewBox
GTOP = 1.28  # the dashed curve stops at this number, in 1e9 cells in a millilitre


def free(t: float, T: float = GD) -> float:
    """The number of cells after t hours, when each cell divides once in the time T."""
    return GN0 * 2 ** (t / T)


def logistic(t: float, T: float = GD) -> float:
    """The number of cells after t hours in the logistic model."""
    return GK / (1 + (GK / GN0 - 1) * 2 ** (-t / T))


def half_time(T: float = GD) -> float:
    """The hours until the logistic model has K/2 cells, where it grows fastest."""
    return T * math.log2(GK / GN0 - 1)


GROWTH_TEXT = {
    "en": {
        "title": "Figure 2: the growth of bacteria in a flask, with and without a limit",
        "desc": (
            "The level axis is the time from 0 to 6 hours, and the upright axis is the number of cells in one "
            "millilitre, up to a little over one billion. The two curves start together near zero. The dashed "
            "curve, with no limit, leaves the figure before 3.5 hours. The solid curve bends after 3 hours and "
            "becomes level at one billion cells."
        ),
        "time": "time (hours)",
        "cells": "billion cells in 1 ml",
        "free": "no limit",
        "logistic": "food for one billion",
    },
    "vi": {
        "title": "Hình 2: sự sinh trưởng của vi khuẩn trong bình, có và không có giới hạn",
        "desc": (
            "Trục ngang là thời gian từ 0 đến 6 giờ, trục đứng là số tế bào trong một mililit, lên đến hơn một "
            "tỉ một chút. Hai đường cong bắt đầu cùng nhau gần số 0. Đường nét đứt, không có giới hạn, ra khỏi "
            "hình trước 3,5 giờ. Đường nét liền cong lại sau 3 giờ và nằm ngang ở mức một tỉ tế bào."
        ),
        "time": "thời gian (giờ)",
        "cells": "tỉ tế bào trong 1 ml",
        "free": "không giới hạn",
        "logistic": "đủ thức ăn cho một tỉ",
    },
}


def gx(t: float) -> float:
    return GX0 + GS * t


def gy(n: float) -> float:
    return GY0 - GU * n / 1e9


def growth_body(lang: str = "en", T: float = GD) -> str:
    """The axes, the two curves and their labels, when each cell divides once in the time T (in hours)."""
    t = GROWTH_TEXT[lang]
    right, top = gx(GH) + 8, gy(GTOP * 1e9)
    end = min(GH, T * math.log2(GTOP * 1e9 / GN0))  # the dashed curve leaves the figure here
    curve = " ".join(f"{gx(h):.1f},{gy(logistic(h, T)):.1f}" for h in (GH * i / 72 for i in range(73)))
    alt = " ".join(f"{gx(h):.1f},{gy(free(h, T)):.1f}" for h in (end * i / 60 for i in range(61)))
    out = [
        f'<line class="axis" x1="{GX0}" y1="{GY0}" x2="{right:.0f}" y2="{GY0}"/>',
        f'<line class="axis" x1="{GX0}" y1="{GY0}" x2="{GX0}" y2="{top:.0f}"/>',
        f'<line class="ref" x1="{GX0}" y1="{gy(GK):.1f}" x2="{right:.0f}" y2="{gy(GK):.1f}"/>',
    ]
    for h in range(GH + 1):
        out.append(f'<line class="tick" x1="{gx(h):.0f}" y1="{GY0}" x2="{gx(h):.0f}" y2="{GY0 + 4}"/>')
        out.append(f'<text class="num" x="{gx(h):.0f}" y="{GY0 + 16}" text-anchor="middle">{h}</text>')
    for n in (0.5, 1):
        y = gy(n * 1e9)
        out.append(f'<line class="tick" x1="{GX0 - 4}" y1="{y:.1f}" x2="{GX0}" y2="{y:.1f}"/>')
        out.append(f'<text class="num" x="{GX0 - 7}" y="{y + 4:.1f}" text-anchor="end">'
                   f"{num(n, 1, lang) if n < 1 else n}</text>")
    # The labels stay clear of the curves: a slow curve ends at the right edge, with its label above it.
    fx, fy = (gx(end) - 9, top + 22) if end < GH else (right, gy(free(end, T)) - 6)
    lx, ly, side = (right, gy(GK) + 74, "end") if T <= GD else (GX0 + 8, gy(GK) + 14, "start")
    out += [
        f'<text class="num" x="{right:.0f}" y="{GY0 + 31}" text-anchor="end">{t["time"]}</text>',
        f'<text class="num" x="{GX0 - 30}" y="10" text-anchor="start">{t["cells"]}</text>',
        f'<polyline class="alt" points="{alt}"/>',
        f'<polyline class="path" points="{curve}"/>',
        f'<text class="lab" x="{fx:.1f}" y="{fy:.1f}" text-anchor="end">{t["free"]}</text>',
        f'<text class="lab a" x="{lx:.0f}" y="{ly:.1f}" text-anchor="{side}">{t["logistic"]}</text>',
        f'<circle class="dot-a" cx="{GX0}" cy="{gy(GN0):.1f}" r="3"/>',
    ]
    return "\n".join(out)


def growth_svg(lang: str = "en") -> str:
    t = GROWTH_TEXT[lang]
    fid = "fig2" if lang == "en" else "fig2vi"
    out = [
        f'<svg class="fig-svg fig-growth" viewBox="0 0 {GW} {GHT}" role="img" '
        f'aria-labelledby="{fid}-title {fid}-desc">',
        f'<title id="{fid}-title">{t["title"]}</title>',
        f'<desc id="{fid}-desc">{t["desc"]}</desc>',
        growth_body(lang),
        "</svg>",
    ]
    return "\n".join(out)


NUMBERS_TEXT = {
    "en": {"cells": "Millions of cells", "hours": "{h} h", "free": "No limit", "logistic": "With a limit"},
    "vi": {"cells": "Triệu tế bào", "hours": "{h} giờ", "free": "Không giới hạn", "logistic": "Có giới hạn"},
}


def millions(n: float, lang: str) -> str:
    """A number of cells in millions, rounded to one, with the mark of the thousands of the language."""
    s = f"{n / 1e6:,.0f}"
    return s.replace(",", ".") if lang == "vi" else s


def growth_numbers(lang: str = "en") -> str:
    """The numbers under Figure 2: the cells in one millilitre after 0, 2, 4 and 6 hours, by each model."""
    t = NUMBERS_TEXT[lang]
    hours = (0, 2, 4, 6)
    out = [
        '<table class="growth-numbers">',
        f'<thead><tr><th scope="col">{t["cells"]}</th>'
        + "".join(f'<th scope="col">{t["hours"].format(h=h)}</th>' for h in hours)
        + "</tr></thead>",
        "<tbody>",
    ]
    for key, model in (("free", free), ("logistic", logistic)):
        cells = "".join(f"<td>{millions(model(h), lang)}</td>" for h in hours)
        out.append(f'<tr><th scope="row">{t[key]}</th>{cells}</tr>')
    return "\n".join([*out, "</tbody>", "</table>"])


# ---------------------------------------------------------------- shelf map

LEVELS = ["elementary", "middle", "high", "undergraduate", "graduate", "research"]
LEVEL_NAMES = {
    "en": ["Elementary", "Middle", "High", "Undergraduate", "Graduate", "Research"],
    "vi": ["Tiểu học", "Trung học cơ sở", "Trung học phổ thông", "Đại học", "Sau đại học", "Nghiên cứu"],
}

# Shelf letter, then the name and the short subject in each language.
SHELVES = [
    (
        "S",
        {
            "en": ("School biology", "Living things, the body, cells, heredity, ecosystems, evolution"),
            "vi": ("Sinh học phổ thông", "Sinh vật, cơ thể người, tế bào, di truyền, hệ sinh thái, tiến hóa"),
        },
    ),
    (
        "F",
        {
            "en": ("Foundations and methods", "Chemistry, statistics, models, programming, the laboratory"),
            "vi": ("Nền tảng và phương pháp", "Hóa học, thống kê, mô hình, lập trình, phòng thí nghiệm"),
        },
    ),
    (
        "M",
        {
            "en": ("Molecules of life", "Proteins, enzymes, metabolism, molecular structures"),
            "vi": ("Các phân tử của sự sống", "Protein, enzyme, chuyển hóa, cấu trúc phân tử"),
        },
    ),
    (
        "C",
        {
            "en": ("Cells", "Membranes, signals, the skeleton of the cell, division, death"),
            "vi": ("Tế bào", "Màng, tín hiệu, khung xương tế bào, phân bào, sự chết tế bào"),
        },
    ),
    (
        "G",
        {
            "en": ("Genes and genomes", "Heredity, gene regulation, genomes, bioinformatics, editing"),
            "vi": ("Gene và hệ gene", "Di truyền, điều hòa gene, hệ gene, tin sinh học, chỉnh sửa gene"),
        },
    ),
    (
        "D",
        {
            "en": ("Development, reproduction and ageing", "From egg to body, stem cells, regeneration, ageing"),
            "vi": ("Phát triển, sinh sản và lão hóa", "Từ trứng đến cơ thể, tế bào gốc, tái sinh, lão hóa"),
        },
    ),
    (
        "B",
        {
            "en": ("Microbes and viruses", "Bacteria, archaea, protists, viruses, microbiomes, resistance"),
            "vi": ("Vi sinh vật và virus", "Vi khuẩn, archaea, nguyên sinh vật, virus, hệ vi sinh vật, kháng thuốc"),
        },
    ),
    (
        "P",
        {
            "en": ("Plants, algae and fungi", "Plant structure and physiology, photosynthesis, crops, fungi"),
            "vi": ("Thực vật, tảo và nấm", "Cấu tạo và sinh lý thực vật, quang hợp, cây trồng, nấm"),
        },
    ),
    (
        "A",
        {
            "en": ("Animals and physiology", "Diversity, anatomy, physiology, hormones, movement"),
            "vi": ("Động vật và sinh lý học", "Đa dạng, giải phẫu, sinh lý, hormone, vận động"),
        },
    ),
    (
        "N",
        {
            "en": ("Nervous systems and behaviour", "Neurons, circuits, senses, memory, sleep, behaviour"),
            "vi": ("Hệ thần kinh và tập tính", "Neuron, mạch thần kinh, giác quan, trí nhớ, giấc ngủ, tập tính"),
        },
    ),
    (
        "H",
        {
            "en": ("Health, immunity and disease", "Immunity, infection, cancer, medicines, vaccines, epidemics"),
            "vi": ("Sức khỏe, miễn dịch và bệnh", "Miễn dịch, nhiễm trùng, ung thư, thuốc, vaccine, dịch bệnh"),
        },
    ),
    (
        "E",
        {
            "en": ("Evolution and the history of life", "Selection, phylogeny, fossils, new species, human origins"),
            "vi": ("Tiến hóa và lịch sử sự sống", "Chọn lọc, phát sinh chủng loại, hóa thạch, loài mới, loài người"),
        },
    ),
    (
        "L",
        {
            "en": ("Ecology and the living Earth", "Populations, communities, oceans, soils, conservation"),
            "vi": ("Sinh thái học và sự sống trên Trái Đất", "Quần thể, quần xã, đại dương, đất, bảo tồn"),
        },
    ),
    (
        "T",
        {
            "en": ("Systems and synthetic biology", "Networks, gene circuits, noise, synthetic genomes, tissues"),
            "vi": ("Sinh học hệ thống và sinh học tổng hợp", "Mạng lưới, mạch gene, nhiễu, hệ gene tổng hợp, mô"),
        },
    ),
    (
        "X",
        {
            "en": ("Frontiers", "Life elsewhere, the virtual cell, biosecurity, open problems"),
            "vi": ("Biên giới nghiên cứu", "Sự sống ngoài Trái Đất, tế bào ảo, an ninh sinh học, bài toán mở"),
        },
    ),
]

# The number of volumes planned for each level and shelf, from the catalogue
# of the roadmap (docs/plan/roadmap/tools/catalogue.txt of biology-handbook, 260 volumes).
COUNTS = {
    "elementary": {"S": 8},
    "middle": {"S": 7},
    "high": {"S": 12},
    "undergraduate": {
        "F": 12, "M": 3, "C": 2, "G": 5, "D": 1, "B": 4, "P": 4, "A": 6, "N": 3, "H": 5, "E": 5, "L": 5, "T": 2,
    },
    "graduate": {
        "F": 5, "M": 6, "C": 4, "G": 6, "D": 4, "B": 5, "P": 3, "A": 5, "N": 6, "H": 7, "E": 4, "L": 6, "T": 3,
    },
    "research": {
        "F": 3, "M": 7, "C": 7, "G": 10, "D": 6, "B": 7, "P": 7, "A": 7, "N": 11, "H": 10, "E": 12, "L": 9, "T": 5,
        "X": 11,
    },
}

TABLE_TEXT = {
    "en": {
        "caption": "Volumes planned on each shelf at each level: {total} in all.",
        "shelf": "Shelf",
        "volumes": "Volumes",
        "all": "All shelves",
    },
    "vi": {
        "caption": "Số tập theo kế hoạch trên mỗi kệ ở mỗi bậc: tổng cộng {total} tập.",
        "shelf": "Kệ sách",
        "volumes": "Số tập",
        "all": "Tất cả các kệ",
    },
}


def bucket(n: int) -> int:
    """The class d1 to d5 of the size of the disc in a cell of Table 1, from the number of its volumes."""
    for i, top in enumerate((2, 4, 6, 9), start=1):
        if n <= top:
            return i
    return 5


def shelf_map_table(lang: str = "en") -> str:
    t = TABLE_TEXT[lang]
    total = sum(sum(v.values()) for v in COUNTS.values())
    out = [
        '<table class="shelf-map">',
        f'<caption><span class="fig-n">{"Table" if lang == "en" else "Bảng"} 1.</span> '
        f'{t["caption"].format(total=total)}</caption>',
        "<thead><tr>",
        f'<th scope="col" class="corner">{t["shelf"]}</th>',
    ]
    for name in LEVEL_NAMES[lang]:
        out.append(f'<th scope="col" class="lv"><span>{name}</span></th>')
    out.append(f'<th scope="col" class="tot"><span>{t["volumes"]}</span></th>')
    out.append("</tr></thead>")
    out.append("<tbody>")
    for code, names in SHELVES:
        name, subject = names[lang]
        row = sum(COUNTS[lv].get(code, 0) for lv in LEVELS)
        out.append(
            f'<tr><th scope="row"><span class="code">{code}</span> '
            f'<span class="name">{name}</span><span class="subj">{subject}</span></th>'
        )
        for lv in LEVELS:
            n = COUNTS[lv].get(code, 0)
            if n:
                out.append(f'<td><span class="dot d{bucket(n)} shelf-{code}">{n}</span></td>')
            else:
                out.append('<td class="nil"><span class="vh">0</span></td>')
        out.append(f'<td class="tot">{row}</td></tr>')
    out.append("</tbody>")
    out.append(f'<tfoot><tr><th scope="row">{t["all"]}</th>')
    for lv in LEVELS:
        out.append(f"<td>{sum(COUNTS[lv].values())}</td>")
    out.append(f'<td class="tot">{total}</td></tr></tfoot>')
    out.append("</table>")
    return "\n".join(out)


# ---------------------------------------------------------------- the home page

# The picture of the home page: a seed head as in Figure 1, with one seed for each volume planned. The shelves follow
# each other from the centre to the edge, in the order of SHELVES, so each shelf is a ring in its own colour.
HEAD_TEXT = {
    "en": {
        "title": "A head of {n} seeds, one for each volume planned",
        "desc": "The seeds lie as in a sunflower. They have the colours of the {k} shelves, in rings: school biology "
                "is in the centre and the frontiers are at the edge.",
    },
    "vi": {
        "title": "Một đĩa hoa có {n} hạt, mỗi hạt là một tập theo kế hoạch",
        "desc": "Các hạt xếp như trên hoa hướng dương. Chúng mang màu của {k} kệ sách, theo từng vòng: sinh học phổ "
                "thông ở giữa và biên giới nghiên cứu ở ngoài cùng.",
    },
}
SHELF_TEXT = {
    "en": {"count": "{n} volumes planned"},
    "vi": {"count": "{n} tập theo kế hoạch"},
}


def shelf_total(code: str) -> int:
    return sum(COUNTS[lv].get(code, 0) for lv in LEVELS)


def volume_head_svg(lang: str = "en") -> str:
    t = HEAD_TEXT[lang]
    fid = "head" if lang == "en" else "headvi"
    total = sum(shelf_total(code) for code, _ in SHELVES)
    out = [
        f'<svg class="fig-svg fig-head" viewBox="0 0 {SW} {SW}" role="img" aria-labelledby="{fid}-title {fid}-desc">',
        f'<title id="{fid}-title">{t["title"].format(n=total)}</title>',
        f'<desc id="{fid}-desc">{t["desc"].format(k=len(SHELVES))}</desc>',
    ]
    i = 0
    for code, _ in SHELVES:
        out.append(f'<g class="shelf-{code}">')
        for _ in range(shelf_total(code)):
            i += 1
            x, y = seed(i)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.2 + 2.6 * i / total:.1f}"/>')
        out.append("</g>")
    return "\n".join([*out, "</svg>"])


def shelves_list(lang: str = "en") -> str:
    """The shelves on the home page: the picture of the first cover of each shelf with its letter and its name."""
    t = SHELF_TEXT[lang]
    out = ['<ul class="books shelf-cards">']
    for code, names in SHELVES:
        name, subject = names[lang]
        out.append(
            f'<li class="book"><span class="book-cover"><span class="cover shelf-{code}" aria-hidden="true">'
            f'<img src="/img/shelf-{code}.svg" alt="" width="700" height="1000" loading="lazy" decoding="async">'
            f'<span class="cover-code">{code}</span><span class="cover-title">{name}</span></span></span>'
            f'<div class="book-text"><h3 class="book-title">{name}</h3>'
            f'<p class="book-status">{subject}</p>'
            f'<p class="book-code">{t["count"].format(n=shelf_total(code))}</p></div></li>'
        )
    return "\n".join([*out, "</ul>"])


def shelf_files() -> dict[Path, str]:
    """The files of the shelves in shell/: the picture of each shelf and the style sheet with the colours."""
    cover = covers()
    css = cover.shelf_css().replace("bhb site pages writes it", "bhb site gen writes it")
    out = {SHELL / "css" / "shelves.css": css}
    for code, names in SHELVES:
        out[SHELL / "img" / f"shelf-{code}.svg"] = cover.art_svg(f"{code}1", f"on the shelf {names['en'][0]}")
    return out


# ---------------------------------------------------------------- write


def replace(text: str, name: str, body: str) -> tuple[str, bool]:
    pat = re.compile(rf"(<!-- gen:{name} -->)(.*?)(<!-- /gen:{name} -->)", re.S)
    if not pat.search(text):
        return text, False
    return pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text), True


def pages() -> list[Path]:
    """The pages of the shell, without the templates of the builder."""
    return sorted(p for p in SHELL.rglob("*.html") if "layout" not in p.relative_to(SHELL).parts)


def parts() -> dict[str, str]:
    out = {}
    for lang in LANGS:
        sfx = "" if lang == "en" else "-vi"
        out[f"volume-head{sfx}"] = volume_head_svg(lang)
        out[f"shelves{sfx}"] = shelves_list(lang)
        out[f"seedhead{sfx}"] = seedhead_svg(lang)
        out[f"growth{sfx}"] = growth_svg(lang)
        out[f"growth-numbers{sfx}"] = growth_numbers(lang)
        out[f"shelf-map{sfx}"] = shelf_map_table(lang)
    return out


def main() -> int:
    found: set[str] = set()
    stale: list[Path] = []
    all_parts = parts()
    for page in pages():
        text = page.read_text()
        new = text
        for name, body in all_parts.items():
            new, hit = replace(new, name, body)
            if hit:
                found.add(name)
        if new != text:
            stale.append(page)
            if "--check" not in sys.argv:
                page.write_text(new)
                print(f"wrote {page.relative_to(ROOT)}")
    for path, body in shelf_files().items():
        if not path.exists() or path.read_text() != body:
            stale.append(path)
            if "--check" not in sys.argv:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body)
                print(f"wrote {path.relative_to(ROOT)}")
    lost = [n for n in all_parts if n not in found]
    if lost:
        print(f"no page of {SHELL} has the marker gen:{', gen:'.join(lost)}")
        return 1
    if "--check" in sys.argv:
        if stale:
            print(f"{', '.join(str(p.relative_to(ROOT)) for p in stale)} not current: run bhb site gen")
            return 1
        print("the computed parts of shell/ are current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
