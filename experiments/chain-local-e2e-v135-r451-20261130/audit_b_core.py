"""R451 offline B data and evidence checks."""
from collections import Counter
from statistics import median
from pathlib import Path
import re
import shutil

from prepare_v12 import digest,read,write
from audit_r4 import receipt_stats,stats_row
from audit_r45 import DESC,group_locate
from score_v12 import steps_from
from sample_stage1 import load_native_functions
from rules_r45 import DATE,candidate_agrees,evidence_audit,locate_differences,paired_locate,program_match,references
from labels_v2 import combine,evidence_rows,labels_pass,literal_summary,read_prior_pair,totalize
from run_r451 import ROOT,PRIOR,COHORTS,verify

P16_MARK='计算有误'
NUMBER=r'[+\-−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?'
OP=r'[+\-−×÷=]'
EQUATION=re.compile(rf'(?<!\w){NUMBER}(?:\s*{OP}\s*{NUMBER})+(?![\w/])')

def candidates_for_math(after):
    # Do not turn formatted dates into subtraction expressions.
    masked=DATE.sub(lambda m:' '*len(m[0]),after)
    return list(dict.fromkeys(after[m.start():m.end()] for m in EQUATION.finditer(masked)))

def evidence_calculation(mapped,meta):
    marks,review=[],[]
    for s in meta['steps']:
        n=s['step']
        turn=mapped.get(n,{}).get('turn')
        flag=isinstance(turn,str) and P16_MARK in turn
        if flag:
            marks.append(dict(step=n,marker_count=turn.count(P16_MARK),turn=turn,after=s['after']))
        elif expressions:=candidates_for_math(s['after']):
            review.append(dict(step=n,expressions=expressions,turn=turn,after=s['after']))
    return dict(marked=marks,expressions_without_marker=review)

def load_sources():
    result={}
    convert=load_native_functions()['convert']
    for c,cfg in COHORTS.items():
        manifest=read(cfg['manifest'])
        meta=read(cfg['meta'])
        source={}
        for a,m in meta.items():
            native=cfg['v11']/f'{a}.json'
            term=cfg['source']/'SOURCE_TERMINALS'/f'{a}.json'
            roster=manifest['roster'][a]
            assert digest(native)==roster['raw_sha256'] and digest(term)==roster['terminal_sha256']
            steps=convert(m['dataset'],m['trajectory_id'],read(native),read(term),m['question'])
            assert len(steps)==len(m['steps'])
            assert all(s['step']==r['step'] and bool(s['docs'])==bool(r['docs']) for s,r in zip(steps,m['steps']))
            before=['\n'.join(r['text'] for r in s['before']) if isinstance(s['before'],list) else s['before'] or '' for s in steps]
            submitted=[dict(step=s['step'],text=''.join(x['text'] for x in s['answer']).strip())
                       for s in steps if s.get('answer')]
            submitted=[s for s in submitted if s['text']]
            assert bool(submitted)==(roster['outcome'] in 'CW')==m['submitted']
            source[a]=dict(steps=steps,before=before,program=program_match(m),
                truth=dict(outcome=roster['outcome'],submission=submitted[-1] if submitted else None,termination=roster['stop']))
        result[c]=dict(manifest=manifest,meta=meta,raw=source)
    return result

def arm_stats(groups,cohorts):
    out={}
    for g in groups:
        c,k,p=g['cohort'],g['version'],g['pass_id']
        arm=dict(name=g['name'],stats=stats_row(len(g['cases'])),cases={},locate={},audit={},P16={})
        stats=arm['stats']
        repairs=Counter()
        per_case=[]
        flags=Counter()
        for a,n in g['cases'].items():
            b=read(ROOT/'RAW'/g['name']/f'{a}.json')
            assert (b['group'],b['trajectory_id'],b['expected_steps'])==(g['name'],a,n)
            assert b['cache_isolation']=='ledger-e2e-r451-20261130-'+g['name'] and 1<=len(b['attempts'])<=4
            m=cohorts[c]['meta'][a]
            source=cohorts[c]['raw'][a]
            first=b['attempts'][0]
            receipt_stats(stats,b)
            stats['schema_ok']+=not b['format_errors']
            repairs.update(first_without_repair=first['parsed'] is not None and not first['repaired'],
                           first_repaired=bool(first.get('repaired')),repaired_final=bool(b.get('repaired')))
            arm['cases'][a]=dict(parsed=b['parsed'],content=b.get('content'))
            per_case.append(dict(alias=a,format_errors=b['format_errors'],retries=b['retries'],parsed=b['parsed'] is not None,
                attempts=[{key:x.get(key) for key in ('attempt','finish_reason','error','elapsed','repaired','escaped_quote_count','usage',
                          'reasoning_tokens')} for x in b['attempts']]))
            if k=='locate':
                loc=references(b['parsed'],m)
                arm['locate'][a]=dict(loc,differences=locate_differences(loc,source['program']))
                continue
            mapped,coverage=steps_from(b,n)
            stats['p4_n']+=1
            stats['p4_ok']+=b['parsed'] is not None and not any(x.startswith('steps') for x in b['format_errors'])
            stats['missing']+=len(coverage['missing'])
            item=evidence_audit(mapped,b['parsed'] or {},source,m,k)
            p16=evidence_calculation(mapped,m)
            arm['P16'][a]=p16
            counts=item['P1_counts']
            flags.update(P1_steps=counts['n'],P1_loose=counts.get('loose',0),P1_strict=counts.get('strict',0),
                         P1_unquoted40=counts.get('unquoted40',0),P3_flags=len(item['P3']),
                         P12_texts=len(item['P12']),P12_names=sum(len(v['missing_names']) for v in item['P12']),
                         P13_steps=len(item['P13']),P13_possible=sum(v['possible_document_basis'] for v in item['P13']),
                         P14_checked=len(item['P14']),P14_failed=sum(not v['pass_check'] for v in item['P14']),
                         P16_marked_steps=len(p16['marked']),P16_mark_occurrences=sum(v['marker_count'] for v in p16['marked']),
                         P16_equations_without_mark=len(p16['expressions_without_marker']))
            arm['audit'][a]=dict(item,P4=dict(coverage=coverage,errors=b['format_errors']))
            arm['cases'][a]['mapped']=mapped
        stats['elapsed_median']=round(median(stats['elapsed']),3)
        stats.update(dict(repairs),per_case=per_case)
        arm['evidence_counts']=dict(flags)
        out[c,k,p]=arm
    return out

