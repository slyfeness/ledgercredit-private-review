"""Run the sample on the shared local Judge with separate, sealed phases."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import http.client
import json
import os
from pathlib import Path
import sys
from time import monotonic
from urllib.parse import urlsplit

from chain_extractor import encode, jsonl, load, replace_text
from chain_extractor_v2 import judge
from chain_extractor_v7 import candidate_equivalent
from chain_reader_v8 import one_line, validate_reader, validate_subgoals

IDS={"170":"C","528":"C","688":"C","266":"W","231":"W","55":"N","694":"N","1247":"N"}
RUNS=("R1","R2")
READER_RUNS={"R1a":"R1","R1b":"R1","R2a":"R2"}
SPLIT="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
CANDIDATE="当前"
EXPECTED={"55":[12,14,15,16,17],"266":[12],"694":[14]}


def current(state):
    return next((r["name"] for r in state if r["status"]==CANDIDATE),None)


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line]


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def frozen_split(path):
    assert digest(path)==SPLIT
    split=load(path)
    train,test=(set(map(str,split[k])) for k in ("train","test"))
    assert (len(train),len(test))==(664,166) and not train&test and set(IDS)<=train and not set(IDS)&test


def connect(work,control):
    service=load(work/"SERVICE_RECEIPT.json")
    assert service["job"]==os.environ["SLURM_JOB_ID"]
    assert (service["tp"],service["replicas"],service["eager"],service["prefix_cache"])==(1,4,False,True)
    urls=service["endpoints"]
    assert len(urls)==4
    for url in urls:
        dest=urlsplit(url)
        assert dest.scheme=="http" and dest.hostname=="127.0.0.1" and dest.path=="/v1"
        conn=http.client.HTTPConnection(dest.hostname,dest.port,timeout=8)
        try:
            conn.request("GET","/v1/models")
            result=conn.getresponse()
            assert result.status==200 and any(r["id"]=="gpt-oss-120b" for r in json.loads(result.read())["data"])
        finally:
            conn.close()
    hashes=load(control/"PROMPT_HASHES.json")
    prompts={}
    for phase,checksum in hashes.items():
        p=control/f"prompt_v8_{phase}.txt"
        assert digest(p)==checksum
        prompts[phase]=p.read_text(encoding="utf-8")
    cfg=load(control/"config_v7.json")
    assert (cfg["model"],cfg["temperature"],cfg["seed"],cfg["reasoning_effort"],cfg["max_tokens"])==(
        "gpt-oss-120b",0,2026112004,"medium",16384)
    return cfg,urls,prompts


def request(work, key, prompt, payload, cfg, check):
    receipts=[]
    for i in (1,2):
        value,error,raw=judge(work,key+f"-pass{i}",prompt,payload,cfg,max_retries=0)
        valid=not error and check(value)
        receipts.append({**raw[0],"attempt":i,"schema_valid":bool(valid),
                         "validation_error":None if valid else (error or "validation_failed")})
        if valid:
            return {"status":"已判","result":value,"attempts":receipts}
    return {"status":"未判","result":None,"attempts":receipts}


def strict_origins(source,q,meta):
    from ledger_grpo.ledgercredit.stages import tool_event
    from ledger_grpo.ledgercredit.ledger import repeat_flags
    p=source/(q+"__rep1")/"trajectory.json"
    assert digest(p)==meta["trace_sha256"]
    trace=load(p)
    received=sorted((r for r in trace["rounds"] if r.get("response_received")),key=lambda r:r["round_id"])
    following={a["round_id"]:b for a,b in zip(received,received[1:])}
    earlier,seen,results=[],set(),{}
    rids=sorted({e["round_id"] for e in trace["tool_events"]})
    for step,rid in enumerate(rids,1):
        origins=[]
        ids=[]
        for event in sorted((e for e in trace["tool_events"] if e["round_id"]==rid),key=lambda e:e["dispatch_order"]):
            next_round=following.get(rid,{})
            fed=bool(next_round.get("token_accounting",{}).get("exact_prompt_token_ids_equal") and any(
                m.get("role")=="tool" and m.get("tool_call_id")==event["tool_call_id"]
                and m.get("content")==event["exact_result"] for m in next_round.get("actor_visible_messages",[])))
            row=tool_event(event,0,fed)
            if fed and row["status"]=="ok":
                _,strict=repeat_flags(row,[r for _,r in earlier],seen)
                if strict:
                    known=[old for old,e in earlier if (e["tool"],e["query_norm"],e["return_sha256"])==
                           (row["tool"],row["query_norm"],row["return_sha256"])]
                    origins.append(min(known))
                    ids.append(event["event_id"])
                earlier.append((step,row))
                seen.update(r["docid"] for r in row["returned_docids"])
        assert ids==meta["strict"][str(step)]
        if origins:
            results[step]=sorted(set(origins))
    assert list(results)==EXPECTED.get(q,[])
    return results


def facts_from_v7(v7,q,run,meta,origins):
    path=v7/"delivery"/"S"/(q+"__rep1")/run
    raw={(r["phase"],r["stage"]):r for r in rows(path/"RAW.jsonl") if not r["error"]}
    state=rows(path/"STATE.jsonl")
    def payload(phase,t):
        return json.loads(raw[phase,t]["request"]["messages"][1]["content"])
    start=payload("S",0)
    question=start["question"]
    kind=start["所问对象类型"]
    start_cands=state[0]["state"]["candidates"]
    start_line="#0｜起点｜计划："+one_line(raw["S",0]["parsed"].get("plan"))+"｜候选："+(
        "；".join(f"{r['name']}（{r['status']}）" for r in start_cands) or "无")
    cases=[]
    for t in range(1,meta["steps"]+1):
        a1=payload("A1",t)
        # Keep the candidate snapshot and static question conditions. The v7 model's checked/unchecked values are omitted.
        a1["state"]={"candidates":a1["state"]["candidates"]}
        a2=payload("A2",t)
        documents=[d for r in a2["returns"] for d in r["returned"]]
        new={d["docid"] for d in documents if "sentences" in d}
        old={d["docid"] for d in documents if "sentences" not in d}-new
        before=state[t-1]["state"]["candidates"]
        after=state[t]["state"]["candidates"]
        added=[r["name"] for r in after if not any(candidate_equivalent(r["name"],p["name"]) for p in before)]
        excluded_before=[r["name"] for r in before if r["status"]=="已排除"]
        excluded=[r["name"] for r in after if r["status"]=="已排除"
                  and not any(candidate_equivalent(r["name"],x) for x in excluded_before)]
        main_before,main_after=current(before),current(after)
        from mechanisms_v7 import candidates_equal
        cases.append({"stage":t,"a1":a1,"new_docs":len(new),"old_docs":len(old),"repeat_of":origins.get(t,[]),
                      "conclusion":raw["B",t]["parsed"].get("conclusion"),"candidate_changed":not candidates_equal(before,after),
                      "candidate":main_after,"candidate_added":added,"new_excluded":excluded,
                      "excluded_before":excluded_before,"reinstated":bool(main_after and not candidate_equivalent(main_after,main_before)
                             and any(candidate_equivalent(main_after,x) for x in excluded_before))})
    return {"query_id":q,"group":IDS[q],"question":question,"answer_type":kind,"start_line":start_line,"stages":cases}


def compact_line(case, subgoals):
    t=case["stage"]
    query="；".join((f"[{i}] " if len(case["a1"]["queries"])>1 else "")+one_line(text)
                  for i,text in enumerate(case["a1"]["queries"],1))
    goal_text="；".join(f"{i}（查询 {g['query_index']}）{one_line(g['object'])}｜{one_line(g['attribute'])}"
                      for i,g in enumerate(subgoals,1)) if subgoals is not None else "未判"
    repeats="｜严格重复："+"、".join(f"#{i}" for i in case["repeat_of"]) if case["repeat_of"] else ""
    cands="无变化"
    if case["candidate_changed"]:
        cands="当前="+(case["candidate"] or "无")
        if case["candidate_added"]:
            cands+="；新增 "+"、".join(case["candidate_added"])
        if case["new_excluded"]:
            cands+="；新排除 "+"、".join(case["new_excluded"])
    return (f"#{t}｜子目标：{goal_text}｜查询：{query}｜新 {case['new_docs']} 旧 {case['old_docs']}{repeats}"
             f"｜结论：{one_line(case['conclusion']) or '—'}｜候选：{cands}")


def a1(work,v7,source,control,cfg,urls,prompts):
    source_meta=load(v7/"SELECTION.json")
    ids=list(IDS)
    chains={}
    tasks=[]
    for j,q in enumerate(ids):
        meta=source_meta["traces"][q]
        assert meta["group"]==IDS[q] and source_meta["split_sha256"]==SPLIT
        origins=strict_origins(source,q,meta)
        for k,run in enumerate(RUNS):
            chain=facts_from_v7(v7,q,run,meta,origins)
            chains[q,run]=chain
            for case in chain["stages"]:
                tasks.append((q,run,case,urls[(2*j+k)%4]))
    def one(task):
        q,run,case,url=task
        p=case["a1"]
        return q,run,case["stage"],request(work/"cache/A1"/q/run,str(case["stage"]),prompts["A1"],p,{**cfg,"url":url},
                lambda value:validate_subgoals(value,len(p["queries"]),{r["id"] for r in p["thinking_before"]}))
    tagged={}
    with ThreadPoolExecutor(max_workers=64) as pool:
        for q,run,t,result in pool.map(one,tasks):
            tagged[q,run,t]=result
    for (q,run),chain in chains.items():
        tid=q+"__rep1"
        subdir=work/"SUBGOALS"/tid
        output=work/"COMPACT"/tid
        subdir.mkdir(parents=True,exist_ok=True)
        output.mkdir(parents=True,exist_ok=True)
        seq=[]
        compact=[]
        sealed={"query_id":q,"group":chain["group"],"question":chain["question"],
                "answer_type":chain["answer_type"],"start_line":chain["start_line"],"stages":[]}
        for case in chain["stages"]:
            t=case["stage"]
            label=tagged[q,run,t]
            goals=label["result"]["subgoals"] if label["result"] is not None else None
            line=compact_line(case,goals)
            compact.append(line)
            seq.append({"stage":t,**label})
            sealed["stages"].append({**{key:value for key,value in case.items() if key!="a1"},"subgoals":goals,"line":line})
        jsonl(subdir/f"{run}.jsonl",seq)
        replace_text(output/f"{run}.json",encode(sealed)+"\n")
        replace_text(output/f"{run}.md","\n".join(["题目："+chain["question"],"所问对象类型："+chain["answer_type"],chain["start_line"],*compact])+"\n")
    files=sorted(p for k in ("SUBGOALS","COMPACT") for p in (work/k).rglob("*") if p.is_file())
    return {"requests":sum(len(r["attempts"]) for r in tagged.values()),"initial":len(tasks),
            "unknown":sum(r["status"]=="未判" for r in tagged.values()),
            "files":{p.relative_to(work).as_posix():digest(p) for p in files}}


def reader(work,cfg,urls,prompts):
    seal=load(work/"REF/SEAL.json")
    assert all(digest(work/name)==value for name,value in seal["hashes"].items())
    assert set(seal["trajectories"])==set(IDS)
    prior=load(work/"A1_RECEIPT.json")
    assert prior["files"]==seal["a1_hashes"]
    assert all(digest(work/name)==value for name,value in prior["files"].items())
    tasks=[]
    memory=[]
    for j,q in enumerate(IDS):
        tid=q+"__rep1"
        for k,(variant,run) in enumerate(READER_RUNS.items()):
            chain=load(work/"COMPACT"/tid/f"{run}.json")
            counts={s["stage"]:len(s["subgoals"]) if s["subgoals"] is not None else 0 for s in chain["stages"]}
            past=[chain["start_line"]]
            for s in chain["stages"]:
                payload={"题目":chain["question"],"所问对象类型":chain["answer_type"],
                         "此前链":past[:],"本步":s["line"]}
                tasks.append((q,variant,s["stage"],payload,counts,urls[(2*j+(run=="R2"))%4]))
                past.append(s["line"])
        memory.extend((q,rep,{"题目":chain["question"],"所问对象类型":chain["answer_type"]},urls[(j+rep)%4])
                      for rep in (1,2))
    def run(t):
        q,variant,step,payload,counts,url=t
        label=request(work/"cache/R"/q/variant,str(step),prompts["R"],payload,{**cfg,"url":url},
                      lambda value: validate_reader(value,step,counts))
        return q,variant,{"stage":step,**label}
    def recall(t):
        q,rep,payload,url=t
        label=request(work/"cache/M"/q,str(rep),prompts["M"],payload,{**cfg,"url":url},
                      lambda obj:isinstance(obj,dict) and "answer" in obj and (
                          obj["answer"] is None or isinstance(obj["answer"],str) and bool(obj["answer"].strip())))
        return {"query_id":q,"rep":rep,**label}
    organized={(q,variant):[] for q in IDS for variant in READER_RUNS}
    with ThreadPoolExecutor(max_workers=96) as pool:
        r_future=pool.submit(lambda: list(pool.map(recall,memory)))
        for q,variant,row in pool.map(run,tasks):
            organized[q,variant].append(row)
        memory_rows=r_future.result()
    for (q,variant),seq in organized.items():
        p=work/"READER"/(q+"__rep1")
        p.mkdir(parents=True,exist_ok=True)
        jsonl(p/f"{variant}.jsonl",seq)
    jsonl(work/"MEMORY.jsonl",memory_rows)
    reader_rows=[r for seq in organized.values() for r in seq]
    return {"reader_initial":len(tasks),"reader_requests":sum(len(r["attempts"]) for r in reader_rows),
            "reader_unknown":sum(r["status"]=="未判" for r in reader_rows),
            "memory_initial":len(memory),"memory_requests":sum(len(r["attempts"]) for r in memory_rows),
            "memory_unknown":sum(r["status"]=="未判" for r in memory_rows)}


def main():
    phase,wr,vr,sr,sp=sys.argv[1:]
    work,v7,source,split=map(Path,(wr,vr,sr,sp))
    control=Path(__file__).parent
    frozen_split(split)
    cfg,urls,prompts=connect(work,control)
    t=monotonic()
    result=(a1(work,v7,source,control,cfg,urls,prompts) if phase=="A1" else reader(work,cfg,urls,prompts))
    result.update(seconds=monotonic()-t, step_id=f"{os.environ['SLURM_JOB_ID']}.{os.environ['SLURM_STEP_ID']}")
    replace_text(work/(phase+"_RECEIPT.json"),encode(result)+"\n")
    print(encode({key:value for key,value in result.items() if key!="files"}),flush=True)


if __name__=="__main__":
    main()
