"""Make the table of small molecules of bhb.figlib.mol.

    uv run --extra chem python scripts/layout_molecules.py <folder for the records of PubChem>

For each name below, the record of PubChem (https://pubchem.ncbi.nlm.nih.gov) gives the number of the compound, its
SMILES and its formula. A record that the folder does not have is fetched. The molecule gets its charges of pH 7
(bhb/figlib/mol/layout.py), RDKit lays it out, and the result goes to bhb/figlib/mol/data/small.json, which is in the
repository: a drawing needs neither PubChem nor RDKit.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from bhb.figlib.mol import layout  # noqa: E402

OUT = os.path.join(ROOT, "bhb", "figlib", "mol", "data", "small.json")
URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{}/property/SMILES,MolecularFormula,Title/JSON"

# the name in the kit: the name in PubChem ("" is the same), then angle, mirror
AMINO = ("glycine L-alanine L-valine L-leucine L-isoleucine L-methionine L-phenylalanine L-tyrosine L-tryptophan"
         " L-serine L-threonine L-cysteine L-proline L-asparagine L-glutamine L-aspartic-acid L-glutamic-acid L-lysine"
         " L-arginine L-histidine").split()
CALLED = {"L-aspartic-acid": "aspartate", "L-glutamic-acid": "glutamate"}
NAMES: dict[str, tuple] = {
    # small ones
    "water": (), "oxygen": ("dioxygen",), "carbon dioxide": (), "ammonia": (), "methane": (), "urea": (),
    "ethanol": (), "glycerol": (),
    # sugars
    "glucose": ("beta-D-glucopyranose",), "fructose": ("beta-D-fructofuranose",), "ribose": ("beta-D-ribofuranose",),
    "deoxyribose": ("2-deoxy-beta-D-ribofuranose",), "sucrose": (), "lactose": ("beta-lactose",),
    "maltose": ("beta-maltose",),
    # bases, nucleotides
    "adenine": (), "guanine": (), "cytosine": (), "thymine": (), "uracil": (),
    "ATP": (), "ADP": ("adenosine diphosphate",), "AMP": ("adenosine monophosphate",), "cyclic AMP": ("cyclic AMP",),
    "GTP": ("guanosine triphosphate",), "deoxyadenosine monophosphate": ("2'-deoxyadenosine 5'-monophosphate",),
    "NAD": ("nadide",),
    # the ways of energy and carbon
    "pyruvate": ("pyruvic acid",), "lactate": ("L-lactic acid",),
    "glucose 6-phosphate": ("beta-D-glucose 6-phosphate",),
    "glyceraldehyde 3-phosphate": ("D-glyceraldehyde 3-phosphate",), "acetate": ("acetic acid",),
    "acetyl coenzyme A": ("acetyl coenzyme A",), "citrate": ("citric acid",), "oxaloacetate": ("oxaloacetic acid",),
    "succinate": ("succinic acid",), "ribulose 1,5-bisphosphate": ("D-ribulose 1,5-bisphosphate",),
    "3-phosphoglycerate": ("3-phospho-D-glyceric acid",),
    # lipids
    "palmitate": ("palmitic acid",), "oleate": ("oleic acid",), "cholesterol": (),
    "phosphatidylcholine": ("1-palmitoyl-2-oleoyl-sn-glycero-3-phosphocholine",), "triglyceride": ("tripalmitin",),
    # signals
    "acetylcholine": (), "dopamine": (), "serotonin": (), "adrenaline": ("epinephrine",), "histamine": (),
    "GABA": ("gamma-aminobutyric acid",), "cortisol": ("hydrocortisone",), "testosterone": (),
    "oestradiol": ("estradiol",),
    "progesterone": (), "thyroxine": ("levothyroxine",), "auxin": ("indole-3-acetic acid",), "ethylene": (),
    "nitric oxide": (), "abscisic acid": (),
    # others
    "caffeine": (), "penicillin G": ("penicillin G",), "retinal": ("11-cis-retinal",), "beta-carotene": (),
    "ascorbic acid": (),
}
# the records of PubChem have the hydrogen of the ring on another nitrogen than the one that the sugar takes in DNA
TAUTOMERS = {"cytosine": "Nc1cc[nH]c(=O)n1", "adenine": "Nc1ncnc2[nH]cnc12", "guanine": "Nc1nc2[nH]cnc2c(=O)[nH]1"}
SOLID = {"water", "oxygen", "carbon dioxide", "ammonia", "methane", "urea", "ethanol", "glycerol", "glucose", "adenine",
         "glycine", "alanine", "ATP", "palmitate", "oleate", "cholesterol", "pyruvate", "lactate", "caffeine"}
# the force field has no good length for two small molecules: the measured places of their atoms on a line
# (0.1 nm), in the order of the SMILES. O2: NIST Chemistry WebBook, C7782447, r_e 1.2075; CO2: NIST CCCBDB, 124-38-9,
# r_CO 1.162
MEASURED = {"oxygen": (-0.604, 0.604), "carbon dioxide": (0.0, -1.162, 1.162)}
TURNS: dict[str, tuple[float, bool]] = {"cytosine": (-120, True), "thymine": (60, True), "uracil": (60, True)}


def record(folder: str, name: str) -> dict:
    p = os.path.join(folder, re.sub(r"\W+", "-", name) + ".json")
    if not os.path.exists(p):
        time.sleep(0.25)            # PubChem takes no more than five requests in a second
        with urllib.request.urlopen(URL.format(urllib.parse.quote(name)), timeout=30) as f, open(p, "wb") as g:
            g.write(f.read())
    return json.load(open(p))["PropertyTable"]["Properties"][0]


def main() -> int:
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    Chem = layout.chem()
    todo = {CALLED.get(a, a.removeprefix("L-")): (a.replace("-acid", " acid"),) for a in AMINO} | NAMES
    data = {}
    for name, how in todo.items():
        try:
            r = record(folder, how[0] if how else name)
        except Exception as e:
            print("MISSING", name, e)
            continue
        mol = layout.charge(Chem.MolFromSmiles(TAUTOMERS.get(name, r["SMILES"])))
        angle, mirror = TURNS.get(name, (0.0, False))
        d = layout.lay_out(mol, angle, mirror, solid=name in SOLID)
        if name in MEASURED:
            d["solid"] = [[a, x, 0.0, 0.0] for a, x in zip([a[0] for a in d["solid"]], MEASURED[name], strict=True)]
        data[name] = {"cid": r["CID"], "title": r["Title"], "formula": r["MolecularFormula"], **d}
        print(f"{name}: CID {r['CID']} {r['Title']}, {r['MolecularFormula']}, {d['smiles']}")
    with open(OUT, "w") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in data.items())
                + "\n}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
