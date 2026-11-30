"""Offline v2 label reconciliation for r4.5 and r4.5.1."""
from collections import Counter
from pathlib import Path
import re

from prepare_v12 import digest,read,write
from audit_r4 import dump,table
from audit_r43 import block
from audit_r45 import original_sources
from rules_r45 import (MEMORY,aliases_in,canon_doc,contiguous,dates,docbody,numeric_alias,
                       program_match,references)
from score_v12 import steps_from

ROOT=Path(__file__).resolve().parent
PRIOR=ROOT.parent/'chain-local-e2e-v134-r45-20261129'
TAGS=('L1','L2','L3','L4_explicit','L4_unheld','L5','L6','L7','L8','L9','L9_bad_question','L11')
CONSENSUS={'L7','L9','L9_bad_question'}
TITLE=re.compile(r'^\s*(?:(?:mr|mrs|ms|miss|dr|prof(?:essor)?|judge|sir|dame|lord|lady|rev|saint|st|capt|captain|president)\.?\s+)+',re.I)
STANCE={'L4_explicit':'明确排除','L4_unheld':'提到但没押','L5':'押它'}
WHY={
 'L1':'非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。',
 'L2':'非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。',
 'L3':'按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。',
 'L4_explicit':'仅使用定位中通过引文校验的「明确排除」。',
 'L4_unheld':'使用定位中通过引文校验的「提到但没押」。',
 'L5':'首次核对通过的「押它」起算，冻结结局为答错或未交卷。',
 'L6':'首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。',
 'L7':'单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。',
 'L8':'继续沿用描述中「凭记忆，文档未证」的标记。',
 'L9':'单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。',
 'L9_bad_question':'双遍都标 narrowing 的步任一遍 question 不在题面时另记。',
 'L11':'继续沿用检索确实未返回文档的步。',
}

def name_meta(meta):
    aliases=[]
    # The frozen source category distinguishes literal short responses from answer entities.
    if meta['answer_type']=='name':
        for val in meta['reference_aliases']:
            if isinstance(val,str):
                v=TITLE.sub('',val).strip()
                if sum(ch.isalpha() for ch in v)>=4 and any(ch.isalpha() for ch in v) and not dates(v) and numeric_alias(v) is None:
                    aliases.append(v)
    return dict(meta,reference_aliases=list(dict.fromkeys(aliases))) if aliases else None

def literal_only(checked,program,is_name):
    if is_name:
        return dict(answer_hits=[],agent_mentions=[])
    accepted=checked['verified']
    d={(x['step'],x['normalized_doc']) for x in accepted['answer_hits']}
    t={x['step'] for x in accepted['agent_mentions']}
    return dict(answer_hits=[x for x in program['answer_hits'] if (x['step'],x['doc']) not in d],
                agent_mentions=[x for x in program['agent_mentions'] if x['step'] not in t])

def labels_pass(mapped,checked,program,meta,truth):
    source=checked['verified']
    name=name_meta(meta)
    relevant=program_match(name) if name else dict(answer_hits=[],agent_mentions=[])
    doc=sorted({r['step'] for r in source['answer_hits']+relevant['answer_hits']})
    thought=sorted({r['step'] for r in source['agent_mentions']+relevant['agent_mentions']})
    holds=sorted({r['step'] for r in source['agent_mentions'] if r['stance']=='押它'})
    y=truth['outcome']
    submit=(truth['submission'] or {}).get('step')
    repeats={n:s['same_as'] for n,s in mapped.items() if type(s.get('same_as')) is int and 1<=s['same_as']<n}
    nar={n:s['narrowing'] for n,s in mapped.items() if s.get('narrowing') is not None}
    bad=[i for i,s in nar.items() if not isinstance(s,dict) or not isinstance(s.get('question'),str)
         or not s['question'] or s['question'] not in meta['question']]
    supp={tag:[r for r in source['agent_mentions'] if r['stance']==kind] for tag,kind in STANCE.items()}
    l=dict(L1=doc,L2=thought,L3=[n for n in doc if n not in thought and n+1 not in thought],
           L4_explicit=sorted({r['step'] for r in supp['L4_explicit']}),
           L4_unheld=sorted({r['step'] for r in supp['L4_unheld']}),
           L5=list(range(holds[0],len(meta['steps'])+1)) if holds and y!='C' else [],
           L6=list(range(holds[0]+1,submit)) if holds and y=='C' and submit is not None else [],
           L7=sorted(repeats),L8=sorted(n for n,s in mapped.items() if isinstance(s.get('turn'),str) and MEMORY.search(s['turn'])),
           L9=sorted(nar),L9_bad_question=sorted(bad),L10=y,
           L11=[step['step'] for step in meta['steps'] if not step['docs'] and not step['has_new_doc']])
    return l|dict(details=dict(first_stance_holding=holds[0] if holds else None,
        stance_holding_steps=holds,stance_evidence=supp,repeat_targets=repeats,repeat_segments=contiguous(repeats),
        narrowing_values=nar,name_eligible=name is not None,matched_name_aliases=name['reference_aliases'] if name else [],
        name_program_matches=relevant,only_literal=literal_only(checked,program,name is not None)))

