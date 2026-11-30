"""Re-derive the v7 mechanisms from original v7 results, without model calls."""
from collections import defaultdict, Counter
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).with_name("code")))
from chain_extractor import jsonl, replace_text
from mechanisms_v7 import agreed_events, derive, markdown_table

EXPECTED={"55":[12,14,15,16,17],"266":[12],"694":[14]}


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line]


def results(v7, q, run):
    folder=v7/"results"/"S"/(q+"__rep1")/run
    raw=rows(folder/"RAW.jsonl")
    calls={}
    for x in raw:
        if not x["error"]:
            calls[x["phase"],x["stage"]]=x
    return folder,calls


def payload(receipt):
    return json.loads(receipt["request"]["messages"][1]["content"])


def main(v7, out):
    selected=json.loads((v7/"SELECTION.json").read_bytes())
    by_id={r["query_id"]:r for r in rows(v7/"results"/"CONDITIONS.jsonl")}
    existing=rows(v7/"results"/"MECHANISMS.jsonl")
    assert len(existing)==len(by_id)==40
    counts=defaultdict(Counter)
    changes=[]
    repaired=[]
    for item in existing:
        tid=item["trajectory_id"]
        q=tid.removesuffix("__rep1")
        meta=selected["traces"][q]
        expected=[int(k) for k,v in meta["strict"].items() if v]
        assert expected==EXPECTED.get(q,[])
        group=item["group"]
        for run in ("R1","R2"):
            folder,calls=results(v7,q,run)
            state=rows(folder/"STATE.jsonl")
            docs={}
            plans={}
            for idx in range(1,meta["steps"]+1):
                a2=payload(calls["A2",idx])
                docs[idx]=len({d["docid"] for result in a2["returns"] for d in result["returned"] if "sentences" in d})
                plans[idx]=calls["A1",idx]["parsed"].get("plan_match")
            facts=defaultdict(set)
            for cit in rows(folder/"CITES.jsonl"):
                if cit["phase"]=="A2" and cit["field"]=="new_facts" and cit["applied"]:
                    facts[cit["step"]].update(cit["conditions"])
            claims=Counter(r["step"] for r in rows(folder/"CLAIMS.jsonl") if r["status"]=="无返回依据")
            ordinary=[r["id"] for r in by_id[q]["conditions"] if not r.get("asked")]
            f=payload(calls["F",meta["steps"]+1])
            answer_map={r["id"]:r["text"] for r in f["answer"]}
            answers=[answer_map[k] for k in state[-1]["answer_ids"]]
            fixed=derive(state,ordinary,docs,meta["strict"],plans,facts,claims,answers,meta["terminal"])
            fixed["trajectory_events"]["practical_answer_refs"]=state[-1]["answer_ids"]
            prior=item[run]
            assert len(prior["steps"])==len(fixed["steps"])
            assert fixed["trajectory_events"]==prior["trajectory_events"]
            for x,y in zip(prior["steps"],fixed["steps"]):
                diff={key for key in x.keys()|y.keys() if x.get(key)!=y.get(key)}
                assert diff<={"strict_repeat","strict_repeat_event_ids"}
                if y.get("strict_repeat"):
                    changes.append((group,q,run,y["stage"]))
                counts[group][run]+=bool(y.get("strict_repeat"))
            assert [r["stage"] for r in fixed["steps"] if r.get("strict_repeat")]==expected
            item[run]=fixed
        agreement=agreed_events(item["R1"],item["R2"])
        check={**agreement,"step_events":{k:v for k,v in agreement["step_events"].items() if k!="strict_repeat"}}
        assert json.loads(json.dumps(check))==item["agreement"]
        item["agreement"]=agreement
        repaired.append(item)
    assert sum(c["R1"] for c in counts.values())==sum(c["R2"] for c in counts.values())==7
    assert len(changes)==14
    table=markdown_table(("组","轨迹","R1 严格重复步数","R2 严格重复步数","两遍同一步"),[
        (g,sum(v["group"]==g for v in existing),counts[g]["R1"],counts[g]["R2"],counts[g]["R1"]) for g in ("C","W","N")])
    detail=markdown_table(("轨迹","两遍修复后的严格重复步"),[
        (q+"__rep1","、".join(map(str,steps))) for q,steps in EXPECTED.items()])
    text=["# v7 严格重复重算","","复算 40 条轨迹的 80 份 v7 结果，模型调用 0 次。",
          "原冻结重复步号保存为 JSON 字符串。派生逻辑统一转为整数后再查。","","原表每遍 0 步，修复后每遍 7 步。",
          "",*table,"",*detail,"",
          "55__rep1 第 18 步未投喂，保持排除。逐遍比较差异仅涉及严格重复标志、原事件引用及其两遍交集；其它机制行和统计值保持一致。",""]
    replace_text(out/"V7_STRICT_FIX.md","\n".join(text))
    jsonl(out/"V7_FIXED_INTERNAL.jsonl",repaired)
    print({"tracks":len(repaired),"runs":80,"strict_per_run":7,"other_differences":0})


if __name__=="__main__":
    main(Path(sys.argv[1]),Path.cwd())
