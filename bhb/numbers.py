"""The measured numbers of living things of numbers.yaml, and `\\num{id}` in the text (docs/content-format.md of the
handbook, section 6, and docs/plan/44-numbers-and-data.md).

    - id: ecoli-length
      value: 2                    # the typical value, or low and high, or all three
      low: 1
      high: 4
      unit: µm                    # a unit of \\qty, or cell, gene, nucleotide, generation, day; 1 for a count
      organism: escherichia-coli  # an id of organisms.yaml; a number with none says in condition: what it is about
      tissue: ...                 # optional: the kind of cell or tissue
      condition: growing cells; the length depends on the food
      method: light microscopy
      year: 2015
      source: milo2015            # a key of refs/, or a list of keys
      grade: rule of thumb        # measured, estimated or rule of thumb
      bnid: 100001                # optional: the number of the entry in BioNumbers
      note: ...                   # optional: a fact for the writer

`tissue`, `condition` and `method` can have a text for each language, as {en: growing cells, vi: ...}. The field `use`
(the volumes that use the number) is for a tool, and a check does not read it.

`\\num{id}` prints the value with its unit, or the range when the entry has no value: 2 µm. `\\num[range]{id}` prints
the range, 1 to 4 µm, and `\\num[full]{id}` prints both, 2 µm (1 to 4 µm). The digits are those of the file, with the
decimal mark of the language, and a unit that is a word prints as a word: 7.2 days, 1.2 × 10^-8 per nucleotide per
generation. In prose the number is a span with the class `measure`, and its title is the record: the
organism, the condition, the range, the method, the source and the grade. In mathematics `\\num{id}` is the \\qty of the
value.

- Q001: an entry of numbers.yaml is not right.
- Q002: an entry has no source, or nothing that says whose number it is, or names a species or a source that does not
  exist.
- Q003: a `\\num` names no entry, or asks for something that the entry does not have.
"""

from __future__ import annotations

import functools
import os
import re
from dataclasses import dataclass, field

from . import constants, dims, organisms, registry
from .registry import Problem, Row

FILE = "numbers.yaml"
NEEDED = ("id", "unit", "method", "year", "source", "grade")
OPTIONAL = ("organism", "value", "low", "high", "tissue", "condition", "bnid", "note", "use")
GRADES = ("measured", "estimated", "rule of thumb")
HINTS = {
    "unit": "write the unit of the number as in \\qty, as unit: µm; words are cell, gene, nucleotide, generation and "
            "day, and a count of other things has unit: 1",
    "method": "say how the number was measured, as method: light microscopy",
    "year": "write the year of the measurement or of the source, as year: 2015",
    "grade": f"write one of {', '.join(GRADES)}",
    "organism": "write the id of the species in organisms.yaml, as organism: escherichia-coli; for a number of many "
                "species, or of a protein in a dish, say in condition: what was measured",
    "source": "open the paper, add it to refs/ and write its key, as source: milo2015; a number with no source does "
              "not go into the text",
}
WORDS = ("cell", "gene", "nucleotide", "generation", "day")      # the units that print as words
SHOWN = ("", "range", "full")       # the options of \num
NUM = re.compile(r"\\num(?:\[([^\]\n]*)\])?\{([^{}\n]*)\}")
_ANY = re.compile(r"\\num(?![A-Za-z])")
_HEAD = re.compile(r"\s*(?:#|:::|\||!\[)")        # a line of Markdown where a span with attributes can break the form


@dataclass
class Number:
    id: str
    row: Row
    value: str = ""
    low: str = ""
    high: str = ""
    unit: str = ""
    organism: str = ""
    tissue: dict[str, str] = field(default_factory=dict)
    condition: dict[str, str] = field(default_factory=dict)
    method: dict[str, str] = field(default_factory=dict)
    year: str = ""
    sources: list[str] = field(default_factory=list)
    grade: str = ""
    si: str = ""            # the part of the unit for \qty in the prose, as g of g/day
    count: str = ""         # the word over the line, as cell
    per: list[str] = field(default_factory=list)       # the words under the line, as nucleotide and generation
    bad: bool = False       # a value or the unit does not parse, so the number cannot be printed

    @property
    def ranged(self) -> bool:
        return bool(self.low and self.high)

    @property
    def qty(self) -> str:
        """The value as a \\qty, or the low end of the range when there is no value, for mathematics: a day is d, and
        the other words are pure numbers."""
        top, _, under = self.si.partition("/")
        under = " ".join(x for x in (under.strip("() "), "d" if "day" in self.per else "") if x)
        top = "d" if self.count == "day" else top
        unit = f"{top or 1}/({under})" if " " in under else f"{top or 1}/{under}" if under else top
        return f"\\qty{{{self.value or self.low}}}{{{unit}}}"


