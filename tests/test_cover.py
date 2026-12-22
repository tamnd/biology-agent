"""Tests of the covers: the picture of each shelf, the colours, the type on the web and the catalogue of the plan."""

from __future__ import annotations

import math

import pytest

from bhb import catalogue
from bhb import cover as covers

# the shelves in the order of the plan, and the volumes of each in the catalogue
VOLUMES = {"S": 27, "F": 20, "M": 16, "C": 13, "G": 21, "D": 11, "B": 16, "P": 14, "A": 18, "N": 20, "H": 22, "E": 21,
           "L": 20, "T": 10, "X": 11}


@pytest.mark.parametrize("shelf", list(covers.CLOTH))
def test_each_shelf_has_a_picture(shelf):
    svg = covers.art_svg(shelf + "3", "A title", "volumes/x/volume.yaml")
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    assert f'fill="#{covers.cloth(shelf + "3")}"' in svg
    assert "<circle" in svg or "<path" in svg or "<line" in svg or "<polyline" in svg or "<polygon" in svg


def test_the_picture_is_the_same_each_time():
    assert covers.art_svg("C1", "Cell Biology") == covers.art_svg("C1", "Cell Biology")
    assert covers.art_svg("C1", "Cell Biology") != covers.art_svg("C2", "Cell Biology")


@pytest.mark.parametrize("shelf", list(covers.CLOTH))
def test_the_type_is_easy_to_read_on_each_cloth(shelf):
    for n in range(1, 60):
        pal = covers.palette(f"{shelf}{n}")
        assert covers.contrast(pal["ink"], pal["bg"]) >= 4.5
        assert covers.contrast(pal["gold"], pal["bg"]) >= 3


def test_each_volume_of_a_shelf_has_its_own_tint():
    tints = {covers.cloth(f"S{n}") for n in range(1, 28)}
    assert len(tints) == 27


