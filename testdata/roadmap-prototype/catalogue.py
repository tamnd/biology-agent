"""The master catalogue of Biology 3.0.
Rows live in catalogue.txt: code|title|level|year or grades|pages|prerequisites|math3 prerequisites|other prerequisites.
The last field names volumes of Physics 3.0, such as physics3:T1.
Commands: check | yaml | table | order | paths | graph | phases | coverage | branches | shelves | blocks | volumes"""
import os, sys
SHELVES = {
 "S": "School biology", "F": "Foundations and methods", "M": "Molecules of life", "C": "Cells",
 "G": "Genes and genomes", "D": "Development, reproduction and ageing", "B": "Microbes and viruses",
 "P": "Plants, algae and fungi", "A": "Animals and physiology", "N": "Nervous systems and behaviour",
 "H": "Health, immunity and disease", "E": "Evolution and the history of life",
 "L": "Ecology and the living Earth", "T": "Systems and synthetic biology", "X": "Frontiers",
}
SUBJECTS = {
 "S": "Living things, the body, cells, heredity, ecosystems, evolution, health, experiments, olympiad biology",
 "F": "Numbers, chemistry, statistics, mathematical models, programming, laboratory methods, imaging, machine learning, history, philosophy, ethics, teaching",
 "M": "Proteins, enzymes, metabolism, structures, folding, lipids and glycans, molecular machines, design, natural products",
 "C": "Cell structure, membranes, signals, skeleton, division, organelles, death, quality control, movement",
 "G": "Heredity, DNA and RNA, gene regulation, chromatin, genomes, bioinformatics, complex traits, genome editing",
 "D": "From egg to body, stem cells, pattern and form, reproduction, regeneration, ageing",
 "B": "Bacteria, archaea, protists, parasites, viruses, phages, microbiomes, resistance",
 "P": "Plant structure, physiology and diversity, algae, fungi, crops, photosynthesis, symbiosis",
 "A": "Animal diversity, anatomy, physiology, hormones, movement, insects, vertebrates, zoology",
 "N": "Neurons, circuits, senses, computation, behaviour, memory, sleep, disease of the brain, consciousness",
 "H": "Immunity, infection, cancer, pathology, pharmacology, vaccines, epidemiology, nutrition, evidence",
 "E": "Selection, population genetics, phylogeny, the fossil record, speciation, origins, human evolution",
 "L": "Populations, communities, ecosystems, oceans, soils, conservation, global change, field methods",
 "T": "Networks, circuits, noise, metabolic models, synthetic genomes, engineered tissues",
 "X": "Life elsewhere, the virtual cell, one health, the living planet, biosecurity, bioelectricity, AI, open problems",
}
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = open(os.path.join(HERE, "catalogue.txt")).read()
FILES = {"S":"S-school.md","F":"F-foundations.md","M":"M-molecules.md","C":"C-cells.md","G":"G-genomes.md",
 "D":"D-development.md","B":"B-microbes.md","P":"P-plants-fungi.md","A":"A-animals.md","N":"N-nervous-systems.md",
 "H":"H-health.md","E":"E-evolution.md","L":"L-ecology.md","T":"T-systems-synthetic.md","X":"X-frontiers.md"}
def anchor(v):
    import re
    h=(v["code"]+" "+v["title"]).lower()
    return re.sub(r"[^\w -]","",h).replace(" ","-")  # GitHub keeps letters such as é
def link(v): return f"[{v['code']}]({FILES[v['code'][0]]}#{anchor(v)})"
LEVELS = ["elementary","middle","high","undergraduate","graduate","research"]
def sibling_levels(name, env):
    """Levels of the volumes of a sibling handbook from its roadmap.yaml, or None without a checkout."""
    import re
    p=os.environ.get(env,os.path.expanduser(f"~/github/tamnd/{name}-handbook/roadmap.yaml"))
    if not os.path.exists(p): return None
    out={}
    for b in re.split(r"\n  - code: ",open(p).read())[1:]:
        m=re.search(r"\n    level: (\S+)",b)
        if m: out[b.split("\n")[0].strip()]=m.group(1)
    return out
