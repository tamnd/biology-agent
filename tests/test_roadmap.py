"""Tests of `bhb roadmap` (bhb/roadmap.py) against the Python prototype of the plan.

testdata/roadmap-prototype/ has the tools/ folder of docs/plan/roadmap/ in tamnd/biology-handbook (catalogue.py,
catalogue.txt and regen.py), as it is. Each test makes a plan folder with them, runs the prototype and bhb on the same
files, and compares the outputs and the exit codes.

    uv run pytest tests/test_roadmap.py
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

import pytest

from bhb import roadmap
from bhb.__main__ import main

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTO = os.path.join(HERE, "testdata", "roadmap-prototype")
GEN = ["coverage", "graph", "paths", "phases"]       # the plan files with a generated block, as in the handbook


def block(cat: roadmap.Plan, v: dict, fields: list[str]) -> str:
    """The plan of the volume v in a shelf file, with all its parts."""
    code = v["code"]
    head = [f"code: {code}", f'title: "{v["title"]}"', f"slug: {roadmap.slug(v['title'])}", f"shelf: {code[0]}",
            f"level: {v['level']}"]
    head += [f"year: {v['year']}"] if "year" in v else []
    head += [f"grades: [{', '.join(map(str, v['grades']))}]"] if "grades" in v else []
    head += [f"{k}: [{', '.join(v[k])}]" for k in ("prereqs", "math3", "physics3")]
    named = ", ".join(f'"{x}"' for x in fields)
    head += [f"pages: {v['pages']}", f"fields: [{named}]", "status: planned"]
    parts = [*roadmap.PARTS]
    if v["level"] in ("graduate", "research"):
        head.append(f"state: {roadmap.STATE}")
        parts.append("Recent research")
    if code[0] == "S":
        parts += ["Wrong ideas", "For adults"]
    return (f"### {code} {v['title']}\n\n```yaml\n" + "\n".join(head) + "\n```\n\n"
            + "".join(f"**{p}.** The text.\n\n" for p in parts))


def make(root, fields=None, edit=None) -> str:
    """A plan folder in root: the prototype, a shelf file for each shelf, and the files with generated blocks.
    `fields(v)` gives the fields of a volume (default: all of them for a graduate or a research volume, else
    Ecology), and `edit(text)` changes the text of catalogue.txt."""
    plan = os.path.join(root, "docs", "plan", "roadmap")
    os.makedirs(os.path.join(plan, "tools"), exist_ok=True)
    for name in ("catalogue.py", "catalogue.txt", "regen.py"):
        shutil.copy(os.path.join(PROTO, name), os.path.join(plan, "tools", name))
    if edit:
        p = os.path.join(plan, "tools", "catalogue.txt")
        with open(p, encoding="utf-8") as f:
            text = edit(f.read())
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
    cat = roadmap.Plan(plan)
    every = cat.fields
    fields = fields or (lambda v: every if v["level"] in ("graduate", "research") else ["Ecology"])
    for sh, name in cat.files.items():
        with open(os.path.join(plan, name), "w", encoding="utf-8") as f:
            f.write(f"# {cat.shelves[sh]}\n\n")
            for v in cat.vols:
                if v["code"][0] == sh:
                    f.write(block(cat, v, fields(v)))
    for name in GEN:
        with open(os.path.join(plan, f"{name}.md"), "w", encoding="utf-8") as f:
            f.write(f"# {name.capitalize()}\n\nThe text.\n\n<!-- gen:{name} -->\nold\n<!-- /gen -->\n\nThe end.\n")
    with open(os.path.join(plan, "volumes.md"), "w", encoding="utf-8") as f:
        f.write("# All volumes\n")
    return plan


def proto(plan: str, *args: str, script: str = "catalogue.py") -> tuple[str, int]:
    r = subprocess.run([sys.executable, os.path.join(plan, "tools", script), *args], capture_output=True,
                       text=True, timeout=120)
    text = r.stdout.replace("(set MATH3_ROADMAP)", "(set BHB_ROADMAP)")        # the variables of bhb
    return text.replace("(set PHYSICS3_ROADMAP)", "(set BHB_PHYSICS_ROADMAP)"), r.returncode


def proto_check(plan: str) -> tuple[str, int]:
    """What the prototype prints, one after the other, and 1 when one fails."""
    outs = [*(proto(plan, c) for c in ("check", "blocks", "coverage")), proto(plan, "--check", script="regen.py")]
    return "".join(o for o, _ in outs), 1 if any(c for _, c in outs) else 0


def bhb(capsys, *args: str) -> tuple[str, int]:
    capsys.readouterr()
    code = main(["roadmap", *args])
    return capsys.readouterr().out, code


@pytest.fixture(autouse=True)
def _no_siblings(monkeypatch, tmp_path_factory):
    none = str(tmp_path_factory.mktemp("m3") / "none.yaml")
    for name in ("BHB_ROADMAP", "BHB_PHYSICS_ROADMAP", "MATH3_ROADMAP", "PHYSICS3_ROADMAP"):
        monkeypatch.setenv(name, none)          # the last two are the variables of the prototype


def test_the_same_output_as_the_prototype(tmp_path, capsys):
    plan = make(tmp_path)
    want = proto_check(plan)
    assert want[1] == 1 and want[0].endswith("stale: volumes.md, coverage.md, graph.md, paths.md, phases.md\n")
    assert bhb(capsys, "check", "--plan", plan) == want
    assert bhb(capsys, "check", "--root", str(tmp_path)) == want


def test_regen_writes_what_the_prototype_writes(tmp_path, capsys):
    plan = make(tmp_path / "a")
    other = make(tmp_path / "b")
    assert bhb(capsys, "regen", "--plan", plan) == (
        "updated: volumes.md, coverage.md, graph.md, paths.md, phases.md\n", 0)
    assert proto(other, script="regen.py")[1] == 0
    for name in ["volumes", *GEN]:
        a = open(os.path.join(plan, f"{name}.md"), encoding="utf-8").read()
        assert a == open(os.path.join(other, f"{name}.md"), encoding="utf-8").read(), name
        assert "The end." in a or name == "volumes"
    out, code = proto_check(plan)
    assert (out, code) == bhb(capsys, "check", "--plan", plan)
    assert code == 0 and out.startswith("ok\n260 volumes 97800 pages\nCounter({") and out.endswith("stale: none\n")
    assert bhb(capsys, "regen", "--plan", plan) == ("updated: none\n", 0)


@pytest.mark.parametrize("cmd", roadmap.CMDS)
def test_each_command_prints_what_the_prototype_prints(tmp_path, capsys, cmd):
    plan = make(tmp_path)
    assert bhb(capsys, "print", cmd, "--plan", plan) == proto(plan, cmd)


def data_line(code: str, change):
    """An edit of catalogue.txt: change(fields) on the line of the volume code."""
    def edit(text: str) -> str:
        m = re.search(rf"^{code}\|.*$", text, re.M)
        return text[:m.start()] + "|".join(change(m.group(0).split("|"))) + text[m.end():]
    return edit


def setf(i: int, value: str):
    return lambda f: f[:i] + [value] + f[i + 1:]


@pytest.mark.parametrize("edit, fault", [
    (data_line("S3", setf(5, "S1,S99")), "S3: unknown S99"),
    (data_line("S5", setf(5, "S3,S4,S9")), "S5: S9 higher level"),
    (data_line("F1", setf(5, "C1,F5")), "F1: F5 later year"),
    (data_line("S8", setf(5, "S5,S6,S3")), "S8: S3 redundant"),
    (data_line("S16", setf(7, "math3:S9")), "S16: math3:S9 in the wrong field"),
    (lambda t: t.replace("S2|My Body|elementary|1,2|130|||\n", "S2|My Body|elementary|1,2|130|||\n" * 2),
     "duplicate code"),
])
def test_the_faults_of_the_catalogue(tmp_path, capsys, edit, fault):
    plan = make(tmp_path, edit=edit)
    want = proto(plan, "check")
    assert want[1] == 1 and fault in want[0].split("\n")
    assert bhb(capsys, "print", "check", "--plan", plan) == want


def test_a_cycle(tmp_path, capsys):
    """The prototype finds the cycle; its reading order would run for ever, and bhb stops."""
    plan = make(tmp_path, edit=data_line("S1", setf(5, "S3")))
    want = proto(plan, "check")
    assert want[1] == 1 and "cycle S1->S3->S1" in want[0]
    assert bhb(capsys, "print", "check", "--plan", plan) == want
    out, code = bhb(capsys, "check", "--plan", plan)
    assert code == 1 and out.startswith(want[0])


def test_the_codes_of_the_siblings(tmp_path, capsys, monkeypatch):
    m3, p3 = tmp_path / "math3.yaml", tmp_path / "physics3.yaml"
    m3.write_text("volumes:\n  - code: S13\n    level: elementary\n  - code: S22\n    level: graduate\n",
                  encoding="utf-8")
    p3.write_text("volumes:\n  - code: S9\n    level: research\n", encoding="utf-8")
    for name, path in (("BHB_ROADMAP", m3), ("MATH3_ROADMAP", m3), ("BHB_PHYSICS_ROADMAP", p3),
                       ("PHYSICS3_ROADMAP", p3)):
        monkeypatch.setenv(name, str(path))
    plan = make(tmp_path)
    want = proto(plan, "check")
    lines = want[0].split("\n")
    assert "F4: math3:S22 higher level" in lines and "S16: math3:S15 not in Math 3.0" in lines
    assert "S16: physics3:S9 higher level" in lines and "F1: physics3:F1 not in Physics 3.0" in lines
    assert "S13: math3:S13 not in Math 3.0" not in lines and "codes not checked" not in want[0]
    assert bhb(capsys, "print", "check", "--plan", plan) == want
    monkeypatch.delenv("BHB_ROADMAP")
    monkeypatch.setenv("HOME", str(tmp_path / "home"))       # bhb reads BHB_ROADMAP, not MATH3_ROADMAP
    out, _ = bhb(capsys, "print", "check", "--plan", plan)
    assert "math3 codes not checked: no roadmap.yaml of math3-handbook (set BHB_ROADMAP)" in out


def test_the_faults_of_the_coverage(tmp_path, capsys):
    plan = make(tmp_path, fields=lambda v: ["Ecology", "Zoology"] if v["level"] == "graduate" else
                ["Ecology"] if v["code"] != "X3" else [])
    want = proto(plan, "coverage")
    assert want[1] == 1 and "Volumes without fields: X3." in want[0]
    assert "Fields without a graduate or a research volume: Animal Behavior and Cognition;" in want[0]
    assert bhb(capsys, "print", "coverage", "--plan", plan) == want


@pytest.mark.parametrize("old, new, fault", [
    ("### S9 Cells\n", "### S9 The Cell\n", "S-school.md S9: heading 'The Cell'"),
    ("### S9 Cells\n", "### S99 Cells\n", "S-school.md S99: not in the catalogue"),
    ("### S9 Cells\n", "### S8 Cells\n", "S-school.md S8: second block"),
    ("pages: 230\n", "pages: 231\n", "S-school.md S9: pages is '231', want '230'"),
    ('fields: ["Ecology"]', "fields: []", "S-school.md S1: no fields"),
    ('fields: ["Ecology"]', 'fields: ["Magic"]', "S-school.md S1: unknown field 'Magic'"),
    ("**Wrong ideas.** ", "", "S-school.md S1: no part 'Wrong ideas'"),
    ("**Links.** The text.", "**Links.** After S2, S98 and math3:S77.",
     "S-school.md S1: names S98, which is not in the catalogue"),
    ("**Labs.** The text.", "**Labs.** The text \u2014 more.", "S-school.md S1: em or en dash"),
])
def test_the_faults_of_the_blocks(tmp_path, capsys, old, new, fault):
    plan = make(tmp_path)
    path = os.path.join(plan, "S-school.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    assert old in text
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.replace(old, new, 1))
    want = proto(plan, "blocks")
    assert want[1] == 1 and fault in want[0].split("\n")
    assert bhb(capsys, "print", "blocks", "--plan", plan) == want


def test_the_command_line(tmp_path, capsys):
    assert main(["roadmap", "check", "--plan", str(tmp_path)]) == 1
    assert "bhb roadmap: no catalogue" in capsys.readouterr().err
    plan = make(tmp_path)
    assert main(["roadmap", "print", "--plan", plan]) == 2
    assert "give one of check, yaml" in capsys.readouterr().err
    tools = tmp_path / "docs" / "plan" / "roadmap" / "tools"
    (tools / "catalogue.txt").write_text("S1|Living Things\n", encoding="utf-8")
    assert main(["roadmap", "check", "--plan", plan]) == 1
    assert "line 1 of catalogue.txt is not code|title|level" in capsys.readouterr().err
    (tools / "catalogue.py").write_text("DATA = ''\n", encoding="utf-8")
    assert main(["roadmap", "check", "--plan", plan]) == 1
    assert "has no SHELVES, SUBJECTS, FILES, FIELDS, BRANCHES, PATHS" in capsys.readouterr().err
