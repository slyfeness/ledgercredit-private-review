from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path

root=Path("inputs")
ref=Path("ref")
selection=json.loads((root/"SELECTION.json").read_bytes())
condition_hashes=json.loads((root/"CONDITION_HASHES.json").read_bytes())
narrative=json.loads(Path("ref_notes.json").read_bytes())
mapping=json.loads(Path("ref_states.json").read_bytes())
output={}
issues=[]
for q in selection["selected_ids"]:
    src=root/q
    data=(src/"PREPARED.json").read_bytes()
    assert sha256(data).hexdigest()==selection["traces"][q]["artifact_sha256"]
    d=json.loads(data)
    path=ref/(q+"__rep1")
    path.mkdir(parents=True,exist_ok=True)
    raw=(src/"CONDITIONS.json").read_bytes()
    assert sha256(raw).hexdigest()==condition_hashes[q]
    (path/"CONDITIONS.json").write_bytes(raw)
    if q not in narrative:
        continue
    condition_set=json.loads(raw)["conditions"]
    ids=[x["id"] for x in condition_set]
    chosen=set(ids)
    record=narrative[q]
    understanding,plan,quote,candidates=record["start"]
    ok_ids={}
    def state():
        return {"candidates":[{"name":key,"status":v} for key,v in candidates.items()],
                "confirmed":[{"id":key,"basis":ok_ids[key]} for key in ids if key in ok_ids],
                "open":[key for key in ids if key not in ok_ids]}
    rows=[{"type":"start","understanding":understanding,"state":state(),"next_plan":plan,"quote":quote}]
    assert len(record["calls"])+2==len(d["rings"])
    for i,details in enumerate(record["calls"],1):
        action,facts,conclusion,next_plan,quote=details[:5]
        prior=state()
        if len(details)>5 and details[5]:
            candidates.update(details[5])
        steps=mapping[q].get(str(i),{})
        assert set(steps)<=chosen
        for key,v in steps.items():
            if v is None:
                ok_ids.pop(key,None)
            else:
                ok_ids[key]=v
        new=state()
        changed=[]
        if new["candidates"]!=prior["candidates"]:
            changed.append("候选变化："+"；".join(f"{k}（{v}）" for k,v in details[5].items()))
        old_ids={v["id"]:v["basis"] for v in prior["confirmed"]}
        now_ids={v["id"]:v["basis"] for v in new["confirmed"]}
        updates=[k for k in ids if k in now_ids and now_ids[k]!=old_ids.get(k)]
        removed=[k for k in ids if k in old_ids and k not in now_ids]
        if updates:
            changed.append("确认或更新 "+"、".join(updates))
        if removed:
            changed.append("撤回 "+"、".join(removed))
        novel={str(h["docid"]) for call in d["rings"][i]["calls"] for h in call["returned"] if "snippet" in h}
        assert all(str(f[0]) in novel for f in facts),(q,i,novel)
        rows.append({"type":"call","stage":i,"action":action,"new_from_return":[{"fact":f,"docid":doc} for doc,f in facts],
                     "conclusion":conclusion,"state":new,"state_change":"；".join(changed) if changed else "没有变化",
                     "next_plan":next_plan,"quote":quote})
    basis,unresolved,quote=record["final"]
    final=d["rings"][-1]["formal_answer"]
    for key,v in mapping[q].get("final",{}).items():
        assert key in chosen
        if v is None:
            ok_ids.pop(key,None)
        else:
            ok_ids[key]=v
    rows.append({"type":"final","final_answer":final,"basis":basis,"unresolved":unresolved,"state":state(),"quote":quote})
    for i,r in enumerate(rows):
        quote=r["quote"]
        source=d["quote_sources"][i]["thought"]
        allowed=source[-1:]+([final] if i==len(rows)-1 and final!="未交卷" else [])
        if quote and not any(quote in s for s in allowed):
            issues.append([q,i,"quote"])
        if len(quote.split())>20:
            issues.append([q,i,"quote_words"])
    output[q]=rows
if issues:
    print(json.dumps({"issues":issues}))
    raise SystemExit(1)
for q,rows in output.items():
    p=ref/(q+"__rep1")/"REF_CODEX.jsonl"
    p.write_text("".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows),encoding="utf-8",newline="\n")
print(json.dumps({"reference_rings":{q:len(rows) for q,rows in output.items()},
                  "verified":True,"assembled_utc":datetime.now(timezone.utc).isoformat()}))