def load():
    vols = []
    for line in DATA.strip().splitlines():
        c,t,l,y,p,pre,m,o = line.split("|")
        v = dict(code=c,title=t,level=l,pages=int(p),
                 prereqs=[x for x in pre.split(",") if x],
                 math3=["math3:"+x for x in m.split(",") if x],
                 physics3=[x for x in o.split(",") if x])
        if l in ("elementary","middle","high"): v["grades"]=[int(x) for x in y.split(",")]
        elif l=="undergraduate": v["year"]=int(y)
        vols.append(v)
    return vols
def slug(t):
    import re
    import unicodedata
    s=unicodedata.normalize("NFKD",t).encode("ascii","ignore").decode().lower().replace("'","")
    return re.sub(r"[^a-z0-9]+","-",s).strip("-")
def rank(v): return (LEVELS.index(v["level"]), v.get("year",0) if v["level"]=="undergraduate" else 0)
def check(vols):
    by={v["code"]:v for v in vols}; errs=[]
    if len(by)!=len(vols): errs.append("duplicate code")
    for v in vols:
        for p in v["prereqs"]:
            if p not in by: errs.append(f"{v['code']}: unknown {p}"); continue
            q=by[p]
            if LEVELS.index(q["level"])>LEVELS.index(v["level"]): errs.append(f"{v['code']}: {p} higher level")
            if q["level"]==v["level"]=="undergraduate" and q["year"]>v["year"]: errs.append(f"{v['code']}: {p} later year")
    # cycles and closure
    clo={}
    def closure(c,stack=()):
        if c in stack: errs.append("cycle "+"->".join(stack+(c,))); return set()
        if c in clo: return clo[c]
        s=set()
        for p in by[c]["prereqs"]:
            if p in by: s|={p}|closure(p,stack+(c,))
        clo[c]=s; return s
    for v in vols: closure(v["code"])
    for v in vols:
        for p in v["prereqs"]:
            others=[o for o in v["prereqs"] if o!=p and o in by]
            if any(p in clo[o] for o in others): errs.append(f"{v['code']}: {p} redundant")
    for field,name,env in (("math3","Math 3.0","MATH3_ROADMAP"),("physics3","Physics 3.0","PHYSICS3_ROADMAP")):
        lv=sibling_levels(field,env)
        for v in vols:
            for m in v[field]:
                pre,_,k=m.partition(":")
                if pre!=field: errs.append(f"{v['code']}: {m} in the wrong field")
                elif lv is None: continue
                elif k not in lv: errs.append(f"{v['code']}: {m} not in {name}")
                elif LEVELS.index(lv[k])>LEVELS.index(v["level"]): errs.append(f"{v['code']}: {m} higher level")
    return errs, clo

# The subject areas of the preprint server bioRxiv, as listed in 01-research-2026.md.
# The interface of bioRxiv returns 25 of these 27 names. Clinical Trials and Epidemiology are closed to new papers.
FIELDS = ["Animal Behavior and Cognition", "Biochemistry", "Bioengineering", "Bioinformatics", "Biophysics",
 "Cancer Biology", "Cell Biology", "Clinical Trials", "Developmental Biology", "Ecology", "Epidemiology",
 "Evolutionary Biology", "Genetics", "Genomics", "Immunology", "Microbiology", "Molecular Biology", "Neuroscience",
 "Paleontology", "Pathology", "Pharmacology and Toxicology", "Physiology", "Plant Biology",
 "Scientific Communication and Education", "Synthetic Biology", "Systems Biology", "Zoology"]
