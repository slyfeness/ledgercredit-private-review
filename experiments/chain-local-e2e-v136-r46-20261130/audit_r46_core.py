"""Assemble locally recomputed v2.1 labels from frozen trajectory and locator evidence."""
from collections import Counter
from pathlib import Path
from statistics import median

from prepare_v12 import digest,read,write
from audit_r4 import dump,table,rate,stats_row,receipt_stats
from audit_r43 import block
from score_v12 import steps_from
from sample_stage1 import load_native_functions
from rules_r45 import canon_doc,program_match,references
from labels_v2 import evidence_rows as v2_evidence,render_evidence
from run_r46 import ROOT,R45,R451,COHORTS,read_seal,frozen_file,verify
from rules_r46 import LABELS,arithmetic,base_pass_audit,combine,for_pass

DESC_FIELDS=('want','got','turn','claims','dropped','reading','holding','same_as')

def sources():
    output={}
    convert=load_native_functions()['convert']
    seals={p:read_seal(p) for p in (R45,R451)}
    for c,spec in COHORTS.items():
        manifest=read(spec['manifest'])
        meta=read(spec['meta'])
        assert set(meta)==set(manifest['roster'])
        holder=R451 if c=='new20c' else R45 if c=='new20b' else spec['source']
        if holder not in seals:
            seals[holder]=read_seal(holder)
        for file in (spec['manifest'],spec['meta']):
            key=file.relative_to(holder).as_posix()
            assert digest(file)==seals[holder][key],key
        native={}
        for name,m in meta.items():
            rec=manifest['roster'][name]
            path=spec['v11']/f'{name}.json'
            term=spec['source']/'SOURCE_TERMINALS'/f'{name}.json'
            assert digest(path)==rec['raw_sha256'] and digest(term)==rec['terminal_sha256']
            ss=convert(m['dataset'],m['trajectory_id'],read(path),read(term),m['question'])
            assert len(ss)==len(m['steps'])
            assert all(s['step']==t['step'] and bool(s['docs'])==bool(t['docs']) for s,t in zip(ss,m['steps']))
            before=['\n'.join(x['text'] for x in s['before']) if isinstance(s['before'],list) else s['before'] or '' for s in ss]
            submit=[dict(step=s['step'],text=''.join(x['text'] for x in s['answer']).strip()) for s in ss if s.get('answer')]
            submit=[s for s in submit if s['text']]
            y=rec['outcome']
            assert bool(submit)==(y in 'CW')==m['submitted']
            numbers={s['step']:arithmetic(s['after']) for s in m['steps']}
            native[name]=dict(steps=ss,before=before,program=program_match(m),arithmetic=numbers,
                truth=dict(outcome=y,submission=submit[-1] if submit else None,termination=rec['stop']))
        output[c]=dict(meta=meta,manifest=manifest,raw=native)
    return output,seals

def load_receipts(c,version,name,n,pass_id,spec,seals):
    path=f'RAW/{c}_{version}_describe_pass{pass_id}/{name}.json'
    if version=='r46':
        first=read(ROOT/path)
        assert first['cache_isolation']==f'ledger-e2e-r46-20261130-{c}_r46_describe_pass{pass_id}'
    else:
        owner=R451 if version=='r451' else R45
        first=frozen_file(owner,path,seals[owner])
    second_key=f'RAW/{c}_r45_locate_pass{pass_id}/{name}.json'
    owner=spec['locate_root']
    second=frozen_file(owner,second_key,seals[owner])
    for role,item in [('describe',first),('locate',second)]:
        tag=version if role=='describe' else 'r45'
        expected=f'{c}_{tag}_{role}_pass{pass_id}'
        assert (item['group'],item['trajectory_id'],item['expected_steps'])==(expected,name,n)
    return first,second

