"""The species of organisms.yaml, and their names in the text (docs/plan/44-numbers-and-data.md and 47-languages.md of
the handbook).

    - id: escherichia-coli        # small letters and hyphens; numbers.yaml, molecules.yaml and the blocks use it
      name: Escherichia coli      # the scientific name
      common: {en: ..., vi: ...}  # one common name for each language; a language with no sure name is left out
      taxid: 562                  # the number in the NCBI Taxonomy; an entry with none has a note that says why
      other_names: [Bacterium coli]     # optional: older names, and names of other lists
      marks: [pathogen]           # optional: pathogen, protected, invasive
      short: E. coli              # optional: only when the short form is not the first letter and the rest
      genes: bacteria             # optional: the style of the gene symbols, when bhb cannot tell it (molecules.py)
      place: {en: ..., vi: ...}   # optional: the place on the tree of life, for the card of the species
      silhouette: ...             # optional: the outline of the species
      note: ...                   # optional: a fact for the writer

In the text a writer puts a scientific name in italics, `*Escherichia coli*` or `*E. coli*`. The first use in a chapter
prints in full, with the common name as its title on a page of the web, and each later use prints short. A heading and
the title of a block print the name as the writer has it, and do not count as the first use. The name of a virus or a
phage has no short form and needs no italics.

- T001: an entry of organisms.yaml is not right.
- T002: the number of the taxonomy is not in the pinned extract (pins.py), or belongs to another species there.
- T003: a species in the text is not in organisms.yaml.
- T004: the name of a species in the text is not in italics.
- T005 (warning): a chapter uses an older name before the name of organisms.yaml.

bhb finds a species that is not in the file by the form of the name: `*X. word*`, a genus of the file with another
word, or two words with Latin endings. A name in italics that has none of these forms passes.
"""

from __future__ import annotations

import difflib
import functools
import os
import re
from collections.abc import Iterator
from dataclasses import dataclass, field

from . import pins, registry
from .registry import ITALIC, Problem, Row

FILE = "organisms.yaml"
NEEDED = ("id", "name")
OPTIONAL = ("taxid", "common", "other_names", "marks", "short", "genes", "place", "silhouette", "note")
MARKS = ("pathogen", "protected", "invasive")
HINTS = {
    "name": "write the scientific name, as name: Escherichia coli",
    "taxid": "find the species at https://www.ncbi.nlm.nih.gov/taxonomy and write its number, as taxid: 562",
}
HIGH_RANKS = ("genus", "family", "order", "class", "phylum", "kingdom", "domain")
# a name of a genus and a species, or of a subspecies; not Influenza A virus, not Escherichia phage lambda
BINOMIAL = re.compile(r"^[A-Z][a-z]+(?:-[a-z]+)?(?: (?!phage\b|\w*virus\b)[a-z]+(?:-[a-z]+)*){1,2}$")
_SHORT = re.compile(r"^([A-Z])\. ?([a-z]+(?:-[a-z]+)*(?: [a-z]+(?:-[a-z]+)*)?)$")


@dataclass
class Organism:
    id: str
    name: str
    row: Row
    common: dict[str, str] = field(default_factory=dict)
    taxid: str = ""
    other_names: list[str] = field(default_factory=list)
    marks: list[str] = field(default_factory=list)
    genes: str = ""
    place: dict[str, str] = field(default_factory=dict)
    own_short: str = ""

    @property
    def binomial(self) -> bool:
        return bool(BINOMIAL.match(self.name))

    @property
    def short(self) -> str:
        """E. coli for Escherichia coli; the full name for a virus."""
        if self.own_short:
            return self.own_short
        genus, _, rest = self.name.partition(" ")
        return f"{genus[0]}. {rest}" if self.binomial else self.name

    def common_in(self, lang: str) -> str:
        """The common name in the language, with no name of another language."""
        return self.common.get(lang, "")


