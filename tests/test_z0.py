"""Tests of the test volume Z0 in testdata/handbook: it uses each form of the content format, it checks clean, and it
builds to a PDF.

    uv run pytest tests/test_z0.py
"""

from __future__ import annotations

import glob
import os
import re
import shutil
import subprocess

import pytest

from bhb.__main__ import main
from bhb.book import Book
from bhb.check import check
from bhb.md import KINDS, NOTES

ROOT = os.path.join(os.path.dirname(__file__), "..", "testdata", "handbook")
VOL = os.path.join(ROOT, "content", "Z0-even-and-odd")


def text() -> str:
    out = []
    for p in sorted(glob.glob(os.path.join(VOL, "**", "*.md"), recursive=True)):
        with open(p, encoding="utf-8") as f:
            out.append(f.read())
    return "\n".join(out)


def test_z0_uses_each_form():
    t = text()
    for kind in KINDS:
        if kind == "state":     # a state is only for research volumes (K005); test_blocks.py tests it
            continue
        assert re.search(rf"^::: {kind}\b", t, re.M), kind
    for who in NOTES:
        assert f"::: note {{for={who}}}" in t, who
    forms = {
        "a statement with no Lean tie": r'\{lean="none: [^"]+"\}',
        "a problem of each level": r"level=1\b[\s\S]*level=2\b[\s\S]*level=3\b",
        "a problem with a source": r"\{level=\d [^}]*source=",
        "an exercise marked lean and compute": r"lean=yes[\s\S]*compute=yes|compute=yes[\s\S]*lean=yes",
        "a numbered equation": r"\$\$ \{#eq:[a-z0-9-]+\}",
        "a subsection with a label": r"^### .+ \{#sec:[a-z0-9-]+\}$",
        "an index mark": r"\[[^\]]+\]\{\.idx\}",
        "an index mark with a subentry": r'\[[^\]]+\]\{\.idx sub="[^"]+"\}',
        "a citation with a place": r"\[@[a-z0-9]+, [^\]]+\]",
        "a citation of two works": r"\[@[a-z0-9]+; @[a-z0-9]+\]",
        "a concept": r"\[\[[a-z0-9-]+\]\]",
        "a concept with its own text": r"\[\[[a-z0-9-]+\|[^\]]+\]\]",
        "a forward concept": r"\[\[[a-z0-9-]+>",
        "a bold term": r"\*\*[a-z ]+\*\*",
        "a reference with a part": r"@[a-z]+:[a-z0-9-]+\[",
        "a reference to a section": r"@sec:[a-z0-9-]+",
        "a reference to an equation": r"@eq:[a-z0-9-]+",
        "a reference to a figure": r"@fig:[a-z0-9-]+",
        "a code block": r"^```text$",
        "a Go listing of a region of examples/": r"^```go file=examples/Z0/\S+\.go region=[a-z]+$",
        "a table": r"^\| --- \|",
        "a block quote": r"^> ",
        "an algorithm with a comment": r"^\d+\. \| .+ ▷ ",
        "a macro with an argument": r"\\sq\{",
        "a law with its evidence": r"^::: law law:\S+ \(.+\) \{evidence=xp:\S+,lab:",
        "a home lab with a safety block": r"^::: lab .*kind=home[^\n]*\n(?:(?!^:::$).*\n)*::: safety$",
        "an activity with an adult": r"^::: lab .*kind=activity[^}]*adult=true",
        "a species": r"(?<!\*)\*[A-Z][a-z]+ [a-z]+\*(?!\*)",
        "a species in its short form": r"(?<!\*)\*[A-Z]\. [a-z]+\*(?!\*)",
        "a gene symbol": r"(?<!\*)\*[a-z]{3}[A-Z]\*(?!\*)",
        "a measured number": r"\\num\{[a-z0-9-]+\}",
        "a measured number with its range": r"\\num\[(?:range|full)\]\{[a-z0-9-]+\}",
        "a simulation": r"^::: simulation sim:\S+ \(.+\) \{sim=[a-z0-9-]+[ }]",
        "a simulation with a moving figure": r"^::: simulation sim:\S+ \(.+\) \{sim=[a-z0-9-]+ interactive=[\w-]+\}",
        "a principle with its scope and its evidence":
            r'^::: principle prin:\S+ \(.+\) \{scope="[^"]+" evidence=ev:\S+\}$',
        "a mechanism with numbered steps": r"^::: mechanism mech:\S+ \(.+\)\n1\. .+\n2\. ",
        "evidence with its control": r"^::: evidence ev:[^\n]*\n(?:(?!^:::$).*\n)*\*Control\.\* ",
        "a card of a species": r"^::: organism org:\S+ \{organism=[a-z-]+ fig=fig:\S+\}$",
        "a field activity with a safety block": r"^::: field field:.*hazard=\d[^\n]*\n(?:(?!^:::$).*\n)*::: safety$",
        "a tree with its data and its figure": r"^::: tree tree:\S+ \(.+\) \{data=[a-z-]+ fig=fig:\S+\}$",
        "a comparison with an empty first cell": r"^::: compare cmp:\S+ \(.+\)\n\| \| ",
    }
    missing = [name for name, rx in forms.items() if not re.search(rx, t, re.M)]
    assert not missing, missing
    assert glob.glob(os.path.join(VOL, "00-front", "*.md")) and glob.glob(os.path.join(VOL, "99-back", "*.md"))
    assert os.path.exists(os.path.join(ROOT, "lean", "book.json"))
    assert len(glob.glob(os.path.join(ROOT, "figs", "Z0", "*.py"))) == 7
    assert os.path.exists(os.path.join(ROOT, "sims", "Z0", "fall", "main.go"))


