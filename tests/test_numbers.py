"""Tests of numbers.yaml, the measured numbers with their record, and of \\num in the text (numbers.py).

    uv run pytest tests/test_numbers.py
"""

from __future__ import annotations

import re

import pytest
from conftest import make
from test_organisms import SETS, found, printed, text

from bhb import numbers
from bhb.book import Book
from bhb.check import check

ORGANISMS = "- {id: escherichia-coli, name: Escherichia coli, taxid: 562}\n"
MILO = "key: milo2015\ntype: article\nauthors: [Ron Milo]\ntitle: Cells\njournal: J\nyear: 2015\n"
NUMBERS = """
- id: ecoli-length
  value: 2.5
  low: 1
  high: 4.0
  unit: µm
  organism: escherichia-coli
  condition: {en: growing cells, vi: tế bào đang lớn}
  method: light microscopy
  year: 2014
  source: milo2015
  grade: rule of thumb
- id: turnover
  value: 80
  low: 20
  high: 200
  unit: g/day
  condition: cells of many animals
  method: "a \\"count\\" of cells"
  year: 2015
  source: [milo2015, euclid300]
  grade: estimated
- id: errors
  value: 2e-8
  low: 1e-9
  high: 1e-7
  unit: 1/(nucleotide generation)
  organism: escherichia-coli
  condition: rich medium
  method: sequencing
  year: 2015
  source: milo2015
  grade: measured
- id: life
  low: 1
  high: 7
  unit: day
  organism: escherichia-coli
  condition: starved cells
  method: a count of colonies
  year: 2015
  source: milo2015
  grade: measured
- id: division
  value: 1
  low: 1
  high: 2
  unit: day
  organism: escherichia-coli
  condition: poor medium
  method: a count of colonies
  year: 2015
  source: milo2015
  grade: measured
"""
LANGS = {"i18n/languages.yaml": "- {tag: en, name: English, state: source}\n"
         "- {tag: vi, name: Tiếng Việt, state: active, folder: vi}\n"}


def book(tmp_path, body: str = "", registry: str = NUMBERS, extra: dict | None = None, **kw) -> Book:
    files = {"organisms.yaml": ORGANISMS, "refs/milo2015.yaml": MILO, "numbers.yaml": registry, **(extra or {})}
    if body:
        files[SETS] = text(body)
    return Book(make(tmp_path, files), **kw)


def shown(b: Book, body: str, lang: str = "en") -> str:
    """The text of `body` with only its numbers written, and with the spans of the records taken away."""
    md = numbers.expand(body, numbers.load(b.root), b, lang)
    return re.sub(r"\[([^\[\]]*)\]\{\.measure [^}]*\}", r"\1", md)


@pytest.mark.parametrize("macro, tex", [
    ("\\num{ecoli-length}", "\\qty{2.5}{µm}"),
    ("\\num[range]{ecoli-length}", "\\qty{1}{} to \\qty{4.0}{µm}"),
    ("\\num[full]{ecoli-length}", "\\qty{2.5}{µm} (\\qty{1}{} to \\qty{4.0}{µm})"),
    ("\\num{turnover}", "\\qty{80}{g} per day"),
    ("\\num{errors}", "\\qty{2e-8}{} per nucleotide per generation"),
    ("\\num{life}", "\\qty{1}{} to \\qty{7}{} days"),
    ("\\num{division}", "\\qty{1}{} day"),
    ("$x = \\num{ecoli-length}$", "$x = \\qty{2.5}{µm}$"),
    ("$x = \\num{turnover}$", "$x = \\qty{80}{g/d}$"),
    ("$x = \\num{errors}$", "$x = \\qty{2e-8}{}$"),
    ("`\\num{ecoli-length}`", "`\\num{ecoli-length}`"),
])
def test_num_is_a_quantity(tmp_path, macro, tex):
    assert shown(book(tmp_path), macro) == tex


@pytest.mark.parametrize("macro, tex", [
    ("\\num[range]{ecoli-length}", "\\qty{1}{} đến \\qty{4.0}{µm}"),
    ("\\num{life}", "\\qty{1}{} đến \\qty{7}{} ngày"),
    ("\\num{errors}", "\\qty{2e-8}{} mỗi nucleotide mỗi thế hệ"),
])
def test_the_words_of_the_language(tmp_path, macro, tex):
    assert shown(book(tmp_path, extra=LANGS, lang="vi"), macro, "vi") == tex


def test_the_page_has_the_record(tmp_path):
    md = printed(book(tmp_path, "A cell is \\num{ecoli-length} long, and it loses \\num{turnover}."))
    assert ('A cell is [$2.5\\ \\mu\\mathrm{m}$]{.measure tabindex="0" title="Escherichia coli; growing cells; 1 to '
            '4.0 µm; light microscopy, 2014; Milo 2015; rule of thumb"} long') in md
    assert "a 'count' of cells, 2015; Milo 2015; Euclid -300; estimated" in md
    assert "\\num" not in md


def test_the_decimal_mark_of_vietnamese(tmp_path):
    vi = {**LANGS, "i18n/vi/Y1-counting/01-small-numbers/01-sets.md":
          "---\ntitle: Tập hợp\nsource: x\nsource_hash: 00000000\n---\n\nTế bào dài \\num{ecoli-length}.\n"}
    md = printed(book(tmp_path, extra=vi, lang="vi"))
    assert "$2{,}5\\ \\mu\\mathrm{m}$" in md
    assert "tế bào đang lớn; 1 đến 4,0 µm; light microscopy, 2014; Milo 2015; quy tắc nhớ nhanh" in md


