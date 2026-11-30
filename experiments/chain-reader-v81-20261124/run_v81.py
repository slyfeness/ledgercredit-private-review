"""Prepare v8.1 compact chains and run independently sealed, loopback requests."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from time import monotonic

sys.path.insert(0,str(Path(__file__).with_name("code")))
from chain_extractor import encode, jsonl, load, replace_text
from chain_extractor_v2 import judge
from chain_extractor_v7 import candidate_equivalent
from chain_reader_v8 import one_line, validate_subgoals
from mechanisms_v7 import candidates_equal
from mechanisms_v81 import validate_reader

OLD={"170":"C","528":"C","688":"C","266":"W","231":"W","55":"N","694":"N","1247":"N"}
HOLD={"205":"C","257":"C","87":"C","323":"W","853":"W","1190":"N","18":"N","1078":"N"}
RUNS={"R1a":"R1","R1b":"R1","R2a":"R2"}
SPLIT="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"


def rows(path):
    return [json.loads(row) for row in path.read_bytes().splitlines() if row]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def freeze_gate(path):
    assert digest(path)==SPLIT
    s=load(path)
    train,test=[set(map(str,s[k])) for k in ("train","test")]
    assert len(train)==664 and len(test)==166 and not train&test
    assert set(OLD)|set(HOLD)<=train


def put_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    replace_text(path,encode(obj)+"\n")


def current(row):
    return next((r["name"] for r in row["state"]["candidates"] if r["status"]=="当前"),None)


def contains(name, collection):
    return isinstance(name,str) and any(candidate_equivalent(name,c) for c in collection)


def source_chain(v7, q, run, group, repeats):
    root=v7/"results"/"S"/(q+"__rep1")/run
    receipts={(r["phase"],r["stage"]):r for r in rows(root/"RAW.jsonl") if not r["error"]}
    states=rows(root/"STATE.jsonl")
    def body(phase,stage):
        return json.loads(receipts[phase,stage]["request"]["messages"][1]["content"])
    initial=body("S",0)
    candidate=states[0]["state"]["candidates"]
    start="#0｜起点｜计划："+one_line(receipts["S",0]["parsed"].get("plan"))+"｜候选："+(
        "；".join(f"{c['name']}（{c['status']}）" for c in candidate) or "无")
    cited=defaultdict(list)
    for row in rows(root/"CITES.jsonl"):
        if row["phase"]=="A2" and row["field"]=="new_facts" and row["applied"]:
            cited[row["step"]].append(row)
    result={"query_id":q,"group":group,"question":initial["question"],"answer_type":initial["所问对象类型"],
            "start_line":start,"timeline":[{"stage":s["stage"],"candidate":current(s),"type":s["type"]} for s in states],"stages":[]}
    for t,before in enumerate(states[:-2],1):
        after=states[t]
        a1=body("A1",t)
        a1["state"]={"candidates":a1["state"]["candidates"]}
        documents=[x for d in body("A2",t)["returns"] for x in d["returned"]]
        new={d["docid"] for d in documents if "sentences" in d}
        old={d["docid"] for d in documents if "sentences" not in d}-new
        lookup={s["id"]:str(d["docid"]) for d in documents for s in d.get("sentences",[])}
        facts=[]
        for item in cited[t]:
            docs=list(dict.fromkeys(lookup[k] for k in item["valid_ids"]))
            assert docs
            facts.append({"text":item["key"],"docids":docs})
        b=receipts["B",t]["parsed"]
        assertions=[c["claim"] for c in b.get("claims",[]) if isinstance(c,dict) and isinstance(c.get("claim"),str)]
        prev,cur=[s["state"]["candidates"] for s in (before,after)]
        excluded=[r["name"] for r in prev if r["status"]=="已排除"]
        added=[r["name"] for r in cur if not contains(r["name"],[z["name"] for z in prev])]
        new_excluded=[r["name"] for r in cur if r["status"]=="已排除" and not contains(r["name"],excluded)]
        main=current(after)
        result["stages"].append({"stage":t, "group":group,"a1":a1,"new_docs":len(new),"old_docs":len(old),
                                 "facts":facts,"assertions":assertions,"conclusion":b.get("conclusion"),
                                 "repeat_of":repeats.get(t,[]),"candidate":main,
                                 "candidate_changed":not candidates_equal(prev,cur),"candidate_added":added,
                                 "new_excluded":new_excluded,"excluded_before":excluded,
                                 "reinstated":bool(main and not candidate_equivalent(main,current(before)) and contains(main,excluded))})
    return result


def prepare(work, v7, v8):
    freeze_gate(v8/"split.json")
    selection=load(v7/"SELECTION.json")
    assert selection["split_sha256"]==SPLIT
    v8_seal=load(v8/"REF/SEAL.json")
    assert all(digest(v8/name)==seal for name,seal in v8_seal["hashes"].items())
    manifest={}
    for q,group in {**OLD,**HOLD}.items():
        chosen=selection["traces"][q]
        assert chosen["group"]==group
        tid=q+"__rep1"
        for run in ("R1","R2"):
            orig={}
            if q in OLD:
                prev=load(v8/"COMPACT"/tid/(run+".json"))
                orig={step["stage"]:step["repeat_of"] for step in prev["stages"] if step["repeat_of"]}
            assert set(orig)=={int(i) for i,items in chosen["strict"].items() if items}
            prepared=source_chain(v7,q,run,group,orig)
            assert len(prepared["stages"])==chosen["steps"]
            path=work/"prepared"/tid/(run+".json")
            put_json(path,prepared)
            manifest[path.relative_to(work).as_posix()]=digest(path)
            if q in OLD:
                old=v8/"SUBGOALS"/tid/(run+".jsonl")
                assert digest(old)==v8_seal["a1_hashes"][old.relative_to(v8).as_posix()]
                dst=work/"SUBGOALS"/tid/(run+".jsonl")
                dst.parent.mkdir(parents=True,exist_ok=True)
                if dst.exists():
                    assert digest(dst)==digest(old)
                else:
                    dst.write_bytes(old.read_bytes())
                render(work,prepared,rows(old),tid,run)
    put_json(work/"PREPARED_HASHES.json",manifest)
    print({"prepared_chains":len(manifest),"existing_A1_reused":16,"train_ids":16})


def render(work, chain, records, tid, run):
    assert [x["stage"] for x in records]==[s["stage"] for s in chain["stages"]]
    out={key:val for key,val in chain.items() if key!="stages"}
    out["stages"]=[]
    for case,label in zip(chain["stages"],records,strict=True):
        t=case["stage"]
        subgoals=None if label["result"] is None else label["result"]["subgoals"]
        qs=case["a1"]["queries"]
        query="；".join((f"[{i}] " if len(qs)>1 else "")+one_line(text) for i,text in enumerate(qs,1))
        goals="；".join(f"{i}（查询 {g['query_index']}）{one_line(g['object'])}｜{one_line(g['attribute'])}"
                      for i,g in enumerate(subgoals,1)) if subgoals is not None else "未判"
        repeats="｜严格重复："+"、".join(f"#{i}" for i in case["repeat_of"]) if case["repeat_of"] else ""
        facts="；".join(f"{i} {one_line(f['text'])}（{','.join(f['docids'])}）"
                       for i,f in enumerate(case["facts"],1)) or "无"
        assertions="；".join(f"{i} {one_line(v)}" for i,v in enumerate(case["assertions"],1)) or "无"
        candidates="无变化"
        if case["candidate_changed"]:
            candidates="当前="+(case["candidate"] or "无")
            if case["candidate_added"]:
                candidates+="；新增 "+"、".join(case["candidate_added"])
            if case["new_excluded"]:
                candidates+="；新排除 "+"、".join(case["new_excluded"])
        line=(f"#{t}｜子目标：{goals}｜查询：{query}｜新 {case['new_docs']} 旧 {case['old_docs']}{repeats}"
              f"｜新事实：{facts}｜结论：{one_line(case['conclusion']) or '无'}｜模型断言：{assertions}｜候选：{candidates}")
        out["stages"].append({**{k:v for k,v in case.items() if k!="a1"},"subgoals":subgoals,"line":line})
    path=work/"COMPACT"/tid/(run+".json")
    put_json(path,out)
    replace_text(path.with_suffix(".md"),"\n".join(["题目："+chain["question"],"所问对象类型："+chain["answer_type"],
                                                  chain["start_line"],*(s["line"] for s in out["stages"])])+"\n")


def check_service(work):
    import http.client
    from urllib.parse import urlsplit
    service=load(work/"SERVICE_RECEIPT.json")
    assert service["job"]==os.environ["SLURM_JOB_ID"]
    assert (service["tp"],service["replicas"],service["eager"],service["prefix_cache"])==(1,4,False,True)
    endpoints=service["endpoints"]
    for url in endpoints:
        p=urlsplit(url)
        assert p.scheme=="http" and p.hostname=="127.0.0.1" and p.path=="/v1"
        conn=http.client.HTTPConnection(p.hostname,p.port,timeout=8)
        try:
            conn.request("GET","/v1/models")
            response=conn.getresponse()
            assert response.status==200 and any(r["id"]=="gpt-oss-120b" for r in json.loads(response.read())["data"])
        finally:
            conn.close()
    return endpoints


def request(cache,key,prompt,body,cfg,validate):
    attempts=[]
    for i in (1,2):
        value,error,raw=judge(cache,key+f".pass{i}",prompt,body,cfg,max_retries=0)
        okay=not error and validate(value)
        attempts.append({**raw[0],"attempt":i,"schema_valid":bool(okay),
                         "validation_error":None if okay else error or "validation_failed"})
        if okay:
            return {"status":"已判","result":value,"attempts":attempts}
    return {"status":"未判","result":None,"attempts":attempts}


def load_runtime(work, control):
    freeze_gate(work/"split.json")
    config=load(control/"config_v7.json")
    assert (config["model"],config["temperature"],config["seed"],config["reasoning_effort"],config["max_tokens"])==(
        "gpt-oss-120b",0,2026112004,"medium",16384)
    hashes=load(control/"PROMPT_HASHES.json")
    prompts={}
    for phase,checksum in hashes.items():
        path=control/f"prompt_v81_{phase}.txt"
        assert digest(path)==checksum
        prompts[phase]=path.read_text(encoding="utf-8")
    return config,check_service(work),prompts


def a1(work,cfg,urls,prompt):
    manifest=load(work/"PREPARED_HASHES.json")
    tasks=[]
    originals={}
    for i,q in enumerate(HOLD):
        tid=q+"__rep1"
        for j,run in enumerate(("R1","R2")):
            p=work/"prepared"/tid/(run+".json")
            assert digest(p)==manifest[p.relative_to(work).as_posix()]
            chain=load(p)
            originals[tid,run]=chain
            tasks.extend((tid,run,s["stage"],s["a1"],urls[(i*2+j)%4]) for s in chain["stages"])
    def call(item):
        tid,run,t,body,url=item
        row=request(work/"cache/A1"/tid/run,str(t),prompt,body,{**cfg,"url":url},
                    lambda value:validate_subgoals(value,len(body["queries"]),{p["id"] for p in body["thinking_before"]}))
        return tid,run,{"stage":t,**row}
    by=defaultdict(list)
    with ThreadPoolExecutor(max_workers=64) as pool:
        for tid,run,row in pool.map(call,tasks):
            by[tid,run].append(row)
    hashes={}
    for (tid,run),seq in by.items():
        path=work/"SUBGOALS"/tid/(run+".jsonl")
        path.parent.mkdir(parents=True,exist_ok=True)
        jsonl(path,seq)
        render(work,originals[tid,run],seq,tid,run)
        for f in (path,work/"COMPACT"/tid/(run+".md"),work/"COMPACT"/tid/(run+".json")):
            hashes[f.relative_to(work).as_posix()]=digest(f)
    return {"planned":len(tasks),"requests":sum(len(r["attempts"]) for seq in by.values() for r in seq),
            "unjudged":sum(r["result"] is None for seq in by.values() for r in seq),"hashes":hashes}


def reader(work,cfg,urls,prompts,group):
    selected=OLD if group=="old" else HOLD
    if group=="hold":
        seal=load(work/"REF/SEAL.json")
        assert set(seal["ids"])==set(HOLD)
        for name,checksum in {**seal["hashes"],**seal["a1_hashes"]}.items():
            assert digest(work/name)==checksum
    calls=[]
    groups={}
    memory=[]
    for i,q in enumerate(selected):
        tid=q+"__rep1"
        for var,run in RUNS.items():
            chain=load(work/"COMPACT"/tid/(run+".json"))
            groups[tid,var]=[]
            counts={s["stage"]:len(s["subgoals"] or []) for s in chain["stages"]}
            prefix=[chain["start_line"]]
            for stage in chain["stages"]:
                payload={"题目":chain["question"],"所问对象类型":chain["answer_type"],"此前链":prefix[:],"本步":stage["line"]}
                calls.append((tid,var,stage["stage"],payload,counts,urls[(2*i+(run=="R2"))%4]))
                prefix.append(stage["line"])
        if group=="hold":
            memory.extend((q,n,{"题目":chain["question"],"所问对象类型":chain["answer_type"]},urls[i%4]) for n in (1,2))
    def read(call):
        tid,var,t,payload,counts,url=call
        row=request(work/"cache/R"/tid/var,str(t),prompts["R"],payload,{**cfg,"url":url},
                    lambda x:validate_reader(x,t,counts))
        return tid,var,{"stage":t,**row}
    def recall(call):
        q,n,payload,url=call
        row=request(work/"cache/M"/q,str(n),prompts["M"],payload,{**cfg,"url":url},
                    lambda x:isinstance(x,dict) and "answer" in x and (
                        x["answer"] is None or isinstance(x["answer"],str) and bool(x["answer"].strip())))
        return {"query_id":q,"rep":n,**row}
    with ThreadPoolExecutor(max_workers=96) as pool:
        memory_future=[pool.submit(recall,x) for x in memory]
        for tid,var,row in pool.map(read,calls):
            groups[tid,var].append(row)
        recalls=[f.result() for f in memory_future]
    for (tid,var),seq in groups.items():
        path=work/"READER"/tid/(var+".jsonl")
        path.parent.mkdir(parents=True,exist_ok=True)
        jsonl(path,seq)
    if memory:
        jsonl(work/"MEMORY.jsonl",recalls)
    all_rows=[row for seq in groups.values() for row in seq]
    return {"planned":len(calls),"requests":sum(len(r["attempts"]) for r in all_rows),
            "unjudged":sum(r["result"] is None for r in all_rows),"memory":len(memory),
            "memory_requests":sum(len(r["attempts"]) for r in recalls),"memory_unjudged":sum(r["result"] is None for r in recalls)}


def main():
    mode,*args=sys.argv[1:]
    work=Path(args[0])
    if mode=="prepare":
        prepare(work,Path(args[1]),Path(args[2]))
        return
    control=Path(__file__).parent
    cfg,urls,prompts=load_runtime(work,control)
    beginning=monotonic()
    if mode=="A1":
        result=a1(work,cfg,urls,prompts["A1"])
    elif mode in ("old","hold"):
        result=reader(work,cfg,urls,prompts,mode)
    else:
        raise ValueError(mode)
    result.update(seconds=monotonic()-beginning,job_id=os.environ["SLURM_JOB_ID"],step_id=os.environ["SLURM_STEP_ID"])
    put_json(work/(mode+"_RECEIPT.json"),result)
    print(encode({k:v for k,v in result.items() if k!="hashes"}),flush=True)


if __name__=="__main__":
    main()