# The main branches of the tree of life: the home volumes where the reader meets each one.
BRANCHES = [
 ("Viruses and other replicators beside the tree", "S22,B2,B9,B12"),
 ("Bacteria", "S22,B1,B3,B5"),
 ("Archaea", "B1,B8,E11"),
 ("Single-celled eukaryotes: amoebae, ciliates, flagellates, diatoms, apicomplexans", "B4,B16,E15"),
 ("Slime moulds and other social amoebae", "B4,E19"),
 ("Red, green and brown algae", "P3,L4"),
 ("Mosses, liverworts and hornworts", "P3,P14"),
 ("Ferns and their relatives", "P3,P14"),
 ("Conifers, cycads and their relatives", "P3,P14"),
 ("Flowering plants", "P1,P3,P14"),
 ("Fungi, with yeasts and moulds", "S10,P4,P13"),
 ("Lichens and other partnerships", "P4,P6,L20"),
 ("Sponges, comb jellies and placozoans", "A1,E17"),
 ("Corals, jellyfish and anemones", "A1,L4,L17"),
 ("Flatworms, ribbon worms, rotifers and their relatives", "A1,A5,B16"),
 ("Molluscs", "A1,A5,L4"),
 ("Segmented worms", "A1,A5,L11"),
 ("Roundworms, tardigrades and their relatives", "A1,A5,A15"),
 ("Spiders, scorpions, mites and horseshoe crabs", "A5,A11"),
 ("Crustaceans", "A5,L4"),
 ("Centipedes and millipedes", "A5,L11"),
 ("Insects", "A5,A11,A16"),
 ("Starfish, sea urchins and their relatives", "A1,A5,L4"),
 ("Sea squirts, lancelets, hagfish and lampreys", "A4,E17"),
 ("Sharks, rays and bony fishes", "A4,L4"),
 ("Amphibians", "A4,L3"),
 ("Turtles, lizards, snakes and crocodiles", "A4"),
 ("Birds, and dinosaurs", "A4,E4,E21"),
 ("Mammals", "A4,E4"),
 ("Primates and humans", "E5,E14"),
 ("Viroids, satellites and prions", "B2,N14"),
 ("Cyanobacteria", "B1,P3"),
 ("Water moulds and downy mildews", "P4,P6"),
 ("Foraminifera and radiolarians", "B4,E9"),
 ("Dinoflagellates, haptophytes and cryptophytes", "B4,L14"),
 ("Euglenids, trypanosomes and metamonads", "B4,B16"),
 ("Deep eukaryote branches with no settled place", "E15"),
 ("Microsporidia, chytrids and other early fungi", "P4"),
 ("Moss animals, lamp shells and horseshoe worms", "A5"),
 ("Arrow worms", "A5,L14"),
 ("Velvet worms", "A5"),
 ("Acorn worms", "A1,E17"),
 ("Xenacoelomorphs, dicyemids and orthonectids", "A1,E17"),
 ("Extinct branches: trilobites, ammonites, early land animals", "E4,E9,E18"),
]
def order(vols):
    """Reading order: a topological order; ties go to the lower level and year, then to catalogue order."""
    by={v["code"]:v for v in vols}; idx={v["code"]:i for i,v in enumerate(vols)}
    done=[]; seen=set()
    left=sorted(vols,key=lambda v:(rank(v),idx[v["code"]]))
    while left:
        for v in left:
            if all(p in seen for p in v["prereqs"]):
                done.append(v["code"]); seen.add(v["code"]); left.remove(v); break
    return done
def dependents(vols,clo):
    d={v["code"]:0 for v in vols}
    for c,s in clo.items():
        for p in s: d[p]+=1
    return d
