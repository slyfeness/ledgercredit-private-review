"""Check query spans with raw tokenizer bytes, independently of prefix decoding."""
import bisect
from functools import lru_cache
from itertools import accumulate
from credit_facts import parse_lists, lines, query_windows
from prepare_wr2 import OUT, archive, decoder

visible=list(range(33,127))+list(range(161,173))+list(range(174,256))
escape={chr(256+j):v for j,v in enumerate(x for x in range(256) if x not in visible)}
escape.update({chr(v):v for v in visible})
tok=decoder().tok
added=set(tok.get_added_tokens_decoder())

@lru_cache(None)
def piece(token):
    s=tok.id_to_token(token)
    return s.encode() if token in added else bytes(escape[ch] for ch in s)

def ranges(ids):
    items=[piece(i) for i in ids]
    raw=b"".join(items)
    # Latin-1 gives exactly one index per byte even for invalid UTF-8 outside the JSON.
    text=raw.decode("latin1")
    cuts=[0,*accumulate(map(len,items))]
    ans=[]
    for _,left,right in parse_lists(text):
        a=bisect.bisect_left(cuts,left)
        b=bisect.bisect_right(cuts,right)-1
        ans.append((a,max(0,b-a)))
    return ans

if __name__=="__main__":
    import json
    q=['汉字中文','x"y','同一个','同一个','🙂一个']
    text="<parameter=query_list>"+json.dumps(q,ensure_ascii=False)+"</parameter>"
    ids=tok.encode(text,add_special_tokens=False).ids
    assert query_windows(decoder(),ids,q)==ranges(ids)
    checked=0
    bad=[]
    for step in range(1,80):
        rows={r["stats"]["request"]:r for r in lines(archive(step))}
        for r in lines(OUT/f"credits-{step}.jsonl"):
            ids=rows[r["rid"]]["ids"]
            for t in r["rounds"]:
                if not t["wasted_queries"]:continue
                start=r["prompt_len"]+t["offset"]
                raw=ids[start:start+t["n"]]
                expected=ranges(raw)
                for p in t["wasted_queries"]:
                    actual=(p["start"]-t["offset"],p["n"])
                    if expected is None or actual!=expected[p["index"]]:
                        bad.append((step,r["rid"],t["t"],p["index"],actual,None if expected is None else expected[p["index"]]))
                    else: checked+=1
    print("Byte-aligned spans",checked,"discrepancies",len(bad),bad[:4])
    assert not bad and checked==15797