@dataclass
class Registry:
    entries: dict[str, Organism] = field(default_factory=dict)
    problems: list[Problem] = field(default_factory=list)
    names: dict[str, Organism] = field(default_factory=dict)             # by the scientific name
    old: dict[str, Organism] = field(default_factory=dict)               # by an older name
    shorts: dict[str, list[Organism]] = field(default_factory=dict)      # by the short form
    genera: set[str] = field(default_factory=set)
    upright: re.Pattern | None = None       # the names that need italics
    by_first: dict[str, re.Pattern] | None = None       # the same names, by their first word

    def get(self, key: str) -> Organism | None:
        return self.entries.get(key)

    def __contains__(self, key: str) -> bool:
        return key in self.entries

    def short_of(self, o: Organism) -> str:
        """The short form, or the full name when two species of the file have the same short form."""
        return o.short if len(self.shorts.get(o.short, ())) == 1 else o.name


def load(root: str) -> Registry:
    """The registry of the handbook at `root`; an empty one when there is no file."""
    key = tuple((f, os.stat(os.path.join(root, f)).st_mtime_ns) for f in registry.files(root, "organisms"))
    return _load(root, key)


@functools.lru_cache(maxsize=16)
def _load(root: str, _key: tuple) -> Registry:
    from .molecules import STYLES
    rows, problems = registry.read(root, "organisms", "T001")
    reg = Registry(problems=problems)
    known = registry.tags(root)
    taxids: dict[str, Organism] = {}
    for row in rows:
        what = f"the species {row.id}"
        problems += registry.fields(row, "T001", NEEDED, OPTIONAL, HINTS, what)
        for f in ("common", "place"):
            problems += registry.bad_languages(row, f, "T001", what, known)
        d = row.data
        one, some, words = registry.text, registry.texts, registry.words
        o = Organism(row.id, one(d.get("name")), row, words(d.get("common")), one(d.get("taxid")),
                     some(d.get("other_names")), some(d.get("marks")), one(d.get("genes")), words(d.get("place")),
                     one(d.get("short")))

        def bad(f: str, msg: str, hint: str, row=row, problems=problems):
            problems.append(Problem(row.path, row.at(f), "T001", msg, hint))
        if not o.name:
            continue
        if not re.match(r"^[A-Z]\S* \S", o.name):
            bad("name", f"`{o.name}` is not the name of a species", "write the genus with a capital letter and the "
                "species with a small letter, as Escherichia coli; the common name goes to common:")
        if o.taxid and not re.fullmatch(r"[1-9]\d*", o.taxid):
            bad("taxid", f"the taxid of {row.id} is `{o.taxid}`", "write only the number, as taxid: 562")
            o.taxid = ""
        elif not o.taxid and "note" not in d:
            bad("id", f"{what} has no taxid", HINTS["taxid"] + "; when the taxonomy has no number yet, say so in note:")
        for x in o.other_names:
            if x.endswith(".") or len(x.split()) > 6:
                bad("other_names", f"`{x}` of {row.id} is not a name", "write only scientific names in other_names:, "
                    "and a sentence in note:")
        for x in o.marks:
            if x not in MARKS:
                bad("marks", f"{what} has the unknown mark {x}", f"the marks are {', '.join(MARKS)}")
        if o.genes and o.genes not in STYLES:
            bad("genes", f"{what} has the unknown style {o.genes} of gene symbols",
                f"the styles are {', '.join(STYLES)}")
        for other, f, x in ((reg.names.get(o.name), "name", o.name), (taxids.get(o.taxid), "taxid", o.taxid)):
            if other is not None and x:
                bad(f, f"the {f} {x} of {row.id} is also that of {other.id}", "keep one entry for each species")
        if o.taxid:
            taxids[o.taxid] = o
        reg.entries[o.id] = o
        reg.names.setdefault(o.name, o)
        reg.shorts.setdefault(o.short, []).append(o)
        if o.binomial:
            reg.genera.add(o.name.split()[0])
    for o in reg.entries.values():
        for x in o.other_names:
            if x not in reg.names:
                reg.old.setdefault(x, o)
    upright = {x for o in reg.entries.values() if o.binomial for x in (o.name, o.short)}
    upright |= {x for x in reg.old if BINOMIAL.match(x)}
    if upright:
        any_of = "|".join(re.escape(x) for x in sorted(upright, key=len, reverse=True))
        reg.upright = re.compile(rf"(?<![\w*.-])(?:{any_of})(?![\w-])")
        reg.by_first = _by_first(upright)
    return reg


