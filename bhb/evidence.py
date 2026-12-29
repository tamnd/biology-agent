"""The biology blocks of the content format, and their checks (K010 to K017).

    ::: principle prin:dna-copies-half (Each new helix keeps one old strand) {scope="all cells" evidence=ev:heavy-dna}
    ::: mechanism mech:stoma-opens (How a pore of a leaf opens)
    ::: evidence ev:heavy-dna (Does the old helix stay whole?)
    ::: organism org:e-coli {organism=escherichia-coli fig=fig:e-coli-photo}
    ::: case case:royal-haemophilia (A family whose blood did not clot)
    ::: field field:daisies (Count the flowers of a meadow) {hazard=1 minutes=60 season=spring replicates=10}
    ::: tree tree:great-apes (People and the great apes) {data=great-apes fig=fig:great-apes-tree}
    ::: compare cmp:mitosis-meiosis (Two ways to divide)

Each kind but the organism has a number from the counter of the statements. md.py reads the blocks and writes their
heads; blocks.py keeps the record of each block. This module has the checks that need the text of the block or the
files of the handbook:

- K010: a principle has `scope="..."` (fault). Its `evidence=` names an evidence block or a data lab (fault for a label
  of another kind or no label; a warning with no `evidence=`, because the evidence may come later).
- K011: a mechanism has two or more steps, numbered 1, 2, 3 in order, and a figure strip in the block (fault). The
  program of the strip has the line `PANELS = 4`, and the number is the number of steps (fault; a warning with no such
  line).
- K012 (fault): an evidence block has its six parts in order: question, method, control, result, what it rules out and
  what stays open. The third part may be an observation, with the reason why no control was possible. It cites a source.
- K013 (fault): an organism card names a species of `organisms.yaml`, and its `fig=` names a figure.
- K014 (fault): a case cites a source. In a volume of shelf H it says that it is not medical advice.
- K015 (warning): a field activity says how the reader leaves the place as it was. Its safety block is H001 (safety.py).
- K016 (fault): a tree has a file in the Newick form in `data/<code>/<name>/extract/`, cites its source, and has the
  support of its branches in the file or in the text.
- K017 (fault): a comparison has a table with an empty first cell, two or more things side by side, and a text in each
  cell.

The words that a check looks for (the names of the parts, "not medical advice") are in bhb/i18n/<lang>/strings.yaml, so
that `bhb check --lang vi` checks the Vietnamese text with Vietnamese words.
"""

from __future__ import annotations

import ast
import functools
import glob
import os
import re
from dataclasses import dataclass, field

from . import fastyaml as yaml
from .blocks import NO, YES, Block, listed
from .diag import Diags

PARTS = ("question", "method", "control", "result", "rules_out", "open")     # of an evidence block, in order
SEASONS = ("spring", "summer", "autumn", "winter", "any")
PEOPLE = ("none", "self", "others")
HAZARDS = ("0", "1", "2", "3")
STEPS = (3, 8)                                      # the panels of a strip (42-figures-and-code.md of the plan)
EMPTY = ("", "-", "--", "\u2013", "\u2014", "?", "...", "\u2026", "n/a", "N/A")     # marks that are no answer
_PART = re.compile(r"^\*([^*\n]+)\.\*(?=\s|$)")
_STEP = re.compile(r"^(\d+)[.)]\s+(.*)$")
_RULE = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
_BAR = re.compile(r"(?<!\\)\|")


# ------------------------------------------------------------------ the words of a language
@functools.cache
def _strings(lang: str, root: str):
    from .strings import Strings
    return Strings(lang, root=root)


def part(ln: str, lang: str, root: str) -> tuple[str, str, int]:
    """The part of an evidence block that starts on the line: its key (question, observation, ...), its name as the
    text has it, and where its text starts; ("", "", 0) for another line."""
    m = _PART.match(ln)
    if not m:
        return "", "", 0
    s = _strings(lang, root)
    name = " ".join(m[1].split()).lower()
    key = next((k for k in (*PARTS, "observation") if s(f"evidence.{k}").lower() == name), "")
    return (key, m[1], m.end()) if key else ("", "", 0)


