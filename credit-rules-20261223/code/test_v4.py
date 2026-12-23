"""Run the four worked examples and replay archived GRPO data without a model."""
import collections
import math
import os
from pathlib import Path
import statistics
import sys
import time

from credit_facts import lines, read, save, write_lines
from credit_runtime import expected_questions
from v4_amounts import allocate, fork_advantages, fork_local
from v4_credit import process, settings
from v4_file_labels import file_labels
from v4_text import OriginalText, text_labels

ROOT=Path(os.environ["W"])
BASE=Path(os.environ["BASE_RUN"])
MODEL=Path("/file_storage01/home/weiyu/lanyi/models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a")
CAT=read(ROOT/"data/catalog.json")

class RealDecoder:
    def __init__(self):
        from tokenizers import Tokenizer
        self.tokenizer=Tokenizer.from_file(str(MODEL/"tokenizer.json"))

    def decode(self,ids,skip_special_tokens=False,**kwargs):
        return self.tokenizer.decode(ids,skip_special_tokens=skip_special_tokens)

class CharDecoder:
    @staticmethod
    def decode(ids,**kwargs):
        return "".join(map(chr,ids))

def action(round_number,tag):
    return dict(round=round_number,tags=[tag],locations=[],cost=int(tag=="W"),relations=[])

def fresh(y,c,weights):
    return dict(Y=y,weights=weights,relations={k:dict(ret=None,use=None,interval=[0,0]) for k in weights},
                actions={f"w{i}":action(i+1,"W") for i in range(c)},waste_complete=True)

def near(values,target):
    assert len(values)==len(target) and all(math.isclose(x,y,rel_tol=0.,abs_tol=1e-12) for x,y in zip(values,target)),(values,target)