def group_audit(c,version,cohort,seals):
    rows={}
    spec=COHORTS[c]
    numbers={p:Counter() for p in (1,2)}
    perf={p:stats_row(20) for p in (1,2)}
    for p in perf:
        perf[p].update(first_without_repair=0,repaired_final=0,first_repaired=0,per_case=[])
    for name,m in cohort['meta'].items():
        n=len(m['steps'])
        raw=cohort['raw'][name]
        outputs=[]
        for p in (1,2):
            receipt,locate=load_receipts(c,version,name,n,p,spec,seals)
            mapped,coverage=steps_from(receipt,n)
            parsed=receipt['parsed'] or {}
            check=references(locate['parsed'],m)
            stat=perf[p]
            receipt_stats(stat,receipt)
            stat['first_without_repair']+=receipt['attempts'][0]['parsed'] is not None and not receipt['attempts'][0].get('repaired')
            stat['first_repaired']+=bool(receipt['attempts'][0].get('repaired'))
            stat['repaired_final']+=bool(receipt.get('repaired'))
            stat['schema_ok']+=not receipt['format_errors']
            stat['missing']+=len(coverage['missing'])
            stat['p4_ok']+=receipt['parsed'] is not None and not any(a.startswith('steps') for a in receipt['format_errors'])
            stat['per_case'].append(dict(alias=name,parsed=receipt['parsed'] is not None,retries=receipt['retries'],
                format_errors=receipt['format_errors'],coverage=coverage,
                attempts=[{k:a.get(k) for k in ('attempt','finish_reason','error','repaired','escaped_quote_count','usage','elapsed','reasoning_tokens')}
                          for a in receipt['attempts']]))
            audit=base_pass_audit(parsed,mapped,m,raw,version)
            failures={s for s,ls in raw['arithmetic'].items() if any(e['status']=='error' for e in ls)}
            lab=for_pass(mapped,check,raw,m,audit,version,sorted(failures))
            marks={x['step'] for x in audit['arithmetic_markers']}
            audit['L12_comparison']=dict(both=sorted(marks&failures),program_only=sorted(failures-marks),turn_only=sorted(marks-failures),
                all_program_errors=sorted(failures))
            audit['locate_counts']=dict(verified={k:len(v) for k,v in check['verified'].items()},
                rejected=len(check['rejected']),parsed_available=check['parsed_available'])
            numbers[p].update(audit['counts'])
            numbers[p].update(L12_error_steps=len(failures),L12_error_equations=sum(t['status']=='error' for x in raw['arithmetic'].values() for t in x),
                L12_excluded_year_ranges=sum(t['status']=='excluded_year_range' for x in raw['arithmetic'].values() for t in x),
                L12_undefined=sum(t['status']=='undefined' for x in raw['arithmetic'].values() for t in x),
                L12_turn_marker_steps=len(marks),L12_turn_marker_occurrences=sum(x['occurrences'] for x in audit['arithmetic_markers']),
                L12_both=len(marks&failures),L12_program_only=len(failures-marks),L12_turn_only=len(marks-failures),
                locate_rejected=len(check['rejected']))
            outputs.append(dict(mapped=mapped,parsed=parsed,raw_content=receipt.get('content') if receipt['parsed'] is None else None,
                                locate=check,labels=lab,audit=audit))
        merged=combine(*(p['labels'] for p in outputs))
        rows[name]=dict(passes=outputs,merged=merged)
    for st in perf.values():
        st['elapsed_median']=round(median(st['elapsed']),3)
    slots=('pass1','pass2','intersection','union','accepted')
    count={k:{s:sum(len(r['merged'][s][k]) for r in rows.values()) for s in slots} for k in LABELS}
    for s in slots:
        count.setdefault('L7_segments',{})[s]=sum(len(r['merged'][s]['details']['l7_segments'] if s in ('pass1','pass2')
                                                    else r['merged'][s]['L7_segments']) for r in rows.values())
    count['L10']=dict(Counter(r['merged']['accepted']['L10'] for r in rows.values()))
    summary=dict(tags=count,audit_by_pass={str(p):dict(n) for p,n in numbers.items()},
         confidence=dict(Counter(r['merged']['confidence'] for r in rows.values())),json={str(p):n for p,n in perf.items()})
    return dict(rows=rows,summary=summary)