@dataclass
class Registry:
    entries: dict[str, Number] = field(default_factory=dict)
    problems: list[Problem] = field(default_factory=list)

    def get(self, key: str) -> Number | None:
        return self.entries.get(key)

    def __contains__(self, key: str) -> bool:
        return key in self.entries


def load(root: str) -> Registry:
    """The registry of the handbook at `root`; an empty one when there is no file."""
    key = tuple((f, os.stat(os.path.join(root, f)).st_mtime_ns) for f in registry.files(root, "numbers"))
    return _load(root, key)


@functools.lru_cache(maxsize=16)
def _load(root: str, _key: tuple) -> Registry:
    rows, problems = registry.read(root, "numbers", "Q001", order=False)
    reg = Registry(problems=problems)
    known = registry.tags(root)
    for row in rows:
        d, what = row.data, f"the number {row.id}"
        found = registry.fields(row, "Q001", NEEDED, OPTIONAL, HINTS, what)
        for p in found:
            if p.msg == f"{what} has no source":
                p.code = "Q002"
        problems += found
        for f in ("tissue", "condition", "method"):
            problems += registry.bad_languages(row, f, "Q001", what, known)
        n = Number(row.id, row, *(registry.text(d.get(f)) for f in ("value", "low", "high", "unit", "organism")),
                   *(registry.words(d.get(f)) for f in ("tissue", "condition", "method")), registry.text(d.get("year")),
                   registry.texts(d.get("source")), registry.text(d.get("grade")))
        reg.entries[n.id] = n

        def bad(f: str, msg: str, hint: str, warning: bool = False, row=row, problems=problems):
            problems.append(Problem(row.path, row.at(f), "Q001", msg, hint, warning))
        n.si, n.count, n.per = split_unit(n.unit)
        value: dict[str, float] = {}
        for f in ("value", "low", "high"):
            x = getattr(n, f)
            if x:
                try:
                    value[f] = dims.parse_number(x).value
                except ValueError as e:
                    n.bad = True
                    bad(f, f"the {f} of {n.id}: {e}", f"write only the number, as {f}: 2.5; the unit goes to unit:")
        try:
            dims.parse_unit(n.si)
        except (ValueError, ZeroDivisionError) as e:
            n.bad = True
            bad("unit", f"the unit of {n.id}: {e}", HINTS["unit"])
        if bool(n.low) != bool(n.high):
            f = "high" if n.low else "low"
            bad("low" if n.low else "high", f"{what} has no {f}", "a range has both ends, low and high")
        if not n.value and not n.ranged:
            n.bad = True
            bad("id", f"{what} has no value and no range", "write value: with the typical value, or low: and high:")
        elif not (n.low or n.high or "note" in d):
            bad("value", f"{what} has a value and no range", "add low: and high: from the source; when the source "
                "gives no range, say so in note:", True)
        ends = [value[f] for f in ("low", "value", "high") if f in value]
        if ends != sorted(ends):
            bad("value" if n.value else "low", f"the value of {n.id} is not between its low and its high",
                "write the lower end in low: and the higher end in high:")
        if not n.organism and not n.condition:
            problems.append(Problem(row.path, row.line, "Q002", f"{what} has no organism", HINTS["organism"]))
        elif not n.condition and not n.tissue:
            bad("id", f"{what} has no condition", "write the medium, the temperature, the age or the state of the "
                "cells in condition:, or condition: any when the number does not depend on it", True)
        if n.year and not re.fullmatch(r"\d{4}", n.year):
            bad("year", f"the year of {n.id} is `{n.year}`", "write a year with four digits")
        if n.grade and n.grade not in GRADES:
            bad("grade", f"{what} has the unknown grade {n.grade}", HINTS["grade"])
    return reg


