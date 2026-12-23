"""Use the original sampled IDs to locate character excerpts and text relations."""
import bisect
import collections
from credit_facts import message_rounds, mentions, norm, tn

def contiguous(positions):
    runs=[]
    for p in sorted(set(positions)):
        if runs and p==runs[-1][0]+runs[-1][1]:
            start,n=runs[-1]
            runs[-1]=(start,n+1)
        else:
            runs.append((p,1))
    return runs

def relation_metadata(catalog_row):
    titles=catalog_row["titles"]
    keys={f"page:{i+1}":(tn(title),) for i,title in enumerate(titles)}
    keys["answer"]=tuple(dict.fromkeys(k for x in catalog_row["reference"] if (k:=tn(x))))
    return keys,{k:1./len(keys) for k in keys}

class OriginalText:
    """Inclusion is based on boundaries of the sampled sequence, with no re-encoding."""
    def __init__(self,decoder,ids):
        self.decoder=decoder
        self.ids=list(ids)
        self.text=self.decode(self.ids)
        self.prefixes={0:(0,True),len(ids):(len(self.text),True)}

    def decode(self,ids):
        return self.decoder.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)

    def prefix(self,n):
        if n not in self.prefixes:
            decoded=self.decode(self.ids[:n])
            if self.text.startswith(decoded):
                result=(len(decoded),True)
            else:
                match=next((i for i,(x,y) in enumerate(zip(self.text,decoded)) if x!=y),min(len(self.text),len(decoded)))
                result=(match,False)
            self.prefixes[n]=result
        return self.prefixes[n]

    def location(self,first,last,exact=False):
        left=bisect.bisect_left(range(len(self.ids)+1),first,key=lambda n:self.prefix(n)[0])
        right=bisect.bisect_right(range(len(self.ids)+1),last,key=lambda n:self.prefix(n)[0])-1
        while left<=right and not self.prefix(left)[1]:
            left+=1
        while right>=left and not self.prefix(right)[1]:
            right-=1
        if left>=right:
            return []
        if exact and (self.prefix(left)[0]!=first or self.prefix(right)[0]!=last):
            return []
        return list(range(left,right))

    def thought_lines(self):
        end=self.text.find("</think>")
        if end<0:
            return
        start=0
        for line in self.text[:end].splitlines(keepends=True):
            content=line.rstrip("\r\n")
            yield start,start+len(content),content
            start+=len(line)

def blank_relations(keys,unknown=False):
    return {k:dict(ret=None,use=None,interval=[0,int(unknown)]) for k in keys}

def text_labels(row,messages,response_ids,decoder,catalog,waste_mode):
    if waste_mode not in ("repeat","stall","judge"):
        raise ValueError("Unknown V4_WASTE")
    keys,weights=relation_metadata(catalog[row["qid"]])
    states=blank_relations(keys)
    rounds=message_rounds(messages)
    assert len(rounds)==len(row["rounds"])
    actions={}
    missing=collections.Counter()
    first_seen=set()
    first_use=set()
    idle=0
    for at,(stage,msg) in enumerate(zip(row["rounds"],rounds,strict=True),1):
        start,n=stage["offset"],stage["n"]
        raw=None
        thought=None
        action_pos=set(range(n))
        adopted=[]
        for relation in sorted(first_seen-first_use):
            snippets=keys[relation]
            text=msg["content"]
            query=" ".join(msg["queries"])
            if not mentions(snippets,text+" "+query):
                continue
            first_use.add(relation)
            if raw is None:
                raw=OriginalText(decoder,response_ids[start:start+n])
                thought=list(raw.thought_lines())
            line=next(((a,b) for a,b,s in thought if mentions(snippets,s)),None)
            local=raw.location(*line) if line else []
            if line is None:
                missing["adoption_query_only" if not mentions(snippets,text) else "adoption_outside_thought"]+=1
            elif not local:
                missing["adoption_token_boundary"]+=1
            if local:
                identifier=f"{at}:use:{local[0]}"
                action=actions.setdefault(identifier,dict(round=at,tags=["P-use"],locations=[start+x for x in local],cost=0,relations=[]))
                assert action["locations"]==[start+x for x in local]
                action["relations"].append(relation)
                action_pos.difference_update(local)
            else:
                identifier=f"{at}:unmapped-use:{relation}"
                actions[identifier]=dict(round=at,tags=["P-use"],locations=[],cost=0,relations=[relation])
            states[relation]["use"]=identifier
            if states[relation]["ret"] is not None:
                states[relation]["interval"]=[1,1]
            adopted.append(relation)
        kind=stage["kind"]
        waste=kind=="repeat" or (waste_mode in ("stall","judge") and kind=="similar" and idle>=2) or (
            waste_mode=="judge" and kind=="new" and idle>=3)
        current={f"page:{x+1}" for x in stage["pages_in_tools"]}
        if stage["answer_in_tools"]:
            current.add("answer")
        new=current-first_seen
        first_seen.update(current)
        action=dict(round=at,tags=[],locations=[start+x for x in sorted(action_pos)],cost=int(waste),relations=[])
        aid=f"{at}:action"
        if waste:
            action["tags"].append("W")
            missing["withheld_waste_retrieval"]+=len(new)
        elif new:
            action["tags"].append("P-ret")
            action["relations"].extend(sorted(new))
            for rel in new:
                states[rel]["ret"]=aid
        if at==len(rounds) and row["submitted"]:
            if row["Y"]==0:
                action["tags"].append("F-")
            elif stage["a"]:
                action["tags"].append("F+")
        if action["tags"]:
            actions[aid]=action
        idle=0 if adopted or new else idle+1
    return dict(Y=row["Y"],weights=weights,relations=states,actions=actions,waste_complete=True,missing=dict(missing))
