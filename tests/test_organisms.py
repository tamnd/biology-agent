"""Tests of organisms.yaml and of the names of species in the text (organisms.py, registry.py).

    uv run pytest tests/test_organisms.py
"""

from __future__ import annotations

import pytest
from conftest import make

from bhb import organisms
from bhb.book import Book
from bhb.check import check

SETS = "content/Y1-counting/01-small-numbers/01-sets.md"
PAIRS = "content/Y1-counting/01-small-numbers/02-pairs.md"

ORGANISMS = """
- id: canis-familiaris
  name: Canis familiaris
  common: {en: dog, vi: chó}
  taxid: 9615
  other_names: [Canis lupus familiaris]
- id: escherichia-coli
  name: Escherichia coli
  taxid: 562
  other_names: [Bacterium coli]
  marks: [pathogen]
- id: homo-sapiens
  name: Homo sapiens
  common: {en: human, vi: người}
  taxid: 9606
- id: sars-cov-2
  name: Severe acute respiratory syndrome coronavirus 2
  common: {en: SARS-CoV-2, vi: SARS-CoV-2}
  taxid: 2697049
"""
TAXONOMY = """# source: a test
# release: 1
taxid\tname\trank\tlineage
562\tEscherichia coli\tspecies\tBacteria | Pseudomonadota
9605\tHomo\tgenus\tEukaryota | Mammalia
9606\tHomo sapiens\tspecies\tEukaryota | Mammalia
9615\tCanis lupus familiaris\tsubspecies\tEukaryota | Mammalia
2697049\tSevere acute respiratory syndrome coronavirus 2\tno rank\tViruses
"""


def text(*lines: str, head: str = "Sets") -> str:
    return f"---\ntitle: {head}\n---\n\nA **set** is a collection [@euclid300]. @def:set\n\n" + "\n\n".join(lines) + \
        "\n\n::: definition def:set (Set)\nA set.\n:::\n"


def book(tmp_path, body: str = "", extra: dict | None = None, registry: str = ORGANISMS, **kw) -> Book:
    files = {"organisms.yaml": registry, "data/pins/taxonomy.tsv": TAXONOMY, **(extra or {})}
    if body:
        files[SETS] = text(body)
    return Book(make(tmp_path, files), **kw)


def found(b: Book, *codes: str) -> list[tuple[str, int, str, str]]:
    return [(d.path, d.line, d.code, d.msg) for d in check(b, web_pages=False) if d.code in codes]


def printed(b: Book) -> str:
    b.collect()
    return b.markdown(b.volumes[0])[0]


def test_the_registry_of_the_test_is_right(tmp_path):
    assert found(book(tmp_path), "T001", "T002", "T003", "T004", "T005") == []


def test_full_at_the_first_use_and_short_after_it(tmp_path):
    md = printed(book(tmp_path, "The bacterium *E. coli* lives in *Homo sapiens*.\n\nWe grow *Escherichia coli* and "
                                "*Homo sapiens*."))
    assert 'The bacterium *Escherichia coli* lives in [*Homo sapiens*]{.species title="human"}.' in md
    assert "We grow *E. coli* and *H. sapiens*." in md


def test_each_chapter_starts_again(tmp_path):
    other = "content/Y2-adding/01-sums/01-adding.md"
    b = book(tmp_path, "We grow *E. coli*.")
    with open(f"{b.root}/content/Y2-adding/01-sums/index.md", encoding="utf-8") as f:
        index = f.read()
    b = book(tmp_path, "We grow *E. coli*.", {"content/Y2-adding/01-sums/index.md": index + "\nWe add *E. coli*.\n"})
    b.collect()
    assert "We add *Escherichia coli*." in b.markdown(b.volumes[1])[0], other


def test_a_heading_keeps_the_name_and_is_no_first_use(tmp_path):
    md = printed(book(tmp_path, "### Life of *Escherichia coli*\n\nHere is *E. coli*."))
    assert "Life of *Escherichia coli*" in md and "Here is *Escherichia coli*." in md