# ------------------------------------------------------------------ organisms.yaml
@dataclass(frozen=True)
class Organism:
    """What a card prints of an entry of organisms.yaml."""
    id: str
    name: str                       # Escherichia coli
    names: dict = field(default_factory=dict, hash=False)     # the common name by language
    places: dict = field(default_factory=dict, hash=False)    # the place on the tree by language
    taxid: str = ""                 # the number of the NCBI Taxonomy

    def common(self, lang: str) -> str:
        return str(self.names.get(lang) or self.names.get("en") or "")

    def place(self, lang: str) -> str:
        return str(self.places.get(lang) or self.places.get("en") or "")


def organisms(root: str) -> dict[str, Organism]:
    path = os.path.join(root, "organisms.yaml")
    try:
        return _organisms(path, os.stat(path).st_mtime_ns)
    except OSError:
        return {}


@functools.cache
def _organisms(path: str, _mtime: int) -> dict[str, Organism]:
    """The entries that the card can print. The schema of the file is checked in the registry, not here, so an entry
    that is not well formed is left out."""
    try:
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError:
        return {}

    def words(x) -> dict:
        return x if isinstance(x, dict) else {"en": x} if x else {}
    rows = data if isinstance(data, list) else [{"id": k, **v} for k, v in data.items() if isinstance(v, dict)] \
        if isinstance(data, dict) else []
    return {str(e["id"]): Organism(str(e["id"]), str(e["name"]), words(e.get("common")), words(e.get("place")),
                                   str(e.get("taxid") or ""))
            for e in rows if isinstance(e, dict) and e.get("id") and e.get("name")}


def organism(root: str, name: str) -> Organism | None:
    return organisms(root).get(name)


# ------------------------------------------------------------------ the attributes of a field activity and a lab
def activity(a: dict, kind: str, s, text=str) -> tuple[list[str], list[tuple[str, str]]]:
    """The words of the line under the title of a field activity or a lab, and its bad attributes as (message, hint).
    s gives the strings of the book, and text converts the words of the writer."""
    what = "a field activity" if kind == "field" else f"a {kind}"
    parts, bad = [], []
    for key, allowed in (("hazard", HAZARDS), ("season", SEASONS), ("people", PEOPLE)):
        v = a.get(key)
        if v is None:
            continue
        if v not in allowed:
            bad.append((f"{key}={v} of {what} is not one of {', '.join(allowed)}", f"as {{{key}={allowed[1]}}}"))
        elif not (key == "season" and v == "any") and not (key == "people" and v == "none"):
            parts.append(s("lab.hazard", number=v) if key == "hazard" else s(f"{key}.{v}"))
    for key in ("minutes", "days", "replicates"):
        v = a.get(key)
        if v is None:
            continue
        if not (v.isdigit() and int(v) > 0):
            bad.append((f"{key}={v} of {what} is not a whole number above 0", f"as {{{key}=10}}"))
        else:
            parts.append(s(f"lab.{key}", n=int(v)))
    adult = a.get("adult", "")
    if adult and adult not in YES + NO:
        bad.append((f"adult= of {what} is true or false, not {adult}", ""))
    elif adult in YES:
        parts.append(s("lab.adult"))
    if a.get("control", "").strip():
        parts.append(s("lab.control", text=text(a["control"].strip())))
    return parts, bad


