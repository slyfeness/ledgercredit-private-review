from hashlib import sha256
from pathlib import Path
import json, sys
import re, unicodedata
v7=Path(r"C:/Users/24413/.codex/chain-extract-v7-20261124")
ids=("270","299","319","301","405","183","233","342")
path=Path(r"C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/V31_REVIEW20_COMPLETE/work_bcp/GOLD.json")
sys.path[:0]=[r"C:/Users/24413/.codex/chain-reader-v8-20261124"]
import grade_v8
grade_v8.IDS=ids
gold=grade_v8.selected_gold(path)
manifest=json.loads((v7/"RESULT_HASHES.json").read_bytes())
def normalize(s):
    return " ".join(re.findall(r"[^\W_]+",unicodedata.normalize("NFKD", s).casefold()))
def alias_signature(s):
    norm=normalize(s)
    words=norm.split()
    if words[:1]==["the"]:
        words.pop(0)
    return tuple(w for w in words if len(w)!=1)
out={}
for q in ids:
    rel=f"S/{q}__rep1/R1/STATE.jsonl"
    raw=(v7/"results"/rel).read_bytes()
    assert sha256(raw).hexdigest()==manifest[rel]
    timeline=[{"stage":row["stage"],"candidate":next((r["name"] for r in row["state"]["candidates"] if r["status"]=="当前"),None)}
              for line in raw.splitlines() if (row:=json.loads(line))["type"]!="final"]
    names=list(dict.fromkeys(row["candidate"] for row in timeline if row["candidate"]))
    diagnostic=[]
    for n in names:
        sig=alias_signature(n)
        exact=any(normalize(n)==normalize(g) for g in gold[q])
        alias=any(sig==alias_signature(g) and sig for g in gold[q])
        overlap=max((len(set(sig)&set(alias_signature(g))) for g in gold[q]),default=0)
        prefix=max((len(set(sig)&set(alias_signature(g)))/max(1,min(len(sig),len(alias_signature(g)))) for g in gold[q]),default=0)
        key=sha256((q+"\0"+n).encode()).hexdigest()[:10]
        diagnostic.append({"id":key,"exact":bool(exact),"alias":bool(alias),"shared":overlap,"short_cover":round(prefix,3),
            "sizes":[len(sig),[len(alias_signature(g)) for g in gold[q]]],
            "positions":[r["stage"] for r in timeline if r["candidate"]==n]})
    print(q,diagnostic)
    out[q]={"gold":gold[q],"timeline":timeline,"diagnostic":diagnostic}
Path("grading_v113.internal.json").write_text(json.dumps(out,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8",newline="\n")
