from pathlib import Path
root=Path.cwd()
p=root/"build_delivery_v13.py"
s=p.read_text(encoding="utf-8")
s=s.replace("from collections import Counter, defaultdict","from collections import Counter")
s=s.replace('for key in t["missed_gold"]}) for rr','for key in t["missed_gold"]})} for rr')
p.write_bytes(s.encode("utf-8"))
prior=root.parent/"chain-v123-all14-20261125"
s=(prior/"publish_v123_private.py").read_text(encoding="utf-8")
s=s.replace("chain-v123-all14-20261125","chain-v13-scale-20261125").replace("results_v123","results_v13").replace("Archive v12.3 paired chains for fourteen frozen training trajectories","Archive v13 paired chains for 44 frozen training trajectories")
s=s.replace('    ids = ("170","205","853","18","55","1190","270","299","319","301","405","183","233","342")',
'''    old = ("170","205","853","18","55","1190","270","299","319","301","405","183","233","342")
    new = tuple(r["query_id"] for r in json.loads((root/"SELECTION_v13.json").read_bytes())["selected"])
    ids = old + new
    assert len(ids)==len(set(ids))==44 and all(re.fullmatch(r"[0-9]+",qid) for qid in ids)''')
s=s.replace('    names = {"REPORT.md","CONDITIONS_v10.json","CONDITIONS_holdout.json","ANSWER_TYPES_all14.json"} | {',
'''    names = {"REPORT.md","CONDITIONS_v13_new.json","Q0_COMPARE_14.md","SELECTION_v13.json"} | {''')
s=s.replace('    actual = {p.relative_to(root)', '''    names |= {f"results_v13/CONFIDENCE/{q}__rep1/CONFIDENCE.jsonl" for q in ids}
    assert len(names)==224
    actual = {p.relative_to(root)''')
s=s.replace('p.wait(timeout=420)','p.wait(timeout=900)')
s=s.replace('prefix="direct-v11-"','prefix="direct-v13-"')
(root/"publish_v13_private.py").write_bytes(s.encode("utf-8"))
