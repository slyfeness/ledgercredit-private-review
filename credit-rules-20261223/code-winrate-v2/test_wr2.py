import json, math, os
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from credit_facts import trajectory, assign_peers, query_windows, save
from winrate_credit import credits, scale, history, prior_path, CAP
from credit_runtime import score_winrate

catalog={"q":{"titles":["Alpha","Beta","Gamma"],"reference":["Paris"]}}
models={"U":np.array([-.23,-2.88,.15,.57,-.72,2.22]),"V":np.array([-.23,-2.88,.15,.57,-.72,2.22,.5])}

class Decoder:
    def decode(self,ids,**kw): return ''.join(map(chr,ids))

def doc(name,text):
    return f'Doc 1 (Title: "{name}")\n{text}'
first=doc("Alpha","Delta")
yes=doc("Beta","Paris")
other=doc("Names","Paris")

def row(*tools,y=0,submit=True,queries=None,offset=0,content="not Paris",p=300):
    messages=[];ids=[];spans=[]
    for i,tool in enumerate(tools):
        qs=queries[i] if queries is not None else (["Paris"] if tool else [])
        text="<parameter=query_list>"+json.dumps(qs,ensure_ascii=False)+"</parameter>"
        calls=[dict(function=dict(arguments=json.dumps(dict(query_list=qs))))] if qs else []
        messages.append(dict(role="assistant",content=content,tool_calls=calls))
        spans.append(dict(offset=len(ids)+offset,sampled=len(text)))
        ids.extend(map(ord,text))
        if tool: messages.append(dict(role="tool",content=json.dumps(dict(result=tool))))
    f=trajectory(qid="q",uid="u",rid="r",reward=y,submitted=submit,messages=messages,spans=spans,
                 catalog=catalog,prompt_len=p,response_ids=[0]*offset+ids,decoder=Decoder())
    f.update(kappa=4,z=math.log(4.5/3.5))
    return f

def scored(*args,**kw):
    return credits([row(*args,**kw)],models)[0][0]["rounds"]

def check():
    r=scored(yes,None)
    assert r[1]["h"]==1 and r[1]["c"]<0 and r[0]["c"]>=0
    r=scored(first,first+"\n---\n"+other,None,queries=[["a"],["a","b"],[]])
    assert r[1]["wasted_queries"][0]["n"]==1 and r[1]["wasted_queries"][0]["c"]<0
    assert not r[1]["waste"]
    win=scored(first,first,None,y=1)
    assert win[1]["waste"] and win[1]["c"]<0
    hom=scored(other,None)
    assert hom[1]["a"] and not hom[1]["h"]
    grouped=scored("\n---\n".join([first]*3),None,queries=[['1','2','3'],[]])
    assert [x["index"] for x in grouped[0]["wasted_queries"]]==[1,2]
    assert not scored(first,None)[1]["a"]
    assert not scored(first,doc("Alpha","Delta 2"),None)[1]["waste"]
    assert scored(first,first,None)[1]["c"]==win[1]["c"]
    last=scored(None)[0]
    assert last["c"]==-last["U"]-.2*last["V"]
    assert scored(None,y=1)[0]["c"]<=scored(yes,None,y=1)[1]["c"]
    assert scored(None,submit=False,queries=[["a"]])[0]["c"]<0
    assert not scored("Search error: Timeout Error: timeout",None)[0]["waste"]
    assert scored("Search error: API Call Failed: API Request Error: 422 Client Error",None)[0]["waste"]
    assert scored(None,None)[0]["waste"]
    assert scored(first,None,p=65000)[0]["b"]==65000/65536
    assert row(None,y=.25)["Y"]==1
    assert row(first,None,content="Paris")["rounds"]==row(first,None,content="not Paris")["rounds"]
    r=scored(first,first,first,None)
    assert r[2]["q"]==1/8 and r[-1]["q"]==2/8
    assert scored(first,doc("Alpha","  Delta\n "),None)[1]["waste"]
    q=['ab\\"c','汉字','同','同']
    raw="<parameter=query_list>\n"+json.dumps(q,ensure_ascii=False)+"\n</parameter>"
    windows=query_windows(Decoder(),list(map(ord,raw)),q)
    assert [json.loads('"'+raw[i:i+n]+'"') for i,n in windows]==q
    assert query_windows(Decoder(),list(map(ord,raw)),q[::-1]) is None
    print("facts + guard examples passed")