def test_the_common_name_of_the_language(tmp_path):
    langs = "- {tag: en, name: English, state: source}\n- {tag: vi, name: Tiếng Việt, state: active, folder: vi}\n"
    b = book(tmp_path, "The dog is *Canis familiaris*.", {
        "i18n/languages.yaml": langs,
        "i18n/vi/Y1-counting/01-small-numbers/01-sets.md":
            "---\ntitle: Tập hợp\nsource: x\nsource_hash: 00000000\n---\n\nChó là *Canis familiaris*.\n"}, lang="vi")
    assert 'Chó là [*Canis familiaris*]{.species title="chó"}.' in printed(b)


@pytest.mark.parametrize("name", ["Panthera tigris", "P. tigris", "Homo erectus", "Escherichia albertii",
                                  "Drosophila melanogaster", "Oryza sativa", "Zea mays",
                                  "Aedes aegypti", "Canis lupus", "Plasmodium falciparum", "Caenorhabditis elegans",
                                  "Escherichia colli"])
def test_a_species_that_is_not_in_the_file(tmp_path, name):
    got = [d for d in check(book(tmp_path, f"Here is *{name}*."), web_pages=False) if d.code == "T003"]
    assert [(d.path, d.line, d.msg) for d in got] == [(SETS, 7, f"the species {name} is not in organisms.yaml")]
    assert "bhb pins" in got[0].hint
    assert ("did you write Escherichia coli?" in got[0].hint) == (name == "Escherichia colli")


@pytest.mark.parametrize("phrase", ["not", "in vitro", "Origin of Species", "Species Plantarum", "The apparatus",
                                    "Homo", "Escherichia is a genus", "Homo sp", "Systema Naturae", "Kon Tum",
                                    "The virus", "Many genera", "Human genus", "et al", "Cell analysis",
                                    "Data transfer", "Large pelvis", "The basis", "Not this"])
def test_italics_that_are_no_species(tmp_path, phrase):
    assert found(book(tmp_path, f"Here is *{phrase}*."), "T003", "T004") == []


def test_a_name_that_is_not_in_italics(tmp_path):
    b = book(tmp_path, "We grow Escherichia coli and E. coli.\n\nThe code `Escherichia coli` and the page "
                       "[a](https://x.org/E. coli) and *Homo sapiens* pass.")
    assert found(b, "T004") == [(SETS, 7, "T004", "the scientific name E. coli is not in italics"),
                                (SETS, 7, "T004", "the scientific name Escherichia coli is not in italics")]


def test_a_virus_needs_no_italics_and_has_no_short_form(tmp_path):
    b = book(tmp_path, "The Severe acute respiratory syndrome coronavirus 2 is a virus.")
    assert found(b, "T003", "T004") == []
    assert organisms.load(b.root).get("sars-cov-2").short == "Severe acute respiratory syndrome coronavirus 2"


def test_an_older_name(tmp_path):
    b = book(tmp_path, "We grow *Bacterium coli*.")
    assert found(b, "T005") == [(SETS, 7, "T005", "Bacterium coli is an older name of Escherichia coli, and the "
                                 "chapter has not named Escherichia coli yet")]
    b = book(tmp_path / "2", "We grow *Escherichia coli* (*Bacterium coli* in older books).")
    assert found(b, "T003", "T005") == []
    assert "*Escherichia coli* (*Bacterium coli* in older books)" in printed(b)


def test_two_species_with_one_short_form(tmp_path):
    reg = ORGANISMS + "- {id: z-one, name: Entamoeba coli, taxid: 5777}\n"
    b = book(tmp_path, "Here are *Escherichia coli* and *Entamoeba coli*, and again *Escherichia coli* and *E. coli*.",
             registry=reg)
    assert found(b, "T003") == [(SETS, 7, "T003", "E. coli is the short form of Escherichia coli and of "
                                 "Entamoeba coli")]
    assert "and again *Escherichia coli*" in printed(b)


