"""Offline semantic grading queue. No gold file is used by inference."""
from collections import defaultdict
import json
from pathlib import Path
import sys

from run_v81 import OLD, HOLD, RUNS, freeze_gate, load, put_json, rows
from mechanisms_v81 import belief_point
from chain_extractor import jsonl


def candidates(root, q, run):
    raw=load(root/"prepared"/(q+"__rep1")/(run+".json"))
    # The terminal render is after the last call and is not a candidate step.
    return [r for r in raw["timeline"] if r["type"]!="final"]


def collect(root, *, selected, include_outputs):
    out=defaultdict(dict)
    def add(q, key, text):
        if text is not None:
            out[q].setdefault(text,[]).append(key)
    for q in selected:
        tid=q+"__rep1"
        for run in ("R1","R2"):
            for row in candidates(root,q,run):
                add(q,["candidate",run,row["stage"]],row["candidate"])
        if not include_outputs:
            continue
        for variant in RUNS:
            for receipt in rows(root/"READER"/tid/(variant+".jsonl")):
                r=receipt["result"]
                if r and r["established"]:
                    add(q,["established",variant,receipt["stage"]],r["answer"])
    if include_outputs and (root/"MEMORY.jsonl").is_file():
        for row in rows(root/"MEMORY.jsonl"):
            if row["result"]:
                add(row["query_id"],["memory",row["rep"]],row["result"]["answer"])
        probe=root/"PROBE/RAW.jsonl"
        observations=rows(probe) if probe.exists() else [
            load(path) for path in sorted((root/"PROBE/responses").glob("*/*.json"))]
        for row in observations:
            if row["status"]=="作答":
                add(row["query_id"],["probe",row["step"],row["sample"]],row["answer"])
    return out


def prepare(root, v8, path, selected, include_outputs, dest):
    freeze_gate(root/"split.json")
    sys.path.append(str(v8))
    import grade_v8
    grade_v8.IDS=tuple(selected)
    gold=grade_v8.selected_gold(path)
    put_json(dest,{"gold_sha256":grade_v8.GOLD_HASH,"gold":gold,
                   "answers":collect(root,selected=selected,include_outputs=include_outputs)})


def checked(raw, verdicts, previous=None):
    grades={}
    for q,answers in raw["answers"].items():
        own=verdicts.get(q,{})
        old=(previous or {}).get(q,{})
        qrows=[]
        for text,appearances in answers.items():
            value=own.get(text,old.get(text))
            if not value or type(value["correct"]) is not bool or not value["basis"]:
                raise ValueError(f"Missing reviewed decision for {q}: {text!r}")
            qrows.append({"query_id":q,"answer":text,"correct":value["correct"],"basis":value["basis"],
                          "uses":appearances})
        grades[q]=qrows
    return grades


def materialize(root, grades, selected):
    seq=[]
    for q in selected:
        verdicts={r["answer"]:r["correct"] for r in grades.get(q,[])}
        for run in ("R1","R2"):
            result=belief_point(candidates(root,q,run),verdicts)
            seq.append({"query_id":q,"trajectory_id":q+"__rep1","run":run,**result})
    return seq


if __name__=="__main__":
    mode=sys.argv[1]
    root=Path.cwd()
    if mode=="old":
        inputs=load(root/"grading_old.internal.json")
        grades=checked(inputs,load(root/"reviewed_old.internal.json"))
        jsonl(root/"BELIEF_OLD.internal.jsonl",materialize(root,grades,OLD))
    elif mode=="prepare":
        prepare(root,Path(sys.argv[2]),Path(sys.argv[3]),OLD if sys.argv[4] in ("old","baseline") else {**OLD,**HOLD},
                sys.argv[4]!="old",root/f"grading_{sys.argv[4]}.internal.json")
    elif mode=="final":
        inputs=load(root/"grading_all.internal.json")
        grades=checked(inputs,load(root/"reviewed_all.internal.json"),load(root/"reviewed_old.internal.json"))
        jsonl(root/"GRADES.jsonl",[r for rs in grades.values() for r in rs])
        jsonl(root/"BELIEF.jsonl",materialize(root,grades,{**OLD,**HOLD}))