# ------------------------------------------------------------------ the files that a block names
def panels(root: str, code: str, prog: str) -> int | None:
    """The number of panels of a strip: the line `PANELS = 4` of its program, read without running it. In a program
    with more than one figure, PANELS = {"name": 4, ...}."""
    from .figs import programs
    path = os.path.join(root, "figs", code, prog + ".py")
    if not os.path.exists(path):
        path = next((p.path for p in programs(root, code) if p.name == prog), "")
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
    except SyntaxError:
        return None
    for x in tree.body:
        if isinstance(x, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PANELS" for t in x.targets):
            try:
                v = ast.literal_eval(x.value)
            except ValueError:
                return None
            v = v.get(prog) if isinstance(v, dict) else v
            return v if isinstance(v, int) else None
    return None


_TOKEN = re.compile(r"\s*(?:(\[[^\]]*\])|([(),;])|(:)\s*([-+0-9.eE]+)|'((?:[^']|'')*)'|([^\s(),:;\[\]']+))")


def newick(text: str) -> tuple[list[str], list[str]]:
    """The leaves of a tree in the Newick form and the labels of its inner nodes, as the support of the branches.
    ValueError says what is wrong."""
    leaves: list[str] = []
    inner: list[str] = []
    depth, pos, before, text = 0, 0, "", text.strip()
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            raise ValueError(f"the text {text[pos:pos + 12]!r} is not of the Newick form")
        pos = m.end()
        comment, sign, length, _, quoted, word = m.groups()
        if comment or length:
            continue
        if sign:
            if sign in ",)" and before in ("(", ","):
                raise ValueError("a branch has no name")
            depth += {"(": 1, ")": -1}.get(sign, 0)
            if depth < 0:
                raise ValueError("a bracket ) closes nothing")
            before = sign
            if sign == ";":
                break
            continue
        name = quoted if quoted is not None else word
        (inner if before == ")" else leaves).append(name)
        before = "name"
    if depth:
        raise ValueError("a bracket ( is not closed")
    if before != ";":
        raise ValueError("the tree does not end with ;")
    return leaves, inner


def _number(s: str) -> bool:
    try:
        return float(s) >= 0
    except ValueError:
        return False


# ------------------------------------------------------------------ the checks
def _lines(b: Block) -> list[str]:
    """The lines of the block without the lines that open or close a block."""
    return [ln for ln in b.src if not ln.lstrip().startswith(":::")]


def _prose(b: Block) -> str:
    return " ".join(" ".join(_lines(b)).split()).lower()


def _what(b: Block) -> str:
    return f"the {b.kind} {b.label}" if b.label else f"a {b.kind} with no label"


def check_volume(book, v, conv, diags: Diags):
    """K010 to K017 for the volume v, from what the converter read."""
    labs = {b.label: b.attrs.get("kind", "") for b in conv.blocks if b.kind == "lab"}
    for b in conv.blocks:
        def fault(code: str, msg: str, hint: str = "", b=b):
            diags.fault(b.path, b.line, 1, code, msg, hint)

        def warn(code: str, msg: str, hint: str = "", b=b):
            diags.warn(b.path, b.line, 1, code, msg, hint)
        if b.kind == "principle":
            _principle(b, book.state.labels, labs, fault, warn)
        elif b.kind == "mechanism":
            _mechanism(b, book.root, v.code, fault, warn)
        elif b.kind == "evidence":
            _evidence(b, book.root, fault)
        elif b.kind == "organism":
            _organism(b, book, fault)
        elif b.kind == "case":
            _case(b, book.root, v.code, fault)
        elif b.kind == "field":
            _field(b, book.root, warn)
        elif b.kind == "tree":
            _tree(b, book, v.code, fault)
        elif b.kind == "compare":
            _compare(b, book.root, fault)


def _principle(b: Block, labels: dict, labs: dict, fault, warn):
    what = _what(b)
    if not b.attrs.get("scope", "").strip():
        fault("K010", f"{what} has no scope", "say for which living things it holds, as "
              "{scope=\"cells of bacteria, archaea and eukaryotes\"}, and name the known exceptions in the text")
    ev = listed(b.attrs.get("evidence", ""))
    if not ev:
        warn("K010", f"{what} names no evidence", "add {evidence=ev:...} or {evidence=lab:...}: the evidence block or "
             "the data lab that tests it")
    for e in ev:
        if e.split(":")[0] not in ("ev", "lab"):
            fault("K010", f"the evidence {e} of {what} is not an evidence block or a data lab",
                  "name a label ev:... or lab:...")
        elif e not in labels:
            fault("K010", f"the evidence {e} of {what} names no label")
        elif labs.get(e, "data") != "data":
            fault("K010", f"the evidence {e} of {what} is a lab with kind={labs[e]}, not a data lab",
                  "a principle needs an evidence block or a lab with kind=data; one lab at home does not test it")


def _mechanism(b: Block, root: str, code: str, fault, warn):
    what = _what(b)
    steps = [(int(m[1]), m[2].strip()) for ln in b.src if (m := _STEP.match(ln))]
    n = len(steps)
    if n < 2:
        fault("K011", f"{what} has {'one step' if n else 'no numbered steps'}", "write each step on a line of its own, "
              "as 1. ..., 2. ..., and say what moves, what changes and what drives it")
    elif [k for k, _ in steps] != list(range(1, n + 1)):
        fault("K011", f"the steps of {what} have the numbers {', '.join(str(k) for k, _ in steps)}",
              f"number them from 1 to {n} in order: the book prints them so, and the panels of the strip have the "
              "same numbers")
    if not b.figures:
        fault("K011", f"{what} has no figure strip", "put a ::: figure block in it, after the steps, with one panel "
              "for each step")
    for prog in b.figures[:1]:
        got = panels(root, code, prog)
        if got is None:
            warn("K011", f"the strip {prog} of {what} does not say how many panels it has",
                 f"add the line PANELS = {max(n, STEPS[0])} to its program in figs/{code}/, and draw that many panels")
        elif n >= 2 and got != n:
            fault("K011", f"{what} has {n} steps, and its strip {prog} has {got} panels",
                  "give each step one panel with the same number: change the steps, or change PANELS and the drawing")


def _evidence(b: Block, root: str, fault):
    what, s = _what(b), _strings(b.lang, root)
    found: list[tuple[str, list[str]]] = []
    for ln in _lines(b):
        key, _, at = part(ln, b.lang, root)
        if key:
            found.append((key, [ln[at:]]))
        elif found:
            found[-1][1].append(ln)
    name = {k: s(f"evidence.{k}") for k in (*PARTS, "observation")}
    keys = ["control" if k == "observation" else k for k, _ in found]
    for k in PARTS:
        if k in keys:
            continue
        if k == "control":
            fault("K012", f"{what} has no control", f"add a paragraph that starts with *{name['control']}.* and says "
                  f"what was compared with what; when no control was possible, start it with *{name['observation']}.* "
                  "and give the reason")
        else:
            fault("K012", f"{what} has no part *{name[k]}.*", f"add a paragraph that starts with *{name[k]}.*")
    if len(set(keys)) < len(keys):
        twice = next(k for k in keys if keys.count(k) > 1)
        fault("K012", f"{what} has the part *{name[twice]}.* more than once", "write each part once")
    elif keys != [k for k in PARTS if k in keys]:
        fault("K012", f"the parts of {what} are not in order",
              "the order is " + ", ".join(f"*{name[k]}.*" for k in PARTS))
    for k, text in found:
        if not " ".join(text).strip():
            fault("K012", f"the part *{name[k]}.* of {what} is empty", "write what the study did or found")
    if not b.cites:
        fault("K012", f"{what} cites no source", "cite the paper that gives the result, as [@meselson1958]")


def _organism(b: Block, book, fault):
    what = _what(b)
    name = b.attrs.get("organism", "")
    if not name:
        fault("K013", f"{what} names no species", "add the id of the species, as {organism=escherichia-coli}")
    elif name not in organisms(book.root):
        fault("K013", f"the species {name} of {what} is not in organisms.yaml",
              "add the species to organisms.yaml, with its names and its taxonomy number, or correct the id")
    _figures(b, book, "K013", fault)
    if not _prose(b):
        fault("K013", f"{what} has no text", "give its size, its genome, its home and why biologists study it")


def _figures(b: Block, book, code: str, fault):
    """The label of fig= names a figure."""
    for f in listed(b.attrs.get("fig", "")):
        lab = book.state.labels.get(f)
        if lab is None or lab.kind != "figure":
            fault(code, f"fig={f} of {_what(b)} names no figure", "name the label of a ::: figure block, as "
                  "{fig=fig:e-coli-photo}, not the program of the figure")


def _case(b: Block, root: str, code: str, fault):
    what = _what(b)
    if not b.cites:
        fault("K014", f"{what} cites no source", "tell only a story that is published, and cite it, as [@rogaev2009]")
    s = _strings(b.lang, root)
    if code[:1] == "H" and s("case.not_advice").lower() not in _prose(b):
        fault("K014", f"{what} is in a health volume and does not say that it is not medical advice",
              f"end it with the sentence \"{s('case.note')}\"")


def _field(b: Block, root: str, warn):
    words = [w.strip().lower() for w in _strings(b.lang, root)("field.leave").split(",")]
    text = _prose(b)
    if not any(re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text) for w in words):
        warn("K015", f"{_what(b)} does not say how the reader leaves the place as it was",
             f"add a sentence on it; the check looks for one of the words {', '.join(words)}")


