"""Tests of molecules.yaml and of the names of genes, proteins and small molecules in the text (molecules.py).

    uv run pytest tests/test_molecules.py
"""

from __future__ import annotations

import re

import pytest
from conftest import make
from test_organisms import SETS, found, printed, text

from bhb import molecules
from bhb.book import Book
from bhb.check import check

ORGANISMS = """
- {id: arabidopsis-thaliana, name: Arabidopsis thaliana, taxid: 3702}
- {id: caenorhabditis-elegans, name: Caenorhabditis elegans, taxid: 6239}
- {id: danio-rerio, name: Danio rerio, taxid: 7955}
- {id: drosophila-melanogaster, name: Drosophila melanogaster, taxid: 7227}
- {id: escherichia-coli, name: Escherichia coli, taxid: 562}
- {id: homo-sapiens, name: Homo sapiens, taxid: 9606}
- {id: mus-musculus, name: Mus musculus, taxid: 10090}
- {id: saccharomyces-cerevisiae, name: Saccharomyces cerevisiae, taxid: 4932}
"""
MOLECULES = """
- id: atp
  kind: small molecule
  name: {en: adenosine triphosphate, vi: ATP}
  symbol: ATP
  formula: C10H16N5O13P3
  molar_mass: 507.18
  pubchem: 5957
  hint: {en: 'the "energy" molecule', vi: phân tử năng lượng}
- id: water
  kind: small molecule
  name: {en: water, vi: nước}
  pubchem: 962
- id: beta-galactosidase
  kind: protein
  name: {en: beta-galactosidase}
  gene: lacZ
  organism: escherichia-coli
  length: 1024
  uniprot: P00722
  hint: the enzyme that cuts lactose
- id: p53
  kind: protein
  name: {en: cellular tumour antigen p53, vi: p53}
  gene: TP53
  organism: homo-sapiens
  length: 393
  uniprot: P04637
  hgnc: HGNC:11998
  hint: a guard of the DNA
"""
PINS = {
    "data/pins/taxonomy.tsv": "taxid\tname\trank\tlineage\n"
        "562\tEscherichia coli\tspecies\tBacteria\n3702\tArabidopsis thaliana\tspecies\tEukaryota | Viridiplantae\n"
        "4932\tSaccharomyces cerevisiae\tspecies\tFungi\n6239\tCaenorhabditis elegans\tspecies\tMetazoa\n"
        "7227\tDrosophila melanogaster\tspecies\tMetazoa\n7955\tDanio rerio\tspecies\tMetazoa | Actinopterygii\n"
        "9606\tHomo sapiens\tspecies\tMammalia\n10090\tMus musculus\tspecies\tMammalia\n",
    "data/pins/uniprot.tsv": "accession\tentry\treviewed\tgene\torganism\tlength\n"
        "P00722\tBGAL_ECOLI\tyes\tlacZ\tEscherichia coli (strain K12)\t1024\n"
        "P02340\tP53_MOUSE\tyes\tTp53 | Trp53\tMus musculus\t390\n"
        "P04637\tP53_HUMAN\tyes\tTP53 | P53\tHomo sapiens\t393\n"
        "Q9XXX9\tQ9XXX9_HUMAN\tno\tTP53\tHomo sapiens\t393\n",
    "data/pins/hgnc.tsv": "id\tsymbol\tname\tuniprot\nHGNC:11998\tTP53\ttumor protein p53\tP04637\n",
    "data/pins/pubchem.tsv": "cid\ttitle\tformula\tmolar_mass\tnames\n"
        "962\tWater\tH2O\t18.015\twater\n5957\t5'-Atp\tC10H16N5O13P3\t507.18\tATP | adenosine triphosphate\n",
}


def book(tmp_path, body: str = "", registry: str = MOLECULES, **kw) -> Book:
    files = {"organisms.yaml": ORGANISMS, "molecules.yaml": registry, **PINS}
    if body:
        files[SETS] = text(body)
    return Book(make(tmp_path, files), **kw)


def test_the_registry_of_the_test_is_right(tmp_path):
    assert found(book(tmp_path), "M001", "M002", "M003", "M004", "M005", "T001", "T002") == []


def test_the_hint_stands_at_the_first_use_in_a_chapter(tmp_path):
    md = printed(book(tmp_path, "The gene *TP53* makes p53, and p53 needs ATP.\n\n"
                          "The genes *lacZ* and *TP53* and ATP."))
    assert ('The gene [*TP53*]{.gene title="a guard of the DNA"} makes [p53]{.molecule title="a guard of the DNA"}, '
            "and p53 needs [ATP]{.molecule title=\"the 'energy' molecule\"}.") in md
    assert 'The genes [*lacZ*]{.gene title="the enzyme that cuts lactose"} and *TP53* and ATP.' in md