PATHS = [
 ("School biology, from living things around us to ecology and evolution", ["S19","S20","S22","S23","S24","S25"]),
 ("Olympiad student", ["S27"]),
 ("Curious adult with school biology", ["F12","A1","E4","F9","L5"]),
 ("Biology degree: the undergraduate core", ["C2","G3","D1","B1","P1","A3","E2","L2","N1","H1","F7","F11"]),
 ("Before medicine: how the body works and fails", ["H3","H2","H4","H5","G4","N1"]),
 ("Biochemist and structural biologist", ["M4","M5","M10","M11","M12"]),
 ("Cell biologist", ["C7","C8","C9","C10","C12"]),
 ("Geneticist and genomicist", ["G12","G13","G15","G16","G19"]),
 ("Genome engineer", ["G21","T8","T9"]),
 ("Developmental and stem cell biologist", ["D6","D7","D8","D11"]),
 ("Microbiologist", ["B10","B11","B13","B14","B15"]),
 ("Virologist", ["B12","H17","H18"]),
 ("Plant and crop scientist", ["P8","P9","P10","P11","P12"]),
 ("Zoologist and physiologist", ["A12","A15","A16","A18"]),
 ("Neuroscientist", ["N10","N11","N12","N13","N14"]),
 ("Mind and behaviour", ["N15","N17","N19","N20"]),
 ("Immunologist", ["H14","H15","H16","X7"]),
 ("Cancer biologist", ["H13","H14","H21"]),
 ("Epidemiologist and public health scientist", ["H18","H12","L10","X4"]),
 ("Drug hunter", ["H10","H11","H20","H12"]),
 ("Evolutionary biologist", ["E12","E16","E19","E20"]),
 ("Palaeontologist", ["E17","E18","E21"]),
 ("Human origins", ["E13","E14"]),
 ("Ecologist", ["L12","L15","L16","L17","L20"]),
 ("Conservation scientist", ["L13","L19","L14"]),
 ("Computational biologist", ["G5","G14","M10","T7","X2"]),
 ("Systems and synthetic biologist", ["T6","T7","T8","T9"]),
 ("Origins and life elsewhere", ["E10","E11","E15","X1","X3"]),
 ("Biology teacher and education researcher", ["S24","S23","F18"]),
]
def path(goals,vols,clo,ordr):
    need=set(goals)
    for g in goals: need|=clo[g]
    uni=all(not g.startswith("S") for g in goals)   # university paths assume the school path
    return [c for c in ordr if c in need and not (uni and c.startswith("S"))]
def shelf_fields(root):
    """Read the fields line of each YAML block in the shelf files, if they exist."""
    import glob,re,os
    out={}
    for f in sorted(glob.glob(os.path.join(root,"[A-Z]-*.md"))):
        code=None
        for line in open(f):
            m=re.match(r"code:\s*(\S+)",line)
            if m: code=m.group(1)
            if line.startswith("fields:") and code:
                out[code]=[n for n in FIELDS if n in re.findall(r'"([^"]+)"',line)]
    return out
def block_errors(vols):
    """Compare the YAML blocks of the shelf files with the catalogue."""
    import glob,re
    by={v["code"]:v for v in vols}; seen=set(); errs=[]
    parts=["Why read it","Milestone","Chapters","Pictures","Labs","Simulations","Sources","Lean","Links"]
    for f in sorted(glob.glob(os.path.join(HERE,"..","[A-Z]-*.md"))):
        fn=os.path.basename(f)
        for m in re.finditer(r"^### ([A-Z]\d+) (.+?)\n(.*?)(?=^### |^## |\Z)",open(f).read(),re.S|re.M):
            c,t,body=m.groups(); w=f"{fn} {c}"
            if c not in by: errs.append(f"{w}: not in the catalogue"); continue
            if c in seen: errs.append(f"{w}: second block")
            seen.add(c); v=by[c]
            y=re.search(r"```yaml\n(.*?)```",body,re.S)
            if not y: errs.append(f"{w}: no YAML block"); continue
            d={k:x.split(" #")[0].strip() for k,x in re.findall(r"^(\w+):[ ]*(.*)$",y.group(1),re.M)}
            lst=lambda xs:"["+", ".join(map(str,xs))+"]"
            want=dict(code=c,title=v["title"],slug=slug(v["title"]),shelf=c[0],level=v["level"],prereqs=lst(v["prereqs"]),
                      math3=lst(v["math3"]),physics3=lst(v["physics3"]),pages=str(v["pages"]),status="planned")
            if "year" in v: want["year"]=str(v["year"])
            if "grades" in v: want["grades"]=lst(v["grades"])
            if v["level"] in ("graduate","research"): want["state"]="2026-12"
            if t.strip()!=v["title"]: errs.append(f"{w}: heading {t!r}")
            for k,x in want.items():
                if d.get(k,"").strip('"')!=x: errs.append(f"{w}: {k} is {d.get(k)!r}, want {x!r}")
            got=re.findall(r'"([^"]+)"',d.get("fields",""))
            if not got: errs.append(f"{w}: no fields")
            for g in got:
                if g not in FIELDS: errs.append(f"{w}: unknown field {g!r}")
            need=parts+(["Recent research"] if v["level"] in ("graduate","research") else [])+(["Wrong ideas","For adults"] if c[0]=="S" else [])
            for q in need:
                if f"**{q}.**" not in body: errs.append(f"{w}: no part {q!r}")
            if "\u2014" in body or "\u2013" in body: errs.append(f"{w}: em or en dash")
            for b in set(re.findall(r"(?<![\w:.-])([SFMCGDBPANHELTX]\d{1,2})(?![\w.-])",re.sub(r"(math3|physics3):\w+","",(body.split("**Links.**")+[""])[1].split("\n")[0]))):
                if b not in by: errs.append(f"{w}: names {b}, which is not in the catalogue")
    for c in by:
        if c not in seen: errs.append(f"{c}: no block in a shelf file")
    return errs
