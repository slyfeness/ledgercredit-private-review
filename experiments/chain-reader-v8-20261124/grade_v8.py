"""Materialize only selected gold entries and unique generated answers for review."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).with_name("code")))
from chain_extractor import encode, replace_text

IDS=("170","528","688","266","231","55","694","1247")
GOLD_HASH="c2611b48ab852152b289c4437db0fa988a04be280a4e5a9486d6b5380fdeeb33"


def jsonl(path):
    return [json.loads(raw) for raw in path.read_bytes().splitlines() if raw]


def selected_gold(path):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==GOLD_HASH
    values=raw.split(b'"provenance"',1)[0]
    result={}
    literals=rb'"(?:[^"\\]|\\.)*"'
    term=literals+rb'|\[\s*(?:'+literals+rb'\s*,\s*)*'+literals+rb'\s*\]'
    for q in IDS:
        pattern=rb'(?<!\\)"'+q.encode()+rb'"\s*:\s*('+term+rb')'
        found=re.findall(pattern,values)
        assert len(found)==1,q
        actual=json.loads(found[0])
        result[q]=[actual] if isinstance(actual,str) else actual
    return result


def collection(root):
    table={}
    def add(q,variant,coord,answer):
        if answer is None:
            return
        key=sha256((q+"\0"+answer).encode("utf-8")).hexdigest()[:12]
        row=table.setdefault(key,{"query_id":q,"answer":answer,"appearances":[]})
        assert row["query_id"]==q and row["answer"]==answer
        row["appearances"].append([variant,coord])
    for q in IDS:
        for var in ("R1a","R1b","R2a"):
            seq=jsonl(root/"READER"/(q+"__rep1")/(var+".jsonl"))
            for row in seq:
                if row["status"]=="已判" and row["result"]["answerable"]:
                    add(q,var,row["stage"],row["result"]["answer"])
    for row in jsonl(root/"MEMORY.jsonl"):
        if row["status"]=="已判":
            add(row["query_id"],"M",row["rep"],row["result"]["answer"])
    return table


if __name__=="__main__":
    path=Path(sys.argv[1])
    root=Path.cwd()
    gold=selected_gold(path)
    genes=collection(root)
    for q in IDS:
        print(q,"gold",gold[q])
        for key,row in genes.items():
            if row["query_id"]==q:
                print(key,repr(row["answer"]),len(row["appearances"]))
    replace_text(root/"grading_input.internal.json",encode({"gold_sha256":GOLD_HASH,"gold":gold,"answers":genes})+"\n")
