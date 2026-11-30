"""Run only V31 with the frozen v16.3 collector utilities and voting ledger."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from threading import Lock
from time import monotonic

import ledger_v163 as ledger
from collect_v163 import Caller, attempt_error, guard, low_confidence, make_sample_wire, needs_retry, tally
from collect_v16 import dump_lines
from v14_runner import endpoints, read, save

KINDS=("T","DG","Q","V")
FIXED_SHA="09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def replay(folder, variant, inp, gold, prompts):
    logs=[json.loads(line) for line in (folder/f"calls_{variant}.jsonl").read_bytes().splitlines()]
    it=iter(logs)

    def judge(kind,prompt,body,sample=0):
        row=next(it)
        guard(kind,body,gold,sample)
        wire=make_sample_wire(prompt,body,variant,sample)
        receipts=row["receipts"]
        assert row["kind"]==kind and row["sample"]==sample and prompt==prompts[kind]
        assert len(receipts)==1+needs_retry(kind,receipts[0])
        assert row["user_content"]==wire["messages"][1]["content"]
        assert all(r["request"]==wire for r in receipts)
        last=receipts[-1]
        error=attempt_error(kind,last)
        assert row["error"]==error and row["raw_output"]==last["raw_response"]
        assert row["parsed"]==(last["parsed"] if error is None else None)
        return row["parsed"]

    vj=ledger.make_voting_judge(judge,n=3)
    t=ledger.run_targets(inp,vj,prompts)
    d,dcalls=ledger.run_docs(inp,t,vj,prompts,use_gold=True,gold=gold)
    chain=ledger.run_chain(inp,t,d,vj,prompts,mode="query",gold=gold)
    assert next(it,None) is None
    # JSON serialization converts integer dictionary keys to strings.
    assert json.loads(json.dumps(t))==read(folder/f"T_{variant}.json")
    assert json.loads(json.dumps([d,dcalls]))==read(folder/f"D_{variant}.json")
    assert chain==[json.loads(x) for x in (folder/f"CHAIN_{variant}.jsonl").read_bytes().splitlines()]
    return len(logs),sum(len(row["receipts"]) for row in logs)


def run(args):
    assert sha(args.input)==FIXED_SHA
    archive=read(args.input)["V31"]
    gold=read(args.gold)["V31"]
    assert set(archive)==set(gold) and len(archive)==26
    assert sum(len(d["steps"]) for d in archive.values())==324
    assert sum(len(s["query"]) for case in archive.values() for s in case["steps"])==326
    assert all(case["conditions"] and isinstance(gold[q],str) and gold[q] for q,case in archive.items())
    assert all(q and q.strip() and "open None" not in q for case in archive.values() for s in case["steps"] for q in s["query"])
    prompts=ledger.load_prompts(str(args.reference))
    assert set(KINDS)<=set(prompts)
    clients=endpoints(args.service,args.job)
    assert len(clients)==4
    started=monotonic()
    out=args.work/"results_A_v163"
    counts={v:{kind:Counter() for kind in KINDS} for v in "ab"}
    flags={v:Counter(T=0,Q=0) for v in "ab"}
    finished=Counter(a=0,b=0)
    latch=Lock()
    done=0

    def progress():
        save(out/"PROGRESS.json",dict(completed=finished,logical=done,counts=counts,seconds=round(monotonic()-started,2)))

    def caller(qid,variant,area,server):
        def report(kind,row):
            nonlocal done
            with latch:
                tally(counts[variant][kind],row)
                done+=1
                if done==1 or done%100==0:
                    progress()
        return Caller(args.work/"receipts_A"/"V31"/qid/variant/area,variant,gold[qid],clients[server],report)

    def target(qid,variant,server):
        call=caller(qid,variant,"T",server)
        t=ledger.run_targets(archive[qid],ledger.make_voting_judge(call,n=3),prompts)
        save(out/"V31"/qid/f"T_{variant}.json",t)
        return t,call.rows

    def doc(qid,variant,i,packet,server):
        call=caller(qid,variant,f"DG/{i:04}",server)
        parsed=ledger.make_voting_judge(call,n=3)(*packet)
        return parsed,call.rows[0]

    def build(qid,v,server,t,d,earlier):
        call=caller(qid,v,"CHAIN",server)
        rows=ledger.run_chain(archive[qid],t,d,ledger.make_voting_judge(call,n=3),
                              prompts,mode="query",gold=gold[qid])
        assert [r["step"] for r in rows]==[x["step"] for x in archive[qid]["steps"]]
        folder=out/"V31"/qid
        dump_lines(folder/f"CHAIN_{v}.jsonl",rows)
        dump_lines(folder/f"calls_{v}.jsonl",earlier+call.rows)
        with latch:
            finished[v]+=1
            flags[v].update(low_confidence(t,rows))
            progress()

    with ExitStack() as stack:
        pools=[stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        targets={}
        for i,q in enumerate(sorted(archive,key=lambda x:len(archive[x]["steps"]),reverse=True)):
            server=i%4
            for v in "ab":
                targets[pools[server].submit(target,q,v,server)]=(q,v,server)
        streams=[]
        offset=0
        for future in as_completed(targets):
            q,v,server=targets[future]
            t,prior=future.result()
            plan=[]
            ledger.run_docs(archive[q],t,ledger.make_voting_judge(lambda *packet, **kwargs:plan.append(packet),n=3),
                            prompts,use_gold=True,gold=gold[q])
            tasks=[]
            for i,packet in enumerate(plan):
                replica=offset%4
                offset+=1
                tasks.append(pools[replica].submit(doc,q,v,i,packet,replica))
            streams.append((q,v,server,t,prior,plan,tasks))
        chains=[]
        for q,v,server,t,prior,plan,tasks in streams:
            ordered=iter(zip(plan,tasks,strict=True))
            dg=[]

            def replay_doc(kind,prompt,body,sample=0):
                packet,task=next(ordered)
                assert packet==(kind,prompt,body) and sample==0
                result,row=task.result()
                dg.append(row)
                return result

            d,dcalls=ledger.run_docs(archive[q],t,ledger.make_voting_judge(replay_doc,n=3),prompts,
                                     use_gold=True,gold=gold[q])
            assert next(ordered,None) is None
            save(out/"V31"/q/f"D_{v}.json",[d,dcalls])
            chains.append(pools[server].submit(build,q,v,server,t,d,prior+dg))
        for future in as_completed(chains):
            future.result()
    seconds=round(monotonic()-started,2)
    assert finished=={"a":26,"b":26}
    assert all(counts[v]["T"]["logical"]==counts[v]["Q"]["logical"]==972 for v in "ab")
    assert all(counts[v]["DG"]["logical"]==748 for v in "ab")
    summary=dict(completed=finished,counts=counts,no_majority=flags,seconds=seconds+args.prior_seconds,
                 restart_seconds=args.prior_seconds,resumed_seconds=seconds,
                 input_sha256=FIXED_SHA,service_job=args.job)
    save(out/"SUMMARY.json",summary)
    checked=[replay(out/"V31"/q,v,row,gold[q],prompts) for q,row in archive.items() for v in "ab"]
    assert sum(x[0] for x in checked)==done
    assert sum(x[1] for x in checked)==sum(c["calls"] for by_kind in counts.values() for c in by_kind.values())
    seal=dict(chains=len(checked),steps=648,attempts=sum(x[1] for x in checked),inconsistencies=0,
              input_sha256=FIXED_SHA,summary_sha256=sha(out/"SUMMARY.json"))
    save(out/"A_READY.json",seal)
    print(json.dumps(summary,ensure_ascii=False),flush=True)
    print("Arm A sealed:",json.dumps(seal),flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    for name in ("input","gold","reference","work","service"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--job",required=True)
    parser.add_argument("--prior-seconds",type=int,default=0)
    run(parser.parse_args())