def combine(left,right):
    inter,union={},{}
    for label in TAGS:
        x,y=set(left[label]),set(right[label])
        inter[label],union[label]=sorted(x&y),sorted(x|y)
    inter['L10']=union['L10']=left['L10']
    assert left['L10']==right['L10']
    final={k:inter[k] if k in CONSENSUS else union[k] for k in TAGS}
    # A bad quotation in either pass is kept only on a step that meets the two-pass narrowing gate.
    final['L9_bad_question']=sorted(set(union['L9_bad_question'])&set(final['L9']))
    final['L10']=left['L10']
    for y in (inter,union,final):
        y['L7_segments']=contiguous(y['L7'])
    return dict(pass1=left,pass2=right,intersection=inter,union=union,accepted_labels=final)

def totalize(rows):
    counts={}
    for tag in (*TAGS,'L7_segments'):
        slots=('pass1','pass2','intersection','union','accepted_labels')
        counts[tag]={s:sum(len((r[s]['details']['repeat_segments'] if s.startswith('pass') else r[s][tag])
                               if tag=='L7_segments' else r[s][tag]) for r in rows.values()) for s in slots}
    counts['L10']=dict(Counter(row['accepted_labels']['L10'] for row in rows.values()))
    return counts

def literal_summary(rows):
    result={}
    for p in ('pass1','pass2'):
        result[p]={k:sum(len(x[p]['details']['only_literal'][k]) for x in rows.values())
                   for k in ('answer_hits','agent_mentions')}
    for k in ('answer_hits','agent_mentions'):
        unique={(a,r['step'],r.get('doc')) for a,v in rows.items() for p in ('pass1','pass2')
                for r in v[p]['details']['only_literal'][k]}
        result.setdefault('both_deduplicated',{})[k]=len(unique)
    return result

def evidence_rows(alias,row,checked,meta):
    results=[]
    for p,v in [('pass1',0),('pass2',1)]:
        rec=row[p]; approved=checked[v]['verified']
        for tag in ('L3','L4_explicit','L4_unheld','L5'):
            for step in rec[tag]:
                anchor=rec['details']['first_stance_holding'] if tag=='L5' else step
                docs=[dict(doc=r['normalized_doc'],quote=r['quote'],step=r['step'],source='verified locator')
                      for r in approved['answer_hits'] if r['step']==anchor]
                if tag=='L3' and not docs:
                    loc=rec['details']['name_program_matches']['answer_hits']
                    for item in (i for i in loc if i['step']==step):
                        for d in meta['steps'][step-1]['docs']:
                            if not d['new'] or canon_doc(d['doc'])!=item['doc']:
                                continue
                            name=name_meta(meta)
                            text=docbody(d)
                            hits=[line for line in text.splitlines() if name and aliases_in(line,name)]
                            docs.append(dict(doc=item['doc'],quote='\n'.join(hits) if hits else text,
                                             step=step,source='literal name match in original document'))
                thought=[x for x in rec['details']['stance_evidence'].get(tag,[]) if x['step']==anchor]
                results.append(dict(alias=alias,pass_id=p,label=tag,step=step,anchor=anchor,document_evidence=docs,
                    thought_evidence=thought,after=meta['steps'][step-1]['after'],
                    after_next=meta['steps'][step]['after'] if step<len(meta['steps']) else None))
    return results

def render_evidence(file,by_cohort):
    out=['# 标签 v2 引文核对','','以下保留原始引文、当前步和下一步的完整思考。','']
    for c,rows in by_cohort.items():
        out.extend([f'## {c}',''])
        for r in rows:
            out.extend([f'### {r["alias"]} · {r["pass_id"]} · {r["label"]} · 第 {r["step"]} 步',''])
            if r['anchor']!=r['step']:
                out.extend([f'押中起点为第 {r["anchor"]} 步。',''])
            if r['document_evidence']:
                for d in r['document_evidence']:
                    out.extend([f'文档 {d["doc"]} · 第 {d["step"]} 步 · {d["source"]}','',d['quote'],''])
            else:
                out.extend(['该标签的定位依据没有关联文档号。',''])
            for t in r['thought_evidence']:
                out.extend([f'定位思考引文 · 第 {t["step"]} 步 · {t["stance"]}','',t['quote'],''])
            out.extend(['本步调用后思考原文','',r['after'],'','下一步调用后思考原文','',
                         r['after_next'] if r['after_next'] is not None else '（无下一步）',''])
    dump(file,out)

