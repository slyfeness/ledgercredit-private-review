"""Score-independent facts extracted from the actual assistant and tool messages."""
from collections import defaultdict
import json
import math
from pathlib import Path
import re
import unicodedata

KINDS = ("new","similar","repeat","early_submit","silent_submit","spoken_submit")
TITLE = re.compile(r'\(Title: "?(.*?)"?\)\n')
TRAILER = re.compile(r"\s*\([^)]*\)\s*$")

def norm(text):
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\b(?:a|an|the)\b", " ", text)
    return " ".join(text.split())

def tn(text):
    return norm(TRAILER.sub("", text))

def mentions(keys, text):
    line = " " + norm(text) + " "
    return any(" " + key + " " in line for key in keys)

def queries_of(message):
    queries = []
    for call in message.get("tool_calls") or ():
        args = (call.get("function") or {}).get("arguments")
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except ValueError:
                continue
        if not isinstance(args, dict):
            continue
        values = args.get("query_list")
        if isinstance(values, list):
            queries.extend(q for q in values if isinstance(q, str))
    return queries

def tool_text(content):
    if isinstance(content, str):
        try:
            decoded = json.loads(content)
        except (ValueError, TypeError):
            return content
    else:
        decoded = content
    if isinstance(decoded, dict) and "result" in decoded:
        value = decoded["result"]
        return value if isinstance(value, str) else json.dumps(value,ensure_ascii=False)
    return content if isinstance(content,str) else json.dumps(content,ensure_ascii=False)

def message_rounds(messages):
    result = []
    for message in messages:
        role=message.get("role")
        if role=="assistant":
            result.append({"content":message.get("content") or "", "queries":queries_of(message), "tools":[]})
        elif role=="tool":
            if not result:
                raise ValueError("Tool message without a preceding assistant")
            result[-1]["tools"].append(tool_text(message.get("content") or ""))
    return result

def overlap(current, previous):
    if not current or not previous:
        return 0.
    def similar(left,right):
        union=left|right
        return len(left&right)/len(union) if union else 0.
    return min(max(similar(q,p) for p in previous) for q in current)

def trajectory(*, qid, uid, rid, reward, submitted, messages, spans, catalog, references=None):
    pages = catalog[qid]["titles"]
    normals = [norm(title) for title in pages]
    title_index=defaultdict(set)
    for i,key in enumerate(normals):
        if key:
            title_index[key].add(i)
    references=references if references is not None else catalog[qid]["reference"]
    keys=tuple(dict.fromkeys(x for key in references if (x:=tn(key))))
    if not pages or not keys:
        raise ValueError(f"No reference relations for {qid}")
    rounds=message_rounds(messages)
    if len(rounds)!=len(spans) or not rounds:
        raise ValueError((rid,"assistant/rollout rounds differ",len(rounds),len(spans)))
    previous_queries=[]
    got_answer=False
    wrote_answer=False
    found=set()
    facts=[]
    for i,(round_,span) in enumerate(zip(rounds,spans,strict=True),1):
        query_words=[set(norm(q).split()) for q in round_["queries"]]
        o=overlap(query_words,previous_queries)
        shown=got_answer
        said=wrote_answer or mentions(keys," ".join([round_["content"],*round_["queries"]]))
        if i==len(rounds) and submitted:
            kind=("early_submit" if not shown else "spoken_submit" if said else "silent_submit")
        elif not query_words or o>=.6:
            kind="repeat"
        elif int(100*o)>=30:
            kind="similar"
        else:
            kind="new"
        response="\n".join(round_["tools"])
        pages_here=set()
        for title in TITLE.findall(response):
            pages_here.update(title_index.get(norm(title),()))
        wrote=mentions(keys," ".join([round_["content"],*round_["queries"]]))
        retrieved=mentions(keys,response)
        n=int(span["sampled"])
        if n<=0 or "matched" in span and span["matched"]!=n:
            raise ValueError((rid,i,"invalid sampled token span"))
        start=span.get("offset")
        facts.append(dict(t=i,tau=(i-1)/20,a=int(shown),b=int(shown and wrote_answer),e=min(1.,len(found)/len(pages)),
                          o=o,kind=kind,n=n,offset=int(start) if start is not None else None,
                          answer_in_model=wrote,answer_in_tools=retrieved,pages_in_tools=sorted(pages_here)))
        previous_queries.extend(query_words)
        found.update(pages_here)
        got_answer=shown or retrieved
        wrote_answer=said
    return dict(qid=qid,uid=uid,rid=rid,Y=float(reward),submitted=bool(submitted),m=len(pages),rounds=facts)

def assign_peers(rows):
    groups=defaultdict(list)
    for r in rows:
        groups[r["uid"]].append(r)
    for uid,group in groups.items():
        if len(group)!=8 or len({r["qid"] for r in group})!=1 or len({r["rid"] for r in group})!=8:
            raise ValueError((uid,"expected eight rollouts for the same question"))
        total=math.fsum(r["Y"] for r in group)
        for r in group:
            if not 0<=r["Y"]<=1:
                raise ValueError((uid,r["Y"]))
            peers=total-r["Y"]
            r.update(kappa=peers,z=math.log((peers+.5)/(7-peers+.5)))
    return rows

def read(path):
    return json.loads(Path(path).read_bytes())

def save(path,value):
    path=Path(path)
    pending=path.with_suffix(path.suffix+".part")
    pending.write_text(json.dumps(value,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n")
    pending.replace(path)

def write_lines(path,rows):
    path=Path(path)
    pending=path.with_suffix(path.suffix+".part")
    with pending.open("w") as f:
        for row in rows:
            f.write(json.dumps(row,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n")
    pending.replace(path)

def lines(path):
    with Path(path).open() as f:
        return [json.loads(row) for row in f if row.strip()]
