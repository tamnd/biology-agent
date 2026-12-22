"""Tests of data/pins/, the pinned extracts of the public databases, and of `bhb pins` (pins.py). No test uses the
network: `Fake` stands for the four databases.

    uv run pytest tests/test_pins.py
"""

from __future__ import annotations

import pytest
from conftest import make
from test_molecules import MOLECULES
from test_organisms import ORGANISMS, found

from bhb import pins
from bhb.__main__ import main
from bhb.book import Book

HEAD = {"x-uniprot-release": "2026_04"}
SPECIES = {"562": "Escherichia coli", "9606": "Homo sapiens", "9615": "Canis lupus familiaris",
           "2697049": "Severe acute respiratory syndrome coronavirus 2"}


class Fake:
    """The answers of the databases, in the form that they had on 2026-12-22, and the addresses that bhb asked for."""

    def __init__(self, down: str = "", changed: str = ""):
        self.asked, self.down, self.changed = [], down, changed

    def __call__(self, url: str):
        self.asked.append(url)
        if self.down and self.down in url:
            raise ConnectionResetError("no answer")
        if "/taxonomy/" in url:
            key = url.split("/")[-1].removesuffix(".json")
            if key not in SPECIES:
                raise pins.NoRecord(url)
            return {"scientificName": SPECIES[key], "rank": "species", "lineage": [
                {"scientificName": "Bacteria" if key == "562" else "Mammalia"},
                {"scientificName": "cellular organisms"}]}, HEAD
        if "/uniprotkb/" in url:
            name, gene, organism, n = {
                "P00722": ("BGAL_ECOLI", "lacZ", "Escherichia coli (strain K12)", 1024),
                "P04637": ("P53_HUMAN", "TP53", "Homo sapiens", 393)}[url.split("/")[-1].partition(".")[0]]
            return {"uniProtkbId": name, "entryType": "UniProtKB reviewed (Swiss-Prot)", "genes": [
                {"geneName": {"value": gene}, "synonyms": [{"value": "P53"}]}],
                "organism": {"scientificName": organism}, "sequence": {"length": n}}, HEAD
        if "genenames" in url:
            return {"response": {"docs": [{"symbol": "TP53", "name": "tumor protein p53", "status": "Approved",
                                           "uniprot_ids": ["P04637"]}]}}, {}
        water = "/962/" in url
        if "synonyms" in url:
            return {"InformationList": {"Information": [{"Synonym": ["WATER", "Ice"] if water else [
                "ATP", "Adenosine triphosphate"]}]}}, {}
        return {"PropertyTable": {"Properties": [
            {"Title": "Water", "MolecularFormula": "H2O", "MolecularWeight": "18.015"} if water else
            {"Title": "5'-Atp", "MolecularFormula": "C10H16N5O13P3", "MolecularWeight": self.changed or "507.18"}]}}, {}


def handbook(tmp_path, **files) -> str:
    return make(tmp_path, {"organisms.yaml": ORGANISMS, "molecules.yaml": MOLECULES, **files})


def renew(root, get, everything=False):
    said = []
    return pins.renew(root, everything, get=get, say=said.append, pause=0), said


def test_the_extracts_make_the_check_pass(tmp_path):
    root = handbook(tmp_path)
    assert {c for *_, c, _ in found(Book(root), "T002", "M003")} == {"T002", "M003"}
    lost, said = renew(root, Fake())
    assert lost == [] and said[0] == "data/pins/taxonomy.tsv: 4 records, 4 fetched"
    assert found(Book(root), "T002", "M003") == []
    pin = pins.load(root, "uniprot")
    assert pin.head["source"] == "UniProtKB, from rest.uniprot.org/uniprotkb"
    assert pin.head["release"] == "2026_04"
    assert pin.get("P04637") == {"accession": "P04637", "entry": "P53_HUMAN", "reviewed": "yes", "gene": "TP53 | P53",
                                 "organism": "Homo sapiens", "length": "393"}
    assert pins.load(root, "pubchem").get("5957")["names"] == "ATP | adenosine triphosphate"


def test_only_new_records_are_fetched(tmp_path):
    root = handbook(tmp_path)
    renew(root, Fake())
    again = Fake()
    renew(root, again)
    assert again.asked == []
    cut = "\n".join(ORGANISMS.split("\n- id: homo-sapiens")[0].splitlines()) + "\n"
    root = handbook(tmp_path, **{"organisms.yaml": cut})
    renew(root, again)
    assert again.asked == [] and list(pins.load(root, "taxonomy").rows) == ["562", "9615"]


def test_renew_fetches_all(tmp_path):
    root = handbook(tmp_path)
    renew(root, Fake())
    renew(root, Fake(changed="507.2"), everything=True)
    assert pins.load(root, "pubchem").get("5957")["molar_mass"] == "507.2"


def test_a_name_that_changed_is_compared_again(tmp_path):
    root = handbook(tmp_path)
    renew(root, Fake())
    root = handbook(tmp_path, **{"molecules.yaml": MOLECULES.replace("{en: water, vi", "{en: ice, vi")})
    fake = Fake()
    renew(root, fake)
    assert len(fake.asked) == 2 and pins.load(root, "pubchem").get("962")["names"] == "ice"


def test_a_number_with_no_record(tmp_path):
    root = handbook(tmp_path, **{"organisms.yaml": "- {id: x-y, name: Xx yus, taxid: 123}\n"})
    assert renew(root, Fake())[0] == ["taxonomy 123"]


def test_a_database_that_does_not_answer(tmp_path):
    root = handbook(tmp_path)
    with pytest.raises(ConnectionError, match="run `bhb pins` again"):
        renew(root, Fake(down="P04637"))
    assert list(pins.load(root, "uniprot").rows) == ["P00722"]


def test_an_answer_of_a_new_form(tmp_path):
    root = handbook(tmp_path)
    with pytest.raises(RuntimeError, match="the answer of taxonomy for 562 has a form"):
        renew(root, lambda url: ({}, {}))


def test_the_command(tmp_path, monkeypatch, capsys):
    root = handbook(tmp_path)
    fake = Fake()
    real = pins.renew
    monkeypatch.setattr(pins, "renew", lambda r, everything: real(r, everything, get=fake, pause=0))
    assert main(["pins", "--root", root]) == 0
    assert "data/pins/hgnc.tsv: 1 records, 1 fetched" in capsys.readouterr().out


def test_bhb_check_uses_no_network(tmp_path, monkeypatch):
    def no(*a, **k):
        raise AssertionError("the check used the network")
    monkeypatch.setattr(pins.urllib.request, "urlopen", no)
    assert found(Book(handbook(tmp_path)), "T002")
