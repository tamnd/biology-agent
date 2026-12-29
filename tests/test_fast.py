"""Tests of the fast paths of a check: each gives what the slow way gives (bhb/fastyaml.py, organisms.py, prose.py).

    uv run pytest tests/test_fast.py
"""

from __future__ import annotations

import io

import pytest
import yaml

from bhb import fastyaml, organisms, prose


@pytest.mark.parametrize("text", [
    "", "- id: a\n  name: Escherichia coli\n  n: 0562\n  yes: no\n", "a: 1\nb: [1, 2.5, 2026-12-29]\n",
    "text: 'một văn bản'\nlong: >-\n  one\n  two\n", "a: &x {b: 1}\nc: *x\n",
])
def test_yaml_gives_the_same_data(text):
    assert fastyaml.safe_load(text) == yaml.safe_load(text)
    assert fastyaml.safe_load(io.StringIO(text)) == yaml.safe_load(text)
    assert fastyaml.base_load(text) == yaml.load(text, Loader=yaml.BaseLoader)


def test_yaml_gives_the_same_lines():
    text = "# note\n- id: a\n  name: x\n\n- id: b\n"
    for fast, slow in ((fastyaml.compose(text), yaml.compose(text)),
                       (fastyaml.base_compose(text), yaml.compose(text, Loader=yaml.BaseLoader))):
        assert [n.start_mark.line for n in fast.value] == [n.start_mark.line for n in slow.value] == [1, 4]


@pytest.mark.parametrize("text", ["a: b: c\n", "- a\nb: 1\n", "a: [1\n", "a: 'x\n", "a: \x07\n"])
def test_yaml_gives_the_same_message(text):
    with pytest.raises(yaml.YAMLError) as slow:
        yaml.safe_load(text)
    with pytest.raises(fastyaml.YAMLError) as fast:
        fastyaml.safe_load(text)
    assert str(fast.value) == str(slow.value)


NAMES = """\
- {id: escherichia-coli, name: Escherichia coli, taxid: '562', other_names: [Bacterium coli]}
- {id: homo-sapiens, name: Homo sapiens, taxid: '9606'}
- {id: homo-sapiens-sapiens, name: Homo sapiens sapiens, taxid: '63221'}
"""


@pytest.mark.parametrize("line", [
    "Escherichia coli grows, E. coli too", "(Homo sapiens sapiens) and Homo sapiens", "Homo sapiens-like", "x.E. coli",
    "The old name is Bacterium coli.", "*Homo sapiens* Homo Homo sapiens", "homo sapiens", "", "Homo  sapiens",
])
def test_names_are_those_of_the_long_pattern(tmp_path, line):
    (tmp_path / "organisms.yaml").write_text(NAMES, encoding="utf-8")
    reg = organisms.load(str(tmp_path))
    assert reg.by_first
    assert [m.span() for m in organisms.upright_names(reg, line)] == [m.span() for m in reg.upright.finditer(line)]


@pytest.mark.parametrize("line", [
    "This is REALLY easy.", "It is, of\tcourse, true.", "The just-so story.", "It is ſimply so.", "We just do it.",
    "Just's", "a kind of leaf", "The water is 4 km deep, e.g. here.",
])
def test_the_word_lists_find_the_same(monkeypatch, line):
    words = prose.load_words()
    fast = prose.check(line, words)
    monkeypatch.setattr(prose, "_may_have", lambda body: lambda word: True)
    assert fast == prose.check(line, words)