def _tree(b: Block, book, code: str, fault):
    what, s = _what(b), _strings(b.lang, book.root)
    name = b.attrs.get("data", "")
    support = False
    if not name:
        fault("K016", f"{what} names no tree file", "add the name of its folder in data/, as {data=great-apes}")
    else:
        folder = f"data/{code}/{name}/extract"
        files = sorted(f for e in ("nwk", "newick", "tre")
                       for f in glob.glob(os.path.join(book.root, *folder.split("/"), f"*.{e}")))
        if not files:
            fault("K016", f"the tree file of {what} does not exist: {folder}/ has no file *.nwk",
                  "put the tree there in the Newick form, with the source of the data in the folder")
        for p in files:
            rel = f"{folder}/{os.path.basename(p)}"
            try:
                with open(p, encoding="utf-8") as f:
                    leaves, inner = newick(f.read())
            except ValueError as e:
                fault("K016", f"the tree file {rel} of {what} cannot be read: {e}",
                      "write one tree in the Newick form, as ((a:1,b:1)0.99:2,c:3);")
                continue
            if len(leaves) < 3:
                fault("K016", f"the tree file {rel} of {what} has {len(leaves)} leaves", "a tree has three or more")
            support = support or any(_number(x) for x in inner)
    if not support and s("tree.support").lower() not in _prose(b):
        fault("K016", f"{what} does not say how sure its branches are",
              f"write the support values into the tree file, or say with the word \"{s('tree.support')}\" in the text "
              "where they are or that there are none")
    if not b.cites:
        fault("K016", f"{what} cites no source", "cite the study that made the tree, as [@perelman2011]")
    _figures(b, book, "K016", fault)


