"""Re-extract DS and GRPO facts on the CPU, never use GRPO to warm up WR2."""
import csv,hashlib,os,json,sys
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from credit_facts import trajectory,assign_peers,lines,read,save

ROOT=Path(__file__).resolve().parent
SOURCE=Path(os.environ["S"])
DS=Path(os.environ["DS"])
OUT=ROOT/"replay"
ORDER=read(ROOT/"SAMPLER_ORDER_CPU.json")["ordered"]

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

@lru_cache(maxsize=1)
def catalog():
    return read(ROOT/"data/catalog.json")

class Decoder:
    def __init__(self):
        from tokenizers import Tokenizer
        model=next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
        self.tok=Tokenizer.from_file(str(model/"tokenizer.json"))
        self.start=self.tok.token_to_id("<|im_start|>")
        self.prefix=self.tok.encode("<|im_start|>assistant\n<think>\n",add_special_tokens=False).ids
        assert self.prefix[0]==self.start
    def decode(self,ids,**kwargs):
        return self.tok.decode(ids,skip_special_tokens=False)
    def prompt(self,ids):
        n=len(self.prefix)
        for i,tid in enumerate(ids):
            if tid==self.start and ids[i:i+n]==self.prefix:
                return i+n
        raise ValueError("No first assistant generation prompt")

@lru_cache(maxsize=1)
def decoder():
    return Decoder()

def extract(raw,uid,rid,reward):
    st=raw["stats"]
    ids=raw["ids"]
    p=decoder().prompt(ids)
    assert len(ids)==st["tokens"] and sum(x["sampled"] for x in raw["rounds"])==st["gen"]
    return trajectory(qid=st["qid"],uid=uid,rid=rid,reward=reward,submitted=st["submitted"],
        messages=raw["messages"],spans=raw["rounds"],catalog=catalog(),prompt_len=p,
        response_ids=ids[p:],decoder=decoder(),context_limit=st["context_limit"])

def seed():
    info={r["qid"]:r for r in read(DS/"info.json")}
    shortcut=read(DS/"shortcuts.json")
    eligible={q for q in info if not shortcut[q]["hit"]}
    planned=set(sum(ORDER,[]))
    keep=eligible-planned
    assert len(planned)==1600 and len(eligible)==102 and len(keep)==81
    judge={r["uid"]:r for r in read(SOURCE/"judge_inputs.json")[:3200]}
    assert len(judge)==3200
    with (SOURCE/"CHANGED.tsv").open(encoding="utf-8",newline="") as f:
        changes={(r["qid"],int(r["rep"])):(r["old_label"]=="True",r["new_label"]=="True")
                 for r in csv.DictReader(f,delimiter="\t")}
    records=[]
    paths=[DS/"info.json",DS/"shortcuts.json",SOURCE/"judge_inputs.json",SOURCE/"CHANGED.tsv",
           ROOT/"data/catalog.json",ROOT/"train.ids"]
    for path in sorted((DS/"batches").glob("*.json")):
        used=False
        for raw in read(path)["rows"]:
            st=raw["stats"]
            q=st["qid"]
            if q not in keep: continue
            used=True
            uid,rep=st["uid"],int(st["rep"])
            j=judge[uid]
            assert (j["qid"],j["rep"])==(q,rep)
            assert info[q]["titles"]==catalog()[q]["titles"]
            assert j["item"]["reference"]==catalog()[q]["reference"]==info[q]["reference"]
            label=j["label_old"]
            if (q,rep) in changes:
                assert label==changes[q,rep][0]
                label=changes[q,rep][1]
            records.append(dict(extract(raw,"DS:"+q,uid,label),rep=rep))
        if used: paths.append(path)
    records.sort(key=lambda x:(x["rep"],x["qid"]))
    assert len(records)==len(set((x["rep"],x["qid"]) for x in records))==648
    assert {x["qid"] for x in records}==keep
    assign_peers(records)
    dest=ROOT/"data/warm.json"
    save(dest,records)
    save(dest.with_name("warm-provenance.json"),dict(n=648,questions=81,excluded=sorted(eligible-keep),
         order=["rep","qid"],sha256=sha(dest),sources={str(p):sha(p) for p in paths}))
    print("Warmup",len(records),"rounds",sum(len(r["rounds"]) for r in records),flush=True)

def archive(step):
    return Path(os.environ["BASE_RUN" if step<=40 else "GRPO_CONTINUATION"])/f"train{step}.jsonl"

def replay_step(step):
    path=archive(step)
    rows=[]
    for r in lines(path):
        s=r["stats"]
        assert not s["validation"] and step==s["step"]
        rows.append(extract(r,f"GRPO:{step}:"+s["qid"],s["request"],s["reward"]))
    assert len(rows)==128 and {r["qid"] for r in rows}==set(ORDER[step-1])
    assign_peers(rows)
    save(OUT/f"facts-{step}.json",dict(step=step,rows=rows,source=str(path),sha256=sha(path)))
    return step,sum(len(r["rounds"]) for r in rows)

if __name__=="__main__":
    if "seed" in sys.argv: seed()
    if "extract" in sys.argv:
        with ProcessPoolExecutor(max_workers=4) as pool:
            for pair in pool.map(replay_step,range(1,80)): print("facts",*pair,flush=True)
