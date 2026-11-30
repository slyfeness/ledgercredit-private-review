"""Check frozen hashes and full private request/receipt boundaries."""
from collections import Counter
from pathlib import Path
import json
import sys

from run_v81 import OLD, HOLD, RUNS, digest, freeze_gate, load, rows


def user(attempt):
    return json.loads(attempt["request"]["messages"][1]["content"])


def baseline(root,v7,v8):
    freeze_gate(root/"split.json")
    sources=load(v7/"RESULT_HASHES.json")
    for name,value in sources.items():
        assert digest(v7/"results"/name)==value
    legacy=load(v8/"REF/SEAL.json")
    for name,value in {**legacy["hashes"],**legacy["a1_hashes"]}.items():
        assert digest(v8/name)==value
        if name.startswith("SUBGOALS/"):
            assert digest(root/name)==value
    prompts=load(root/"PROMPT_HASHES.json")
    for phase,value in prompts.items():
        assert digest(root/"code"/f"prompt_v81_{phase}.txt")==value
    assert digest(root/"code/prompt_v81_M.txt")==digest(v8/"code/prompt_v8_M.txt")
    print({"v7_frozen_files":len(sources),"v8_sealed_files":len(legacy["hashes"]),
           "v8_A1_reused_unchanged":len(legacy["a1_hashes"]),"prompt_hashes":len(prompts)})


def run(root):
    seal=load(root/"REF/SEAL.json")
    assert set(seal["ids"])==set(HOLD)
    for name,value in {**seal["hashes"],**seal["a1_hashes"]}.items():
        assert digest(root/name)==value
    sizes=Counter()
    expected_prompts={tag:(root/"code"/f"prompt_v81_{tag}.txt").read_text(encoding="utf-8") for tag in ("A1","R","M")}
    def verify_wire(attempt,phase):
        wire=attempt["request"]
        assert wire["messages"][0]=={"role":"system","content":expected_prompts[phase]}
        assert (wire["model"],wire["reasoning_effort"],wire["temperature"],wire["max_tokens"],wire["seed"])==(
            "gpt-oss-120b","medium",0,16384,2026112004)
    for q in {**OLD,**HOLD}:
        tid=q+"__rep1"
        chain={}
        for mode in ("R1","R2"):
            chain[mode]=load(root/"COMPACT"/tid/(mode+".json"))
            for row in rows(root/"SUBGOALS"/tid/(mode+".jsonl")):
                for req in row["attempts"]:
                    assert set(user(req)["state"])=={"candidates"}
                    if q in HOLD: verify_wire(req,"A1")
                    sizes["reused_A1" if q in OLD else "new_A1"]+=1
        seen={}
        for var,mode in RUNS.items():
            seen[var]=rows(root/"READER"/tid/(var+".jsonl"))
            state=chain[mode]
            stream=[state["start_line"],*[s["line"] for s in state["stages"]]]
            assert len(seen[var])==len(stream)-1
            for row in seen[var]:
                t=row["stage"]
                for req in row["attempts"]:
                    verify_wire(req,"R")
                    body=user(req)
                    assert set(body)=={"题目","所问对象类型","此前链","本步"}
                    assert body["题目"]==state["question"] and body["所问对象类型"]==state["answer_type"]
                    assert body["此前链"]==stream[:t] and body["本步"]==stream[t]
                    sizes["reader"]+=1
        assert [row["attempts"][0]["request"] for row in seen["R1a"]]==[
            row["attempts"][0]["request"] for row in seen["R1b"]]
    for row in rows(root/"MEMORY.jsonl"):
        for req in row["attempts"]:
            verify_wire(req,"M")
            assert set(user(req))=={"题目","所问对象类型"}
            sizes["memory"]+=1
    assert sizes["new_A1"]>=208 and sizes["reader"]>=660 and sizes["memory"]>=16
    print(dict(sizes))


if __name__=="__main__":
    here=Path.cwd()
    baseline(here,Path(sys.argv[1]),Path(sys.argv[2]))
    if "--with-run" in sys.argv:
        run(here)