def split_unit(unit: str) -> tuple[str, str, list[str]]:
    """The part of a unit that \\qty reads, the word over the line and the words under it: g/day is g, no word and
    [day]; 1/(nucleotide generation) is a pure number, no word and the two words."""
    top, _, under = unit.partition("/")
    under = under.strip()
    parts = (under[1:-1] if under.startswith("(") and under.endswith(")") else under).split()
    per = [x for x in parts if x in WORDS]
    rest = [x for x in parts if x not in WORDS]
    count = top.strip() if top.strip() in WORDS else ""
    if not per and not count:
        return ("" if unit == "1" else unit), "", []
    top = "" if count or top.strip() == "1" else top.strip()
    return (f"{top or 1}/({' '.join(rest)})" if rest else top), count, per


def check_file(book, diags) -> Registry:
    """Q001 and Q002 for numbers.yaml."""
    reg = load(book.root)
    registry.report(reg.problems, diags)
    species = organisms.load(book.root)
    for n in reg.entries.values():
        if n.organism and n.organism not in species:
            diags.fault(n.row.path, n.row.at("organism"), 1, "Q002", f"the organism {n.organism} of {n.id} is not in "
                        "organisms.yaml", "add the species to organisms.yaml, or correct the id")
        for k in n.sources:
            if k not in book.refs:
                diags.fault(n.row.path, n.row.at("source"), 1, "Q002", f"the source {k} of {n.id} is not in refs/",
                            "add the work to refs/ with its DOI, or correct the key")
    return reg


# ------------------------------------------------------------------ \num in the text
def expand(md: str, reg: Registry, book, lang: str) -> str:
    """Each `\\num{}` of the Markdown `md` as `\\qty{}{}`, which constants.expand writes as LaTeX. In prose the number
    is in a span with its record. A `\\num` that is not right stays as it is (the check gives its fault)."""
    if "\\num" not in md:
        return md

    def math(m: re.Match) -> str:
        n = reg.get(m[2].strip())
        return m[0] if n is None or n.bad or not n.value or m[1] else n.qty

    out = []
    for code, part in constants.segments(md):
        if code:
            out.append(part)
            continue
        pos = 0
        for m in constants._MATH.finditer(part):
            out += [_prose(part, pos, m.start(), reg, book, lang), NUM.sub(math, m[0])]
            pos = m.end()
        out.append(_prose(part, pos, len(part), reg, book, lang))
    return "".join(out)


def _prose(text: str, a: int, b: int, reg: Registry, book, lang: str) -> str:
    out, at = [], a
    for m in NUM.finditer(text, a, b):
        n = reg.get(m[2].strip())
        shown = written(n, m[1] or "", book) if n is not None else ""
        if not shown:
            continue
        ln = text[text.rfind("\n", 0, m.start()) + 1:m.start()]
        plain = _HEAD.match(ln) or ln.rfind("{") > ln.rfind("}")      # in the attributes of a block
        out += [text[at:m.start()], shown if plain else
                f'[{shown}]{{.measure tabindex="0" title="{registry.title(record(n, book, lang))}"}}']
        at = m.end()
    return "".join(out) + text[at:b]


def written(n: Number, option: str, book) -> str:
    """The number as `\\qty`, with the words of a range in the language of the book; "" when it cannot be printed."""
    if n.bad or option not in SHOWN or option and not n.ranged:
        return ""
    unit = dims.parse_unit(n.si)
    span = book.s("num.range", low=f"\\qty{{{n.low}}}{{{n.si if unit.angle else ''}}}",
                  high=f"\\qty{{{n.high}}}{{{n.si}}}") + in_words(n, n.high, book) if n.ranged else ""
    if option == "range" or not n.value:
        return span
    value = f"\\qty{{{n.value}}}{{{n.si}}}" + in_words(n, n.value, book)
    return book.s("num.full", value=value, range=span) if option == "full" else value