def test_names_in_code_links_and_mathematics_stay(tmp_path):
    md = printed(book(tmp_path, "See `ATP`, $\\text{ATP}$ and [here](https://x.org/ATP), and mATP or ATP-like."))
    assert ".molecule" not in md


def test_the_hint_of_the_language(tmp_path):
    langs = "- {tag: en, name: English, state: source}\n- {tag: vi, name: Tiếng Việt, state: active, folder: vi}\n"
    make(tmp_path, {"i18n/languages.yaml": langs, "i18n/vi/Y1-counting/01-small-numbers/01-sets.md":
                    "---\ntitle: Tập hợp\nsource: x\nsource_hash: 00000000\n---\n\nTế bào dùng ATP.\n"})
    assert 'Tế bào dùng [ATP]{.molecule title="phân tử năng lượng"}.' in printed(book(tmp_path, lang="vi"))


@pytest.mark.parametrize("body, code, msg", [
    ("The gene *BRCA1*.", "M004", "the gene symbol BRCA1 is not in molecules.yaml"),
    ("The gene *lacY*.", "M004", "the gene symbol lacY is not in molecules.yaml"),
    ("The gene *unc-22*.", "M004", "the gene symbol unc-22 is not in molecules.yaml"),
    ("The gene *Trp53*.", "M004", "the gene symbol Trp53 is not in molecules.yaml"),
    ("The gene *Tp53*.", "M004",
     "the gene symbol Tp53 is not in molecules.yaml, "
     "but TP53 of homo-sapiens is"),
    ("The gene *LacZ*.", "M004",
     "the gene symbol LacZ is not in molecules.yaml, "
     "but lacZ of escherichia-coli is"),
    ("The protein *p53*.", "M005", "p53 is a protein, and it is in italics"),
    ("The molecule *ATP*.", "M005", "ATP is a small molecule, and it is in italics"),
])
def test_the_faults_of_the_text(tmp_path, body, code, msg):
    b = book(tmp_path, body)
    assert found(b, "M004", "M005") == [(SETS, 7, code, msg)]
    assert all(d.hint for d in check(b, web_pages=False) if d.code == code)


@pytest.mark.parametrize("phrase", ["not", "DNA", "water", "in vitro", "x", "Why", "a word", "The Origin", "2024"])
def test_italics_that_are_no_gene(tmp_path, phrase):
    assert found(book(tmp_path, f"Here is *{phrase}*."), "M004", "M005") == []


GOOD = {"human": "TP53 HLA-A C9orf72 MT-CO1", "mouse": "Trp53 H2-Aa mt-Co1", "fly": "Adh eve white bcd CG1234",
        "worm": "unc-22 ced-3 daf-16 clec-4.1", "yeast": "CDC28 GAL4 YAL001C", "plant": "FLC LFY rbcL PHYB",
        "bacteria": "lacZ recA rpoB dnaK", "fish": "tp53 sox10 pax6a"}
BAD = {"human": "Tp53 tp53", "mouse": "TP53 trp53", "fly": "un-", "worm": "unc22 UNC-22 Unc-22", "yeast": "cdc28 Cdc28",
       "plant": "Flc", "bacteria": "LacZ LACZ lac-Z", "fish": "TP53 Tp53"}


@pytest.mark.parametrize("style", GOOD)
def test_the_styles_of_the_gene_symbols(style):
    form = molecules.STYLES[style][0]
    assert all(re.fullmatch(form, x) for x in GOOD[style].split())
    assert not any(re.fullmatch(form, x) for x in BAD[style].split())


@pytest.mark.parametrize("species, gene, good", [
    ("homo-sapiens", "Tp53", False), ("mus-musculus", "TP53", False), ("mus-musculus", "Trp53", True),
    ("drosophila-melanogaster", "eve", True), ("caenorhabditis-elegans", "UNC-22", False),
    ("saccharomyces-cerevisiae", "Cdc28", False), ("arabidopsis-thaliana", "Flc", False),
    ("arabidopsis-thaliana", "FLC", True), ("escherichia-coli", "LacZ", False), ("danio-rerio", "tp53", True),
])
def test_a_symbol_in_the_style_of_its_species(tmp_path, species, gene, good):
    reg = (f"- {{id: g, kind: gene, name: {{en: a gene}}, gene: {gene}, organism: {species}, "
           "hgnc: 'HGNC:11998', hint: x}\n")
    got = [d for d in check(book(tmp_path, registry=reg), web_pages=False) if d.code == "M002"]
    assert bool(got) != good
    assert all(d.msg.startswith(f"the gene symbol {gene} of g is not in the style of ") and "write " in d.hint
               for d in got)


