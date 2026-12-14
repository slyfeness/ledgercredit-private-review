"""Postflight. Check raw replies, call the frozen mapper and report engineering counters only."""
import hashlib,json,re,shutil,csv
from collections import Counter
from pathlib import Path as P
from datetime import datetime,timezone
from service_backend_m2ind import read,write,digest
from mapping import tables
from split import convert,EVENTS,STATES
from statistics import mean,median
def data(name):return read(P(name+'.json'))
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).isoformat(timespec='milliseconds')
def signature(q):
    return hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fixed(q):return {k:v for k,v in q.items() if k not in ('messages','max_tokens')}
base=P('../../m3-pilot-10-20261213')
cfg=read(base/'CONFIG.json')
logs=read(base/'LOCATIONS.json')
system=(base/'PROMPT_M3.md').read_text()
audit=data('REQUEST_AUDIT')
assert audit['before']==audit['after'] and len(audit['after'])==20
arm=data('COST')
cost=arm
for name in ['mapping','split']:assert digest(P(name+'.py'))==cfg[name+'_sha256']
assert digest(base/'LOCATIONS.json')=='5a1d5766e20c4bb5a4634a972352023102a829a3bffcf6d4fa13c4ca48d94c63'
for folder in ('MAPPED_OUTPUTS','COMPATIBLE_OUTPUTS','CONVERSION_LOGS','STATE_HISTORY'):P(folder).mkdir(exist_ok=True)
issues=Counter(); kinds=Counter(); tails=Counter(); affected=set()
stats={}; ids=set(); rows=[]; flags=[]; total=Counter(); times=[]
P('MAPPED_OUTPUTS').mkdir(exist_ok=True)
for k,log in logs.items():
    raw=data('RAW/'+k)
    req=raw['request']
    old=read(base/'RAW'/(k+'.json'))
    assert signature(req)==audit['after'][k]['payload']
    assert signature(req['messages'])==audit['before'][k]['pilot10_messages']==signature(old['request']['messages'])
    assert req==dict(old['request'],cache_salt='m3-eng-01-'+P.cwd().name+'-'+old['request']['cache_salt'])
    assert raw['replica']==old['replica']
    obj=raw['raw_response']
    assert obj['id'] not in ids and len(obj['choices'])==1
    ids.add(obj['id'])
    ch=obj['choices'][0]
    message=ch['message']
    path=P('OUTPUTS',k+'.md')
    assert path.read_bytes()==(message.get('content') or '').encode()
    z=arm['requests'][k]
    assert len(message.get('reasoning') or message.get('reasoning_content') or '')==z['reasoning_chars']
    assert z['input']==obj['usage']['prompt_tokens']==cfg['context']-req['max_tokens']
    assert z['completion']==obj['usage']['completion_tokens']==len(ch['token_ids'])
    assert z['finish']==ch['finish_reason'] and [i for i,x in enumerate(ch['token_ids']) if x==248069]==z['markers']
    assert raw['end']-raw['start']==raw['elapsed_s']==z['elapsed_s']
    times.append((raw['start'],raw['end']))
    body=path.read_bytes().decode()
    text,mapped,conv=convert(body,log)
    compat=P('COMPATIBLE_OUTPUTS',k+'.md')
    mappedfile=P('MAPPED_OUTPUTS',k+'.json')
    logfile=P('CONVERSION_LOGS',k+'.json')
    compat.write_text(text)
    shared=dict(key=k,output_sha256=digest(path),log_sha256=log['log_sha'],compatible_sha256=digest(compat))
    write(mappedfile,dict(mapped,**shared))
    write(logfile,dict(conv,**shared))
    assert read(logfile)==dict(conv,**shared)
    assert read(mappedfile)==dict(mapped,**shared)
    assert (text,mapped,conv)==convert(body,log)
    readback=tables(compat.read_text(),log)
    rawlines=body.splitlines()
    assert [r['raw'] for r in conv['rows']]==[r for r in rawlines if r.strip()]
    counts=Counter({x:int(z[x]) for x in ('input','completion','reasoning','content','truncated','empty','context_limit','marker_anomaly','autonomous_end','body_truncated')})
    counts['source_tables']=int(len(conv['headers'])==1)
    counts['issues']=len(conv['issues'])
    counts['location_issues']=sum(bool(r.get('location',{}).get('issues')) for r in conv['rows'])
    counts['latin_col_not_parsed']=sum(1 for r in conv['rows'] if 'stage_without_column' in r.get('location',{}).get('issues',[]) and re.search(r'(?i)\b(?:C|col)\s*[1-4]\b',r['location']['raw']))
    counts['readback_failed']=len(mapped['unparsed'])+len(mapped['outside'])
    kinds.update(r['cells'][0] for r in conv['rows'] if 'location' in r)
    for section,types in [('events',EVENTS),('states',STATES)]:
        expect=[r for r in conv['rows'] if 'location' in r and r['cells'][0] in types]
        counts[section]=len(expect)
        assert len(expect)==conv['projected'][section]
        if section=='events':assert [r['events_line'] for r in expect]==sorted(r['events_line'] for r in expect)
        else:assert [m['source_line'] for m in mapped['states']]==[x['line'] for x in conv['history'] if x['kind'] in STATES]
        counts[section+'_flagged']=sum(bool(r['location']['issues']) for r in expect)
        assert len(readback[section])==len(mapped[section])
        for orig,r in zip(readback[section],mapped[section]):
            assert all(r[key]==v for key,v in orig.items())
            assert r['raw']==text.splitlines()[r['line']-1]
            if not r['location']['issues']:
                assert r['location']['unit'] and r['location']['candidates']==[r['location']['unit']]
            else: assert r['location']['unit'] is None
    # Independent state replay and projection cross-check.
    hist=conv['history']
    assert len(hist)==sum(x.get('cells',[''])[0] in STATES|EVENTS and 'location' in x for x in conv['rows'])
    ordered=[(x['time'],x['line']) for x in hist if x['time']]
    assert ordered==sorted(ordered)
    assert [m['source_line'] for m in mapped['events']]==[r['line'] for r in conv['rows'] if 'location' in r and r['cells'][0] in EVENTS]
    cells={r['line']:r['cells'] for r in conv['rows'] if 'location' in r}
    sc={m['source_line']:m['cells'][3:5] for m in mapped['states']}
    state={}
    for row in hist:
        line=row['line'];kind=row['kind'];key=(row['need'],row['candidate'])
        assert row['raw']==rawlines[line-1]
        if row['before'] is not None:assert row['before']==state.get(key,{'h':'0','s':'0'})
        if row['applied']:
            assert row['time'] and kind in STATES
            target=['1',row['before']['s']] if kind=='P-ret' else ['1','1'] if kind=='P-use' else cells[line][4:6]
            assert row['after']==dict(zip(('h','s'),target)) and sc[line]==target
            state[key]=row['after']
        else:
            assert row['before']==row['after']
            if kind in STATES:assert row['issues']
        if kind in ('E','O','W'):assert not row['applied']
    counts['history']=len(hist)
    counts['state_applied']=sum(x['applied'] for x in hist)
    counts['state_not_applied']=counts['states']-counts['state_applied']
    hp=P('STATE_HISTORY',k+'.json')
    snapshot=dict(**shared,history=hist,last_valid=[dict(need=a,candidate=b,**v) for (a,b),v in state.items()])
    write(hp,snapshot)
    assert read(hp)==snapshot
    issues.update(conv['counts'])
    if conv['issues']:affected.add(k)
    for x in conv['issues']:
        flags.append(f"|[{k}](CONVERSION_LOGS/{k}.json)|{x['line'] or '—'}|{x['code']}|{x.get('previous','—')}|")
    tails[log['tail'] or 'none']+=1
    counts['total_tokens']=z['input']+z['completion']
    assert counts['total_tokens']==obj['usage']['total_tokens']
    z.update(max_tokens=req['max_tokens'],total_tokens=counts['total_tokens'],replica=raw['replica'],request_sha256=signature(req),structure=conv['counts'])
    total.update(counts)
    stats[k]=dict(counts,raw_sha256=digest(P('RAW',k+'.json')),response_id=obj['id'],issues=conv['counts'])
    rows.append(f"|[{k}](OUTPUTS/{k}.md)|{log['steps']}|{raw['replica']}|{z['input']}|{z['reasoning']}|{z['content']}|{z['completion']}|{z['elapsed_s']:.2f}|{z['finish']}|{counts['events']}|{counts['states']}|{counts['location_issues']}|{counts['issues']}|")
assert len(ids)==20 and min(x for x,_ in times)==arm['start'] and max(x for _,x in times)==arm['end']
assert cost['judge_wall_s']==arm['judge_wall_s']==arm['end']-arm['start']
assert total['issues']==sum(issues.values())
assert total['events']==sum(kinds[k] for k in EVENTS) and total['states']==sum(kinds[k] for k in STATES)
t=total
write(P('STRUCTURE.json'),dict(requests=stats,total=t,issues=issues,types=kinds,tails=tails))
print(P.cwd().name,t,issues)