def old_b_arms(cohorts,expected):
    baseline=read(PRIOR/'REPORT_V13_R45.json')
    old={}
    loc_meta={p:dict(name=f'new20b_r45_locate_pass{p} (reused)',locate={},case_count=20) for p in (1,2)}
    for a,m in cohorts['new20b']['meta'].items():
        both=read_prior_pair('new20b',a,len(m['steps']),expected)
        per={}
        for p in (1,2):
            desc=both['describe',p]
            loc=references(both['locate',p]['parsed'],m)
            frozen=baseline['arms'][f'new20b_r45_locate_pass{p}']['locate'][a]
            assert all(loc[key]==frozen[key] for key in ('verified','rejected','missing_or_invalid_arrays','parsed_available'))
            loc_meta[p]['locate'][a]=dict(loc,differences=locate_differences(loc,cohorts['new20b']['raw'][a]['program']))
            per[p]=dict(mapped=steps_from(desc,len(m['steps']))[0],parsed=desc['parsed'])
        old[a]=per
    return old,loc_meta

def run_comparisons(cohorts,arms,old_loc):
    all_labels,all_holding,loc_out,summary={}, {},{},{}
    evidence={}
    for c,cohort in cohorts.items():
        rows={}
        holds={}
        documents=[]
        stats=Counter()
        pair_stats={k:Counter(pass1=0,pass2=0,intersection=0,union=0)
                    for k in ('answer_hits','agent_mentions','path_facts')}
        per_location={p:(arms[c,'locate',p] if c=='new20c' else old_loc[p]) for p in (1,2)}
        loc_out[c]=per_location
        for a,m in cohort['meta'].items():
            native=cohort['raw'][a]
            locs=[per_location[i]['locate'][a] for i in (1,2)]
            desc=[arms[c,'describe',i]['cases'][a]['mapped'] for i in (1,2)]
            labels=[labels_pass(v,q,native['program'],m,native['truth']) for v,q in zip(desc,locs)]
            row=combine(*labels)
            rows[a]=row
            documents.extend(evidence_rows(a,row,locs,m))
            per=[]
            for n in range(1,len(m['steps'])+1):
                x,y=(d.get(n,{}) for d in desc)
                stats['expected_steps']+=1
                per.append(dict(step=n,pass1=x.get('holding'),pass2=y.get('holding')))
                for field in ('holding','same_as','narrowing'):
                    avail=field in x and field in y
                    matched=False
                    if avail:
                        if field=='holding':
                            matched=candidate_agrees(x[field],y[field])
                        elif field=='same_as':
                            matched=x[field]==y[field]
                        else:
                            matched=(x[field] is None)==(y[field] is None)
                    stats[field+'_paired']+=avail
                    stats[field+'_agree']+=matched
            holds[a]=dict(question=m['question'],holding=per)
            pair=paired_locate(*locs)
            for k,z in pair.items():
                pair_stats[k].update(pass1=z['pass1'],pass2=z['pass2'],
                    intersection=len(z['intersection']),union=len(z['union']))
            row['locator_agreement']=pair
        all_labels[c]=rows
        all_holding[c]=holds
        evidence[c]=documents
        summary[c]=dict(labels=totalize(rows),only_literal=literal_summary(rows),P15_describe=dict(stats),
            P15_locate={k:dict(v) for k,v in pair_stats.items()},
            P17_trajectories=len(holds),P17_paired_steps=sum(len(t['holding']) for t in holds.values()),
            P17_nonempty_values=sum(t[k] is not None for h in holds.values() for t in h['holding'] for k in ('pass1','pass2')),
            locates={str(i):group_locate(z) for i,z in per_location.items()})
    return all_labels,all_holding,loc_out,evidence,summary
