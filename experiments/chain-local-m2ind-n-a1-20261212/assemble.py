"""Rebuild all three comparisons. Use the A0 parser in the primary comparison."""
import csv, hashlib, json, functools, re, shutil
from collections import Counter,defaultdict
from pathlib import Path
from design import ROOT,A0,OLD,read,write,sha
import m2ind as m
from parser_patch import repair
PASSES=('pass1','pass2')
ARMS={'M2IND':set(),'A0':set(),'A1-C3':{3},'A1-C4':{4},'COMBINED':{3,4}}
REPLACE={3:ROOT/'C3',4:ROOT/'C4'}
def save(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    write(path,obj)
def receipt(arm,j):
    c=j['column']
    src=REPLACE[c] if c in ARMS[arm] else OLD if arm=='M2IND' else A0
    return src/'RAW_M2IND'/j['pass']/(j['job_id']+'.json')
def read_specs(p):
    return [json.loads(s) for s in p.read_text().splitlines()]
def metrics(path):
    raw=read(path)
    total=Counter(calls=1,valid=int(raw['valid']),retries=raw['retries'],sum_request_seconds=raw['elapsed'])
    for a in raw['attempts']:
        total.update(attempts=1,input=a['usage'].get('prompt_tokens',0),output=a['usage'].get('completion_tokens',0),
                     truncated=int(a['finish_reason']=='length'),empty=int(not (a['content'] or '').strip()))
    return total
@functools.lru_cache(maxsize=4096)
def hit(q,t):
    return m.sc.found_in(q,t)
def count_quotes(led,k,c,fr,parts):
    evidence=led.evidence if c==3 else led.cognition
    field='对应原文片段' if c==3 else '对应思考原话'
    result=Counter()
    issues=[]
    for e in evidence:
        if e['stage']!=k:continue
        if not e['parsed']:
            result['unparsed_record']+=1
            continue
        val=e['fields'].get(field)
        qs=m._quotes(val)
        if not qs:
            result['quote_field_missing_or_short']+=1
        for q in qs:
            match='literal' if q in fr else hit(q,fr) or 'unmatched'
            result[match]+=1
            if c==4 and parts:
                loc=[name for name,p in parts.items() if p and (q in p or hit(q,p)=='exact')]
                result['location_'+('_and_'.join(loc) or 'unresolved')]+=1
                if match=='unmatched':issues.append(dict(record=e['id'],kind=match,length=len(q),quote=q))
            elif match=='unmatched':
                pieces=[piece.strip() for piece in re.split(r'\.{3,}|…+',q) if len(piece.strip())>=8]
                if len(pieces)>=2 and all(p in fr or hit(p,fr)=='exact' for p in pieces):
                    kind='ellipsis_fragments_found'
                else:
                    kind='unresolved_quote_mismatch'
                result[kind]+=1
                issues.append(dict(record=e['id'],kind=kind,length=len(q),quote=q))
    return result,issues
def get_patch(tr,n,r):
    ids=[d['id'] for d in tr['stages'][n-1]['docs']]
    if not r['content']:return r,[]
    new,edits=repair(r['content'],ids)
    return dict(r,content=new),edits
def main():
    base=read_specs(A0/'JOBS.jsonl')
    new={(j['pass'],j['job_id']):j for j in read_specs(ROOT/'JOBS.jsonl')}
    assert len(base)==1384 and len(new)==682
    token_index={}
    for c, dst in REPLACE.items():
        token_index.update({(dst,q['call_id'],q['attempt']):q for q in read(dst/'TOKENS.json')})
    for src,n in ((A0,'REASONING_TOKENS.json'),(OLD,'REASONING_TOKENS.json')):
        token_index.update({(src,q['call_id'],q['attempt']):q for q in read(src/n)})
    exceptions=[]
    
    a0_wall=read(A0/'DONE.json')['wall']
    old_wall=read(OLD/'RUN_DONE.json')['formal_wall_seconds']
    all_stats={}
    for arm in ARMS:
        bykey=defaultdict(list)
        totals=Counter()
        added=Counter()
        by_col=defaultdict(Counter)
        pass_checks=defaultdict(lambda:defaultdict(Counter))
        patch_info=Counter()
        per_trajectory=defaultdict(Counter)
        states=[]
        end_overlap=Counter()
        for j in base:
            key=(j['pass'],j['job_id'])
            j1=new[key] if j['column'] in ARMS[arm] and not j['skip'] else j
            src=receipt(arm,j)
            bykey[j['pass'],j['tid']].append((j1,src))
            if j['skip']:continue
            r=read(src)
            assert r['messages_sha256']==m.messages_sha(j1['messages'])
            observed=metrics(src)
            for a in r['attempts']:
                split=token_index[src.parents[3],r['call_id'],a['attempt']]
                observed.update(thinking_tokens=split['reasoning_tokens'] or 0,body_tokens=split['content_tokens'] or 0)
                if a['reasons'] and (j['column'] in ARMS[arm]):
                    exceptions.append(dict(arm=arm,call=r['call_id'],attempt=a['attempt'],reasons=a['reasons'],usage=a['usage']))
            totals.update(observed)
            per_trajectory['/'.join((j['pass'],j['tid']))].update(observed)
            by_col[j['column']].update(observed)
            if j['column'] in ARMS[arm]:added.update(observed)
        for ps in PASSES:
            for tid in m.CASES:
                tr=m.load_traj('inputs',tid)
                needs=m.load_needs('NEEDS_REF',tid)
                outputs={}
                raw_lookup={}
                for j,path in bykey[ps,tid]:
                    content=m.load_results([j],path.parents[2])[j['job_id']]
                    assert not content.get('missing')
                    outputs[j['job_id']]=content
                    if not j['skip']:
                        raw_lookup[j['job_id']]=path
                led=m.build(tr,needs,outputs)
                if m.last_kind(tr)=='final':
                    end_overlap['final_cases']+=1
                    thought=m.N.segments(tr)[f"T{len(tr['stages'])}"].strip()
                    answer=tr['final']['text'].strip()
                    end_overlap['answer_already_in_thought_literal']+=int(bool(answer) and answer in thought)
                    end_overlap['thought_equals_answer']+=int(bool(thought) and thought==answer)
                n=len(tr['stages'])
                for k in range(1,n+1):
                    for c in (3,4):
                        col=pass_checks[ps][c]
                        j=f'{tid}/S{k:02d}_c{c}'
                        col['program_skipped']+=int(outputs[j]['skip'])
                        col['calls_valid']+=int(bool(outputs[j]['valid']))
                        fr=m.fragment(tr,c,k)[0]
                        seg=m.N.segments(tr)
                        parts={'thought':seg[f'T{k}'],'final':tr['final']['text']} if c==4 and k==n and m.last_kind(tr)=='final' else None
                        q,issues=count_quotes(led,k,c,fr,parts)
                        col.update(q)
                        rec=[e for e in (led.evidence if c==3 else led.cognition) if e['stage']==k]
                        col.update(records=len(rec),parsed=sum(e['parsed'] for e in rec),unknown_need=sum(e['needs']==['未明确'] for e in rec),unknown_items=sum(z['stage']==k for z in led.unknowns) if c==4 else 0,
                                  no_info=sum(z['stage']==k for z in led.no_info) if c==3 else 0)
                        if issues:states.append(dict(pass_id=ps,tid=tid,stage=k,column=c,quotes=issues))
                for variant,y in [('FROZEN_PARSER',outputs)]:
                    if arm in ('M2IND','A0'):continue
                    dst=ROOT/'DERIVED'/arm
                    out=dst/'CHAINS'/ps/(tid+'.md')
                    out.parent.mkdir(parents=True,exist_ok=True)
                    chain=m.render_chain(tr,needs,y,led,ps).replace('M2 独立片段四列思维链',arm+' 四列思维链',1)
                    assert all(q in chain for s in tr['stages'] for q in s['queries'])
                    out.write_text(chain)
                    save(dst/'LEDGERS'/ps/(tid+'.json'),led.to_json())
                fixed=dict(outputs)
                remarks=[]
                for k in range(1,n+1):
                    j=f'{tid}/S{k:02d}_c3'
                    fixed[j],edits=get_patch(tr,k,outputs[j])
                    if edits:remarks.append(dict(stage=k,edits=edits))
                if remarks:
                    repaired=m.build(tr,needs,fixed)
                    patch_info.update(affected_tracks=1,headings=sum(len(x['edits']) for x in remarks),old_records=len(led.evidence),
                                      new_records=len(repaired.evidence),old_missing_doc=sum(not e.get('fields',{}).get('文档编号') for e in led.evidence),
                                      new_missing_doc=sum(not e.get('fields',{}).get('文档编号') for e in repaired.evidence),old_no_info=len(led.no_info),new_no_info=len(repaired.no_info))
                    save(ROOT/'OFFLINE_PARSER_PATCH'/arm/ps/(tid+'.json'),dict(ledger=repaired.to_json(),changes=remarks))
        realwall={3:read(ROOT/'C3'/'DONE.json')['wall'],4:read(ROOT/'C4'/'DONE.json')['wall']}
        added_wall=sum(realwall[c] for c in ARMS[arm])
        eqwall=old_wall if arm=='M2IND' else a0_wall*totals['sum_request_seconds']/read(A0/'CHECKS.json')['total']['seconds']
        all_stats[arm]=dict(full=totals,added=added,by_column=by_col,by_pass=pass_checks,parser_patch=patch_info,ending=end_overlap,new_wall=added_wall,full_wall=eqwall,per_trajectory=per_trajectory)
        save(ROOT/'DIAGNOSTICS'/f'{arm}.json',states)
    save(ROOT/'RESULTS.json',all_stats)
    save(ROOT/'FAILED_ATTEMPTS.json',exceptions)
    print({arm:(s['full']['calls'],s['new_wall'],s['parser_patch']['headings']) for arm,s in all_stats.items()})
if __name__=='__main__':main()

