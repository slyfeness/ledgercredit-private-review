"""Compact viewer and decoder for manually composed holdout reference rows."""
from pathlib import Path
import json
import sys

from run_v81 import HOLD, load, put_json


def show(root, q):
    data=load(root/"COMPACT"/(q+"__rep1")/"R1.json")
    print(q,data["question"])
    for step in data["stages"]:
        t=step["stage"]
        goals=step["subgoals"] or []
        print(f"#{t} {step['new_docs']}新",step["candidate"] or "")
        for i,g in enumerate(goals,1):
            print(i,g["object"],"｜",g["attribute"])
        print("事实", " / ".join(z["text"] for z in step["facts"])[:330],
              "｜结论", (step["conclusion"] or "")[:240])


def encode_manual(root, q):
    manual=load(root/"manual"/(q+".json"))
    notes=load(root/"holdout_raw_reading.internal.json")[q]
    source=load(root/"COMPACT"/(q+"__rep1")/"R1.json")["stages"]
    steps=[]
    assert len(source)==len(manual["goals"])
    for current, marks in zip(source,manual["goals"],strict=True):
        goals=current["subgoals"] or []
        t=current["stage"]
        assert len(goals)==len(marks),(q,t,len(goals),len(marks))
        row={"stage":t,"subgoals":[]}
        for i, (goal, line) in enumerate(zip(goals,marks,strict=True),1):
            target,needed,prior,outcome,quality,*reason=line.split(maxsplit=5)
            same=None
            if target!="-":
                j,k=map(int,target.split("."))
                assert 1<=j<t and 1<=k<=len(source[j-1]["subgoals"] or []),(q,t,line)
                same={"step":j,"subgoal":k}
            answered=None if prior=="-" else int(prior)
            assert answered is None or 0<=answered<t,(q,t,line)
            level={"x":"没结果","g":"只是猜测","f":"找到","r":"否定"}[outcome]
            if not reason:
                text=f"#{t} 的结果为{level}。"
                if same:
                    text+=f"与 #{same['step']} 的子目标 {same['subgoal']} 同对象同属性。"
                if answered is not None:
                    text+=f"#{answered} 已给出明确结果。"
            else:
                text=reason[0]
            row["subgoals"].append({"index":i,"same_as":same,"needed":{"y":"需要","n":"不需要"}[needed],
                   "answered_before":answered,"result":level,
                   "quality":{"A":"准确","G":"太泛","O":"对象错","L":"漏了查询里的对象"}[quality],
                   "reason":text})
        steps.append(row)
    tb=manual["t_belief"]
    why=next((v["basis"] for v in notes["primary"] if v["step"]==tb),
              "独立读取原始思考后核对候选，未见正确答案成为主要候选。")
    put_json(root/"ref-decisions"/(q+".json"),{"t_belief":tb,"belief_basis":why,
                           "t_evidence":notes["evidence"],"evidence_basis":notes["evidence_basis"],"steps":steps})


if __name__=="__main__":
    root=Path.cwd()
    mode,*ids=sys.argv[1:]
    for q in ids or list(HOLD):
        assert q in HOLD
        (show if mode=="show" else encode_manual)(root,q)