def _lab(cloth: str) -> tuple[float, float, float]:
    """A colour in CIE L*a*b*, in which the distance is near to the difference that the eye sees."""
    r, g, b = (((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
               for c in (int(cloth[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    xyz = ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b,
           (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    x, y, z = (t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in xyz)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def test_the_cloths_are_easy_to_tell_apart():
    """Also after each volume makes its cloth darker: no two covers of different shelves have near the same colour."""
    tints = {shelf: [_lab(covers.cloth(f"{shelf}{n}")) for n in range(1, last + 1)] for shelf, last in VOLUMES.items()}
    for a in VOLUMES:
        for b in VOLUMES:
            if a != b:
                assert math.dist(_lab(covers.CLOTH[a]), _lab(covers.CLOTH[b])) > 15, (a, b)
                assert min(math.dist(p, q) for p in tints[a] for q in tints[b]) > 10, (a, b)


def test_each_school_volume_has_its_own_picture():
    codes = [f"S{n}" for n in range(1, 28)]
    assert set(covers.SCHOOL) == set(range(1, 28)) and len(set(covers.SCHOOL.values())) == 27
    assert len({str(covers.motif(code)) for code in codes}) == len(codes)
    # a volume with no picture of its own has the leaf
    assert covers.motif("S28") == covers.school_leaf(28) and covers.motif("S40") == covers.school_leaf(40)


@pytest.mark.parametrize("shelf", list(covers.CLOTH))
def test_each_volume_of_a_shelf_has_its_own_picture(shelf):
    pictures = {str(covers.motif(f"{shelf}{n}")) for n in range(1, VOLUMES[shelf] + 1)}
    assert len(pictures) == VOLUMES[shelf]


def test_the_shelves_are_those_of_biology():
    assert list(covers.CLOTH) == ["S", "F", "M", "C", "G", "D", "B", "P", "A", "N", "H", "E", "L", "T", "X"]
    assert list(covers.CLOTH) == list(VOLUMES) and sum(VOLUMES.values()) == 260
    assert list(covers.SHELF_NAMES) == list(covers.CLOTH)
    assert covers.SHELF_NAMES["H"] == "Health, immunity and disease"
    assert len(set(covers.CLOTH.values())) == len(covers.CLOTH)
    assert set(covers.MOTIFS) == set(covers.CLOTH)
    assert len({covers.MOTIFS[k] for k in covers.MOTIFS}) == len(covers.MOTIFS)


@pytest.mark.parametrize("shelf", list(covers.CLOTH))
def test_each_picture_stays_on_the_cover(shelf):
    """The shapes of each motif stay near the box of the motif, above the type of the cover."""
    for n in range(1, 30):
        for s in covers.motif(f"{shelf}{n}"):
            pts = [(s[1], s[2])] if s[0] == "circle" else s[1]
            for x, y in pts:
                assert -1 <= x <= covers.W + 1 and covers.BOX[1] - 130 <= y <= covers.BOX[3] + 80, (shelf, n, s[0])


def test_each_shelf_has_a_gold_mark():
    for shelf in covers.CLOTH:
        shapes = covers.motif(f"{shelf}1")
        assert any("gold" in s for s in shapes), shelf


def _cross(a, b) -> float:
    return a[0] * b[1] - a[1] * b[0]


def _way(p, q) -> tuple[float, float]:
    return q[0] - p[0], q[1] - p[1]


def test_the_double_helix_of_g_is_right_handed():
    """In a right-handed helix the strands in front lean to the right of the axis, and those at the back to the left."""
    for n in (1, 3, 5, 7, 9, 11):
        lines = [s for s in covers.motif(f"G{n}") if s[0] == "line"]
        pairs = [s for s in lines if len(s[1]) == 2 and s[2] == "line"]
        axis = _way(pairs[0][1][1], pairs[-1][1][1])
        front = [s[1] for s in lines if len(s[1]) > 40 and s[2] == "ink"]
        back = [s[1] for s in lines if len(s[1]) > 40 and s[2] == "line"]
        assert len(front) >= 3 and len(back) >= 3
        assert all(_cross(axis, _way(p[0], p[-1])) > 0 for p in front), n
        assert all(_cross(axis, _way(p[0], p[-1])) < 0 for p in back), n
        assert sum(s[2] == "gold" for s in lines) == 1                       # one base pair


def test_the_karyotype_of_g_has_23_pairs():
    for n in (2, 4, 6, 20):
        arms = [s for s in covers.motif(f"G{n}") if s[0] == "poly"]
        assert len(arms) == 2 * 46                                           # two arms to each chromosome
        assert sum(s[3] == "gold" for s in arms) == 2 * 2                    # one pair is gold
        size = [round(max(y for _, y in arms[i + 1][1]) - min(y for _, y in arms[i][1])) for i in range(0, 92, 2)]
        assert all(size[i] == size[i + 1] for i in range(0, 44, 2))
        assert (size[44] == size[45]) == (n % 4 == 0)                        # X and X, or X and Y


def test_the_seeds_of_p_are_at_the_golden_angle():
    assert math.degrees(covers.GOLDEN) == pytest.approx(137.508, abs=0.001)
    cx, cy = (covers.BOX[0] + covers.BOX[2]) / 2, (covers.BOX[1] + covers.BOX[3]) / 2
    for n in (1, 3, 5):
        seeds = [(s[1] - cx, s[2] - cy) for s in covers.motif(f"P{n}")]
        assert len(seeds) > 400
        for i in range(10, 400, 13):
            turn = math.degrees(math.atan2(*seeds[i + 1][::-1]) - math.atan2(*seeds[i][::-1])) % 360
            assert min(turn, 360 - turn) == pytest.approx(137.508, abs=0.01)
        assert math.hypot(*seeds[399]) == pytest.approx(2 * math.hypot(*seeds[99]))     # the radius is as the root of i


def test_an_antibody_of_h_has_its_chains():
    """IgG has two heavy chains of four domains and two light chains of two; the IgM of the picture has five units."""
    for n, units in ((1, 1), (3, 1), (2, 5), (4, 5)):
        ovals = [s for s in covers.motif(f"H{n}") if s[0] == "poly" and len(s[1]) > 12]
        heavy = [s for s in ovals if s[2] == "faint" and s[3] == "ink"]
        light = [s for s in ovals if s[2] == "fill" and s[3] == "line"]
        assert (len(heavy), len(light)) == (8 * units, 4 * units), n


def test_the_cycles_of_l_turn_against_the_clock():
    """Prey on the level axis and predators on the upright axis: first the prey grow, then the predators."""
    for n in (1, 3, 5, 7):
        loops = [s[1] for s in covers.motif(f"L{n}") if s[0] == "line" and len(s[1]) > 50]
        assert len(loops) == 5
        for p in loops:
            area = sum(_cross(a, b) for a, b in zip(p, [*p[1:], p[0]], strict=True)) / 2
            assert area < 0, n                                               # y goes down on the cover


def test_the_ring_of_t_has_an_odd_number_of_genes():
    """A ring of genes, each of which stops the next one, can keep time only with an odd number of genes."""
    for n, genes in ((1, 3), (3, 5), (5, 7), (7, 3), (9, 5)):
        assert sum(s[0] == "circle" and s[4] == "fill" for s in covers.motif(f"T{n}")) == genes


def test_the_shelf_css_has_each_shelf():
    css = covers.shelf_css()
    for shelf, cloth in covers.CLOTH.items():
        assert f".shelf-{shelf} {{ --cloth: #{cloth};" in css


def test_the_shelf_css_gives_each_volume_the_tint_of_its_cover():
    """The tint of a cover is a class of covers-<hash>.css, not a style attribute, which the check of the site
    refuses: v0.1.9 stopped in the check of the site on 132 of them."""
    css = covers.shelf_css(["S1", "N1", "S1", "bad code"])
    assert f".cloth-S1 {{ --cloth: #{covers.cloth('S1')}; }}" in css
    assert f".cloth-N1 {{ --cloth: #{covers.cloth('N1')}; }}" in css
    assert css.count(".cloth-S1 ") == 1 and "bad" not in css
    assert css.index(".shelf-S ") < css.index(".cloth-S1 ")    # the tint of the volume wins over the shelf


def test_the_cover_on_the_web_escapes_the_type():
    out = covers.cover_html("A1", "Wings & <feathers>", "Undergraduate", "/read/a1/cover.svg", author="A. Author")
    assert 'class="cover shelf-A cloth-A1" aria-hidden="true"' in out and "style=" not in out
    assert 'loading="lazy"' not in out                  # a cover shows at once, also at the end of a long shelf
    assert "Wings &amp; &lt;feathers&gt;" in out and 'alt=""' in out and "A. Author" in out


class _Vol:
    def __init__(self, level):
        self.level = level


@pytest.mark.parametrize("title, size, lines", [
    ("Quang hợp và hô hấp", 54, ["Quang hợp", "và hô hấp"]),        # not "Quang hợp và hô" and "hấp"
    ("Genetics and Genomes", 54, ["Genetics", "and Genomes"]),
    ("Enzymes and Metabolism", 54, ["Enzymes and", "Metabolism"]),
    ("Mathematical Methods for Biology I", 44, ["Mathematical Methods", "for Biology I"]),   # 3 lines touch the author
    ("Phương pháp toán cho sinh học I", 54, ["Phương pháp toán", "cho sinh học I"]),
    ("Heat and the Body", 54, ["Heat and the Body"]),
    ("Cell Biology", 54, ["Cell Biology"]),
])
def test_the_title_on_the_cover_has_balanced_lines(title, size, lines):
    assert covers.title_lines(title) == (size, lines)


def test_no_line_of_a_title_is_one_short_word_alone():
    for title in ("Quang hợp và hô hấp", "Genetics and Genomes", "Giải phẫu và sinh lí", "Seeds and the Life of Plants",
                  "Sinh học tế bào và ứng dụng", "Tế bào học"):
        size, lines = covers.title_lines(title)
        width = {s: w for s, w, _ in covers.TITLE_SIZES}[size]
        assert all(len(x) <= width for x in lines), lines
        assert len(lines) == 1 or len(lines[-1].split()) > 1, lines


def test_a_long_title_gets_smaller_type_and_stays_above_the_author():
    size, lines = covers.title_lines("Reproducibility and Causal Inference in the Life Sciences")
    assert size < 54 and 780 + (len(lines) - 1) * size * 1.12 <= 880
    assert " ".join(lines) == "Reproducibility and Causal Inference in the Life Sciences"
    size, lines = covers.title_lines("Psychoneuroimmunoendocrinology")     # a word is never cut
    assert lines == ["Psychoneuroimmunoendocrinology"] and size == 36
    assert covers.title_lines("") == (54, [""])


def test_a_no_break_space_keeps_two_words_on_one_line():
    assert covers.title_lines("Sinh học tế bào và ứng dụng")[1] == ["Sinh học tế", "bào và ứng dụng"]
    assert covers.title_lines("Sinh học tế\u00a0bào và ứng dụng")[1] == ["Sinh học tế\u00a0bào", "và ứng dụng"]


def test_the_name_of_a_level():
    def s(key):
        if key == "level.undergraduate":
            return "Đại học"
        raise KeyError(key)
    assert covers.level_name(s, _Vol("undergraduate")) == "Đại học"
    assert covers.level_name(s, _Vol("unknown")) == "unknown"
    assert covers.level_name(s, _Vol("")) == ""


def test_the_catalogue_of_the_plan(tmp_path):
    (tmp_path / "roadmap.yaml").write_text(
        "shelves:\n  A: Algebra\nvolumes:\n  - code: A1\n    title: Linear Algebra\n    level: undergraduate\n",
        encoding="utf-8")
    plan = tmp_path / "docs" / "plan" / "roadmap"
    plan.mkdir(parents=True)
    (plan / "A-algebra.md").write_text(
        "# Algebra\n\n### A1 Linear Algebra\n\n**Why read it.** It is the base of the rest. You compute with it.\n\n"
        "### A2 Advanced Linear Algebra\n\nNo text here.\n", encoding="utf-8")
    assert catalogue.roadmap(str(tmp_path))["A1"]["title"] == "Linear Algebra"
    assert catalogue.shelves(str(tmp_path)) == {"A": "Algebra"}
    assert catalogue.blurbs(str(tmp_path)) == {"A1": "It is the base of the rest. You compute with it."}
    assert catalogue.first_sentence("It is the base of the rest. You compute with it.") == "It is the base of the rest."


def test_an_empty_catalogue(tmp_path):
    assert catalogue.roadmap(str(tmp_path)) == {} and catalogue.shelves(str(tmp_path)) == {}
    assert catalogue.blurbs(str(tmp_path)) == {}


PHASES = """# Phases

## The phases

| Phase | Releases | Volumes | Count | Pages |
| --- | --- | --- | --- | --- |
| 1. Pilot | v0.4.0 | A1, A2 | 2 | 950 |
| 2. First year | v0.6.0 | F1, N1 | 2 | 900 |
| 4. Year two | v1.x | the 3 year 2 volumes | 3 | 700 |

With the D14 check a volume can pass its budget.

## Phase 4: year two

| Order | Volume | Track | Dependents | Why first |
| --- | --- | --- | --- | --- |
| 1 | A3 Groups | 1 | 135 | Needs A2 |
| 2 | N3 Real Analysis | 2 | 238 | Needed by N6 |

## Phase 5: year three

1. **Wave 1 (2 volumes):** N6 Measure, A4 Rings. N6 by itself is needed by most.
2. **Wave 2:** the others. By shelf: D1 to D3 (3).

## The school track

| Order | Volumes | Count | Pages | Why |
| --- | --- | --- | --- | --- |
| 1 | High school: S3 to S4 | 2 | 300 | First |
| 2 | Elementary: S1 to S2 | 2 | 200 | Last |
"""


def test_the_order_of_writing(tmp_path):
    codes = ["A1", "A2", "A3", "A4", "F1", "N1", "N3", "N6", "D1", "D2", "D3", "D14", "S1", "S2", "S3", "S4", "S5"]
    (tmp_path / "roadmap.yaml").write_text(
        "volumes:\n" + "".join(f"  - code: {c}\n    title: T{c}\n" for c in codes), encoding="utf-8")
    plan = tmp_path / "docs" / "plan" / "roadmap"
    plan.mkdir(parents=True)
    (plan / "phases.md").write_text(PHASES, encoding="utf-8")
    uni, school = catalogue.writing_order(str(tmp_path))
    assert uni == ["A1", "A2", "F1", "N1", "A3", "N3", "N6", "A4", "D1", "D2", "D3"]
    assert school == ["S3", "S4", "S1", "S2"]
    started = {"A1", "F1", "S1"}
    assert catalogue.next_volumes(str(tmp_path), ["S1", "S5", "A1", "A2"], started, 6) == \
        ["S5", "A2", "S3", "N1", "S4", "A3"]
    # with no order of writing, the roadmap in shelf order
    (plan / "phases.md").unlink()
    assert catalogue.writing_order(str(tmp_path)) == ([], [])
    assert catalogue.next_volumes(str(tmp_path), ["A2"], started, 3) == ["A2", "A3", "A4"]