if __name__=="__main__":
    vols=load(); cmd=sys.argv[1] if len(sys.argv)>1 else "check"
    errs,clo=check(vols)
    if cmd=="check":
        print("\n".join(errs) or "ok"); print(len(vols),"volumes",sum(v["pages"] for v in vols),"pages")
        from collections import Counter
        print(Counter(v["level"] for v in vols)); print(Counter(v["code"][0] for v in vols))
        for name,env in (("math3","MATH3_ROADMAP"),("physics3","PHYSICS3_ROADMAP")):
            if sibling_levels(name,env) is None: print(f"{name} codes not checked: no roadmap.yaml of {name}-handbook (set {env})")
        sys.exit(1 if errs else 0)
    elif cmd=="yaml":
        for v in vols:
            print(f"### {v['code']} {v['title']}\n\n```yaml\ncode: {v['code']}\ntitle: {v['title']}\nslug: {slug(v['title'])}\nshelf: {v['code'][0]}\nlevel: {v['level']}")
            if "year" in v: print(f"year: {v['year']}")
            if "grades" in v: print(f"grades: {v['grades']}")
            print(f"prereqs: [{', '.join(v['prereqs'])}]\nmath3: [{', '.join(v['math3'])}]\nphysics3: [{', '.join(v['physics3'])}]\npages: {v['pages']}\nfields: []\nstatus: planned"+("\nstate: 2026-12" if v["level"] in ("graduate","research") else "")+f"\n```\n")
    elif cmd=="table":
        for sh,name in SHELVES.items():
            vs=[v for v in vols if v["code"][0]==sh]
            print(f"\n### {sh}: {name} ({len(vs)} volumes, {sum(v['pages'] for v in vs)} pages)\n")
            print("| Code | Title | Level | Year or grades | Pages | Prerequisites | Math 3.0 |\n| --- | --- | --- | --- | --- | --- | --- |")
            for v in vs:
                yg=str(v.get("year","")) or ", ".join(map(str,v.get("grades",[])))
                print(f"| {v['code']} | {v['title']} | {v['level']} | {yg} | {v['pages']} | {', '.join(v['prereqs'])} | {', '.join(x[6:] for x in v['math3'])} |")

    elif cmd=="shelves":
        for sh,name in SHELVES.items():
            vs=[v for v in vols if v["code"][0]==sh]; ls=[l for l in LEVELS if any(v["level"]==l for v in vs)]
            print(f"| {name} | {sh} | {SUBJECTS[sh]} | {', '.join(ls) if len(ls)<4 else ls[0]+' to '+ls[-1]} | {len(vs)} |")
    elif cmd=="blocks":
        e=block_errors(vols); print("\n".join(e) or "ok"); sys.exit(1 if e else 0)
    elif cmd=="order":
        print(", ".join(order(vols)))
    elif cmd in ("paths","graph","phases","coverage","branches"):
        by={v["code"]:v for v in vols}; ordr=order(vols); dep=dependents(vols,clo)
        pg=lambda cs: sum(by[c]["pages"] for c in cs)
        if cmd=="paths":
            print("| # | Reader | Goals | Codes | Volumes | Pages |\n| --- | --- | --- | --- | --- | --- |")
            for i,(r,g) in enumerate(PATHS):
                cs=path(g,vols,clo,ordr)
                print(f"| {i} | {r} | {', '.join(g)} | {', '.join(cs)} | {len(cs)} | {pg(cs):,} |")
        elif cmd=="graph":
            E=sum(len(v["prereqs"]) for v in vols); M=sum(len(v["math3"]) for v in vols)
            m3=sorted({x for v in vols for x in v["math3"]})
            depth={}
            for c in ordr: depth[c]=1+max([depth[p] for p in by[c]["prereqs"]],default=0)
            deep=max(ordr,key=lambda c:depth[c]); chain=[deep]
            while by[chain[-1]]["prereqs"]:
                chain.append(max(by[chain[-1]]["prereqs"],key=lambda p:depth[p]))
            sinks=[c for c in ordr if dep[c]==0]; srcs=[c for c in ordr if not by[c]["prereqs"]]
            print(f"- volumes {len(vols)}; biology edges {E}; math3 edges {M}; distinct math3 volumes {len(m3)}")
            print("- Math 3.0 volumes used:", ", ".join(x[6:] for x in m3))
            print("- Physics 3.0 volumes used:", ", ".join(sorted({x[9:] for v in vols for x in v["physics3"]})))
            print(f"- longest chain {depth[deep]}: "+" -> ".join(reversed(chain)))
            print(f"- sources {len(srcs)}: {', '.join(srcs)}")
            print(f"- sinks {len(sinks)}: {', '.join(sinks)}\n")
            print("| Code | Title | Level | Direct prerequisites | Depth | Dependents (all) |\n| --- | --- | --- | --- | --- | --- |")
            for c in ordr:
                v=by[c]; print(f"| {c} | {v['title']} | {v['level']} | {len(v['prereqs'])} | {depth[c]} | {dep[c]} |")
        elif cmd=="phases":
            def tab(cs):
                print("| Order | Volume | Pages | Dependents | Prerequisites |\n| --- | --- | --- | --- | --- |")
                for i,c in enumerate(cs,1):
                    v=by[c]; print(f"| {i} | {c} {v['title']} | {v['pages']} | {dep[c]} | {', '.join(v['prereqs'])} |")
                print(f"\nTotal: {len(cs)} volumes, {pg(cs):,} pages.\n")
            def wave(sel):
                cs=[c for c in ordr if sel(by[c])]
                # inside a phase: topological, with more dependents first
                out=[];seen=set()
                while cs:
                    ready=[c for c in cs if all(p in seen or p not in cs for p in by[c]["prereqs"])]
                    c=max(ready,key=lambda c:(dep[c],-ordr.index(c))); out.append(c); seen.add(c); cs.remove(c)
                return out
            for name,sel in [("Phases 1 and 2: year 1",lambda v:v.get("year")==1),("Phase 4: year 2",lambda v:v.get("year")==2),
                             ("Phase 5: year 3",lambda v:v.get("year")==3),("Phase 6: year 4",lambda v:v.get("year")==4),
                             ("Phase 7: graduate",lambda v:v["level"]=="graduate"),
                             ("Phase 8: research",lambda v:v["level"]=="research"),
                             ("School track",lambda v:v["level"] in ("elementary","middle","high"))]:
                print(f"### {name}\n")
                if name=="School track":   # written high school first, then middle, elementary, olympiad
                    cs=[c for c in ordr if sel(by[c])]; oly=["S26","S27"]
                    key=lambda c:({"high":0,"middle":1,"elementary":2}[by[c]["level"]], ordr.index(c))
                    tab(sorted([c for c in cs if c not in oly],key=key)+oly)
                else: tab(wave(sel))
        elif cmd=="coverage":
            import os
            ph=shelf_fields(os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
            print("| Field | School | Undergraduate | Graduate | Research |\n| --- | --- | --- | --- | --- |")
            bad=[]
            for d in FIELDS:
                cs=[c for c in ordr if d in ph.get(c,[])]
                f=lambda L:", ".join(link(by[c]) for c in cs if by[c]["level"] in L) or "none"
                g,r=f(["graduate"]),f(["research"])
                if g=="none" or r=="none": bad.append(d)
                print(f"| {d} | {f(['elementary','middle','high'])} | {f(['undergraduate'])} | {g} | {r} |")
            print(f"\nThe shelf files give fields for {len(ph)} of {len(vols)} volumes.\n")
            print("Fields without a graduate or a research volume:", "; ".join(bad) or "none.")
            miss=[c for c in ordr if not ph.get(c)]
            if miss: print("\nVolumes without fields:", ", ".join(miss)+".")
            sys.exit(1 if bad or miss else 0)
        elif cmd=="branches":
            print("| Branch | Home volumes |\n| --- | --- |")
            for b,h in BRANCHES: print(f"| {b} | {', '.join(link(by[c])+' '+by[c]['title'] for c in h.split(','))} |")
    elif cmd=="volumes":
        from collections import Counter
        by={v["code"]:v for v in vols}; ordr=order(vols)
        T=lambda vs: sum(v["pages"] for v in vs)
        print("# All volumes\n")
        print("This file is generated from the master catalogue by `python3 tools/regen.py` (README.md, section \"The checks\"). Do not edit it by hand. It lists every volume of Biology 3.0 by level, and inside a level by shelf and code. Each code links to the plan of the volume in its shelf file.\n")
        print("## Totals\n\n| Level | Volumes | Pages |\n| --- | --- | --- |")
        for l in LEVELS:
            vs=[v for v in vols if v["level"]==l]; print(f"| {l} | {len(vs)} | {T(vs):,} |")
        print(f"| total | {len(vols)} | {T(vols):,} |\n")
        print("| Shelf | Volumes | Pages |\n| --- | --- | --- |")
        for sh,name in SHELVES.items():
            vs=[v for v in vols if v["code"][0]==sh]; print(f"| [{sh} {name}]({FILES[sh]}) | {len(vs)} | {T(vs):,} |")
        print("\n## Shelves by level\n")
        print("| Shelf | " + " | ".join(LEVELS) + " |\n| --- |" + " --- |"*len(LEVELS))
        for sh,name in SHELVES.items():
            c=Counter(v["level"] for v in vols if v["code"][0]==sh)
            print(f"| {sh} | " + " | ".join(str(c.get(l,"")) for l in LEVELS) + " |")
        for l in LEVELS:
            vs=[v for v in vols if v["level"]==l]
            print(f"\n## {l.capitalize()}\n")
            if l in ("elementary","middle","high"):
                print("| Code | Title | Grades | Prerequisites | Math 3.0 | Pages |\n| --- | --- | --- | --- | --- | --- |")
                for v in vs:
                    g=v["grades"]; gs=f"{g[0]} to {g[-1]}" if len(g)>1 else str(g[0])
                    print(f"| {link(v)} | {v['title']} | {gs} | {', '.join(v['prereqs']) or 'none'} | {', '.join(x[6:] for x in v['math3']) or ''} | {v['pages']} |")
            elif l=="undergraduate":
                for y in (1,2,3,4):
                    ys=[v for v in vs if v["year"]==y]
                    print(f"### Year {y} ({len(ys)} volumes, {T(ys):,} pages)\n")
                    print("| Code | Title | Prerequisites | Math 3.0 | Pages |\n| --- | --- | --- | --- | --- |")
                    for v in ys:
                        print(f"| {link(v)} | {v['title']} | {', '.join(v['prereqs'])} | {', '.join(x[6:] for x in v['math3'])} | {v['pages']} |")
                    print()
            else:
                print("| Code | Title | Shelf | Prerequisites | Math 3.0 | Pages |\n| --- | --- | --- | --- | --- | --- |")
                for v in vs:
                    print(f"| {link(v)} | {v['title']} | {v['code'][0]} | {', '.join(v['prereqs'])} | {', '.join(x[6:] for x in v['math3'])} | {v['pages']} |")
        print("\n## Reading order\n\nA topological order of the graph: every volume comes after all its prerequisites, and ties go to the lower level and year, then to the order of the catalogue. The reading paths of paths.md are taken from this order.\n")
        print(", ".join(ordr))
