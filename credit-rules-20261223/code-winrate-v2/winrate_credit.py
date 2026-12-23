"""WR2 scoring. All fits, guardrails and RMS calculations use float64."""
import math
from pathlib import Path
import numpy as np
from credit_facts import read

CAP=2*.875/math.sqrt(.125)
FROZEN_SEED=Path(__file__).resolve().parent/"data/warm.json"

def matrices(rows):
    steps=[(r,s) for r in rows for s in r["rounds"]]
    u=np.array([(1,s["b"],s["a"],s["e"],s["q"],s["h"]) for r,s in steps],dtype=np.float64)
    return {"U":u,"V":np.column_stack((u,[r["z"] for r,s in steps]))},np.asarray([r["Y"] for r,s in steps],dtype=np.float64)

def sigmoid(values):
    values=np.asarray(values,dtype=np.float64)
    return np.exp(-np.logaddexp(0.,-values))

def nll(matrix,y,beta):
    z=matrix@beta
    return float(np.sum(np.logaddexp(0.,z)-y*z))

def fit(rows):
    batch,labels=matrices(rows)
    if not 0<labels.mean()<1:
        raise ValueError("Unpenalized intercept has no finite optimum for a constant endpoint label")
    models={}
    for name,matrix in batch.items():
        penalty=np.repeat(1.1,matrix.shape[1])
        penalty[0]=0.
        beta=np.zeros_like(penalty)
        for i in range(1,101):
            p=sigmoid(matrix@beta)
            gradient=matrix.T@(p-labels)+penalty*beta
            hessian=matrix.T@((p*(1.-p))[:,None]*matrix)+np.diag(penalty)
            update=np.linalg.solve(hessian,gradient)
            beta-=update
            if np.max(np.abs(update))<1e-9:
                break
        else:
            raise ValueError(f"{name} Newton fit did not converge")
        if not np.isfinite(beta).all():
            raise ValueError(f"{name} has nonfinite coefficients")
        models[name]=beta
    return models


def credits(rows,models):
    x,y=matrices(rows)
    preds={name:sigmoid(mat@models[name]) for name,mat in x.items()}
    loss={name:nll(mat,y,models[name])/len(y) for name,mat in x.items()}
    out=[]
    first=0
    for row in rows:
        last=first+len(row["rounds"])-1
        g=0.
        turns=[]
        for i in range(last,first-1,-1):
            t=row["rounds"][i-first]
            u,v=float(preds["U"][i]),float(preds["V"][i])
            raw=(row["Y"] if i==last else float(preds["U"][i+1]))-u
            delta=raw
            outcome=.2*(row["Y"]-v)
            guard3=i==last and row["submitted"] and row["Y"]==1 and not t["h"]
            if guard3:
                star=np.array([1.,t["b"],1.,min(1.,t["e"]+1./row["m"]),0.,1.])
                delta=min(delta,1.-float(sigmoid(star@models["U"])))
                outcome=min(outcome,.2*(1.-float(sigmoid(np.append(star,row["z"])@models["V"]))))
            g=delta+.25*g
            penalty=.2*v*(1.-v)
            c=g+outcome
            if t["waste"]:
                c=min(delta,0.)-penalty
            elif i!=last and t["progress"]:
                c=max(c,delta,0.)
            special=[]
            if t["wasted_queries"]:
                alt=x["U"][i].copy()
                alt[1]=min(alt[1]+.05,1.)
                alt[4]=min(alt[4]+.125,1.)
                price=min(float(sigmoid(alt@models["U"]))-u,0.)-penalty
                special=[dict(part,c=price) for part in t["wasted_queries"]]
            turns.append(dict(t,U=u,V=v,delta=delta,raw_delta=raw,o=outcome,g=g,
                              c=c,guard3=guard3,wasted_queries=special))
        if abs(math.fsum(s["raw_delta"] for s in turns)-row["Y"]+turns[-1]["U"])>1e-12:
            raise ValueError("Broken raw delta telescope")
        out.append(dict(row,rounds=turns[::-1]))
        first=last+1
    return out,loss

