import os,json,re
from pathlib import Path

def dual_stop(processor,kwargs):
    tok=getattr(processor,"tokenizer",processor)
    ids=[tok.convert_tokens_to_ids(k) for k in ("<|im_end|>","<|endoftext|>")]
    assert ids==[248046,248044] and not kwargs.get("ignore_eos",False)
    return sorted(set(ids).union(kwargs.get("stop_token_ids") or []))

def save(data):
    filename=Path(os.environ["GO2_CASE"])/("turns-%d.jsonl"%os.getpid())
    with filename.open("a") as out:
        out.write(json.dumps(data,ensure_ascii=True)+"\n")

def write_round(uid,turn,ids,text,gi=False,**meta):
    if set(ids[:-1]) & {248044,248046}:
        raise ValueError("Interior EOS after stop repair")
    if len(ids)==10000:
        from tail_stats import metrics
        meta["tail_stats"]=metrics(ids)
    tags=list(re.finditer(r"<(?:search|answer)>" if gi else r"<tool_call>",text,re.I))
    closing=text.rfind("</think>")
    group="iv" if not tags else "iii" if closing<0 else "i" if tags[-1].start()>closing else "ii"
    save(dict(kind="round", uid=str(uid), turn=turn, tokens=len(ids), last_id=ids[-1] if ids else None,
              opening="<think>" in text, closing=closing>=0, category=group, tags=len(tags), **meta))
