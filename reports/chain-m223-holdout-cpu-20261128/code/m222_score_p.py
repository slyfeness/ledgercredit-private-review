"""Measure P-verdict agreement for independently scored P audit cards."""
from pathlib import Path
from collections import Counter
import csv
import json


def score(examples,judgments):
    pred={x["example_id"]:x["verdict"] for x in examples}
    assert len(judgments)==len(pred) and {x["example_id"] for x in judgments}==set(pred)
    valid=("一致","不一致","说不清")
    matrix=Counter()
    for row in judgments:
        label=row["verdict"].strip()
        assert label in valid,"Fill every verdict before scoring"
        matrix[label,pred[row["example_id"]]]+=1
    return dict(n=len(pred),agreement=sum(matrix[v,v] for v in valid)/len(pred),
                human_by_judge={v:{k:matrix[v,k] for k in valid} for v in valid})


if __name__=="__main__":
    root=Path(__file__).resolve().parent
    examples=json.loads((root/"P_EXAMPLES.json").read_bytes())
    with (root/"p_judgments.tsv").open(encoding="utf-8-sig",newline="") as source:
        data=score(examples,list(csv.DictReader(source,delimiter="\t")))
    print(json.dumps(data,ensure_ascii=False,indent=2))
