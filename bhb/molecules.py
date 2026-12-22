"""The genes, proteins and small molecules of molecules.yaml, and their names in the text (docs/plan/45-architecture.md
of the handbook).

    - id: p53
      kind: protein               # small molecule, protein, or gene (for a gene with no protein)
      name: {en: cellular tumour antigen p53, vi: p53}
      gene: TP53                  # the symbol of the gene, in the style of the species
      organism: homo-sapiens      # an id of organisms.yaml
      length: 393                 # optional: the number of amino acids of the UniProt entry
      uniprot: P04637             # the accession of the entry in UniProt
      hgnc: HGNC:11998            # the number of a human gene at the HGNC
      hint: a protein that stops the cell cycle when DNA is damaged     # one text, or one for each language

    - id: atp
      kind: small molecule
      name: {en: adenosine triphosphate, vi: ATP}
      symbol: ATP                 # optional: the short name
      formula: C10H16N5O13P3      # optional: of the neutral molecule
      molar_mass: 507.18          # optional: in g/mol
      pubchem: 5957               # the number of the compound (CID) in PubChem

`note` is a fact for the writer, in each kind. An entry has names and identifiers, and no sequence.

In the text a gene symbol is in italics, `*TP53*`, and a protein or a small molecule is upright, p53 and ATP. On a page
of the web the first use in a chapter has the hint of the entry as its title.

- M001: an entry of molecules.yaml is not right.
- M002: a gene symbol of the file is not in the style of its species (`STYLES`).
- M003: an identifier is not in the pinned extract (pins.py), or disagrees with it.
- M004: a gene symbol in the text is not in molecules.yaml, or has other capital letters there.
- M005: a protein or a small molecule is in italics in the text.

bhb finds a gene symbol that is not in the file by its form: letters with a number (Trp53, unc-22), abcD (lacZ), or
three or more capital letters. It cannot tell an upright protein from another word, so no code covers a protein that is
not in the file.
"""

from __future__ import annotations

import functools
import os
import re
from dataclasses import dataclass, field

from . import organisms, pins, registry
from .registry import ITALIC, Problem, Row

FILE = "molecules.yaml"
KINDS = {       # the fields that each kind needs, and its optional fields
    "protein": (("id", "kind", "name", "organism", "uniprot", "hint"), ("gene", "hgnc", "symbol", "length", "note")),
    "gene": (("id", "kind", "name", "gene", "organism", "hint"), ("hgnc", "uniprot", "note")),
    "small molecule": (("id", "kind", "name", "pubchem"), ("symbol", "formula", "molar_mass", "hint", "note")),
}
HINTS = {
    "name": "write the name in each language, as name: {en: insulin, vi: insulin}",
    "organism": "write the id of the species in organisms.yaml, as organism: homo-sapiens",
    "uniprot": "find the reviewed entry at https://www.uniprot.org and write its accession, as uniprot: P04637",
    "pubchem": "find the compound at https://pubchem.ncbi.nlm.nih.gov and write its CID, as pubchem: 5957",
    "gene": "write the symbol of the gene, as gene: TP53",
    "hint": "say in one phrase what the thing does, as hint: the hormone that tells cells to take in glucose",
}
IDS = {"uniprot": (re.compile(r"^(?:[OPQ]\d[A-Z0-9]{3}\d|[A-NR-Z]\d(?:[A-Z][A-Z0-9]{2}\d){1,2})$"), "P04637"),
       "hgnc": (re.compile(r"^HGNC:[1-9]\d*$"), "HGNC:11998"), "pubchem": (re.compile(r"^[1-9]\d*$"), "5957"),
       "length": (re.compile(r"^[1-9]\d*$"), "393"), "molar_mass": (re.compile(r"^\d+(?:\.\d+)?$"), "507.18"),
       "formula": (re.compile(r"^(?:[A-Z][a-z]?\d*)+(?:[+-]\d*)?$"), "C6H12O6")}
LINKS = {"uniprot": "https://www.uniprot.org/uniprotkb/{}",
         "hgnc": "https://www.genenames.org/data/gene-symbol-report/#!/hgnc_id/{}",
         "pubchem": "https://pubchem.ncbi.nlm.nih.gov/compound/{}"}