def _cells(ln: str) -> list[str]:
    s = ln.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip() for c in _BAR.split(s)]


def _compare(b: Block, root: str, fault):
    what, unknown = _what(b), _strings(b.lang, root)("compare.unknown")
    rows = [ln for ln in b.src if ln.lstrip().startswith("|")]
    if len(rows) < 3 or not _RULE.match(rows[1]):
        fault("K017", f"{what} has no table", "write a table: the things to compare in the first row after an empty "
              "cell, then one row for each property")
        return
    head = _cells(rows[0])
    if head[0]:
        fault("K017", f"the first cell of {what} is '{head[0]}'", "leave it empty: the first column has the "
              "properties, and the first row has the things to compare")
    if len(head) < 3:
        fault("K017", f"{what} has only one thing in its first row", "a comparison has two or more things side by side")
    for ln in rows[2:]:
        got = _cells(ln)
        if len(got) != len(head):
            fault("K017", f"the row '{got[0]}' of {what} has {len(got)} cells, and the first row has {len(head)}",
                  "give each thing one cell in each row")
            continue
        for h, c in zip(head, got, strict=True):
            if c in EMPTY:
                at = f"the cell '{got[0]}', '{h}'" if h else "the first cell of a row"
                fault("K017", f"{at} of {what} is empty", f"fill it, or write \"{unknown}\" when nobody knows"
                      if h else "name the property that the row compares")
