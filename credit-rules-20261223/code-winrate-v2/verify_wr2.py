"""Read-only CPU cross-check of replay logs, using direct residuals and finite sums."""
from pathlib import Path
from collections import Counter
import math,os,statistics
import numpy as np
from credit_facts import read,lines,save
from winrate_credit import fit

base=Path(__file__).resolve().parent
replay=base/"replay"
warm=read(base/"data/warm.json")
orders=read(base/"SAMPLER_ORDER_CPU.json")["ordered"]
assert not set(sum(orders,[])).intersection(r["qid"] for r in warm)
assert [*zip(*[(r["rep"],r["qid"]) for r in warm])][0]==tuple(sorted(r["rep"] for r in warm))
assert all(len(g)==8 for g in [[r for r in warm if r["qid"]==q] for q in {r["qid"] for r in warm}])
count=Counter()
history=[]
residual=0.
errors=[]
for step in range(1,80):
    f=read(replay/f"fit-{step}.json")
    rows=lines(replay/f"credits-{step}.jsonl")
    assert {r["qid"] for r in rows}==set(orders[step-1])
    training=warm[:max(0,1664-128*(step-1))]+sum(history[-13:],[])
    assert len(training)==f["fit_trajectories"]
    coeff=f["coefficients"]
    assert f["fit_fallback"] is None
    assert f["fit_steps"]==([0] if step<14 else [])+list(range(max(1,step-13),step))
    design=np.array([[1,t["b"],t["a"],t["e"],t["q"],t["h"],r["z"],r["Y"]] for r in training for t in r["rounds"]])
    for key in ("U","V"):
        b=np.array(coeff[key])
        X=design[:,:len(b)]
        gradient=X.T@(1/(1+np.exp(-(X@b)))-design[:,-1])
        gradient[1:]+=1.1*b[1:]
        residual=max(residual,float(np.abs(gradient).max()))
    def prob(features,name):
        return 1/(1+math.exp(-sum(a*b for a,b in zip(features,coeff[name],strict=True))))
    nbar=statistics.mean(r["N"] for r in rows)
    for r in rows:
        turns=r["rounds"]
        peers=sum(s["reward"]>0 for s in rows if s["qid"]==r["qid"] and s["rid"]!=r["rid"])
        assert peers==r["kappa"] and r["Y"]==int(r["reward"]>0)
        z=math.log((peers+.5)/(7.5-peers))
        assert z==r["z"]
        k=min(2,r["N"]/nbar)
        assert r["k"]==k
        deltas=[];outs=[]
        for i,t in enumerate(turns):
            x=[1,max(i/20,(r["prompt_len"]+t["offset"])/65536),t["a"],t["e"],t["q"],t["h"]]
            u=prob(x,"U");v=prob(x+[z],"V")
            errors.extend([abs(u-t["U"]),abs(v-t["V"])])
            d=(turns[i+1]["U"] if i+1<len(turns) else r["Y"])-u
            out=(r["Y"]-v)/5
            if i+1==len(turns) and r["submitted"] and r["Y"] and not t["h"]:
                alt=[1,x[1],1,min(1,1/r["m"]+t["e"]),0,1]
                d=min(d,1-prob(alt,"U"))
                out=min(out,(1-prob(alt+[z],"V"))/5)
            deltas.append(d);outs.append(out)
        for i,t in enumerate(turns):
            c=sum(d/4**j for j,d in enumerate(deltas[i:]))+outs[i]
            if t["waste"]: c=min(0,deltas[i])-t["V"]*(1-t["V"])/5
            if t["progress"]: c=max(0,c,deltas[i])
            def val(c):
                return max(-math.sqrt(24.5),min(math.sqrt(24.5),f["rho"]*c*k))
            errors.extend([abs(c-t["c"]),abs(val(c)-t["A"])])
            for q in t["wasted_queries"]:
                u=prob([1,min(t["b"]+.05,1),t["a"],t["e"],min(t["q"]+.125,1),t["h"]],"U")
                price=min(0,u-t["U"])-t["V"]*(1-t["V"])/5
                errors.extend([abs(price-q["c"]),abs(val(price)-q["A"])])
    if step==73:
        import copy
        alt=copy.deepcopy(training)
        st={r["request"]:r["tokens"] for r in lines(Path(os.environ["GRPO_CONTINUATION"])/"trajectories.jsonl")
            if 60<=r["step"]<=72 and not r["validation"]}
        extra=Counter()
        for r in alt:
            end=r["rounds"][-1]
            p=st[r["rid"]]-end["offset"]-end["n"]
            extra[p-r["prompt_len"]]+=1
            for t in r["rounds"]:
                t["b"]=max((t["t"]-1)/20,(p+t["offset"])/65536)
        old=fit(alt)["U"]
        np.testing.assert_array_equal(old.round(2),[-.23,-2.88,.15,.57,-.72,2.22])
        save(base/"STEP73_CPU.json",dict(true_prompt_U=coeff["U"],residual_prompt_U=old.tolist(),
              extra_0=extra[0],extra_1=extra[1],extra_over_one=1664-extra[0]-extra[1],max_extra=max(extra)))
    history.append(rows)
    if len(history)>13: history.pop(0)
m=lines(replay/"credit_metrics.jsonl")
assert len(m)==79
for key in ["wrong_submit_positive","waste_positive","query_positive","progress_negative"]:
    assert sum(r[key] for r in m)==0
assert max(errors)<1e-9
result=dict(total_steps=len(m),max_formula_difference=max(errors),max_logistic_gradient=residual,
            total_rounds=sum(t["rounds"] for t in m),fit_fallbacks=sum(bool(t["fit_fallback"]) for t in m),
            totals={k:sum(t[k] for t in m) for k in ["wasted_rounds","wasted_queries","wasted_query_tokens",
            "generated_tokens","bad_arguments","http422","service_faults","unlocated_queries",
            "wrong_submit_positive","waste_positive","query_positive","progress_negative","context_limit"]})
print(result)
save(base/"REPLAY_CPU.json",result)
