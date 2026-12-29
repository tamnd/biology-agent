"""YAML with the fast loader. A check reads some thousands of YAML files, and the loader of PyYAML in Python takes ten
times the time of the loader in C (libyaml). The functions have the names of PyYAML and give the same data and the same
line numbers. When the fast loader finds a fault, the loader in Python reads the text again, so that the message and
its place stay those of PyYAML."""

from __future__ import annotations

import yaml
from yaml import BaseLoader, MappingNode, Node, SafeLoader, SequenceNode, YAMLError

__all__ = ["YAMLError", "MappingNode", "SequenceNode", "Node", "safe_load", "base_load", "compose", "base_compose"]

_SAFE = getattr(yaml, "CSafeLoader", SafeLoader)
_BASE = getattr(yaml, "CBaseLoader", BaseLoader)


def _read(run, src, fast, slow):
    text = src if isinstance(src, (str, bytes)) else src.read()
    try:
        return run(text, fast)
    except YAMLError, ValueError, UnicodeError:
        return run(text, slow)


def safe_load(src):
    """yaml.safe_load."""
    return _read(yaml.load, src, _SAFE, SafeLoader)


def base_load(src):
    """yaml.load with BaseLoader, which makes only text."""
    return _read(yaml.load, src, _BASE, BaseLoader)


def compose(src) -> Node | None:
    """yaml.compose: the nodes, with their lines."""
    return _read(yaml.compose, src, _SAFE, SafeLoader)


def base_compose(src) -> Node | None:
    """yaml.compose with BaseLoader."""
    return _read(yaml.compose, src, _BASE, BaseLoader)
