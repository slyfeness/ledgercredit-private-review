from pathlib import Path
import json,sys
case=next(x for x in json.loads(Path("INPUT_CHECKED.json").read_bytes()) if x["trajectory_id"]==sys.argv[1]+"__rep1")
stage=int(sys.argv[2])
s=case["steps"][stage-1]
if stage==1:
 print("QUESTION:",case["question"]);print("ASSERTIONS:",json.dumps(case["assertions"],ensure_ascii=False))
print("BEFORE:",s["thinking_before"])
f=s["facts"]
print("STAGE:",f["stage"],"QUERY:",f["query"],"SUPPORT:",f["first_supported"])
for d in f["returned"]:
 print("DOC",d["docid"], d["title"], ("OLD "+str(d["previous_seen_stages"])) if "previous_seen_stages" in d else d["snippet"])
print("AFTER:",s["next_thinking"])
if "formal_answer" in s: print("SUBMITTED:",s["formal_answer"])