def scale_checks():
    from copy import deepcopy
    from winrate_credit import parts
    group=[dict(row(first,None,y=i%2),rid=str(i)) for i in range(8)]
    group[3]=dict(row(first,first,None,y=.25),rid="3")
    for r in group: r.pop("z"); r.pop("kappa")
    assign_peers(group)
    assert group[3]["kappa"]==3 and group[0]["kappa"]==4
    rewards=[(-1 if r["Y"]==0 else 1)*math.sqrt(7/8) for r in group]
    result=credits(group,models)[0]
    scales=scale(result,rewards)
    perm=credits(assign_peers(list(reversed(deepcopy(group)))),models)[0]
    assert scale(perm,rewards[::-1])==scales and result==perm[::-1]
    for rho in (3.8,2.913):
        zero=scale(result,[0.]*8,rho)
        assert zero["rho"]==rho and zero["rho_fallback"] and zero["post_rms"]>0
    heavy=deepcopy(result)
    heavy[0]["rounds"][0]["n"]*=100
    heavy[0]["rounds"][1]["offset"]=heavy[0]["rounds"][0]["n"]
    stats=scale(heavy,[10.0]*8)
    assert heavy[0]["k"]==2 and abs(stats["pre_rms"]-10)<1e-9
    assert 0<stats["post_rms"]<=CAP and max(abs(p["A"]) for r in heavy for t in r["rounds"] for _,_,p in parts(t))==CAP
    query=scored(first,first+"\n---\n"+other,None,queries=[["a"],["a","b"],[]])[1]
    fp=query["wasted_queries"][0]
    s=np.array([1.,min(1,query["b"]+.05),query["a"],query["e"],min(1,query["q"]+.125),query["h"]])
    assert abs(fp["c"]-(min(0,1/(1+math.exp(-models["U"]@s))-query["U"])-.2*query["V"]*(1-query["V"])))<1e-14
    assert sum(n for _,n,p in parts(query))==query["n"]
    z=scored(first,first,None,y=1)
    assert z[-1]["guard3"] and z[-1]["delta"]<z[-1]["raw_delta"]
    assert abs(z[0]["g"]-(z[0]["delta"]+.25*z[1]["delta"]+.0625*z[2]["delta"]))<1e-14
    assert not scored(first,yes,None,y=1)[2]["guard3"]
    assert scored(first,yes,None,y=1)[2]["e"]==2/3
    assert scored(first,yes,None,y=1)[2]["q"]==0
    assert scored(*([None]*12))[-1]["q"]==1
    for err in ["Search error: Server Error (500)","Search error: Connection Error",
                "Search execution failed: execution exception","Search error: API Response JSON Decode Error"]:
        assert not scored(err,None)[0]["waste"]
    assert scored("Error: 'query_list' is missing",None)[0]["waste"]
    print("peer, shuffle, clipping, zero signal, counterfactual, pricing and service checks passed")

def check_ancestry():
    from winrate_credit import FROZEN_SEED
    from credit_facts import read
    from unittest.mock import patch
    replay=Path(__file__).resolve().parent/"replay"
    expected={1:648,2:776,8:1544,9:1664,13:1664,14:1664,15:1664,79:1664}
    for s,n in expected.items():
        rows,src=history(s,FROZEN_SEED,replay)
        assert len(rows)==n and [a["step"] for a in src if a["step"]]==list(range(max(1,s-13),s))
    with TemporaryDirectory(dir=Path(__file__).parent/"tmp") as tmp:
        base,mid,current=[Path(tmp)/name for name in ("base","mid","current")]
        for r in [base,mid,current]:r.mkdir()
        for parent,child,step in [(base,mid,10),(mid,current,20)]:
            ckpt=parent/f"global_step_{step}"
            ckpt.mkdir()
            (child/"RESUMED_FROM").write_text(str(ckpt)+"\n")
        for i in range(8,22):
            for dest in [base,mid,current]:
                for name in (f"facts-{i}.json",f"fit-{i}.json"):
                    (dest/name).symlink_to(replay/name)
        # Simulate stale files on both sides using actual distinct contents in the wrong run.
        for dest,i in [(base,14),(mid,21),(current,20)]:
            link=dest/f"facts-{i}.json"
            link.unlink()
            link.write_text("{}")
        hist,sources=history(22,FROZEN_SEED,current)
        assert len(hist)==1664 and len(sources)==13
        (mid/"facts-19.json").unlink()
        try: history(22,FROZEN_SEED,current)
        except FileNotFoundError: pass
        else: raise AssertionError("Missing history silently replaced")
        (mid/"facts-19.json").symlink_to(replay/"facts-19.json")
        # Force fit failure while carrying the last valid rho across the resume boundary.
        prev=read(replay/"fit-20.json")
        (mid/"fit-20.json").unlink()
        save(mid/"fit-20.json",dict(prev,rho=2.513))
        rows=read(replay/"facts-21.json")["rows"]
        with patch("winrate_credit.fit",side_effect=FloatingPointError("fixture")):
            out,fit=score_winrate(rows,[0.]*128,21,current)
            assert fit["rho"]==2.513 and fit["coefficients"]==prev["coefficients"] and (current/"ALERT").exists()
            try: score_winrate(rows,[0.]*128,1,current)
            except FloatingPointError: pass
            else: raise AssertionError("fit failure at step 1 must stop")
    print("13-step warmup, nested resume, missing history, coefficient and rho fallback passed")

if __name__=="__main__":
    check()
    scale_checks()
    check_ancestry()
