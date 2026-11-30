"""Validation, paired confidence and per-phase truncation control for v13."""
import json
from threading import Lock

from ledger_v123 import same

PHASES = tuple(f"Q{i}" for i in range(6))


def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    partial = path.with_suffix(path.suffix+".part")
    partial.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    partial.replace(path)


def validate_q0(value):
    if not isinstance(value,dict):
        return ["输出必须是对象"]
    conditions=value.get("conditions")
    errors=[]
    if not isinstance(conditions,list) or len(conditions)<3 or any(
        not isinstance(c,dict) or not isinstance(c.get("text"),str) or not c["text"].strip()
        for c in conditions
    ):
        errors.append("conditions 至少包含 2 条 c 条件及最后的 A，每条都需要非空 text")
    else:
        expected=[f"c{i}" for i in range(1,len(conditions))]+["A"]
        if [c.get("id") for c in conditions] != expected:
            errors.append("conditions 编号必须依次为 c1、c2……，最后为 A")
        if not conditions[-1]["text"].startswith("Asked:"):
            errors.append("最后一个条件的 text 必须以 Asked: 开头")
    answer=value.get("answer_type")
    if not isinstance(answer,str) or not answer.strip():
        errors.append("answer_type 必须是非空字符串")
    return errors


def confidence(a,b):
    result=[]
    for x,y in zip(a,b,strict=True):
        assert x["step"]==y["step"]
        tx,ty=x["derived"]["tier"],y["derived"]["tier"]
        dx,dy=x["derived"]["chain"]["answer"],y["derived"]["chain"]["answer"]
        result.append({"step":x["step"],"tier_a":tx,"tier_b":ty,"answer_a":dx,"answer_b":dy,
                       "agree":tx==ty and ((dx is None and dy is None) or same(dx,dy))})
    return result


class StopRequested(RuntimeError):
    pass


class TruncationGuard:
    def __init__(self,work,send):
        self.work=work
        self.send=send
        self.lock=Lock()
        self.stats={p:{"completed":0,"truncated":0} for p in PHASES}
        self.inflight=0
        self.triggered=None

    def __call__(self,folder,key,*args,**kwargs):
        phase=key[:2]
        with self.lock:
            if self.triggered is not None:
                raise StopRequested(self.triggered["phase"])
            self.inflight+=1
        try:
            result=self.send(folder,key,*args,**kwargs)
        except BaseException:
            with self.lock:
                self.inflight-=1
            raise
        with self.lock:
            self.inflight-=1
            row=self.stats[phase]
            for receipt in result[2]:
                row["completed"]+=1
                row["truncated"]+=receipt.get("finish_reason")=="length"
                # Integer arithmetic keeps exactly 2% within the configured limit.
                if self.triggered is None and row["truncated"]*50>row["completed"]:
                    self.triggered={"phase":phase,**row,"inflight_at_stop":self.inflight}
                    write(self.work/"TRUNCATION_STOP.json",self.triggered)
                    print(json.dumps({"truncation_stop":self.triggered}),flush=True)
        return result
