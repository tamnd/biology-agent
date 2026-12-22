"""The pinned extracts of the public databases, in data/pins/ of the handbook, and `bhb pins`, which writes them.

`bhb check` compares the registries with these files and never uses the network, so that a check gives the same result
on each machine and on each day. An extract has only the records that the registries name:

    data/pins/taxonomy.tsv   the number, name, rank and lineage of each species of organisms.yaml
    data/pins/uniprot.tsv    the entry name, gene, organism and length of each `uniprot:` of molecules.yaml
    data/pins/hgnc.tsv       the approved symbol and the UniProt entries of each `hgnc:`
    data/pins/pubchem.tsv    the title, formula and molar mass of each `pubchem:`, and those of our names that PubChem
                             gives to the compound

The files are tables with a tab between the cells. The lines with # at the top give the source, its release and the day
of the last fetch. An extract holds identifiers and names, and no sequence.

`bhb pins` fetches the records that are missing and takes out those that no registry names. `bhb pins --renew` fetches
all of them again: do it once for each edition of the handbook, and read the diff. This command is the only part of the
registries that uses the network. The taxonomy is the copy of the NCBI Taxonomy that UniProt serves, with the same
numbers.
"""

from __future__ import annotations

import datetime
import functools
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

DIR = "data/pins"
BAR = " | "         # between the values of one cell
AGENT = "bhb (tool of an open handbook)"
TABLES = {
    "taxonomy": ("taxid", "name", "rank", "lineage"),
    "uniprot": ("accession", "entry", "reviewed", "gene", "organism", "length"),
    "hgnc": ("id", "symbol", "name", "uniprot"),
    "pubchem": ("cid", "title", "formula", "molar_mass", "names"),
}
SOURCES = {
    "taxonomy": "the NCBI Taxonomy, from rest.uniprot.org/taxonomy",
    "uniprot": "UniProtKB, from rest.uniprot.org/uniprotkb",
    "hgnc": "the HUGO Gene Nomenclature Committee, from rest.genenames.org",
    "pubchem": "PubChem, from pubchem.ncbi.nlm.nih.gov/rest/pug",
}


@dataclass
class Pin:
    """One extract: its records by the identifier, each a mapping from the name of the column to the text."""
    name: str
    head: dict[str, str] = field(default_factory=dict)        # source, release, date
    rows: dict[str, dict[str, str]] = field(default_factory=dict)

    @property
    def path(self) -> str:
        return f"{DIR}/{self.name}.tsv"

    def get(self, key: str) -> dict[str, str] | None:
        return self.rows.get(key)


def many(cell: str) -> list[str]:
    return [x for x in cell.split(BAR) if x]


def load(root: str, name: str) -> Pin:
    """The extract `name`; an empty one when there is no file."""
    path = os.path.join(root, DIR, f"{name}.tsv")
    try:
        return _load(path, name, os.stat(path).st_mtime_ns)
    except OSError:
        return Pin(name)


@functools.lru_cache(maxsize=32)
def _load(path: str, name: str, _mtime: int) -> Pin:
    pin = Pin(name)
    columns: list[str] = []
    with open(path, encoding="utf-8") as f:
        for ln in f:
            ln = ln.rstrip("\n")
            if ln.startswith("#"):
                key, _, value = ln[1:].partition(":")
                pin.head[key.strip()] = value.strip()
            elif ln and not columns:
                columns = ln.split("\t")
            elif ln:
                cells = dict(zip(columns, ln.split("\t"), strict=False))
                pin.rows[cells[columns[0]]] = cells
    return pin


def save(root: str, pin: Pin) -> None:
    def cell(x: str) -> str:
        return " ".join(str(x).split())
    columns = TABLES[pin.name]
    out = [f"# {k}: {cell(v)}" for k, v in pin.head.items()] + ["\t".join(columns)]
    for key in sorted(pin.rows, key=_order):
        out.append("\t".join(cell(pin.rows[key].get(c, "")) for c in columns))
    path = os.path.join(root, pin.path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def _order(key: str) -> tuple[int, str]:
    """HGNC:132 before HGNC:1722, and 562 before 9606."""
    n = re.search(r"\d+$", key)
    return (int(n[0]) if n and (key.isdigit() or ":" in key) else 0, key)


# ------------------------------------------------------------------ the four databases
class NoRecord(Exception):
    """The database has no record with the number."""


def fetch(url: str) -> tuple[dict, dict[str, str]]:
    """The JSON at the address and the headers of the answer. Three tries, because the databases are busy at times."""
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    for n in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r), {k.lower(): v for k, v in r.headers.items()}
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                raise NoRecord(url) from e
            if n == 2:
                raise
        except (urllib.error.URLError, TimeoutError):
            if n == 2:
                raise
        time.sleep(2 * (n + 1))
    raise AssertionError("not reached")


def _taxonomy(key: str, _names, get) -> tuple[dict, str]:
    d, head = get(f"https://rest.uniprot.org/taxonomy/{int(key)}.json")
    line = [x["scientificName"] for x in d.get("lineage", []) if x.get("scientificName") != "cellular organisms"]
    return {"taxid": key, "name": d["scientificName"], "rank": d.get("rank", ""),
            "lineage": BAR.join(line)}, _release(head)