def frozen_hashes():
    expected={}
    for line in (PRIOR/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        sha,n=line.split('  ',1)
        expected[n]=sha
    return expected

def read_prior_pair(c,a,steps,expected):
    result={}
    for k in ('describe','locate'):
        for p in (1,2):
            group=f'{c}_r45_{k}_pass{p}'
            name=f'RAW/{group}/{a}.json'
            file=PRIOR/name
            assert digest(file)==expected[name],name
            row=read(file)
            assert (row['group'],row['trajectory_id'],row['expected_steps'])==(group,a,steps)
            result[k,p]=row
    return result

def diff(old,fresh):
    entries=[]
    for a,row in fresh.items():
        base=old[a]
        for before,after in [('L_pass1','pass1'),('L_pass2','pass2'),('intersection','intersection'),
                             ('union','union'),('union','accepted_labels')]:
            for k in TAGS:
                x,y=set(base[before][k]),set(row[after][k])
                if x!=y:
                    entries.append(dict(alias=a,scope=after,label=k,added=sorted(y-x),removed=sorted(x-y),rule=WHY[k]))
    return entries

def render_diff(file,all_changes):
    out=['# R45 标签 v1 与 v2 逐条对照','','逐遍原始候选、交集、并集均与同口径旧结果比较。正式标签相对旧并集，L7、L9 用双遍门槛。','']
    for c,rows in all_changes.items():
        out.extend([f'## {c}',''])
        counts=Counter()
        for r in rows:
            for kind in ('added','removed'):
                counts[r['label'],r['scope'],kind]+=len(r[kind])
        out+=table(['标签','范围','新增步','去掉步'],[
            (k,scope,counts[k,scope,'added'],counts[k,scope,'removed'])
            for k in TAGS for scope in ('pass1','pass2','intersection','union','accepted_labels')])
        out+=table(['轨迹','范围','标签','新增步号','去掉步号','规则原因'],[
            (r['alias'],r['scope'],r['label'],r['added'],r['removed'],r['rule']) for r in rows])
    dump(file,out)

def main():
    d=ROOT/'A_PART_DONE.json'
    expected=frozen_hashes()
    old_file=PRIOR/'REPORT_V13_R45.json'
    assert digest(old_file)==expected[old_file.name]
    old=read(old_file)
    cohorts=original_sources()
    all_evidence={}
    all_changes={}
    metrics={}
    outputs=[]
    for c,cohort in cohorts.items():
        rows={}
        proof=[]
        for a,m in cohort['meta'].items():
            raw=cohort['raw'][a]; n=len(m['steps'])
            source=read_prior_pair(c,a,n,expected)
            mapped=[steps_from(source['describe',p],n)[0] for p in (1,2)]
            checked=[references(source['locate',p]['parsed'],m) for p in (1,2)]
            for p,r in enumerate(checked,1):
                prior=old['arms'][f'{c}_r45_locate_pass{p}']['locate'][a]
                assert all(r[k]==prior[k] for k in ('verified','rejected','missing_or_invalid_arrays','parsed_available')),(c,a,p)
            x,y=[labels_pass(z,r,raw['program'],m,raw['truth']) for z,r in zip(mapped,checked)]
            mixed=combine(x,y)
            rows[a]=mixed
            proof.extend(evidence_rows(a,mixed,checked,m))
        fname=f'LABELS_V2_{c.upper()}.json'
        metrics[c]=dict(counts=totalize(rows),only_literal=literal_summary(rows),evidence_entries=len(proof))
        write(ROOT/fname,dict(cohort=c,trajectory_labels=rows,summary=metrics[c]))
        all_evidence[c]=proof
        all_changes[c]=diff(old['derived_details'][c],rows)
        changes=Counter()
        for r in all_changes[c]:
            if r['scope']=='accepted_labels':
                changes[r['label'],'added']+=len(r['added'])
                changes[r['label'],'removed']+=len(r['removed'])
        metrics[c]['changes_from_old_union']={k:dict(added=changes[k,'added'],removed=changes[k,'removed']) for k in TAGS}
        outputs.append(fname)
    render_evidence(ROOT/'LABELS_V2_EVIDENCE.md',all_evidence)
    render_diff(ROOT/'LABELS_V1_V2_DIFF.md',all_changes)
    outputs.extend(('LABELS_V2_EVIDENCE.md','LABELS_V1_V2_DIFF.md'))
    write(d,dict(mode='local CPU, offline',models_called=0,gpu_calls=0,exact_legacy_locate_audits=80,
        original_report_sha256=digest(old_file),outputs_sha256={n:digest(ROOT/n) for n in outputs},summary=metrics))
    print('A complete: 40 trajectories, 160 original receipts, 80 exact locator comparisons.')

if __name__=='__main__':
    main()
