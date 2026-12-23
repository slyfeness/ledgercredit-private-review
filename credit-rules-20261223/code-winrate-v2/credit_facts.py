"""Score-independent facts extracted from the actual assistant and tool messages."""
from collections import defaultdict
import json
import math
from pathlib import Path
import re
import unicodedata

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

import bisect

DOC=re.compile(r'^Doc (\d+) \(Title: "?(.*?)"?\)\r?$',re.M)
PARAM=re.compile(r'<parameter=query_list>\s*')
BAD_422=re.compile(r'\b422\b')
SPACE=re.compile(r'\s*')

def documents(text):
    groups=[]
    marks=list(DOC.finditer(text))
    for i,match in enumerate(marks):
        if match[1]=="1" or not groups:
            groups.append([])
        nxt=marks[i+1] if i+1<len(marks) else None
        body=text[match.end():nxt.start() if nxt else len(text)].strip()
        if nxt and nxt[1]=="1" and body.endswith("\n---"):
            body=body[:-4]
        title=match[2]
        groups[-1].append((title," ".join(body.split())))
    return groups

def parse_lists(text):
    entries=[]
    parser=json.JSONDecoder()
    for mark in PARAM.finditer(text):
        i=mark.end()
        if text[i:i+1]!="[":
            return None
        i=SPACE.match(text,i+1).end()
        if text[i:i+1]=="]":
            continue
        while True:
            if text[i:i+1]!='"':
                return None
            try:
                value,end=parser.raw_decode(text,i)
            except ValueError:
                return None
            entries.append((value,i+1,end-1))
            i=SPACE.match(text,end).end()
            if text[i:i+1]=="]":
                break
            if text[i:i+1]!=",":
                return None
            i=SPACE.match(text,i+1).end()
    return entries

def query_windows(decoder,ids,queries):
    # Locate original token boundaries, never tokenize a rendered tool call.
    def decode(xs):
        return decoder.decode(xs,skip_special_tokens=False,clean_up_tokenization_spaces=False)
    text=decode(ids)
    entries=parse_lists(text)
    if entries is None or [x[0] for x in entries]!=queries:
        return None
    cache={0:(0,True),len(ids):(len(text),True)}
    def boundary(i):
        if i not in cache:
            p=decode(ids[:i])
            # A byte-level token can finish inside a UTF-8 code point.
            if text.startswith(p):
                cache[i]=(len(p),True)
            else:
                cache[i]=(len(os_prefix(p,text)),False)
        return cache[i][0]
    windows=[]
    for value,start,end in entries:
        offsets=range(len(ids)+1)
        lo=bisect.bisect_left(offsets,start,key=boundary)
        hi=bisect.bisect_right(offsets,end,key=boundary)-1
        while lo<hi and not cache[lo][1]: lo+=1
        while hi>lo and not cache[hi][1]: hi-=1
        windows.append((lo,max(0,hi-lo)))
    return windows

def os_prefix(a,b):
    return a[:next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))]

def error_kind(tool):
    if tool.startswith("Error: 'query_list'"):
        return "bad_argument"
    if tool.startswith("Search error:") and BAD_422.search(tool):
        return "http422"
    if tool.startswith(("Search error:","Search execution failed:","Search request failed",
                        "Error processing search results:","Unknown API state","API Call Failed",
                        "Tool execution failed","Error executing tool")):
        return "service"
    return None

def trajectory(*,qid,uid,rid,reward,submitted,messages,spans,catalog,prompt_len,response_ids,decoder,
               references=None,context_limit=False):
    pages=catalog[qid]["titles"]
    title_map=defaultdict(set)
    for j,name in enumerate(pages):
        if key:=norm(name):
            title_map[key].add(j)
    keys=tuple(filter(None,map(tn,references if references is not None else catalog[qid]["reference"])))
    rounds=message_rounds(messages)
    if not pages or not keys or not rounds or len(rounds)!=len(spans):
        raise ValueError((rid,"missing evidence metadata or round mismatch"))
    if reward not in (0,.25,1) or prompt_len<=0:
        raise ValueError((rid,reward,prompt_len))
    seen=set()
    found=set()
    a=h=idle=0
    facts=[]
    for i,(turn,span) in enumerate(zip(rounds,spans,strict=True)):
        last=i==len(rounds)-1
        offset,n=int(span["offset"]),int(span["sampled"])
        if offset<0 or n<=0 or span.get("matched",n)!=n or offset+n>len(response_ids):
            raise ValueError((rid,i,"invalid rollout span"))
        tools=turn["tools"]
        qs=turn["queries"]
        errors=[error_kind(tool) for tool in tools]
        service="service" in errors
        groups=[g for tool in tools for g in documents(tool)]
        new=[]
        before=len(found)
        got=bool(a) or mentions(keys,"\n".join(tools))
        hit=bool(h)
        for group in groups:
            fresh=False
            for title,body in group:
                normalized=norm(title)
                key=(normalized,body)
                fresh |= key not in seen
                seen.add(key)
                if normalized in title_map:
                    found.update(title_map[normalized])
                    hit |= mentions(keys,title+" "+body)
            new.append(fresh)
        progress=not last and (got>a or hit>h or len(found)>before)
        wasted=not last and not progress and not any(new) and not service
        exceptions=[]
        missing=0
        mismatch=len(groups)!=len(qs)
        if not last and any(new) and not service:
            if mismatch:
                missing=len(qs)
            elif not all(new):
                windows=query_windows(decoder,response_ids[offset:offset+n],qs)
                if windows is None:
                    missing=new.count(False)
                else:
                    for j,(start,count) in enumerate(windows):
                        if not new[j]:
                            if count:
                                exceptions.append(dict(index=j,start=offset+start,n=count))
                            else:
                                missing+=1
        facts.append(dict(t=i+1,b=max(i/20,(prompt_len+offset)/65536),a=a,e=before/len(pages),
                          q=min(idle,8)/8,h=h,offset=offset,n=n,progress=progress,waste=wasted,
                          queries=len(qs),groups=len(groups),new_groups=sum(new),wasted_queries=exceptions,
                          unlocated=missing,service_fault=service,bad_argument=errors.count("bad_argument"),
                          http422=errors.count("http422")))
        idle=0 if progress else idle+1
        a,h=int(got),int(hit)
    return dict(qid=qid,uid=uid,rid=rid,request=rid,Y=int(reward>0),reward=float(reward),
                submitted=bool(submitted),m=len(pages),prompt_len=prompt_len,
                context_limit=bool(context_limit),rounds=facts)