def _uniprot(key: str, _names, get) -> tuple[dict, str]:
    q = urllib.parse.quote(key, safe="")
    d, head = get(f"https://rest.uniprot.org/uniprotkb/{q}.json"
                  "?fields=accession,id,gene_names,organism_name,length,reviewed")
    if "organism" not in d:
        raise NoRecord(key)         # an entry that UniProt took out
    genes = []
    for g in d.get("genes", []):
        genes += [g[k]["value"] for k in ("geneName",) if k in g] + [x["value"] for x in g.get("synonyms", [])]
    return {"accession": key, "entry": d["uniProtkbId"], "reviewed": "no" if "TrEMBL" in d["entryType"] else "yes",
            "gene": BAR.join(genes), "organism": d["organism"]["scientificName"],
            "length": str(d.get("sequence", {}).get("length", ""))}, _release(head)


def _hgnc(key: str, _names, get) -> tuple[dict, str]:
    d, _ = get(f"https://rest.genenames.org/fetch/hgnc_id/{int(key.removeprefix('HGNC:'))}")
    docs = d["response"]["docs"]
    if not docs or docs[0].get("status") != "Approved":
        raise NoRecord(key)
    return {"id": key, "symbol": docs[0]["symbol"], "name": docs[0].get("name", ""),
            "uniprot": BAR.join(docs[0].get("uniprot_ids", []))}, ""


def _pubchem(key: str, names: list[str], get) -> tuple[dict, str]:
    base = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{int(key)}"
    d, _ = get(f"{base}/property/Title,MolecularFormula,MolecularWeight/JSON")
    p = d["PropertyTable"]["Properties"][0]
    try:
        s, _ = get(f"{base}/synonyms/JSON")
        known = {x.lower() for x in s["InformationList"]["Information"][0].get("Synonym", [])}
    except NoRecord:
        known = set()
    title = p.get("Title", "").lower()
    known |= {title, re.sub(r"^\([+-]\)-", "", title)}         # (+)-lactose is lactose
    return {"cid": key, "title": p.get("Title", ""), "formula": p.get("MolecularFormula", ""),
            "molar_mass": str(p.get("MolecularWeight", "")),
            "names": BAR.join(n for n in names if n.lower() in known)}, ""


def _release(head: dict[str, str]) -> str:
    return head.get("x-uniprot-release", "")


FETCH = {"taxonomy": _taxonomy, "uniprot": _uniprot, "hgnc": _hgnc, "pubchem": _pubchem}


def wanted(root: str) -> dict[str, dict[str, list[str]]]:
    """For each database the identifiers that the registries name, with the names that the registry gives to each."""
    from . import molecules, organisms
    out: dict[str, dict[str, list[str]]] = {name: {} for name in TABLES}
    for o in organisms.load(root).entries.values():
        if o.taxid:
            out["taxonomy"][o.taxid] = [o.name]
    for m in molecules.load(root).entries.values():
        for name in ("uniprot", "hgnc", "pubchem"):
            if key := getattr(m, name):
                out[name].setdefault(key, []).extend(m.database_names())
    return out


def _renamed(known: list[str], names: list[str]) -> bool:
    """Whether the registry changed the names of a compound since the fetch."""
    return not known or any(n not in names for n in known)


def renew(root: str, everything: bool = False, get=fetch, say=print, pause: float = 0.25) -> list[str]:
    """Bring the extracts up to date with the registries: the identifiers with no record in their database are the
    result. With `everything`, each record is fetched again."""
    lost = []
    for name, want in wanted(root).items():
        old = load(root, name)
        new = Pin(name, dict(old.head), {k: v for k, v in old.rows.items() if k in want and not everything})
        # a compound whose names in molecules.yaml changed is compared again
        todo = [k for k in want if k not in new.rows or
                (name == "pubchem" and _renamed(many(new.rows[k].get("names", "")), want[k]))]
        release, failed, got = "", None, 0
        for n, key in enumerate(sorted(todo, key=_order)):
            if n and pause:
                time.sleep(pause)           # the databases ask for no more than a few questions in a second
            try:
                new.rows[key], release = FETCH[name](key, want[key], get)
                got += 1
            except NoRecord:
                lost.append(f"{name} {key}")
            except (KeyError, IndexError, ValueError, TypeError) as e:
                raise RuntimeError(f"the answer of {name} for {key} has a form that bhb does not know: {e!r}") from e
            except OSError as e:        # no network, or a database that does not answer: keep what came
                failed = e
                break
        if not want and not old.rows:
            continue
        if got or new.rows != old.rows:
            new.head = {"source": SOURCES[name],
                        "release": release or old.head.get("release", "") or "none; see the date",
                        "date": datetime.date.today().isoformat() if got else old.head.get("date", "")}
            save(root, new)
            _load.cache_clear()
        say(f"{new.path}: {len(new.rows)} records, {got} fetched")
        if failed is not None:
            raise ConnectionError(f"{SOURCES[name]} did not answer ({failed}); the records that came are in "
                                  f"{new.path}, so run `bhb pins` again for the rest")
    return lost


# ------------------------------------------------------------------ bhb pins
def add_parser(sub, common) -> None:
    p = sub.add_parser("pins", parents=[common], help="fetch the records of the public databases that the registries "
                       "organisms.yaml and molecules.yaml name, into data/pins/ (the only step with the network)")
    p.add_argument("--renew", action="store_true", help="fetch all the records again, for a new edition")


def cmd_pins(a) -> int:
    from .__main__ import find_root
    root = find_root(a.root)
    try:
        lost = renew(root, a.renew)
    except ConnectionError as e:
        raise SystemExit(f"bhb: {e}") from e
    for x in lost:
        print(f"no record: {x}: correct the number in the registry")
    return 1 if lost else 0
