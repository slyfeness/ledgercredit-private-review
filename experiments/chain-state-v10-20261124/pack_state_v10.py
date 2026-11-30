"""Collect controller receipts into byte-verifiable RAW JSONL parts."""
from pathlib import Path
import sys

from execute_state_v10 import PROMPTS, WIRE, atomic, compact, digest,load


def main(root, control):
    receipt=load(root/"EXECUTION_RECEIPT.json")
    manifest=load(root/"INPUT_MANIFEST.json")
    prompts={p:(control/f"prompt_v10_{p}.txt").read_text(encoding="utf-8") for p in PROMPTS}
    records=[]
    for run in receipt["runs"]:
        tid,variant=run["trajectory"],run["run"]
        folder=root/"RAW"/tid
        steps=[__import__("json").loads(raw) for raw in (root/"INFERENCE"/tid/(variant+".jsonl")).read_bytes().splitlines()]
        assert len(steps)==run["steps"]==manifest["source"][tid]["steps"]
        part=[]
        size=0
        n=0
        def flush():
            nonlocal part,size
            path=folder/f"{variant}-{len([r for r in records if r['trajectory']==tid and r['run']==variant])+1:03}.jsonl"
            atomic(path,"".join(part))
            records.append({"path":path.relative_to(root).as_posix(),"sha256":digest(path),"bytes":path.stat().st_size,
                            "rows":len(part),"trajectory":tid,"run":variant})
            part,size=[],0
        for step in steps:
            for phase in ("A1","A2","B2"):
                info=step["calls"][phase]
                assert 1<=len(info["attempts"])<=3
                assert info["passed"]==(not info["attempts"][-1]["errors"])
                previous_errors=[]
                for attempt in info["attempts"]:
                    path=folder/variant/f'{step["step"]:03}'/attempt["file"]
                    raw=load(path)
                    body=raw["request"]
                    assert {k:body[k] for k in WIRE if k!="timeout_seconds"}=={k:v for k,v in WIRE.items() if k!="timeout_seconds"}
                    assert body["messages"][0]=={"role":"system","content":prompts[phase]}
                    payload=__import__("json").loads(body["messages"][1]["content"])
                    assert payload.get("上一次校验错误",[])==previous_errors
                    previous_errors=attempt["errors"]
                    allowed={
                       "A1":{"条件清单","当前状态","本次查询","调用前思考"},
                       "A2":{"条件清单","当前状态","本次查询","本次返回"},
                       "B2":{"条件清单","模型此刻的答案","v7本步候选线","上一步条件表","本步证据",
                             "此前还没采纳的证据","下一轮思考"},
                    }[phase]
                    if phase=="B2" and step["final_sentences"]:
                        allowed.add("正式答案")
                        assert payload["正式答案"]==step["final_sentences"]
                    assert payload.keys()-{"上一次校验错误"}==allowed
                    raw["wire_scope_verified"]=True
                    line=compact({"step":step["step"],"phase":phase,"attempt":attempt["attempt"],"validation_errors":attempt["errors"],
                                  "source":path.relative_to(root).as_posix(),"receipt":raw})+"\n"
                    length=len(line.encode())
                    if part and size+length>550_000:
                        flush()
                    part.append(line)
                    size+=length
                    n+=1
        if part:
            flush()
        assert n==run["attempts"]
    total=sum(r["rows"] for r in records)
    assert total==receipt["requests"]
    atomic(root/"RAW_INDEX.json",compact({"requests":total,"files":records})+"\n")
    print(compact({"raw_requests_verified":total,"parts":len(records)}),flush=True)


if __name__=="__main__":
    main(*(Path(a) for a in sys.argv[1:]))
