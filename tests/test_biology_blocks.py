"""Tests of the biology blocks: principle, mechanism, evidence, organism, case, field, tree and compare. Their numbers
and heads in English and Vietnamese, their LaTeX, EPUB and web forms, the faults of their attributes (S004), and the
checks of evidence.py (K010 to K017) and of the safety block of a field activity (H001).

    uv run pytest tests/test_biology_blocks.py
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import textwrap
import zipfile

import pytest
from test_blocks import md_of

from bhb import evidence, reader
from bhb.__main__ import main
from bhb.book import Book
from bhb.check import check
from bhb.content import source_hash

LIFE = "content/Y1-counting/01-small-numbers/03-life.md"
LIFE_TEXT = """
    ---
    title: Life
    ---

    The claim is @prin:one-strand. It stands on @ev:heavy-dna, and @mech:copy tells how (@fig:copy-strip).

    ::: principle prin:one-strand (One old strand) {scope="the DNA of cells" evidence=ev:heavy-dna}
    Each new helix keeps one old strand. Some viruses are exceptions.
    :::

    ::: mechanism mech:copy (Copying)
    1. The strands part.
    2. New blocks find their places.

    ::: figure fig:copy-strip {fig=y1-strip width=1 alt="Two panels."}
    One helix becomes two.
    :::
    :::

    ::: evidence ev:heavy-dna (Where do the strands go?)
    *Question.* Is the old helix whole?

    *Method.* Cells grew with heavy nitrogen.

    *Control.* DNA of cells with only heavy nitrogen.

    *Result.* There was one band [@euclid300].

    *Rules out.* A helix that stays whole.

    *Open.* How the strands part.
    :::

    ::: organism org:e-coli {organism=escherichia-coli fig=fig:copy-strip}
    Size: about 2 µm. Home: the gut.
    :::

    ::: case case:royal-blood (The blood of a family)
    A change in *F9* slows the clotting of the blood [@euclid300].
    :::

    ::: field field:petals (Count petals) {hazard=1 minutes=40 season=spring replicates=10 people=none}
    Count the petals of ten flowers. Leave the plants as they were.

    ::: safety
    Stay away from the road.
    :::
    :::

    ::: tree tree:apes (Apes) {data=apes fig=fig:copy-strip}
    Source: 54 regions of DNA [@euclid300]. Chimpanzees are closest to people.
    :::

    ::: compare cmp:divisions (Two divisions)
    | | Mitosis | Meiosis |
    | --- | --- | --- |
    | Divisions | One | Two |
    | Age | not known | not known |
    :::
"""
STRIP = 'PANELS = 2\n\n\ndef tikz():\n    return r"\\draw (0,0) -- (1,1);"\n'
ORGANISMS = """
    - id: escherichia-coli
      name: Escherichia coli
      common: {en: colon bacterium, vi: vi khuẩn đường ruột}
      place: {en: a bacterium, vi: một vi khuẩn}
      taxonomy: 562
