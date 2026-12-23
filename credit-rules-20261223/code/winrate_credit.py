"""Float64 win-rate fits and stage scores, independent of the training backend."""
import os
from pathlib import Path
import numpy as np
from credit_facts import KINDS, read

FROZEN_SEED=Path("data/seed-ordered.json")
FROZEN_TRAJECTORIES=1712
STEP_TRAJECTORIES=128
DEFAULT_BUFFER_STEPS=13

def sigmoid(values):
    values=np.asarray(values,dtype=np.float64)
    return np.exp(-np.logaddexp(0.,-values))

def matrices(rows):
    labels=[]; states=[]; kinds=[]; peers=[]
    for trajectory in rows:
        for step in trajectory["rounds"]:
            states.append((1.,step["tau"],step["a"],step["b"],step["e"]))
            key=KINDS.index(step["kind"])
            kinds.append([int(key==i) for i in range(1,len(KINDS))])
            peers.append(trajectory["z"])
            labels.append(trajectory["Y"])
    u=np.asarray(states,dtype=np.float64)
    return {"U":u,"Q":np.column_stack((u,kinds)),"V":np.column_stack((u,peers))},np.asarray(labels,dtype=np.float64)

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

def apply_interaction_rule(kind,y,u,category,instant,outcome):
    if kind=="repeat":
        outcome=category
    elif kind=="early_submit" and y==0:
        category=instant=outcome=-u
    return category,instant,outcome

def credits(rows,models):
    matrices_,y=matrices(rows)
    predicted={name:sigmoid(matrix@models[name]) for name,matrix in matrices_.items()}
    loss={name:nll(matrix,y,models[name])/len(y) for name,matrix in matrices_.items()}
    index=0
    batches=[]
    for row in rows:
        rounds=[]
        outcome=row["Y"]
        raw=[]
        for i,step in enumerate(row["rounds"]):
            u,q,v=[float(predicted[k][index]) for k in ("U","Q","V")]
            change=(outcome if i+1==len(row["rounds"]) else float(predicted["U"][index+1]))-u
            raw.append(change)
            category,instant,result=apply_interaction_rule(step["kind"],outcome,u,q-u,change,outcome-v)
            rounds.append(dict(step,U=u,Q=q,V=v,category=category,instant=instant,
                               raw_instant=change,outcome=result,c=(category+instant+.5*result)/2.5))
            index+=1
        assert abs(sum(raw)-(outcome-rounds[0]["U"]))<=1e-12,(row["rid"],"win-rate telescope")
        batches.append(dict(row,rounds=rounds))
    return batches,loss

def scale(rows,baseline):
    numerator=np.mean(np.square(np.asarray(baseline,dtype=np.float64)))
    denominator=np.mean([sum(t["n"]*t["c"]**2 for t in r["rounds"])/sum(t["n"] for t in r["rounds"]) for r in rows])
    if not denominator and numerator:
        raise ValueError("Cannot match nonzero GRPO RMS with zero credit")
    rho=float(np.sqrt(numerator/denominator)) if denominator else 0.
    for row in rows:
        for stage in row["rounds"]:
            stage["A"]=rho*stage["c"]
            if not np.isfinite(stage["A"]):
                raise ValueError("Nonfinite win-rate credit")
    return rho

def prior_path(root,resume,filename):
    project=Path(__file__).resolve().parent
    directory=root
    seen={root.resolve()}
    while not (directory/filename).is_file():
        if resume is None:
            return directory/filename
        directory=resume.resolve()
        if directory in seen or not directory.is_relative_to(project):
            raise ValueError(("Invalid checkpoint facts ancestry",str(directory)))
        seen.add(directory)
        parent=directory/"RESUMED_FROM"
        resume=Path(parent.read_text().strip()).resolve().parent if parent.is_file() else None
    return directory/filename

def history(step,seed,root,resume=None,buffer_steps=DEFAULT_BUFFER_STEPS):
    if step<1 or buffer_steps<1:
        raise ValueError("step and WR_BUFFER_STEPS must be positive")
    rows=[]; sources=[]
    seed_offset=(step-1)*STEP_TRAJECTORIES
    if seed_offset<FROZEN_TRAJECTORIES:
        frozen=read(seed)
        if len(frozen)!=FROZEN_TRAJECTORIES:
            raise ValueError((str(seed),"invalid frozen win-rate seed size",len(frozen)))
        kept=frozen[seed_offset:]
        rows.extend(kept)
        sources.append(dict(step=0,path=str(seed),start_index=seed_offset,trajectories=len(kept)))
    for previous in range(max(1,step-buffer_steps),step):
        active=prior_path(root,resume,f"facts-{previous}.json")
        past=read(active)
        if past["step"]!=previous or len(past["rows"])!=STEP_TRAJECTORIES:
            raise ValueError((str(active),"invalid history checkpoint"))
        rows.extend(past["rows"])
        sources.append(dict(step=previous,path=str(active),trajectories=len(past["rows"])))
    return rows,sources