# the first word of a name with a space after it: Escherichia, E.
_FIRST = re.compile(r"(?<![\w*.-])[A-Z][\w.-]*(?= )")


def _by_first(names: set[str]) -> dict[str, re.Pattern] | None:
    """The names of each first word as one pattern; None when a first word has another form than _FIRST."""
    groups: dict[str, list[str]] = {}
    for x in names:
        first = x.partition(" ")[0]
        if " " not in x or not re.fullmatch(r"[A-Z][\w.-]*", first):
            return None
        groups.setdefault(first, []).append(x)
    return {k: re.compile("(?:" + "|".join(re.escape(x) for x in sorted(v, key=len, reverse=True)) + r")(?![\w-])")
            for k, v in groups.items()}


def upright_names(reg: Registry, s: str) -> Iterator[re.Match]:
    """The names that need italics in a line: reg.upright.finditer(s). The pattern of all names takes a long time on
    each line, so this one looks first for the first word of a name."""
    if reg.by_first is None:
        yield from reg.upright.finditer(s) if reg.upright else ()
        return
    end = 0
    for w in _FIRST.finditer(s):
        rx = reg.by_first.get(w[0])
        if rx is not None and w.start() >= end and (m := rx.match(s, w.start())):
            end = m.end()
            yield m


def check_file(root: str, diags) -> Registry:
    """T001 and T002 for organisms.yaml."""
    reg = load(root)
    registry.report(reg.problems, diags)
    pin = pins.load(root, "taxonomy")
    for o in reg.entries.values():
        if not o.taxid:
            continue
        line, got = o.row.at("taxid"), pin.get(o.taxid)
        if got is None:
            diags.fault(o.row.path, line, 1, "T002", f"the taxid {o.taxid} of {o.id} is not in {pin.path}",
                        "run `bhb pins` and commit the file; when it finds no record, correct the number")
        elif got["name"] not in (o.name, *o.other_names):
            diags.fault(o.row.path, line, 1, "T002", f"the taxid {o.taxid} is {got['name']} in the NCBI Taxonomy, and "
                        f"{o.id} has the name {o.name}", f"correct the number or the name; when both are "
                        f"names of one species, add {got['name']} to other_names:")
        elif got["rank"] in HIGH_RANKS:
            diags.fault(o.row.path, line, 1, "T002", f"the taxid {o.taxid} of {o.id} is the number of a {got['rank']}",
                        "write the number of the species")
    return reg


# ------------------------------------------------------------------ the names in the text
_LATIN = re.compile(r"(?:us|um|(?<![aeoy]s)is|[a-z]i|ensis|ae|ata|iva|ina|ica|osa|aria|orum|arum|ifera|iana|oides|"
                    r"escens|[bg]ra|alba|gaster|[a-z]{2}pes|ceps|icola|icolor|igena|[iou]fer|mays|elegans|sapiens|repens|"
                    r"virens|nigricans)$")
_GENUS = re.compile(r"^[A-Z][a-z]{2,}$")
_GENUS_END = re.compile(r"(?:[aeoxs]|um|on|er|yx|or)$")
# words of English that end as a Latin word, and names of works
_ENGLISH = frozenset("""
abacus album algae algebra alibi alluvium aluminium amoebae angina antennae apparatus aquarium aria asparagus atrium
axis bacillus bacterium bonus bronchus cactus calcium callus cambium campus census centrum cerebellum cerebrum chorus
circus citrus colloquium colosseum consensus continuum coronavirus cranium crisis crocus curriculum data debris discus
divina endothelium epidermis epithelium equilibrium eucalyptus exodus fauna fetus focus foetus formulae forum fungus
genius genus gingiva gluteus gymnasium helium herbarium hibiscus hippocampus hippopotamus humus hyphae hypothalamus
ileum impetus iris isthmus larvae lithium locus lotus lupus magnesium malaria maximum medium millennium minimum minus
modulus momentum mucosa mucus museum mycelium nautilus nebulae nucleolus nucleus octopus oesophagus opium opossum
optimum ovum papyrus pelvis pendulum petroleum phosphorus platinum platypus plus podium possum potassium premium pupae
quantum quorum radii radium radius rectum retina rhombus saliva sarcophagus serum sinus sodium solarium spectrum
stadium status sternum stimulus strata stylus surplus symposium taxi tennis terminus terrarium thalamus this thymus
titanium trapezium uranium uterus vacuum vagina versus vertebra vertebrae virus walrus wiki
""".split())
_WORKS = frozenset("Acta Corpus Flora Genera Historia Opera Philosophia Principia Species Summa Systema".split())