def examples():
    b10=[fresh(y,c,{"x":1.}) for y,c in zip([1,1,1,0],[6,2,2,5])]
    for row in b10[:3]:
        for i in range(7):
            row["actions"][f"pos{i}"]=action(i+1,"F+" if i==6 else "P-ret")
    out=allocate(b10)
    near([p["outcome_advantage"] for p in out],[1/3,1/3,1/3,-1])
    near([p["excess"] for p in out],[4/9,0,0,2/5])
    near([out[0]["amounts"]["pos0"]["result"],out[0]["amounts"]["w0"]["waste"],out[3]["amounts"]["w0"]["waste"],
          out[3]["unallocated_outcome"],allocate(b10,"full")[0]["amounts"]["pos6"]["result"]],
         [1/21,-2/27,-2/25,-1,1/3])
    patterns=[[0,0,None,1],[0,0,1,1],[1,0,1,1],[0,0,None,1]]
    b12=[fresh(0,c,{**{str(i):.1 for i in range(4)},"other":.6}) for c in [2,16,2,2]]
    for r,pattern in enumerate(patterns):
        for i,v in enumerate(pattern):
            if v is None:
                b12[i]["relations"][str(r)]["interval"]=[0,1]
            elif v:
                ret,use=f"{r}ret",f"{r}use"
                b12[i]["actions"].update({ret:action(1,"P-ret"),use:action(2,"P-use")})
                b12[i]["relations"][str(r)]=dict(ret=ret,use=use,interval=[1,1])
    out=allocate(b12)
    near([sum(p["relation_awards"].values()) for p in out],[1/30,0,1/10,7/30])
    near([out[1]["excess"],out[1]["amounts"]["w0"]["waste"]],[7/8,-7/128])
    filtered=fork_local(b12,{"0"},[set(),set(),set(),{"0ret","1ret","2use"}])
    near(list(filtered[3].values()),[1/30,1/60])
    cross=[[i//2!=j//2 for j in range(4)] for i in range(4)]
    fork1=fork_advantages([0,0,1,1],[False,False,True,True],[400,500,1000,1500],[0,0,1,2],cross,cross,cross)
    fork2=fork_advantages([1]*4,[True]*4,[300,400,800,1200],[0,0,1,2],cross,cross,cross)
    near(fork1,[-2/3,-2/3,2/3,2/3])
    near(fork2,[11/24,7/18,-3/8,-17/36])
    return {"ordinary_B10":True,"all_wrong_B12":True,"branch_7_6":fork1,"branch_7_7":fork2,"branch_all_wrong":True}

def fixtures():
    catalog={"q":{"reference":["Answer"],"titles":["Page"]}}
    snippets=["Find evidence\n</think>query", "Page corroborates this\n</think>dup", "Already enough\n</think><answer>Answer</answer>"]
    ids=list(map(ord,"".join(snippets)))
    stages=[]
    at=0
    for i,part in enumerate(snippets):
        stages.append(dict(t=i+1,offset=at,n=len(part),answer_in_tools=i==0,pages_in_tools=[0] if i==0 else [],
                           a=i>0,kind=("new","repeat","spoken_submit")[i]))
        at+=len(part)
    row=dict(qid="q",rid="rid",uid="group",Y=1,submitted=True,rounds=stages)
    messages=[{"role":"assistant","content":part} for part in snippets]
    messages[-1]["tool_calls"]=[{"function":{"arguments":"{\"query_list\":[\"Answer\"]}"}}]
    member=text_labels(row,messages,ids,CharDecoder(),catalog,"repeat")
    near([member["weights"]["answer"],member["weights"]["page:1"]],[.5,.5])
    assert member["actions"]["2:action"]["tags"]==["W"]
    assert member["actions"]["3:action"]["tags"]==["F+"]
    assert member["relations"]["page:1"]["interval"]==[1,1]
    assert member["missing"]["adoption_outside_thought"]==1
    msgs=[dict(m) for m in messages]
    msgs[-1]["content"]="final body unrelated"
    query_only=text_labels(row,msgs,ids,CharDecoder(),catalog,"repeat")
    assert query_only["missing"]["adoption_query_only"]==1
    assert query_only["actions"][query_only["relations"]["answer"]["use"]]["locations"]==[]
    ready={"rid":"rid","qid":"q","complete":True,"events":[
        {"type":"P-use","relation":"Page","round":"R2","quote":"Page corroborates"},
        {"type":"P-ret","relation":"page:1","round":1,"quote":"Find evidence"},
        {"type":"W","round":2,"quote":"dup"},
        {"type":"F+","round":3,"quote":"<answer>Answer</answer>"},
        {"type":"O","round":2,"relation":"answer","quote":"absent"}]}
    labelled=file_labels(row,ids,CharDecoder(),catalog,ready)
    assert labelled["relations"]["page:1"]["interval"]==[1,1]
    assert labelled["missing"]["unmapped_O"]==1
    assert len(labelled["actions"][labelled["relations"]["page:1"]["ret"]]["locations"])==len("Find evidence")
    conflicting=ready|{"events":ready["events"]+[{"type":"E","round":2,"quote":"dup"}]}
    changed=file_labels(row,ids,CharDecoder(),catalog,conflicting)
    assert changed["missing"]["same_action_choose_E"]==1
    later={"rid":"rid","events":[{"type":"P-ret","relation":"page:1","round":3,"quote":"not present"}]}
    unknown=file_labels(row,ids,CharDecoder(),catalog,later)
    assert unknown["relations"]["page:1"]["interval"]==[0,1] and unknown["missing"]["unmapped_P-ret"]==1
    os.environ["V4_BRANCH"]="1"
    try:
        settings()
    except NotImplementedError:
        pass
    else:
        raise AssertionError("Branch request was silently accepted")
    finally:
        os.environ.pop("V4_BRANCH")
    return {"text":True,"file_input_fixture":True,"branch_sampling_rejected":True}

def stalled_search_regression():
    catalog={"q":{"reference":["Answer"],"titles":["New page"]}}
    snippets=["Find other material","Repeat the search","Refine the query","New direction"]
    ids=list(map(ord,"".join(snippets)))
    stages=[]
    pos=0
    for i,(kind,part) in enumerate(zip(["new","repeat","similar","new"],snippets,strict=True)):
        stages.append(dict(t=i+1,offset=pos,n=len(part),answer_in_tools=False,
                           pages_in_tools=[0] if i==1 else [],a=False,kind=kind))
        pos+=len(part)
    row=dict(qid="q",rid="qid",uid="group",Y=0,submitted=False,rounds=stages)
    messages=[{"role":"assistant","content":part} for part in snippets]
    for mode in ("stall","judge"):
        member=text_labels(row,messages,ids,CharDecoder(),catalog,mode)
        assert member["actions"]["2:action"]["tags"]==["W"]
        assert member["missing"]["withheld_waste_retrieval"]==1
        assert member["relations"]["page:1"]["ret"] is None
        assert {a["round"] for a in member["actions"].values() if "W" in a["tags"]}=={2}
    return True

def real_token_fixture(decoder):
    path=ROOT/"replay"/"facts-1.json"
    fact=read(path)["rows"][0]
    archive=next(r for r in lines(BASE/"train1.jsonl") if r["stats"]["request"]==fact["rid"])
    prompt=read(Path(os.environ["BASE"])/"trace"/(fact["rid"]+".setup"))["length"]
    ids=archive["ids"][prompt:]
    n=fact["rounds"][0]["n"]
    offset=fact["rounds"][0]["offset"]
    src=OriginalText(decoder,ids[offset:offset+n])
    expected=min(32,n)
    snippet=src.decode(ids[offset:offset+expected])
    assert snippet and src.text.startswith(snippet)
    record={"rid":fact["rid"],"qid":fact["qid"],"complete":False,"events":[
        {"type":"P-ret","round":"R1","relation":"answer","quote":snippet,"char_start":0}]}
    result=file_labels(fact,ids,decoder,CAT,record)
    action=result["actions"][result["relations"]["answer"]["ret"]]
    assert action["locations"]==list(range(offset,offset+expected)) and result["events"][0]["mapped"]
    return {"sampled_tokens_matched":expected,"source_step":1,"label_source":"synthetic input for alignment test"}

def replay(decoder, waste="repeat", submit="split", selected_steps=None):
    output_dir=ROOT/"replay_v4"
    if selected_steps is not None:
        output_dir=output_dir/f"{waste}-{submit}"
    output_dir.mkdir(exist_ok=True,parents=True)
    snapshots=sorted((ROOT/"replay").glob("facts-*.json"),key=lambda p:int(p.stem.split("-")[-1]))
    trace=Path(os.environ["BASE"])/"trace"
    report=[]
    for path in snapshots:
        before=time.perf_counter()
        doc=read(path)
        step=doc["step"]
        if selected_steps is not None and step not in selected_steps:
            continue
        output=output_dir/f"credits-{step}.jsonl"
        info=output.with_suffix(".json")
        if info.is_file() and output.is_file():
            cached=read(info)
            if cached.get("idle_rule")=="any_first_evidence_or_use":
                report.append(cached)
                continue
        facts=doc["rows"]
        source={r["stats"]["request"]:r for r in lines(BASE/f"train{step}.jsonl")}
        assert len(source)==len(facts)==128 and len(expected_questions(BASE,step))==16
        assert {r["qid"] for r in facts}==expected_questions(BASE,step)
        groups=collections.defaultdict(list)
        messages={}
        ids=[]
        for row in facts:
            rid=row["rid"]
            groups[row["uid"]].append(row["Y"])
            source_row=source[rid]
            messages[rid]=source_row["messages"]
            prompt=read(trace/f"{rid}.setup")["length"]
            response=source_row["ids"][prompt:]
            assert len(response)>=max(s["offset"]+s["n"] for s in row["rounds"])
            ids.append(response)
        moments={k:(statistics.mean(v),statistics.stdev(v)+1e-6) for k,v in groups.items()}
        adv=[(row["Y"]-moments[row["uid"]][0])/moments[row["uid"]][1] for row in facts]
        results,_,stats=process(facts,messages,ids,adv,decoder,CAT,("text",waste,submit,"raw"))
        count=collections.Counter()
        missing=collections.Counter()
        total_tokens=0
        for row in results:
            count.update(tag for a in row["v4"]["actions"].values() for tag in a["tags"])
            missing.update(row["v4"]["missing"])
            total_tokens+=sum(p["n"] for s in row["rounds"] for p in s["segments"])
        stats.update(step=step,idle_rule="any_first_evidence_or_use",trajectories=len(results),rounds=sum(len(r["rounds"]) for r in results),
                     events=count,missing=missing,nonzero_tokens=total_tokens,seconds=time.perf_counter()-before)
        write_lines(output,results)
        save(info,stats)
        report.append(stats)
        save(output_dir/"PROGRESS.json",report)
        print("V4 replay",waste,submit,step,len(results),round(stats["seconds"],3),flush=True)
    if selected_steps is not None and {r["step"] for r in report}!=set(selected_steps):
        raise ValueError(("Missing V4 replay steps",waste,submit,selected_steps))
    return report

def run():
    summary=dict(examples=examples(),fixtures=fixtures(),stalled_search_reset=stalled_search_regression())
    decoder=RealDecoder()
    summary["file_real_token_fixture"]=real_token_fixture(decoder)
    if "replay-only" not in sys.argv:
        import test_wr
        os.environ.update(CREDIT_RULE="v4",GRPO_COMPARE_RUN=str(BASE),GO2_CASE=str(ROOT/"tmp"/"v4-integration"))
        Path(os.environ["GO2_CASE"]).mkdir(exist_ok=True)
        entries=[]
        for step,scale in ((1,"raw"),(2,"grpo")):
            os.environ["V4_SCALE"]=scale
            entries.append(test_wr.actual_entry(step,decoder))
        summary["real_batched_entry"]=entries
        save(ROOT/"V4_CPU.json",summary)
    summary["replay"]=replay(decoder)
    summary["config_replays"]={}
    for waste in ("repeat","stall","judge"):
        for submit in ("split","full"):
            key=f"{waste}-{submit}"
            summary["config_replays"][key]=replay(decoder,waste,submit,(8,16,24))
    save(ROOT/"V4_CPU.json",summary)
    print("V4 checks completed",len(summary["replay"]),flush=True)

if __name__=="__main__":
    run()