def parts(t):
    """Disjoint response-relative spans. Query exceptions replace the base price."""
    start=t["offset"]
    end=start+t["n"]
    for part in t["wasted_queries"]:
        if part["start"]<start or part["n"]<=0 or part["start"]+part["n"]>end:
            raise ValueError("Overlapping or invalid query token range")
        if start<part["start"]:
            yield start,part["start"]-start,t
        start=part["start"]+part["n"]
        yield part["start"],part["n"],part
    if start<end:
        yield start,end-start,t

def scale(rows,baseline,previous_rho=3.8):
    if len(rows)!=len(baseline) or not np.isfinite(baseline).all():
        raise ValueError("Invalid GRPO baseline")
    for r in rows:
        r["N"]=sum(t["n"] for t in r["rounds"])
    mean_n=sum(r["N"] for r in rows)/len(rows)
    for r,a in zip(rows,baseline,strict=True):
        r.update(k=min(r["N"]/mean_n,2.),A_grpo=float(a))
        for t in r["rounds"]:
            t["k"]=r["k"]
    def segments():
        for r in rows:
            for t in r["rounds"]:
                for _,n,p in parts(t):
                    yield r,n,p
    numerator=math.fsum(float(x)**2 for x in baseline)
    denominator=math.fsum((p["c"]*r["k"])**2*n/r["N"] for r,n,p in segments())
    if not math.isfinite(denominator) or (not denominator and numerator):
        raise ValueError("Invalid WR2 RMS denominator")
    rho=math.sqrt(numerator/denominator) if numerator else float(previous_rho)
    if not (rho>0 and math.isfinite(rho)):
        raise ValueError("Invalid credit scale")
    for r in rows:
        for t in r["rounds"]:
            for p in [t,*t["wasted_queries"]]:
                before=rho*p["c"]*r["k"]
                if not math.isfinite(before):
                    raise ValueError("Nonfinite credit")
                p.update(A_pre=before,A=min(CAP,max(-CAP,before)))
    def rms(key):
        return math.sqrt(math.fsum(n*p[key]**2/r["N"] for r,n,p in segments())/len(rows))
    pre,post,base=rms("A_pre"),rms("A"),math.sqrt(numerator/len(rows))
    if (numerator and abs(pre-base)>1e-5) or post>pre+1e-12:
        raise ValueError(("RMS mismatch",pre,post,base))
    return dict(rho=rho,rho_fallback=not numerator,grpo_rms=base,pre_rms=pre,post_rms=post,
                mean_N=mean_n,clip_limit=CAP)

def prior_path(root,step,pattern):
    # A checkpoint owns only steps <= its boundary. Never fill holes from stale runs.
    current=root.resolve()
    visited=set()
    while (current/"RESUMED_FROM").is_file():
        if current in visited:
            raise ValueError("Resume cycle")
        visited.add(current)
        ckpt=Path((current/"RESUMED_FROM").read_text().strip()).resolve(strict=True)
        cutoff=int(ckpt.name.removeprefix("global_step_"))
        if ckpt.name!=f"global_step_{cutoff}" or ckpt.parent.parent!=root.resolve().parent:
            raise ValueError(("Invalid checkpoint",str(ckpt)))
        if step>cutoff: break
        current=ckpt.parent
    return (current/pattern.format(step)).resolve(strict=True)

def history(step,seed,root):
    if step<1: raise ValueError(step)
    rows=[]; sources=[]
    n=max(0,min(648,1664-128*(step-1)))
    if n:
        frozen=read(seed)
        if len(frozen)!=648: raise ValueError("Unexpected DS warmup size")
        # Peer features were computed on the original complete groups before slicing.
        rows.extend(frozen[:n])
        sources.append(dict(step=0,path=str(seed),trajectories=n))
    for s in range(max(1,step-13),step):
        path=prior_path(root,s,"facts-{}.json")
        data=read(path)
        if data["step"]!=s or len(data["rows"])!=128:
            raise ValueError(("Invalid history",str(path)))
        rows.extend(data["rows"])
        sources.append(dict(step=s,path=str(path),trajectories=128))
    return rows,sources