def test_an_allowance(tmp_path):
    b = book(tmp_path, "<!-- bhb:allow T003 the title of a painting -->\nHere is *Panthera tigris*.")
    assert found(b, "T003", "S004") == []


@pytest.mark.parametrize("entry, code, line, msg", [
    ("- name: Homo sapiens", "T001", 1, "an entry of organisms.yaml has no id"),
    ("- id: Homo\n  name: Homo sapiens", "T001", 1, "`Homo` is not an id"),
    ("- id: h\n  taxid: 9606", "T001", 1, "the species h has no name"),
    ("- id: h\n  name: Homo sapiens", "T001", 1, "the species h has no taxid"),
    ("- id: h\n  name: people\n  taxid: 9606", "T001", 2, "`people` is not the name of a species"),
    ("- id: h\n  name: Homo sapiens\n  taxid: many", "T001", 3, "the taxid of h is `many`"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 9606\n  colour: red", "T001", 4, "the species h has the unknown field "
     "colour"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 9606\n  marks: [rare]", "T001", 4, "the species h has the unknown mark "
     "rare"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 9606\n  genes: cat", "T001", 4, "the species h has the unknown style cat "
     "of gene symbols"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 9606\n  common: {xx: man}", "T001", 4, "the species h has common in the "
     "unknown language xx"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 9606\n  other_names: [A sentence.]", "T001", 4, "`A sentence.` of h is "
     "not a name"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 9606\n- id: h\n  name: Homo x\n  taxid: 1", "T001", 4, "the id h is used "
     "twice"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 9606\n- id: i\n  name: Homo sapiens\n  taxid: 9606", "T001", 5,
     "the name Homo sapiens of i is also that of h"),
    ("- id: i\n  name: Homo sapiens\n  taxid: 9606\n- id: h\n  name: Escherichia coli\n  taxid: 562", "T001", 4,
     "the entry h is out of order"),
    ("id: h", "T001", 1, "organisms.yaml must be a list of entries"),
    ("- id: h\n  name: 'x", "T001", 3, "organisms.yaml is not YAML: found unexpected end of stream"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 9999", "T002", 3, "the taxid 9999 of h is not in "
     "data/pins/taxonomy.tsv"),
    ("- id: h\n  name: Homo sapiens\n  taxid: 562", "T002", 3, "the taxid 562 is Escherichia coli in the NCBI "
     "Taxonomy, and h has the name Homo sapiens"),
    ("- id: h\n  name: Homo sapiens\n  other_names: [Homo]\n  taxid: 9605", "T002", 4, "the taxid 9605 of h is the "
     "number of a genus"),
])
def test_the_faults_of_an_entry(tmp_path, entry, code, line, msg):
    got = [d for d in check(book(tmp_path, registry=entry + "\n"), web_pages=False) if d.path == "organisms.yaml"]
    assert (code, line, msg) in [(d.code, d.line, d.msg) for d in got], got
    assert all(d.hint for d in got)


def test_an_entry_with_no_number_has_a_note(tmp_path):
    reg = "- id: h\n  name: Thiomargarita magnifica\n  note: The taxonomy has no number for it.\n"
    assert found(book(tmp_path, registry=reg), "T001", "T002") == []


def test_a_registry_of_shelves(tmp_path):
    b = book(tmp_path, extra={"organisms/F.yaml": "- {id: mus-musculus, name: Mus musculus, taxid: 10090}\n"})
    assert "mus-musculus" in organisms.load(b.root) and "homo-sapiens" in organisms.load(b.root)
    assert ("organisms/F.yaml", 1) in [(p, n) for p, n, *_ in found(b, "T002")]


def test_a_handbook_with_no_file(tmp_path):
    b = Book(make(tmp_path, {SETS: text("Here is *E. coli*.")}))
    assert [m for *_, m in found(b, "T001", "T003")] == ["the species E. coli is not in organisms.yaml"]
