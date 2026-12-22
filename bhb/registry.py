"""What the registries organisms.yaml, molecules.yaml and numbers.yaml of the handbook share: the reader of a file that
is a list of entries, and the small checks of an entry.

A registry is one file at the top of the handbook, or that file and one file for each shelf (numbers.yaml and
numbers/F.yaml), when it passes 2,000 lines. `read` gives the entries with the line of each entry and of each field, so
that a fault points at the line that a writer must change. The values keep the text of the file: 1.50 stays 1.50.
"""

from __future__ import annotations

import glob
import os
import re
from dataclasses import dataclass, field

import yaml

from . import languages

ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_LINES = 2000


@dataclass
class Problem:
    """Something that a writer must repair in a registry."""
    path: str
    line: int
    code: str
    msg: str
    hint: str = ""
    warning: bool = False


@dataclass
class Row:
    """An entry of a registry as the file has it."""
    path: str
    line: int
    data: dict
    lines: dict[str, int] = field(default_factory=dict)

    @property
    def id(self) -> str:
        return text(self.data.get("id"))

    def at(self, key: str) -> int:
        return self.lines.get(key, self.line)


def text(x) -> str:
    """A scalar of a registry as text with single spaces; "" for nothing, a list or a mapping."""
    return " ".join(x.split()) if isinstance(x, str) else ""


def texts(x) -> list[str]:
    """A list of a registry; one word stands for a list with one word."""
    if isinstance(x, list):
        return [text(y) for y in x if text(y)]
    return [text(x)] if text(x) else []


def words(x) -> dict[str, str]:
    """A text that can be in each language: `{en: ..., vi: ...}`, or one text in English."""
    if isinstance(x, dict):
        return {k: text(y) for k, y in x.items() if text(y)}
    return {"en": text(x)} if text(x) else {}


def files(root: str, name: str) -> list[str]:
    """The files of the registry `name` (organisms, molecules, numbers), relative to the root."""
    got = [f"{name}.yaml"] if os.path.isfile(os.path.join(root, f"{name}.yaml")) else []
    return got + sorted(f"{name}/{os.path.basename(p)}" for p in glob.glob(os.path.join(root, name, "*.yaml")))


def read(root: str, name: str, code: str, group: str = "", order: bool = True) -> tuple[list[Row], list[Problem]]:
    """The entries of the registry `name` and the problems of the form of its files, with the code `code`: a file that
    is not YAML or not a list, an entry with no id, an id that is used twice, and entries that are not in the order of
    their ids. With `group`, the order holds for the entries with one value of that field; with `order` false, any
    order is right."""
    rows: list[Row] = []
    problems: list[Problem] = []
    seen: dict[str, Row] = {}
    for rel in files(root, name):
        with open(os.path.join(root, rel), encoding="utf-8") as f:
            src = f.read()
        try:
            node = yaml.compose(src, Loader=yaml.BaseLoader)
            data = yaml.load(src, Loader=yaml.BaseLoader)      # BaseLoader makes only text
        except yaml.YAMLError as e:
            mark = getattr(e, "problem_mark", None)
            problems.append(Problem(rel, mark.line + 1 if mark else 1, code, f"{rel} is not YAML: "
                                    f"{getattr(e, 'problem', '') or e}", "correct the line; put a text with a colon "
                                    "or a # in single quotes"))
            continue
        if node is None:
            continue
        if not isinstance(node, yaml.SequenceNode):
            problems.append(Problem(rel, 1, code, f"{rel} must be a list of entries",
                                    "start each entry with a line `- id: name-of-the-entry`"))
            continue
        if src.count("\n") > MAX_LINES:
            problems.append(Problem(rel, MAX_LINES, code, f"{rel} has more than {MAX_LINES} lines",
                                    f"move the entries of a shelf to {name}/<shelf>.yaml, as {name}/F.yaml", True))
        last: dict[str, str] = {}
        for item, entry in zip(node.value, data, strict=True):
            line = item.start_mark.line + 1
            if not isinstance(entry, dict):
                problems.append(Problem(rel, line, code, f"an entry of {rel} is not a mapping",
                                        "start the entry with a line `- id: name-of-the-entry`"))
                continue
            row = Row(rel, line, entry, {k.value: k.start_mark.line + 1 for k, _ in item.value})
            if not ID.match(row.id):
                problems.append(Problem(rel, line, code, f"`{row.id}` is not an id" if row.id else
                                        f"an entry of {rel} has no id",
                                        "write the id in small letters, digits and hyphens, as escherichia-coli"))
                continue
            old = seen.get(row.id)
            if old is not None:
                problems.append(Problem(rel, line, code, f"the id {row.id} is used twice", f"the first is at "
                                        f"{old.path}:{old.line}; join the two entries or change one id"))
                continue
            kind = text(entry.get(group)) if group else ""
            if order and row.id < last.get(kind, ""):
                problems.append(Problem(rel, line, code, f"the entry {row.id} is out of order",
                                        f"move it before {last[kind]}: the entries are in the order of their ids, so "
                                        "that two writers do not change the same lines", True))
            last[kind] = max(row.id, last.get(kind, ""))
            seen[row.id] = row
            rows.append(row)
    return rows, problems


def fields(row: Row, code: str, needed: tuple[str, ...], optional: tuple[str, ...], hints: dict[str, str],
           what: str) -> list[Problem]:
    """A problem for each field that the entry needs and does not have, and for each field that bhb does not know."""
    out = []
    for f in needed:
        if row.data.get(f) in (None, "", [], {}):
            out.append(Problem(row.path, row.at(f), code, f"{what} has no {f}", hints.get(f, f"add the field {f}")))
    for f in row.data:
        if f not in needed and f not in optional:
            out.append(Problem(row.path, row.at(f), code, f"{what} has the unknown field {f}",
                               f"the fields are {', '.join((*needed, *optional))}"))
    return out


def tags(root: str) -> list[str]:
    """The languages of the handbook, as en and vi."""
    return [x.tag for x in languages.load(root)]


def bad_languages(row: Row, key: str, code: str, what: str, known: list[str]) -> list[Problem]:
    """A problem for each language of a text field that is no language of the handbook."""
    x = row.data.get(key)
    strange = [k for k in x if k not in known] if isinstance(x, dict) else []
    return [Problem(row.path, row.at(key), code, f"{what} has {key} in the unknown language {k}",
                    f"the languages are {', '.join(known)}") for k in strange]


def report(problems: list[Problem], diags) -> None:
    for p in problems:
        (diags.warn if p.warning else diags.fault)(p.path, p.line, 1, p.code, p.msg, p.hint)


def protected(s: str) -> list[tuple[int, int]]:
    """The parts of a line of Markdown that are no text of the reader: the target of a link, the attributes in
    braces, a tag and a web address."""
    return [m.span() for m in _NO_TEXT.finditer(s)]


_NO_TEXT = re.compile(r"\]\([^)\n]*\)|\{[^{}\n]*\}|<[^<>\n]*>|https?://\S+|\x00\d+\x00")


def inside(spans: list[tuple[int, int]], a: int, b: int) -> bool:
    return any(x < b and a < y for x, y in spans)


def title(s: str) -> str:
    """A text as the value of title="..." of a span: with no character that ends the value or a cell of a table."""
    return " ".join(s.replace('"', "'").replace("|", "/").replace("\\", "").replace("{", "(").replace("}", ")").split())


# a stretch in italics, *...*, or in bold italics, ***...***; not bold
ITALIC = re.compile(r"(?<![*\\\w])(\*\*\*|\*)(?![*\s])([^*\n]*[^*\s\\])\1(?![*\w])")