# ------------------------------------------------------------------ the style of the gene symbols of a species
_BACTERIA = r"[a-z]{3}[A-Z]?\d*"
STYLES = {      # the form, and the rule with an example, for the hint
    "human": (r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*|C[0-9XY]+orf\d+", "capital letters and digits, as TP53"),
    "mouse": (r"[A-Z][a-z0-9]*(?:-[A-Za-z0-9]+)*|mt-[A-Z][a-z0-9]*",
              "a capital letter, then small letters and digits, as Trp53"),
    "fly": (r"[A-Za-z][A-Za-z0-9]*(?:[-.:()][A-Za-z0-9]+\)?)*", "letters and digits, as Adh or eve; the symbol starts "
            "with a capital letter when the gene is named after a dominant allele or a protein"),
    "worm": (r"[a-z]{3,4}-\d+(?:\.\d+)?", "three or four small letters, a hyphen and a number, as unc-22"),
    "yeast": (r"[A-Z]{3}\d+[A-Z]?|Y[A-P][LR]\d{3}[WC](?:-[A-Z])?", "three capital letters and a number, as CDC28"),
    "fission-yeast": (r"[a-z]{3}\d+", "three small letters and a number, as cdc2"),
    "plant": (r"[A-Z][A-Z0-9]*(?:[-.][A-Z0-9]+)*|[a-z]{3}[A-Z]\d*",
              "capital letters and digits, as FLC; a gene of the chloroplast has the style of bacteria, as rbcL"),
    "maize": (r"[a-z]+\d*|[a-z]{3}[A-Z]\d*", "small letters and a number, as tb1"),
    "bacteria": (_BACTERIA, "three small letters, then one capital letter, as lacZ"),
    "fish": (r"[a-z][a-z0-9]*(?:[-.][a-z0-9]+)*", "small letters and digits, as tp53"),
}
STYLE_OF = {"Homo sapiens": "human", "Mus musculus": "mouse", "Rattus norvegicus": "mouse",
            "Drosophila melanogaster": "fly", "Caenorhabditis elegans": "worm", "Saccharomyces cerevisiae": "yeast",
            "Schizosaccharomyces pombe": "fission-yeast", "Zea mays": "maize", "Danio rerio": "fish",
            "Xenopus laevis": "fish", "Xenopus tropicalis": "fish"}
STYLE_OF_GROUP = {"Bacteria": "bacteria", "Archaea": "bacteria", "Viridiplantae": "plant", "Rodentia": "mouse",
                  "Mammalia": "human", "Aves": "human", "Actinopterygii": "fish", "Amphibia": "fish"}


def style_of(o: organisms.Organism, taxonomy: pins.Pin) -> str:
    """The style of the symbols of a species: `genes:` of its entry, else that of the species, else that of its group
    in the pinned taxonomy; "" when bhb knows none."""
    if o.genes in STYLES:
        return o.genes
    if o.name in STYLE_OF:
        return STYLE_OF[o.name]
    line = pins.many((taxonomy.get(o.taxid) or {}).get("lineage", ""))
    return next((s for g, s in STYLE_OF_GROUP.items() if g in line), "")


# ------------------------------------------------------------------ molecules.yaml
@dataclass
class Molecule:
    id: str
    kind: str
    row: Row
    name: dict[str, str] = field(default_factory=dict)
    gene: str = ""
    organism: str = ""
    symbol: str = ""
    uniprot: str = ""
    hgnc: str = ""
    pubchem: str = ""
    length: str = ""
    formula: str = ""
    molar_mass: str = ""
    hint: dict[str, str] = field(default_factory=dict)

    @property
    def what(self) -> str:
        return f"the {self.kind} {self.id}"

    def links(self) -> dict[str, str]:
        """The page of the entry in each database, by the field."""
        return {k: url.format(getattr(self, k)) for k, url in LINKS.items() if getattr(self, k)}

    def database_names(self) -> list[str]:
        """The names that PubChem can have for the compound: ascorbic acid and vitamin C for `ascorbic acid, vitamin
        C`."""
        en = self.name.get("en", "")
        return list(dict.fromkeys(x for x in (self.symbol, en, *re.split(r", (?:an? )?", en)) if x))

    def short_names(self) -> set[str]:
        """The names of a protein or a small molecule that no other word looks like: p53, FtsZ, GLUT1, ATP."""
        if self.kind == "gene":
            return set()
        got = {part.split()[-1] for n in self.name.values() for part in n.split(",") if part.strip()}
        got = {w for w in got if _SYMBOL.match(w) and w not in _ABBREVIATIONS}
        return got | {self.symbol} if self.symbol else got

    def title(self, lang: str) -> str:
        return registry.title(self.hint.get(lang) or ("" if lang == "en" else self.name.get(lang, "")))


# a word with a digit or two capital letters, as p53 and FtsZ
_SYMBOL = re.compile(r"^(?=[A-Za-z])(?=.*\d|.*[A-Z].*[A-Z])[A-Za-z0-9]{3,}$")


@dataclass
class Registry:
    entries: dict[str, Molecule] = field(default_factory=dict)
    problems: list[Problem] = field(default_factory=list)
    genes: dict[str, list[Molecule]] = field(default_factory=dict)       # by the symbol of the gene
    folded: dict[str, list[Molecule]] = field(default_factory=dict)      # the same, in small letters
    upright: dict[str, list[Molecule]] = field(default_factory=dict)     # by a short name of a protein or a molecule
    words: re.Pattern | None = None

    def get(self, key: str) -> Molecule | None:
        return self.entries.get(key)

    def __contains__(self, key: str) -> bool:
        return key in self.entries


def load(root: str) -> Registry:
    """The registry of the handbook at `root`; an empty one when there is no file."""
    key = tuple((f, os.stat(os.path.join(root, f)).st_mtime_ns) for f in registry.files(root, "molecules"))
    return _load(root, key)


@functools.lru_cache(maxsize=16)
def _load(root: str, _key: tuple) -> Registry:
    rows, problems = registry.read(root, "molecules", "M001", group="kind")
    reg = Registry(problems=problems)
    known = registry.tags(root)
    for row in rows:
        d, kind = row.data, registry.text(row.data.get("kind"))
        if kind not in KINDS:
            msg = f"the entry {row.id} has the kind `{kind}`" if kind else f"the entry {row.id} has no kind"
            problems.append(Problem(row.path, row.at("kind"), "M001", msg, f"the kinds are {', '.join(KINDS)}"))
            continue
        m = Molecule(row.id, kind, row, registry.words(d.get("name")), hint=registry.words(d.get("hint")),
                     **{k: registry.text(d.get(k)) for k in ("gene", "organism", "symbol", "uniprot", "hgnc", "pubchem",
                                                             "length", "formula", "molar_mass")})
        problems += registry.fields(row, "M001", *KINDS[kind], HINTS, m.what)
        for f in ("name", "hint"):
            problems += registry.bad_languages(row, f, "M001", m.what, known)
        if m.name and not m.name.get("en"):
            problems.append(Problem(row.path, row.at("name"), "M001", f"{m.what} has no English name", HINTS["name"]))
        for f, (form, example) in IDS.items():
            x = getattr(m, f)
            if x and not form.match(x):
                problems.append(Problem(row.path, row.at(f), "M001", f"the {f} of {m.id} is `{x}`",
                                        f"write it as {f}: {example}"))
                setattr(m, f, "")
        reg.entries[m.id] = m
        if m.gene:
            reg.genes.setdefault(m.gene, []).append(m)
            reg.folded.setdefault(m.gene.lower(), []).append(m)
    for m in reg.entries.values():
        for w in m.short_names():
            reg.upright.setdefault(w, []).append(m)
    if reg.upright:
        any_of = "|".join(re.escape(w) for w in sorted(reg.upright, key=len, reverse=True))
        reg.words = re.compile(rf"(?<![\w*/@#-])(?:{any_of})(?![\w*-])")
    return reg


def check_file(root: str, diags) -> Registry:
    """M001 to M003 for molecules.yaml."""
    reg = load(root)
    registry.report(reg.problems, diags)
    species = organisms.load(root)
    pin = {name: pins.load(root, name) for name in pins.TABLES}
    for m in reg.entries.values():
        def fault(f: str, code: str, msg: str, hint: str, m=m):
            diags.fault(m.row.path, m.row.at(f), 1, code, msg, hint)
        o = species.get(m.organism)
        if m.organism and o is None:
            fault("organism", "M001", f"the organism {m.organism} of {m.id} is not in organisms.yaml",
                  "add the species to organisms.yaml, or correct the id")
        style = style_of(o, pin["taxonomy"]) if o is not None else ""
        if m.gene and style and not re.fullmatch(STYLES[style][0], m.gene):
            fault("gene", "M002", f"the gene symbol {m.gene} of {m.id} is not in the style of {o.name}",
                  f"write {STYLES[style][1]}")
        if m.gene and m.organism == "homo-sapiens" and not m.hgnc and "hgnc" not in m.row.data:
            fault("gene", "M001", f"the human gene {m.gene} of {m.id} has no hgnc",
                  "find the gene at https://www.genenames.org and write its number, as hgnc: HGNC:11998")
        _against_pins(m, o, pin, fault)
    return reg


def _against_pins(m: Molecule, o: organisms.Organism | None, pin: dict[str, pins.Pin], fault) -> None:
    """M003: what the pinned extracts say about the identifiers of an entry."""
    got = {}
    for f in LINKS:
        key = getattr(m, f)
        got[f] = pin[f].get(key) if key else None
        if key and got[f] is None:
            fault(f, "M003", f"the {f} {key} of {m.id} is not in {pin[f].path}",
                  "run `bhb pins` and commit the file; when it finds no record, correct the number")
    if u := got["uniprot"]:
        if m.gene and m.gene not in pins.many(u["gene"]):
            fault("gene", "M003", f"{m.uniprot} of {m.id} has the gene {u['gene'] or 'with no name'} in UniProt, and "
                  f"the entry has {m.gene}", "correct the accession or the symbol of the gene")
        if o is not None:
            tax = pin["taxonomy"].get(o.taxid) or {}
            names = [o.name, *o.other_names, tax.get("name", "")]
            if not any(n and (u["organism"] == n or u["organism"].startswith((n + " ", n + "("))) for n in names):
                fault("organism", "M003", f"{m.uniprot} of {m.id} is a protein of {u['organism']} in UniProt, and the "
                      f"entry has {o.name}", "correct the accession or the organism")
        if m.length and m.length != u["length"]:
            fault("length", "M003", f"{m.uniprot} of {m.id} has {u['length']} amino acids in UniProt, and the entry "
                  f"has {m.length}", f"write length: {u['length']}")
        if u["reviewed"] == "no":
            fault("uniprot", "M003", f"{m.uniprot} of {m.id} is not a reviewed entry of UniProt",
                  "write the accession of the reviewed entry of this protein")
    if h := got["hgnc"]:
        if m.gene and m.gene != h["symbol"]:
            fault("gene", "M003", f"{m.hgnc} of {m.id} has the approved symbol {h['symbol']}, and the entry has "
                  f"{m.gene}", f"write gene: {h['symbol']}, or correct the number")
        if m.uniprot and h["uniprot"] and m.uniprot not in pins.many(h["uniprot"]):
            fault("hgnc", "M003", f"{m.hgnc} of {m.id} goes with {h['uniprot']} in UniProt, and the entry has "
                  f"{m.uniprot}", "correct the accession or the number of the gene")
    if c := got["pubchem"]:
        if not any(n in pins.many(c["names"]) for n in m.database_names()):
            fault("pubchem", "M003", f"the compound {m.pubchem} of {m.id} is {c['title']} in PubChem, and PubChem "
                  f"does not know it as {m.name.get('en', m.id)}", "correct the number; when only the name in "
                  "molecules.yaml changed, run `bhb pins`")
        if m.formula and m.formula != c["formula"]:
            fault("formula", "M003", f"the formula of {m.id} is {c['formula']} in PubChem, and the entry has "
                  f"{m.formula}", f"write formula: {c['formula']}, or correct the number of the compound")
        if m.molar_mass and not _same(m.molar_mass, c["molar_mass"]):
            fault("molar_mass", "M003", f"the molar mass of {m.id} is {c['molar_mass']} in PubChem, and the entry has "
                  f"{m.molar_mass}", f"write molar_mass: {c['molar_mass']}")


def _same(a: str, b: str) -> bool:
    """Whether two decimal numbers agree in the digits of the one with fewer decimals."""
    try:
        n = min(len(x.partition(".")[2]) for x in (a, b))
        return abs(float(a) - float(b)) <= 0.51 * 10.0 ** -n
    except ValueError:
        return False


# ------------------------------------------------------------------ the names in the text
_GENE = re.compile(r"^(?:[A-Za-z]{2,}-?\d+[A-Za-z0-9.-]*|[a-z]{3}[A-Z]\d*|[A-Z]{3,7})$")
_ABBREVIATIONS = frozenset("""
AIDS AND BLAST BMJ CITES CRISPR COVID-19 DNA FAO HIV IUCN JAMA MRI NASA NOT PCR PNAS RNA TCVN UNESCO USA WHO
""".split())


def inline(conv, s: str, i: int, plain: bool) -> str:
    """The genes and the molecules in a line of Markdown, for md.Converter.inline: checked, and with their hint at the
    first use in the chapter. Code and mathematics are out of the line."""
    reg: Registry | None = conv.molecules
    if reg is None or not s:
        return s
    if "*" in s:
        skip = registry.protected(s)
        s = ITALIC.sub(lambda m: m[0] if registry.inside(skip, *m.span()) else _gene(conv, reg, m, i, plain), s)
    if reg.words is not None and not plain:
        skip = registry.protected(s) + [m.span() for m in ITALIC.finditer(s)]

        def hint(m: re.Match) -> str:
            if registry.inside(skip, *m.span()) or m[0] in conv.named:
                return m[0]
            return _hinted(conv, reg.upright[m[0]], m[0], m[0], "molecule")
        s = reg.words.sub(hint, s)
    return s


def _hinted(conv, got: list[Molecule], key: str, shown: str, cls: str) -> str:
    """The word with the hint of its entry at the first use in the chapter. A symbol of two species has no hint."""
    if key in conv.named:
        return shown
    conv.named.add(key)
    title = got[0].title(conv.text_lang) if len(got) == 1 else ""
    return f'[{shown}]{{.{cls} title="{title}"}}' if title else shown


def _gene(conv, reg: Registry, m: re.Match, i: int, plain: bool) -> str:
    text = m[2]
    if text in reg.genes:
        return m[0] if plain or m[1] != "*" else _hinted(conv, reg.genes[text], m[0], m[0], "gene")
    if text in reg.upright:
        conv.fault(i, "M005", f"{text} is a {reg.upright[text][0].kind}, and it is in italics",
                   f"write {text} upright; only the symbol of a gene is in italics")
        return m[0]
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9.-]*", text) or text in _ABBREVIATIONS:
        return m[0]
    near = reg.folded.get(text.lower(), []) if re.search(r"\d|.[A-Z]", text) else []
    if near and not (text == text.lower() and all(x.organism == "saccharomyces-cerevisiae" for x in near)):
        conv.fault(i, "M004", f"the gene symbol {text} is not in {FILE}, but {near[0].gene} of {near[0].organism} is",
                   f"write *{near[0].gene}* for that gene; for the gene of another species add an entry with its own "
                   "symbol")
    elif not near and _GENE.match(text):
        conv.fault(i, "M004", f"the gene symbol {text} is not in {FILE}",
                   "add the gene or its protein to molecules.yaml with its organism and its accession in UniProt, then "
                   "run `bhb pins`; for a word that is no gene, take the italics away or put <!-- bhb:allow M004 "
                   "reason --> on the line before")
    return m[0]
