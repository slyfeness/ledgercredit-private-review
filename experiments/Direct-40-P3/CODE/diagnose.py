"""Supplemental structural observations. Keep parse_events.py and its counts intact."""
from collections import Counter,defaultdict
import json,re
from parse_events import read,dump,P,refs,events,cells

rules={
 'P-use_current_D':'P-use 引用本阶段文档',
 'E_current_D':'E 引用本阶段文档',
 'W_current_D':'W 引用本阶段文档',
 'P-use_no_prior_D':'P-use 未引用此前可见文档',
 'P-use_and_E':'同阶段出现 P-use 和 E',
 'P-ret_and_W':'同阶段出现 P-ret 和 W',
 'nonunique_Q':'并行搜索阶段责任栏无法唯一确定本轮查询'}
def diagnose():
    results=[]
    extra=[]
    for item in read('MANIFEST.json'):
        name=item['alias']
        parsed=read('PARSED/'+name+'.json')
        locations=read('LOCATIONS/'+name+'.json')
        docs={p['display']:s['display'] for s in locations for p in s['pieces'] if p['kind']=='doc'}
        raw=P('OUTPUTS/'+name+'.md').read_text().splitlines()
        valid={s['display'] for s in locations}
        by_stage=defaultdict(list)
        last=None
        seen=set()
        for e in parsed['events']:
            sid=e['stage']
            assert e['raw']==raw[e['line']-1]
            if sid!=last and sid in seen:
                extra.append(dict(alias=name,stage=sid,line=e['line'],issue='noncontiguous_stage'))
            seen.add(sid)
            last=sid
            if sid in valid and e['kind'] in events:
                by_stage[sid].append(e)
        for s in locations:
            sid=s['display']
            queries=[p['display'] for p in s['pieces'] if p['kind']=='search']
            group=by_stage[sid]
            kinds={e['kind'] for e in group}
            def add(code,rows,**kwargs):
                results.append(dict(alias=name,stage=sid,stage_id=s['stage_id'],code=code,diagnostic=rules[code],
                                    lines=[e['line'] for e in rows],events=[e['kind'] for e in rows],**kwargs))
            for a,b in [('P-use','E'),('P-ret','W')]:
                if {a,b}<=kinds:
                    add(a+'_and_'+b,[e for e in group if e['kind'] in (a,b)])
            for e in group:
                kind=e['kind']
                # Read explicit D pointers from the behavior, responsibility, evidence and reason cells.
                cited=sorted({w for col in e['fields'][3:] for w in refs(col) if w.startswith('D')})
                linked={d:docs.get(d) for d in cited}
                if kind in ('P-use','E','W') and sid in linked.values():
                    add(kind+'_current_D',[e],documents=linked)
                if kind=='P-use' and not any(v and v<sid for v in linked.values()):
                    add('P-use_no_prior_D',[e],documents=linked)
                if len(queries)>1:
                    explicit=sorted(set(e['refs']['4']).intersection(queries))
                    if len(explicit)!=1:
                        add('nonunique_Q',[e],queries=queries,responsibility=e['fields'][4],local_queries=explicit)
    summary=Counter(r['code'] for r in results)
    counts={k:summary[k] for k in rules}
    P('VERIFY/INTRA_STAGE_REFERENCES.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in results))
    dump('VERIFY/structural_supplement.json',dict(diagnostic_counts=counts,noncontiguous_stages=extra))
    return counts,extra
if __name__=='__main__':diagnose()