def clause_evidence(case,group,meta,raw,item):
    result=[]
    merged=item['merged']
    loc=[p['locate'] for p in item['passes']]
    adjusted={}
    for p in ('pass1','pass2'):
        clone=dict(merged[p])
        clone['L4_unheld']=[]
        adjusted[p]=clone
    for r in v2_evidence(case,adjusted,loc,meta):
        r['group']=group
        r['accepted']=r['step'] in merged['accepted'][r['label']]
        result.append(r)
    for i,p in enumerate(item['passes'],1):
        lp=p['labels']
        for k in ('L4_unsubmitted','L12','L13'):
            for n in lp[k]:
                docs=[dict(doc=r['normalized_doc'],quote=r['quote'],step=n,source='verified locator')
                      for r in loc[i-1]['verified']['answer_hits'] if r['step']==n]
                thought=lp['details']['last_unsubmitted_mentions'] if k=='L4_unsubmitted' else []
                descriptor={}
                if k=='L12':
                    descriptor['arithmetic']=[r for r in raw['arithmetic'][n] if r['status']=='error']
                    descriptor['turn_marker']=next((r for r in p['audit']['arithmetic_markers'] if r['step']==n),None)
                if k=='L13':
                    s=p['mapped'].get(n,{})
                    descriptor.update(claims=[r for r in p['audit']['P13'] if r['step']==n],dropped=s.get('dropped'))
                result.append(dict(alias=case,group=group,pass_id=f'pass{i}',label=k,step=n,anchor=n,
                    document_evidence=docs,thought_evidence=thought,detail=descriptor,
                    accepted=n in merged['accepted'][k],after=meta['steps'][n-1]['after'],
                    after_next=meta['steps'][n]['after'] if n<len(meta['steps']) else None))
    return result

def evidence_file(cohorts,groups):
    data={}
    out=['# 标签 v2.1 · 逐条证据','','每条保留该步和下一步完整调用后思考。','']
    for name,group in groups.items():
        c=group['cohort']
        source=cohorts[c]
        rows=[]
        for a,r in group['rows'].items():
            rows.extend(clause_evidence(a,name,source['meta'][a],source['raw'][a],r))
        data[name]=len(rows)
        out.extend([f'## {name}',''])
        if not rows:
            out.extend(['（无条目）',''])
        for r in rows:
            status='正式标签' if r['accepted'] else '候选标签，未进入正式统计'
            out.extend([f'### {r["alias"]} · {r["pass_id"]} · {r["label"]} · 第 {r["step"]} 步 · {status}',''])
            if r['anchor']!=r['step']:
                out.extend([f'押中起点为第 {r["anchor"]} 步。',''])
            for d in r['document_evidence']:
                out.extend([f'文档 {d["doc"]} · 第 {d["step"]} 步 · {d["source"]}','',d['quote'],''])
            if not r['document_evidence']:
                out.extend(['依据未关联可用的定位文档号。',''])
            for x in r['thought_evidence']:
                out.extend([f'定位引文 · 第 {x["step"]} 步 · {x["stance"]}','',x['quote'],''])
            if r.get('detail'):
                out.extend(['算式或排除条目','',block(r['detail']),''])
            out.extend(['当步调用后思考全文','',r['after'],'','下一步调用后思考全文','',
                        r['after_next'] if r['after_next'] is not None else '（无下一步）',''])
    dump(ROOT/'LABELS_V21_EVIDENCE.md',out)
    return data

def audit(online):
    verify()
    co,seals=sources()
    groups={}
    for c,v in COHORTS.items():
        key=f'{c}_{v["prior"]}'
        groups[key]=dict(group_audit(c,v['prior'],co[c],seals),cohort=c,version=v['prior'])
        print('Audited',key,flush=True)
    if online:
        for c in COHORTS:
            key=f'{c}_r46'
            groups[key]=dict(group_audit(c,'r46',co[c],seals),cohort=c,version='r46')
            print('Audited',key,flush=True)
    return co,groups
