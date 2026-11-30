"""Score independently completed P verdict review cards."""
from collections import Counter
import csv
import json
from pathlib import Path

VERDICTS = ("一致", "不一致", "说不清")


def score(examples, judgments):
    predicted = {item["p_id"]: item["verdict"] for item in examples}
    ids = [row["p_id"] for row in judgments]
    assert predicted and len(ids) == len(set(ids)) == len(predicted) and set(ids) == predicted.keys()
    matrix = Counter()
    for row in judgments:
        observed = predicted[row["p_id"]]
        correct = {"1":True, "0":False, "对":True, "错":False}[row["correct"].strip()]
        expected = row["expected_verdict"].strip() or (observed if correct else "")
        assert expected in VERDICTS and (expected == observed) == correct, row["p_id"]
        matrix[expected, observed] += 1
    return {"n":len(predicted), "agreement":sum(matrix[t,t] for t in VERDICTS)/len(predicted),
            "human_by_judge":{h:{j:matrix[h,j] for j in VERDICTS} for h in VERDICTS}}


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    examples = json.loads((root / "P_EXAMPLES.json").read_bytes())
    with (root / "p_judgments.tsv").open(encoding="utf-8-sig", newline="") as handle:
        result = score(examples, list(csv.DictReader(handle, delimiter="\t")))
    print(json.dumps(result,ensure_ascii=False,indent=2))