def test_no_span_where_it_would_break_the_block(tmp_path):
    b = book(tmp_path)
    for head in ("## The \\num{ecoli-length} cell", "| \\num{ecoli-length} |",
                 "::: problem {title=\"\\num{ecoli-length}"):
        assert ".measure" not in numbers.expand(head, numbers.load(b.root), b, "en")


def test_the_source_of_a_number_is_a_work_of_the_chapter(tmp_path):
    b = book(tmp_path, "A cell is \\num{ecoli-length} long.")
    assert "Milo" in printed(b).split("## Works cited")[1]


@pytest.mark.parametrize("body, msg", [
    ("It is \\num{ecoli-lenght}.", "\\num{ecoli-lenght} names no number of numbers.yaml"),
    ("It is \\num{2.5}.", "\\num{2.5} names no number of numbers.yaml"),
    ("It is \\num ecoli.", "\\num needs the id of a number in braces"),
    ("It is \\num[long]{ecoli-length}.", "\\num[long]{ecoli-length}: the option is range or full"),
    ("It is $\\num[range]{ecoli-length}$.", "\\num{ecoli-length} is a range, and it stands in mathematics"),
    ("It is $\\num{life}$.", "\\num{life} is a range, and it stands in mathematics"),
])
def test_a_num_that_is_not_right(tmp_path, body, msg):
    b = book(tmp_path, body)
    assert found(b, "Q003") == [(SETS, 7, "Q003", msg)]
    assert all(d.hint for d in check(b, web_pages=False) if d.code == "Q003")


def test_right_nums(tmp_path):
    body = "\\num{ecoli-length}, \\num[full]{errors}, \\num{life}, $\\num{turnover}$ and `\\num{x}` and $\\numfoo$."
    assert found(book(tmp_path, body), "Q001", "Q002", "Q003") == []


BASE = {"id": "a", "value": "2", "low": "1", "high": "3", "unit": "µm", "organism": "escherichia-coli",
        "condition": "c", "method": "m", "year": "2015", "source": "milo2015", "grade": "measured"}


def entry(**fields) -> str:
    return "- " + "\n  ".join(f"{k}: {v}" for k, v in {**BASE, **fields}.items() if v) + "\n"


@pytest.mark.parametrize("fields, code, msg, line", [
    ({"source": ""}, "Q002", "the number a has no source", 1),
    ({"source": "nobody"}, "Q002", "the source nobody of a is not in refs/", 10),
    ({"organism": "", "condition": ""}, "Q002", "the number a has no organism", 1),
    ({"organism": "e-coli"}, "Q002", "the organism e-coli of a is not in organisms.yaml", 6),
    ({"condition": ""}, "Q001", "the number a has no condition", 1),
    ({"method": ""}, "Q001", "the number a has no method", 1),
    ({"year": ""}, "Q001", "the number a has no year", 1),
    ({"unit": ""}, "Q001", "the number a has no unit", 1),
    ({"grade": ""}, "Q001", "the number a has no grade", 1),
    ({"grade": "good"}, "Q001", "the number a has the unknown grade good", 11),
    ({"year": "'15'"}, "Q001", "the year of a is `15`", 9),
    ({"value": "5"}, "Q001", "the value of a is not between its low and its high", 2),
    ({"high": ""}, "Q001", "the number a has no high", 3),
    ({"value": "", "low": "", "high": ""}, "Q001", "the number a has no value and no range", 1),
    ({"low": "", "high": ""}, "Q001", "the number a has a value and no range", 2),
    ({"colour": "red"}, "Q001", "the number a has the unknown field colour", 12),
])
def test_the_faults_of_an_entry(tmp_path, fields, code, msg, line):
    got = [d for d in check(book(tmp_path, registry=entry(**fields)), web_pages=False) if d.path == "numbers.yaml"]
    assert [(d.code, d.msg, d.line) for d in got] == [(code, msg, line)]
    assert got[0].hint


@pytest.mark.parametrize("fields, msg", [
    ({"value": "about 2"}, "the value of a: "), ({"value": "2 µm"}, "the value of a: "),
    ({"unit": "furlong"}, "the unit of a: "), ({"unit": "µm/week"}, "the unit of a: "),
])
def test_a_value_or_a_unit_that_does_not_parse(tmp_path, fields, msg):
    b = book(tmp_path, "It is \\num{a}.", registry=entry(**fields))
    assert [m[:len(msg)] for *_, m in found(b, "Q001")] == [msg]


def test_a_number_of_no_species(tmp_path):
    reg = entry(organism="", condition="lysozyme in water") + entry(id="b", low="", high="", note="no range is given")
    assert found(book(tmp_path, registry=reg), "Q001", "Q002") == []


def test_two_numbers_with_one_id(tmp_path):
    assert any("a" in m for *_, m in found(book(tmp_path, registry=entry() + entry()), "Q001"))


@pytest.mark.parametrize("unit, parts", [
    ("µm", ("µm", "", [])), ("1", ("", "", [])), ("g/day", ("g", "", ["day"])), ("cell", ("", "cell", [])),
    ("1/(nucleotide generation)", ("", "", ["nucleotide", "generation"])), ("day", ("", "day", [])),
    ("g/(L day)", ("g/(L)", "", ["day"])), ("cell/mL", ("1/(mL)", "cell", [])), ("km/h", ("km/h", "", [])),
])
def test_the_words_of_a_unit(unit, parts):
    assert numbers.split_unit(unit) == parts


def test_the_units_check_reads_num(tmp_path):
    reg = numbers.load(book(tmp_path).root)
    assert numbers.as_qty("x = \\num{ecoli-length} + \\num{nobody}", reg) == "x = \\qty{2.5}{µm} + \\num{nobody}"