"""
NWK = "data/Y1/apes/extract/apes.nwk"
BIO = {LIFE: LIFE_TEXT, "figs/Y1/y1-strip.py": STRIP, "figs/Y1/y1-strip.svg": '<svg xmlns="http://www.w3.org/2000/svg" '
       'width="10" height="10" viewBox="0 0 10 10"><path d="M0 0L10 10" stroke="#000"/></svg>\n',
       "organisms.yaml": ORGANISMS, NWK: "((human:6.6,chimpanzee:6.6)100:1.7,gorilla:8.3);\n"}
CODES = ("H001", "S004", "K")
ENVS = ("bhbprinciple", "bhbmechanism", "bhbevidence", "bhborganism", "bhbcase", "bhbfield", "bhbtree", "bhbcompare")


def swap(*pairs: tuple[str, str], text: str = LIFE_TEXT) -> str:
    for a, b in pairs:
        assert text.count(a) == 1, (a, text.count(a))
        text = text.replace(a, b)
    return text


def of(root: str, lang: str = "en") -> list:
    return [d for d in check(Book(root, lang)) if d.code.startswith(CODES)]


def msgs(handbook, *pairs, **files) -> list[tuple[str, str, str]]:
    """(code, level, message) of LIFE with the changes; `files` replaces files by the names of BIO."""
    names = {"strip": "figs/Y1/y1-strip.py", "nwk": NWK, "organisms": "organisms.yaml"}
    extra = {names[k]: v for k, v in files.items()}
    return [(d.code, d.level, d.msg) for d in of(handbook({**BIO, LIFE: swap(*pairs), **extra}))]


# ------------------------------------------------------------------ the numbers and the heads
def test_the_biology_blocks_check_clean(handbook):
    root = handbook(BIO)
    assert [(d.code, d.line, d.msg) for d in check(Book(root)) if d.path == LIFE] == [] and of(root) == []


def test_numbers_and_heads(handbook):
    md = md_of(handbook(BIO))
    assert '::: {#prin-one-strand .stmt .principle latex-env="bhbprinciple"}' in md
    assert '[Principle 1.5 (One old strand).]{latex-cmd="bhbsthead"} Each new helix' in md
    assert re.search(r"are exceptions\.\n\n\[Scope: the DNA of cells · "
                     r"Evidence: \[Evidence 1\.7\]\(#ev-heavy-dna\)\]\{\.boxmeta", md)
    assert '::: {#mech-copy .box .mechanism latex-env="bhbmechanism" title="Mechanism 1.6 (Copying)"}' in md
    assert 'latex-env="bhbevidence" title="Evidence 1.7 (Where do the strands go?)"}' in md
    assert '[Question.]{.evpart latex-cmd="bhbevpart"} Is the old helix whole?' in md
    assert '[Rules out.]{.evpart latex-cmd="bhbevpart"} A helix' in md
    # the card of a species has no number, and takes its words from organisms.yaml
    assert 'latex-env="bhborganism" title="Organism (colon bacterium)"}' in md
    assert re.search(r"\[\*Escherichia coli\* · a bacterium · [^·]*562 · \[Figure 1\.2\]\(#fig-copy-strip\)\]", md)
    assert 'latex-env="bhbcase" title="Case 1.8 (The blood of a family)"}' in md
    assert 'latex-env="bhbfield" title="Fieldwork 1.9 (Count petals)"}' in md
    assert "[Hazard class 1 · Spring · 40 minutes · 10 replicates]{.boxmeta" in md
    assert 'latex-env="bhbtree" title="Tree 1.10 (Apes)"}' in md and "`data/Y1/apes`]{.boxmeta" in md
    assert 'latex-env="bhbcompare" title="Comparison 1.11 (Two divisions)"}' in md
    # the references print the word and the number
    assert "The claim is [Principle 1.5](#prin-one-strand). It stands on [Evidence 1.7](#ev-heavy-dna)" in md


def test_the_vietnamese_words(handbook):
    md = md_of(handbook(BIO), "vi")
    for head in ("Cơ chế 1.6 (Copying)", "Bằng chứng 1.7 (", "Sinh vật (colon bacterium)", "Trường hợp 1.8 (",
                 "Khảo sát thực địa 1.9 (", "Cây phát sinh chủng loại 1.10 (", "So sánh 1.11 ("):
        assert f'title="{head}' in md, head
    assert "[Nguyên lý 1.5 (One old strand).]" in md and "[Phạm vi: the DNA of cells · Bằng chứng: " in md


def test_a_lab_prints_its_hazard_and_its_control(handbook):
    """The attributes that a lab takes from bhb 0.2.0 stand in its line, as those of a field activity."""
    lab = ('::: lab lab:dye (Dye) {kind=home kit=kitchen adult=true hazard=1 minutes=30 days=2 replicates=5 '
           'control="a cup with no dye" people=self}')
    text = swap(("::: field field:petals (Count petals) {hazard=1 minutes=40 season=spring replicates=10 people=none}",
                 lab))
    line = re.search(r"\[(Home lab · [^\]]*)\]\{\.boxmeta", md_of(handbook({**BIO, LIFE: text})))[1]
    for word in ("Kitchen kit", "Hazard class 1", "30 minutes", "2 days", "5 replicates", "a cup with no dye",
                 "With an adult"):
        assert word in line, line


# ------------------------------------------------------------------ the faults
@pytest.mark.parametrize("attr, msg", [
    ("hazard=4", "hazard=4 of a field activity is not one of 0, 1, 2, 3"),
    ("season=monsoon", "season=monsoon of a field activity is not one of spring, summer, autumn, winter, any"),
    ("people=friends", "people=friends of a field activity is not one of none, self, others"),
    ("minutes=long", "minutes=long of a field activity is not a whole number above 0"),
    ("replicates=0", "replicates=0 of a field activity is not a whole number above 0"),
])
def test_s004_the_attributes_of_a_field_activity(handbook, attr, msg):
    old = "{hazard=1 minutes=40 season=spring replicates=10 people=none}"
    assert msgs(handbook, (old, f"{{{attr}}}")) == [("S004", "fault", msg)]


def test_h001_a_field_activity_has_a_safety_block(handbook):
    got = msgs(handbook, ("\n\n    ::: safety\n    Stay away from the road.\n    :::\n", "\n"))
    assert [(c, level) for c, level, _ in got] == [("H001", "fault")] and "has no safety block" in got[0][2]


def test_k010_a_principle_has_a_scope_and_evidence(handbook):
    what = "the principle prin:one-strand"
    assert msgs(handbook, ('scope="the DNA of cells" ', "")) == [("K010", "fault", f"{what} has no scope")]
    assert msgs(handbook, (" evidence=ev:heavy-dna", "")) == [("K010", "warning", f"{what} names no evidence")]
    assert msgs(handbook, ("evidence=ev:heavy-dna", "evidence=mech:copy")) == [
        ("K010", "fault", f"the evidence mech:copy of {what} is not an evidence block or a data lab")]
    assert msgs(handbook, ("evidence=ev:heavy-dna", "evidence=ev:light")) == [
        ("K010", "fault", f"the evidence ev:light of {what} names no label")]
    lab = ("\n    ::: lab lab:beans (Beans) {kind=%s data=beans}\n"
           "    Count.\n\n    ::: safety\n    Wash.\n    :::\n    :::\n")
    for kind, want in (("data", []), ("home", [("K010", "fault", f"the evidence lab:beans of {what} is a lab with "
                                                "kind=home, not a data lab")])):
        text = swap(("evidence=ev:heavy-dna", "evidence=lab:beans")) + lab % kind
        assert [(d.code, d.level, d.msg) for d in of(handbook({**BIO, LIFE: text})) if d.code == "K010"] == want


def test_k011_the_steps_and_the_panels_of_a_mechanism(handbook):
    what = "the mechanism mech:copy"
    assert msgs(handbook, ("    2. New blocks", "    3. New blocks")) == [
        ("K011", "fault", f"the steps of {what} have the numbers 1, 3")]
    assert msgs(handbook, strip=STRIP.replace("2", "3", 1)) == [
        ("K011", "fault", f"{what} has 2 steps, and its strip y1-strip has 3 panels")]
    assert msgs(handbook, strip=STRIP.replace("PANELS = 2\n", "")) == [
        ("K011", "warning", f"the strip y1-strip of {what} does not say how many panels it has")]
    assert msgs(handbook, strip=STRIP.replace("PANELS = 2", 'PANELS = {"y1-strip": 2}')) == []
    figure = ('\n    ::: figure fig:copy-strip {fig=y1-strip width=1 alt="Two panels."}\n'
              '    One helix becomes two.\n    :::\n')
    got = msgs(handbook, (figure, ""), (" fig=fig:copy-strip}\n    Size", "}\n    Size"),
               (" fig=fig:copy-strip}\n    Source", "}\n    Source"))
    assert got == [("K011", "fault", f"{what} has no figure strip")]
    got = msgs(handbook, ("    1. The strands part.\n    2. New blocks find their places.\n", "    It copies.\n"))
    assert got == [("K011", "fault", f"{what} has no numbered steps")]


def test_k012_the_six_parts_of_an_evidence_block(handbook):
    what = "the evidence ev:heavy-dna"
    control = "    *Control.* DNA of cells with only heavy nitrogen.\n\n"
    assert msgs(handbook, (control, "")) == [("K012", "fault", f"{what} has no control")]
    d = of(handbook({**BIO, LIFE: swap((control, ""))}))[0]
    assert d.path == LIFE and "*Observation.*" in d.hint and "give the reason" in d.hint
    # an observation with its reason stands in place of the control
    assert msgs(handbook, ("*Control.* DNA of cells", "*Observation.* No control was possible, for it is DNA")) == []
    assert msgs(handbook, (" [@euclid300].\n\n    *Rules", ".\n\n    *Rules")) == [
        ("K012", "fault", f"{what} cites no source")]
    assert msgs(handbook, ("*Open.* How", "How")) == [("K012", "fault", f"{what} has no part *Open.*")]
    assert msgs(handbook, ("*Method.* Cells", "*Result.* Cells"), ("*Result.* There", "*Method.* There")) == [
        ("K012", "fault", f"the parts of {what} are not in order")]
    assert msgs(handbook, ("*Open.* How the strands part.", "*Open.*")) == [
        ("K012", "fault", f"the part *Open.* of {what} is empty")]
    assert ("K012", "fault", f"{what} has the part *Question.* more than once") in msgs(
        handbook, ("*Open.* How", "*Question.* How"))


def test_k013_the_species_of_a_card(handbook):
    what = "the organism org:e-coli"
    assert msgs(handbook, ("organism=escherichia-coli", "organism=e-coli")) == [
        ("K013", "fault", f"the species e-coli of {what} is not in organisms.yaml")]
    assert msgs(handbook, ("organism=escherichia-coli ", "")) == [("K013", "fault", f"{what} names no species")]
    assert msgs(handbook, ("escherichia-coli fig=fig:copy-strip", "escherichia-coli fig=ev:heavy-dna")) == [
        ("K013", "fault", f"fig=ev:heavy-dna of {what} names no figure")]
    assert msgs(handbook, ("    Size: about 2 µm. Home: the gut.\n", "")) == [("K013", "fault", f"{what} has no text")]


def test_k014_a_case_cites_its_source(handbook):
    what = "the case case:royal-blood"
    assert msgs(handbook, ("the blood [@euclid300]", "the blood")) == [("K014", "fault", f"{what} cites no source")]


def test_k014_a_case_of_a_health_volume_is_not_advice(tmp_path):
    """In a volume of shelf H, and only there, the case says that it is not medical advice."""
    root = str(tmp_path / "h")
    shutil.copytree(os.path.join(os.path.dirname(__file__), "..", "testdata", "handbook"), root)
    os.rename(os.path.join(root, "content", "Z0-even-and-odd"), os.path.join(root, "content", "H1-even-and-odd"))
    for d in ("figs", "data"):
        os.rename(os.path.join(root, d, "Z0"), os.path.join(root, d, "H1"))
    page = os.path.join(root, "content", "H1-even-and-odd", "04-chromosomes-in-pairs", "01-two-of-each.md")
    for p, a, b in ((os.path.join(root, "content", "series.yaml"), "[Z0]", "[H1]"),
                    (os.path.join(root, "content", "H1-even-and-odd", "volume.yaml"), "code: Z0", "code: H1")):
        text = open(p, encoding="utf-8").read()
        with open(p, "w", encoding="utf-8") as f:
            f.write(text.replace(a, b))
    assert [d.msg for d in of(root) if d.code == "K014"] == []
    text = open(page, encoding="utf-8").read()
    with open(page, "w", encoding="utf-8") as f:
        f.write(text.replace(" It is not medical advice.", ""))
    assert [(d.level, d.msg) for d in of(root) if d.code == "K014"] == [
        ("fault", "the case case:royal-blood is in a health volume and does not say that it is not medical advice")]


def test_k015_a_field_activity_leaves_the_place_as_it_was(handbook):
    got = msgs(handbook, (" Leave the plants as they were.", ""))
    assert got == [("K015", "warning", "the field field:petals does not say how the reader leaves the place as it was")]


def test_k016_the_file_and_the_support_of_a_tree(handbook):
    what = "the tree tree:apes"
    assert msgs(handbook, ("data=apes ", "")) == [
        ("K016", "fault", f"{what} does not say how sure its branches are"),
        ("K016", "fault", f"{what} names no tree file")]
    assert msgs(handbook, ("data=apes ", "data=whales "))[0] == (
        "K016", "fault", f"the tree file of {what} does not exist: data/Y1/whales/extract/ has no file *.nwk")
    assert msgs(handbook, nwk="((human,chimpanzee)100,gorilla;")[0] == (
        "K016", "fault", f"the tree file {NWK} of {what} cannot be read: a bracket ( is not closed")
    bare = "((human:6.6,chimpanzee:6.6):1.7,gorilla:8.3);"
    assert msgs(handbook, nwk=bare) == [("K016", "fault", f"{what} does not say how sure its branches are")]
    assert msgs(handbook, ("Chimpanzees are", "The study gives no support values. Chimpanzees are"), nwk=bare) == []
    assert msgs(handbook, (" [@euclid300]. Chimpanzees", ". Chimpanzees")) == [
        ("K016", "fault", f"{what} cites no source")]


def test_k017_the_cells_of_a_comparison(handbook):
    what = "the compare cmp:divisions"
    assert msgs(handbook, ("| Age | not known | not known |", "| Age | not known | |")) == [
        ("K017", "fault", f"the cell 'Age', 'Meiosis' of {what} is empty")]
    assert msgs(handbook, ("| Divisions | One | Two |", "| Divisions | One | ? |")) == [
        ("K017", "fault", f"the cell 'Divisions', 'Meiosis' of {what} is empty")]
    assert msgs(handbook, ("| | Mitosis | Meiosis |", "| What | Mitosis | Meiosis |")) == [
        ("K017", "fault", f"the first cell of {what} is 'What'")]
    assert [m for _, _, m in msgs(handbook, ("| Divisions | One | Two |", "| Divisions | One |"))] == [
        f"the row 'Divisions' of {what} has 2 cells, and the first row has 3"]
    table = LIFE_TEXT[LIFE_TEXT.index("    | | Mitosis"):LIFE_TEXT.index("| Age | not known | not known |\n") + 32]
    assert msgs(handbook, (table, "    They differ.\n")) == [("K017", "fault", f"{what} has no table")]


def test_each_fault_has_a_hint_that_says_what_to_do(handbook):
    text = swap(('scope="the DNA of cells" ', ""), ("    2. New blocks", "    3. New blocks"),
                ("    *Control.* DNA of cells with only heavy nitrogen.\n\n", ""), ("=escherichia-coli", "=e-coli"),
                ("the blood [@euclid300]", "the blood"), (" Leave the plants as they were.", ""),
                ("data=apes ", "data=whales "), ("| Divisions | One | Two |", "| Divisions | One | |"))
    got = of(handbook({**BIO, LIFE: text}))
    assert {d.code for d in got} == {f"K01{n}" for n in range(8)}
    assert all(d.hint and d.path == LIFE and d.line > 1 for d in got), [d.msg for d in got if not d.hint]


def test_the_checks_of_a_translation(handbook):
    """bhb check --lang vi reads the names of the parts in Vietnamese, and I001 lets a scope change its words."""
    body = textwrap.dedent(LIFE_TEXT).split("---\n", 2)[2]
    vi = body
    for a, b in (("*Question.*", "*Câu hỏi.*"), ("*Method.*", "*Phương pháp.*"), ("*Control.*", "*Đối chứng.*"),
                 ("*Result.*", "*Kết quả.*"), ("*Rules out.*", "*Loại trừ.*"), ("*Open.*", "*Còn bỏ ngỏ.*"),
                 ('scope="the DNA of cells"', 'scope="DNA của tế bào"'),
                 ("Leave the plants as they were.", "Để nguyên các cây như lúc đầu.")):
        assert a in vi
        vi = vi.replace(a, b)
    root = handbook(BIO)
    md_of(root, "vi")                      # makes Vietnamese active
    path = os.path.join(root, LIFE.replace("content/", "i18n/vi/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)

    def put(text: str) -> list[tuple[str, str]]:
        en = open(os.path.join(root, LIFE), encoding="utf-8").read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"---\ntitle: Sự sống\nsource: {LIFE}\nsource_hash: {source_hash(en)}\ntranslator: t\n"
                    f"reviewed_by: \"\"\n---\n" + text)
        return [(d.code, d.msg) for d in check(Book(root, "vi")) if d.code.startswith((*CODES, "I001"))]
    assert put(vi) == []
    md = md_of(root, "vi")
    assert "[Đối chứng.]{.evpart" in md and "[Phạm vi: DNA của tế bào · Bằng chứng: " in md
    # a translated card has the Vietnamese name of the species and its Vietnamese place on the tree
    assert 'title="Sinh vật (vi khuẩn đường ruột)"' in md and "[*Escherichia coli* · một vi khuẩn · " in md
    got = put(vi.replace("*Đối chứng.*", "*Control.*"))
    assert [c for c, _ in got] == ["K012"] and "no control" in got[0][1]


@pytest.mark.parametrize("text, leaves, inner", [
    ("(a,b,c);", 3, []), ("((a:1,b:2)0.98:1,c);", 3, ["0.98"]),
    ("(('Homo sapiens',b)100[x],c)root;", 3, ["100", "root"])])
def test_newick(text, leaves, inner):
    got = evidence.newick(text)
    assert len(got[0]) == leaves and got[1] == inner


@pytest.mark.parametrize("text, why", [
    ("(a,b,c)", "does not end with ;"), ("((a,b),c;", "is not closed"), ("(a,b));", "closes nothing"),
    ("(a,,c);", "a branch has no name")])
def test_newick_faults(text, why):
    with pytest.raises(ValueError, match=re.escape(why)):
        evidence.newick(text)


# ------------------------------------------------------------------ the three outputs
@pytest.mark.skipif(not shutil.which("pandoc"), reason="pandoc is not installed")
def test_the_latex_of_the_blocks(handbook):
    root = handbook(BIO)
    assert main(["build", "--root", root, "--volume", "Y1", "--formats", "tex", "--version", "0.1.0",
                 "--date", "2026-12-14"]) == 0
    with open(os.path.join(root, "build", "Y1", "body.tex"), encoding="utf-8") as f:
        body = f.read()
    sty = open(os.path.join(os.path.dirname(__file__), "..", "tex", "biology.sty"), encoding="utf-8").read()
    for env in ENVS:
        assert body.count(f"\\begin{{{env}}}") == body.count(f"\\end{{{env}}}") == 1, env
        assert re.search(r"\\(newenvironment|bhbnewbox)\{" + env + r"\}", sty), env
    assert "\\bhbsthead{Principle 1.5 (One old strand).}" in body and "\\bhbevpart{Question.}" in body
    assert "\\begin{bhbmechanism}{Mechanism 1.6 (Copying)}" in body
    # a longtable cannot stand in a tcolorbox, so the comparison is an environment of its own
    assert body.index("\\begin{bhbcompare}") < body.index("\\begin{longtable}") < body.index("\\end{bhbcompare}")


@pytest.mark.skipif(not all(shutil.which(t) for t in ("pandoc", "tectonic", "pdfseparate", "pdftocairo", "pdftotext")),
                    reason="needs pandoc, tectonic and poppler")
@pytest.mark.parametrize("lang", ["en", "vi"])
def test_the_pdf_and_the_epub(handbook, lang):
    root = handbook(BIO)
    if lang == "vi":
        md_of(root, "vi")
    assert main(["build", "--root", root, "--volume", "Y1", "--formats", "pdf,epub", "--version", "0.1.0",
                 "--date", "2026-12-14"] + ([] if lang == "en" else ["--lang", lang])) == 0
    book = os.path.join(root, "build", "Y1-counting-0.1.0" + ("" if lang == "en" else "-vi"))
    text = subprocess.run(["pdftotext", book + ".pdf", "-"], capture_output=True, text=True).stdout
    for w in ("Principle 1.5", "MECHANISM 1.6", "EVIDENCE 1.7", "ORGANISM", "CASE 1.8", "FIELDWORK 1.9", "TREE 1.10",
              "Comparison 1.11", "Rules out.") if lang == "en" else \
            ("Nguyên lý 1.5", "CƠ CHẾ 1.6", "BẰNG CHỨNG 1.7", "SINH VẬT", "TRƯỜNG HỢP 1.8", "KHẢO SÁT THỰC ĐỊA 1.9",
             "CÂY PHÁT SINH CHỦNG LOẠI 1.10", "So sánh 1.11"):
        assert w in text, w
    with zipfile.ZipFile(book + ".epub") as z:
        html = "".join(z.read(n).decode("utf-8") for n in z.namelist() if n.endswith(".xhtml"))
        css = "".join(z.read(n).decode("utf-8") for n in z.namelist() if n.endswith(".css"))
    assert 'class="stmt principle"' in html and "div.stmt.principle" in css and 'class="evpart"' in html
    for kind in ("mechanism", "evidence", "organism", "case", "field", "tree", "compare"):
        assert f'class="box {kind}"' in html and f"div.box.{kind}" in css, kind


@pytest.mark.skipif(not shutil.which("pandoc"), reason="pandoc is not installed")
def test_the_web_page_of_the_blocks(handbook):
    html = reader.pandoc(md_of(handbook(BIO)))
    assert '<div id="prin-one-strand" class="stmt principle">' in html
    assert re.search(r'<div id="mech-copy" class="box mechanism">\s*<p><span class="box-title">Mechanism 1\.6 '
                     r'\(Copying\)</span></p>\s*<ol[^>]*>', html)
    assert '<span class="evpart">Control.</span>' in html
    assert re.search(r'<div id="cmp-divisions" class="box compare">.*?<table', html, re.S)
    assert "latex-" not in html


def test_the_sheet_of_the_web_page_uses_the_colours_of_the_site():
    """web/blocks.css has a rule for each kind and no colour of its own, so that the dark theme follows."""
    with open(os.path.join(os.path.dirname(__file__), "..", "web", "blocks.css"), encoding="utf-8") as f:
        css = re.sub(r"/\*.*?\*/", "", f.read(), flags=re.S)
    for name in (".stmt.principle", *(f".box.{k}" for k in ("mechanism", "evidence", "organism", "case", "field",
                                                            "tree", "compare")), ".evpart"):
        assert re.search(re.escape(name) + r"[^{}]*\{", css), name
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgb|hsl", css)
