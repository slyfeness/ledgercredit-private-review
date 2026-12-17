"""Qwen Judge transport only. Preserve the official prompt, parsers and retry policies."""
import os
from functools import lru_cache

@lru_cache(maxsize=1)
def tokenizer():
    from tokenizers import Tokenizer
    from pathlib import Path
    home=Path(os.environ.get("b","/file_storage01/home/weiyu/lanyi"))
    return Tokenizer.from_file(str(home/"models/Qwen3.8-27B/tokenizer.json"))

def answer(ids,finish,parse,tok=None):
    if not ids or finish!="stop":return "",{"status":"incomplete"}
    if tok is None:tok=tokenizer()
    if ids[-1] in {tok.token_to_id('<|im_end|>'),tok.token_to_id('<|endoftext|>')}:ids=ids[:-1]
    end=tok.token_to_id('</think>')
    cuts=[i for i,x in enumerate(ids) if x==end]
    info={"ends":len(cuts)}
    candidates=[]
    for pos in cuts:
        text=tok.decode(ids[pos+1:],skip_special_tokens=False)
        result=parse(text)
        if result is not None:candidates.append((pos,result,text))
    info["valid"]=len(candidates)
    if not candidates:return "",dict(info,status="unparsed")
    if any(hit[1]!=candidates[0][1] for hit in candidates[1:]):
        return "",dict(info,status="conflict")
    # Same parsed object, including analysis if present. Minimize the preamble.
    pos,_,body=candidates[-1]
    return body,dict(info,status="ok",cut=pos)

def from_choice(choice,parse):
    message=choice["message"]
    if message.get("reasoning") or message.get("reasoning_content"):
        raise RuntimeError("Judge service unexpectedly split reasoning")
    ids=choice["token_ids"]
    if not ids:raise RuntimeError("Missing raw Judge token IDs")
    return answer(ids,choice["finish_reason"],parse)