@pytest.mark.skipif(not shutil.which("go"), reason="go is not installed")
def test_z0_simulations_pass_their_tests(tmp_path):
    """The programs of the simulations of Z0 build, and their tests pass (the format asks it, K008 will check it)."""
    env = dict(os.environ, GOCACHE=str(tmp_path / "gocache"), GOTOOLCHAIN="local")
    out = subprocess.run(["go", "test", "./..."], cwd=os.path.join(ROOT, "sims"), capture_output=True, text=True,
                         env=env)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "ok  \tgithub.com/tamnd/biology-handbook/sims/Z0/fall" in out.stdout


def test_z0_checks_clean():
    d = check(Book(ROOT))
    found = [f"{x.path}:{x.line}: {x.code} {x.msg}" for x in d]
    assert not found, "\n".join(found)


def test_z0_check_command(capsys):
    assert main(["check", "--root", ROOT]) == 0
    assert "0 faults, 0 warnings" in capsys.readouterr().err


@pytest.mark.skipif(not all(shutil.which(t) for t in ("pandoc", "tectonic", "pdfseparate", "pdftocairo")),
                    reason="needs pandoc, tectonic and poppler")
def test_z0_builds_a_pdf(tmp_path):
    root = str(tmp_path / "handbook")
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns("build", ".cache"))
    assert main(["build", "--root", root, "--volume", "Z0", "--formats", "pdf", "--version", "0.1.0",
                 "--date", "2026-12-14"]) == 0
    pdf = os.path.join(root, "build", "Z0-even-and-odd-0.1.0.pdf")
    assert os.path.getsize(pdf) > 50_000
    with open(pdf, "rb") as f:
        assert f.read(5) == b"%PDF-"
    # the contents have their heading (and it runs over their second page), but they do not list themselves
    if shutil.which("pdftotext"):
        text = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
        page = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
        assert re.search(r"^\f?Contents$", page, re.M) and not re.search(r"Contents[ ⋅.]+[ivx\d]", page)
        # the Go listing is code under the name of its file, not a run of text
        assert re.search(r"examples/Z0/oddsum/oddsum\.go\s+s := 0\nfor k := 1; k <= n; k\+\+ \{", text)
        # a URL with ~ prints as it is, and the journal of an article is printed
        assert "https://mathcs.clarku.edu/~djoyce/java/elements/bookIX/bookIX.html" in text
        assert re.search(r"The American\s+Mathematical Monthly 97\(2\), 144, 1990", text)