def entry(kind: str, /, **fields) -> str:
    base = {"protein": {"id": "e", "kind": "protein", "name": "{en: p53}", "gene": "TP53", "organism": "homo-sapiens",
                        "uniprot": "P04637", "hgnc": "HGNC:11998", "hint": "x"},
            "small molecule": {"id": "e", "kind": "small molecule", "name": "{en: water}", "pubchem": "962"}}[kind]
    d = {**base, **fields}
    return "- " + "\n  ".join(f"{k}: {v}" for k, v in d.items() if v) + "\n"


@pytest.mark.parametrize("kind, fields, code, msg", [
    ("protein", {"kind": "enzyme"}, "M001", "the entry e has the kind `enzyme`"),
    ("protein", {"kind": ""}, "M001", "the entry e has no kind"),
    ("protein", {"uniprot": ""}, "M001", "the protein e has no uniprot"),
    ("protein", {"hint": ""}, "M001", "the protein e has no hint"),
    ("protein", {"hgnc": ""}, "M001", "the human gene TP53 of e has no hgnc"),
    ("protein", {"sequence": "x"}, "M001", "the protein e has the unknown field sequence"),
    ("protein", {"uniprot": "p53"}, "M001", "the uniprot of e is `p53`"),
    ("protein", {"organism": "homo"}, "M001", "the organism homo of e is not in organisms.yaml"),
    ("protein", {"name": "{vi: p53}"}, "M001", "the protein e has no English name"),
    ("protein", {"uniprot": "P99999"}, "M003", "the uniprot P99999 of e is not in data/pins/uniprot.tsv"),
    ("protein", {"hgnc": "HGNC:5"}, "M003", "the hgnc HGNC:5 of e is not in data/pins/hgnc.tsv"),
    ("protein", {"uniprot": "P02340"}, "M003", "P02340 of e has the gene Tp53 | Trp53 in UniProt, and the entry "
     "has TP53"),
    ("protein", {"uniprot": "P02340"}, "M003", "P02340 of e is a protein of Mus musculus in UniProt, and the entry "
     "has Homo sapiens"),
    ("protein", {"uniprot": "P02340"}, "M003", "HGNC:11998 of e goes with P04637 in UniProt, and the entry has "
     "P02340"),
    ("protein", {"uniprot": "Q9XXX9"}, "M003", "Q9XXX9 of e is not a reviewed entry of UniProt"),
    ("protein", {"length": "394"}, "M003", "P04637 of e has 393 amino acids in UniProt, and the entry has 394"),
    ("protein", {"gene": "P53"}, "M003", "HGNC:11998 of e has the approved symbol TP53, and the entry has P53"),
    ("small molecule", {"pubchem": ""}, "M001", "the small molecule e has no pubchem"),
    ("small molecule", {"pubchem": "5957"}, "M003", "the compound 5957 of e is 5'-Atp in PubChem, and PubChem does "
     "not know it as water"),
    ("small molecule", {"formula": "HO2"}, "M003", "the formula of e is H2O in PubChem, and the entry has HO2"),
    ("small molecule", {"molar_mass": "18.2"}, "M003", "the molar mass of e is 18.015 in PubChem, and the entry has "
     "18.2"),
])
def test_the_faults_of_an_entry(tmp_path, kind, fields, code, msg):
    got = [d for d in check(book(tmp_path, registry=entry(kind, **fields)), web_pages=False)
           if d.path == "molecules.yaml"]
    assert (code, msg) in [(d.code, d.msg) for d in got], got
    assert all(d.hint for d in got)


def test_right_entries(tmp_path):
    reg = entry("small molecule", id="d", formula="H2O", molar_mass="18.02") + entry("protein", length="393")
    assert found(book(tmp_path, registry=reg), "M001", "M002", "M003") == []


def test_the_links_of_an_entry(tmp_path):
    reg = molecules.load(book(tmp_path).root)
    assert reg.get("p53").links() == {"uniprot": "https://www.uniprot.org/uniprotkb/P04637", "hgnc":
                                      "https://www.genenames.org/data/gene-symbol-report/#!/hgnc_id/HGNC:11998"}
    assert reg.get("atp").links() == {"pubchem": "https://pubchem.ncbi.nlm.nih.gov/compound/5957"}