def in_words(n: Number, value: str, book) -> str:
    """The words of the unit after the value, with a space before them: ` cells`, ` per day`."""
    many = 1 if dims.parse_number(value).value == 1 else 2
    out = [book.s(f"num.unit.{n.count}", n=many)] if n.count else []
    out += [book.s("num.per", unit=book.s(f"num.unit.{x}", n=1)) for x in n.per]
    return "".join(f" {x}" for x in out)


def record(n: Number, book, lang: str) -> str:
    """The record of a number in one line, for the title of its span on a page."""
    def words(x: dict[str, str]) -> str:
        return x.get(lang) or x.get("en", "")

    def digits(x: str) -> str:
        return re.sub(r"[eE]([+-]?\d+)$", r" × 10^\1", x).replace(".", constants.decimal_of(lang))
    o = organisms.load(book.root).get(n.organism)
    unit = (f" {n.si}" if n.si else "") + (in_words(n, n.high, book) if n.ranged else "")
    refs = [book.refs.get(k) for k in n.sources]
    parts = [o.name if o else "", words(n.tissue), words(n.condition),
             book.s("num.range", low=digits(n.low), high=digits(n.high)) + unit if n.ranged and n.value else "",
             ", ".join(x for x in (words(n.method), n.year) if x), "; ".join(r.short_in(book.s) for r in refs if r),
             book.s("num.grade." + n.grade.replace(" ", "_")) if n.grade in GRADES else ""]
    return "; ".join(p for p in parts if p)


def as_qty(tex: str, reg: Registry) -> str:
    """A formula with each `\\num{id}` as the `\\qty` of its value, for the checks of the units and the examples."""
    if "\\num" not in tex:
        return tex

    def one(m: re.Match) -> str:
        n = reg.get(m[2].strip())
        return m[0] if n is None or n.bad else n.qty
    return NUM.sub(one, tex)


def cite(conv, md: str) -> None:
    """The sources of the numbers of a file are works of the chapter, as if the text cited them."""
    reg: Registry | None = conv.numbers
    if reg is None or "\\num" not in md:
        return
    for code, part in constants.segments(md):
        for m in () if code else NUM.finditer(part):
            n = reg.get(m[2].strip())
            for k in n.sources if n is not None else ():
                if k in conv.refs:
                    conv.cited_all.add(k)
                    if k not in conv.cited:
                        conv.cited.append(k)


def check_volume(book, v, diags) -> None:
    """Q003 for each `\\num` in the Markdown files of `v`."""
    reg = load(book.root)
    for f in v.files:
        if not f.rel.endswith(".md") or "\\num" not in f.body:
            continue
        for code, part, start in constants._parts(f.body):
            for m in () if code else _ANY.finditer(part):
                line = f.line0 + f.body.count("\n", 0, start + m.start())
                got = NUM.match(part, m.start())
                msg, hint = _fault(reg, got, constants.in_math(part, m.start()))
                if msg:
                    diags.fault(f.rel, line, 1, "Q003", msg, hint)


def _fault(reg: Registry, m: re.Match | None, math: bool) -> tuple[str, str]:
    if m is None:
        return "\\num needs the id of a number in braces", "write \\num{ecoli-length}"
    key, option = m[2].strip(), m[1]
    n = reg.get(key)
    if n is None:
        return (f"\\num{{{key}}} names no number of {FILE}", "use an id of numbers.yaml, or add the number there with "
                "its organism and its source; for a number that nobody measured write \\qty{value}{unit}")
    if option is not None and option not in SHOWN[1:]:
        return f"\\num[{option}]{{{key}}}: the option is range or full", \
            f"write \\num{{{key}}} or \\num[range]{{{key}}}"
    if option and not n.ranged:
        return (f"\\num[{option}]{{{key}}}: the number has no range", f"write \\num{{{key}}}, or add low: and high: to "
                f"the entry in {FILE}")
    if math and (option or not n.value):
        return (f"\\num{{{key}}} is a range, and it stands in mathematics", "write the range in the prose, outside the "
                "dollar signs; mathematics takes only \\num of an entry with a value")
    return "", ""