def looks_latin(text: str) -> bool:
    """Whether two or three words in italics have the form of the name of a species, as Panthera tigris."""
    w = text.split()
    return (len(w) in (2, 3) and bool(_GENUS.match(w[0])) and bool(_GENUS_END.search(w[0])) and w[0] not in _WORKS
            and all(re.fullmatch(r"[a-z]{4,}(?:-[a-z]+)*", x) for x in w[1:])
            and bool(_LATIN.search(w[1])) and w[1] not in _ENGLISH)


def inline(conv, s: str, i: int, plain: bool) -> str:
    """The names of species in a line of Markdown, for md.Converter.inline: checked, and in full or short. Code and
    mathematics are out of the line."""
    reg: Registry | None = conv.organisms
    if reg is None or not s:
        return s
    skip = registry.protected(s)
    italics = [m for m in ITALIC.finditer(s) if not registry.inside(skip, *m.span())] if "*" in s else []
    if reg.upright is not None:
        spans = skip + [m.span() for m in italics]
        for m in upright_names(reg, s):
            if not registry.inside(spans, *m.span()):
                conv.fault(i, "T004", f"the scientific name {m[0]} is not in italics",
                           f"write *{m[0]}*, with a star on each side", col=1)
    out, at = [], 0
    for m in italics:
        new = _name(conv, reg, m[2], i, plain)
        if new is not None:
            star, (name, title) = m[1], new
            out += [s[at:m.start()], f'[*{name}*]{{.species title="{title}"}}' if title and star == "*" else
                    f"{star}{name}{star}"]
            at = m.end()
    return "".join(out) + s[at:]


def find(reg: Registry, text: str) -> list[Organism]:
    """The species with this scientific name, short form or older name."""
    if o := reg.names.get(text) or reg.old.get(text):
        return [o]
    if m := _SHORT.match(text):
        text = f"{m[1]}. {m[2]}"
    return reg.shorts.get(text, [])


def _name(conv, reg: Registry, text: str, i: int, plain: bool) -> tuple[str, str] | None:
    """The name as the chapter prints it, with its common name at the first use; None when the text stays as it is."""
    text = " ".join(text.split())
    got = find(reg, text)
    if len(got) > 1:
        conv.fault(i, "T003", f"{text} is the short form of {' and of '.join(o.name for o in got)}",
                   f"write the name in full, as *{got[0].name}*")
        return None
    if not got:
        if _SHORT.match(text) or (text.split()[0] in reg.genera and BINOMIAL.match(text)
                                  and not re.match(r"\S+ (?:sp|spp|and|or|is|in|of|et|the|ex)\b", text)) \
                or looks_latin(text):
            near = difflib.get_close_matches(text, [*reg.names, *reg.shorts], 1, 0.8)
            conv.fault(i, "T003", f"the species {text} is not in {FILE}",
                       (f"did you write {near[0]}? If not, " if near else "") + "add it to organisms.yaml with its "
                       "name and its number in the NCBI Taxonomy, then run `bhb pins`; for italics that are no "
                       "species, put <!-- bhb:allow T003 reason --> on the line before")
        return None
    o = got[0]
    if text in reg.old:
        if not plain and o.binomial and o.id not in conv.species:
            conv.warn(i, "T005", f"{text} is an older name of {o.name}, and the chapter has not named {o.name} yet",
                      f"write *{o.name}* first, and the older name in brackets after it")
        return None
    if plain or not o.binomial:
        return None
    if o.id in conv.species:
        return reg.short_of(o), ""
    conv.species.add(o.id)
    return o.name, registry.title(o.common_in(conv.text_lang))
