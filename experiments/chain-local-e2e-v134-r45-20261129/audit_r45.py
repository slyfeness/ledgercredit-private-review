"""Compute R45 audits, full review chapters, and safe A/B packages from frozen receipts."""
from collections import Counter
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
import random
import re
import sys
import zipfile

from run_r45 import ROOT,PRIOR,COHORTS,verify,HASHES,SEALED_SHA
from prepare_v12 import read,write,digest
from audit_r43 import block
from audit_r4 import dump,table,rate,receipt_stats,stats_row
from score_v12 import steps_from
from sample_stage1 import load_native_functions
from rules_r45 import (FIELDS,TAG_NAMES,candidate_agrees,contiguous,evidence_audit,labels,
                       locate_differences,paired_locate,program_match,references)

REPORT='REPORT_V13_R45'
KEY=ROOT/'BLIND_AB_KEY.json'
FULL=ROOT/'FULL_FOR_CLAUDE'
BLIND=ROOT/'BLIND_AB_FOR_CLAUDE'
DESC=('want','got','turn','holding','same_as','narrowing')
L3=('want','got','turn')

def original_sources():
    result={}
    convert=load_native_functions()['convert']
    for c,paths in COHORTS.items():
        manifest=read(paths['manifest'])
        meta=read(paths['meta'])
        raw={}
        for a,m in meta.items():
            row=manifest['roster'][a]
            original=(ROOT if c=='new20b' else PRIOR)/'SOURCE_TERMINALS'/f'{a}.json'
            raw_file=paths['v11']/f'{a}.json'
            assert digest(raw_file)==row['raw_sha256'] and digest(original)==row['terminal_sha256']
            steps=convert(m['dataset'],m['trajectory_id'],read(raw_file),read(original),m['question'])
            assert len(steps)==len(m['steps'])
            first=[]
            for s,expected in zip(steps,m['steps']):
                assert s['step']==expected['step']
                assert bool(s['docs'])==bool(expected['docs'])
                first.append('\n'.join(x['text'] for x in s['before']) if isinstance(s['before'],list) else s['before'] or '')
            submissions=[dict(step=s['step'],text=''.join(x['text'] for x in s['answer']).strip())
                         for s in steps if s.get('answer')]
            submissions=[x for x in submissions if x['text']]
            outcome=row['outcome']
            assert bool(submissions)==(outcome in 'CW')==m['submitted'],a
            raw[a]=dict(steps=steps,before=first,truth=dict(outcome=outcome,
                        submission=submissions[-1] if submissions else None,termination=row['stop']),
                        program=program_match(m))
        result[c]=dict(manifest=manifest,meta=meta,raw=raw)
    return result

def counts_for_audit(audits):
    stats=Counter()
    for x in audits.values():
        for key,val in x['P1_counts'].items():
            stats['P1_'+key]+=val
        stats['P3_flags']+=len(x['P3'])
        stats['P12_text_items']+=len(x['P12'])
        stats['P12_missing_name_instances']+=sum(len(r['missing_names']) for r in x['P12'])
        stats['P13_memory_steps']+=len(x['P13'])
        stats['P13_possible_basis']+=sum(r['possible_document_basis'] for r in x['P13'])
        stats['P14_checked_steps']+=len(x['P14'])
        stats['P14_failed']+=sum(not r['pass_check'] for r in x['P14'])
    return dict(stats)

def arm_data(groups,cohorts):
    result={}
    for g in groups:
        c,k,p=(g[x] for x in ('cohort','version','pass_id'))
        source,meta=cohorts[c]['raw'],cohorts[c]['meta']
        stats=stats_row(len(g['cases']))
        stats.update(first_without_repair=0,repaired_final=0,repaired_attempts=0,first_repaired=0,
                     failed_final_cases=[],per_case=[],p1=Counter())
        cases, audits, loc = {},{},{}
        for a,n in g['cases'].items():
            record=read(ROOT/'RAW'/g['name']/f'{a}.json')
            assert (record['group'],record['trajectory_id'],record['expected_steps'])==(g['name'],a,n)
            assert record['cache_isolation']=='ledger-e2e-r45-20261129-'+g['name']
            assert len(record['attempts'])<=4
            receipt_stats(stats,record)
            first=record['attempts'][0]
            stats['first_without_repair']+=first['parsed'] is not None and not first.get('repaired',False)
            stats['first_repaired']+=bool(first.get('repaired'))
            stats['repaired_final']+=bool(record.get('repaired'))
            stats['repaired_attempts']+=sum(bool(x.get('repaired')) for x in record['attempts'])
            stats['schema_ok']+=not record['format_errors']
            if record['parsed'] is None:
                stats['failed_final_cases'].append(a)
            stats['per_case'].append(dict(alias=a,format_errors=record['format_errors'],retries=record['retries'],
                parsed=record['parsed'] is not None,
                attempts=[{key:x.get(key) for key in ('attempt','finish_reason','error','elapsed','repaired','escaped_quote_count',
                            'usage','reasoning_tokens')} for x in record['attempts']]))
            cases[a]=dict(parsed=record['parsed'],content=record.get('content'))
            if k=='locate':
                quality=references(record['parsed'],meta[a])
                loc[a]=dict(quality,differences=locate_differences(quality,source[a]['program']))
                continue
            mapped,coverage=steps_from(record,n)
            stats['p4_n']+=1
            stats['p4_ok']+=record['parsed'] is not None and not any(err.startswith('steps') for err in record['format_errors'])
            stats['missing']+=len(coverage['missing'])
            checks=evidence_audit(mapped,record['parsed'] or {},source[a],meta[a],k)
            audits[a]=dict(checks,P4=dict(coverage=coverage,format_errors=record['format_errors']))
            cases[a]['mapped']=mapped
        stats['elapsed_median']=round(median(stats['elapsed']),3)
        result[c,k,p]=dict(name=g['name'],stats=stats,cases=cases,audits=audits,locate=loc,
                            evidence_totals=counts_for_audit(audits))
    return result

def group_locate(arm):
    count=Counter(parsed_trajectories=0,unparsed_trajectories=0,invalid_arrays=0,rejected_total=0)
    reasons=Counter()
    for row in arm['locate'].values():
        count['parsed_trajectories']+=row['parsed_available']
        count['unparsed_trajectories']+=not row['parsed_available']
        count['invalid_arrays']+=len(row['missing_or_invalid_arrays'])
        count['rejected_total']+=len(row['rejected'])
        for k in FIELDS:
            count['verified_'+k]+=len(row['verified'][k])
            count['rejected_'+k]+=sum(x['field']==k for x in row['rejected'])
        for x in row['rejected']:
            reasons[x['reason']]+=1
        for k,v in row['differences'].items():
            if k=='locate_available':
                continue
            count[k+'_all']+=len(v)
            if row['parsed_available'] and not row['missing_or_invalid_arrays']:
                count[k]+=len(v)
    return dict(count,reason_counts=dict(reasons))

def comparison(cohorts,arms):
    summary={}
    diagnostics={}
    for c,cohort in cohorts.items():
        rows={}
        compare=Counter()
        label_totals={key:Counter(pass1=0,pass2=0,intersection=0,union=0) for key in (*TAG_NAMES,'L7_segments')}
        locate_totals={key:Counter(pass1=0,pass2=0,intersection=0,union=0) for key in FIELDS}
        verdicts=Counter()
        for a,m in cohort['meta'].items():
            truth=cohort['raw'][a]['truth']
            verdicts[truth['outcome']]+=1
            prog=cohort['raw'][a]['program']
            l,r=[arms[c,'locate',p]['locate'][a] for p in (1,2)]
            d,e=[arms[c,'describe',p]['cases'][a]['mapped'] for p in (1,2)]
            ld,le=(labels(x,k,prog,m,truth) for x,k in ((d,l),(e,r)))
            inter,union={},{}
            for tag in TAG_NAMES:
                x,y=set(ld[tag]),set(le[tag])
                inter[tag],union[tag]=sorted(x&y),sorted(x|y)
                label_totals[tag].update(dict(pass1=len(x),pass2=len(y),intersection=len(x&y),union=len(x|y)))
            inter['L7_segments'],union['L7_segments']=(contiguous(x['L7']) for x in (inter,union))
            label_totals['L7_segments'].update(dict(pass1=len(ld['details']['repeat_segments']),
                pass2=len(le['details']['repeat_segments']),intersection=len(inter['L7_segments']),union=len(union['L7_segments'])))
            loc_pair=paired_locate(l,r)
            for name,q in loc_pair.items():
                locate_totals[name].update(dict(pass1=q['pass1'],pass2=q['pass2'],
                                               intersection=len(q['intersection']),union=len(q['union'])))
            n=len(m['steps'])
            per_step=[]
            for i in range(1,n+1):
                x,y=d.get(i,{}),e.get(i,{})
                fields=dict(holding=candidate_agrees(x.get('holding'),y.get('holding')),
                     same_as=x.get('same_as')==y.get('same_as') if 'same_as' in x and 'same_as' in y else False,
                     narrowing_presence=(x.get('narrowing') is not None)==(y.get('narrowing') is not None)
                           if 'narrowing' in x and 'narrowing' in y else False)
                compare['expected_steps']+=1
                for field,ok in fields.items():
                    name='narrowing' if field=='narrowing_presence' else field
                    available=name in x and name in y
                    compare[field+'_paired']+=available
                    compare[field+'_agree']+=available and ok
                per_step.append(dict(step=i,paired_fields=[k for k in ('holding','same_as','narrowing')
                                                             if k in x and k in y],**fields))
            inter['L10']=union['L10']=truth['outcome']
            r44_labels={scope:{key:value[key] for key in ('L1','L2','L3','L4_explicit','L10','L11')}
                for scope,value in [('pass1',ld),('pass2',le),('intersection',inter),('union',union)]} if c=='new20b' else None
            rows[a]=dict(program=prog,L_pass1=ld,L_pass2=le,intersection=inter,union=union,
                         r44_shared_labels=r44_labels,
                         locate_pair=loc_pair,describe_pair=per_step,
                         r44_comparable_labels_source='shared independent locator and program; no holding-dependent labels'
                         if c=='new20b' else None)
        diagnostics[c]=rows
        summary[c]=dict(label_counts={k:dict(v) for k,v in label_totals.items()},L10=dict(verdicts),
                        locate_pair={k:dict(v) for k,v in locate_totals.items()},describe_pair=dict(compare))
    return summary,diagnostics

def readable_row(row,fields):
    out=[]
    for k in fields:
        out.extend([f'**{k}**','',block(row.get(k)),''])
    return out

def review_files(cohorts,arms,derived):
    rng=random.Random(4545)
    mapping={}
    for c,cohort in cohorts.items():
        for a,m in cohort['meta'].items():
            r=cohort['raw'][a]
            step_meta=m['steps']
            truth=r['truth']
            full=[f'# {a}','',f'题目 {m["question"]}',f'标准答案 {m["reference_answer"]}',
                  f'结局 {truth["outcome"]}', '交卷内容','',block(truth['submission']),'',
                  '检索为空的步 '+', '.join(str(s['step']) for s in step_meta if not s['docs'] and not s['has_new_doc']), '',
                  f'全文返回见 [{a}.md](../{c.upper()}_FULLDOCS/{a}.md)。','']
            compare_versions=[('describe','r4.5 描述',DESC)]
            if c=='new20b':
                compare_versions.append(('r44','r4.4',L3))
            for step,src in zip(step_meta,r['steps']):
                n=step['step']
                assert n==src['step']
                full.extend([f'## 第 {n} 步','','### 查询','',*src['query'],'','### 本步新文档',''])
                docs=[d for d in step['docs'] if d['new']]
                full.extend([f'- {x["doc"]} · {x["title"]}' for x in docs] or ['（无新文档）'])
                full.extend(['','### 调用后思考全文','',step['after'],''])
                for version,title,fields in compare_versions:
                    for p in (1,2):
                        row=arms[c,version,p]['cases'][a]['mapped'].get(n,{})
                        full.extend([f'### {title} 第 {p} 遍','',*readable_row(row,fields)])
            for p in (1,2):
                desc=arms[c,'describe',p]['cases'][a]
                loc=arms[c,'locate',p]['locate'][a]
                full.extend([f'## 第 {p} 遍定位核验','',block(loc),'',
                             f'## 第 {p} 遍派生标签','',block(derived[c][a][f'L_pass{p}']),'',
                             f'## 第 {p} 遍 ending','',block((desc['parsed'] or {}).get('ending')),''])
                for version,title in [('describe','描述'),('locate','定位')]+([('r44','r4.4')] if c=='new20b' else []):
                    attempt=arms[c,version,p]['cases'][a]
                    if attempt['parsed'] is None:
                        full.extend([f'### {title} 第 {p} 遍未解析输出','',block(attempt['content']),''])
            full.extend(['## 程序匹配','',block(r['program']),'','## 派生标签交集和并集','',
                         block({key:derived[c][a][key] for key in ('intersection','union')}),''])
            if c=='new20b':
                for p in (1,2):
                    response=arms[c,'r44',p]['cases'][a]['parsed'] or {}
                    full.extend([f'## r4.4 第 {p} 遍其余字段','',
                                 block({k:response.get(k) for k in ('answer_path','directions','key_turns','final_outcome')}),''])
            full.extend(['## P12–P14 清单',''])
            for version,title,_ in compare_versions:
                for p in (1,2):
                    ls=arms[c,version,p]['audits'][a]
                    full.extend([f'### {title} 第 {p} 遍','',block({k:ls[k] for k in ('P12','P13','P14')}),''])
            dump(FULL/f'{a}.md',full)

            if c=='new20b':
                versions=['r44','describe']
                rng.shuffle(versions)
                mapping[a]=dict(zip(('A','B'),versions))
                text=[f'# {a}','']
                for letter,version in zip(('A','B'),versions):
                    msteps=arms[c,version,1]['cases'][a]['mapped']
                    text.extend([f'## {letter}',''])
                    for i in range(1,len(step_meta)+1):
                        text.extend([f'### 第 {i} 步','',*readable_row(msteps.get(i,{}),L3)])
                dump(BLIND/f'{a}.md',text)
    assert len(mapping)==20
    write(KEY,dict(seed=4545,pass_id=1,mapping=mapping))

def spotcheck(meta,rows):
    eligible=sorted((a,n['step']) for a,p in meta.items() for n in p['steps'])
    picks=random.Random(45).sample(eligible,30)
    parts=['# NEW20B 描述第一遍 · 随机抽查 30 步','','固定种子 45。','']
    for a,n in picks:
        step=meta[a]['steps'][n-1]
        frame=rows[a]['mapped'].get(n,{})
        parts.extend([f'## {a} 第 {n} 步','',*readable_row(frame,('got','turn')),
                      '### 调用后思考全文','',step['after'],'','### 本步新文档',''])
        docs=[d for d in step['docs'] if d['new']]
        if not docs:
            parts.extend(['（无新文档）',''])
        for d in docs:
            parts.extend([f'#### {d["doc"]} · {d["title"]}','',d['text'][:1500],''])
    dump(ROOT/'SPOTCHECK_FOR_CLAUDE.md',parts)
    return [dict(trajectory=a,step=n) for a,n in picks]

def write_report(cohorts,arms,summaries,derived,picks,service,baseline,deadline):
    data=read(ROOT/'INPUT_VALIDATION_R45.json')
    old=read(ROOT/'OLD_R44_NEW20_01_REPAIR.json')
    m=cohorts['new20b']['manifest']
    lines=['# r4.5 新样本对照与 NEW20 回归','','链的质量由 Claude 通读判断。以下是运行和程序核对结果。','',
           '## 输入与选样','',
           f'NEW20B 为 20 条、{m["total_steps"]} 步，来源 {m["dataset_counts"]}，结局 {m["outcome_counts"]}。'
           f'{m["long_count"]} 条至少 15 步，答案类型 {m["answer_type_counts"]}，{len(m["overlap"])} 项排重均为 0。'
           f'DSW 的 {m["dsw_availability"]["verified_training_questions"]} 道可核实训练题均在排除范围内。',
           f'NEW20 回归复用 20 条、{cohorts["new20"]["manifest"]["total_steps"]} 步。',
           f'两批共 {data["total_cases"]} 份输入通过字节逆变换核验，改写 {data["labels_changed"]} 处首查询标签，'
           f'NOGOLD 共删除 {data["gold_headers_removed"]} 行标准答案，其他字节完全一致。','']
    lines+=table(['样本','来源','原始轨迹','步数','结局','答案类型','空返回步'],[
        (a,r['dataset'],r['trajectory_id'],r['steps'],r['outcome'],r['answer_type'],r['empty_return_steps'])
        for a,r in m['roster'].items()])
    lines.extend(['## JSON 回执、用量与时延',''])
    lines+=table(['组别','首次原样可解析','首次含修复可解析','最终可解析','靠修复的最终回执',
                  '重试','截断尝试','单条时延中位数（秒）','输入 / 输出 / 思考 token'],[
        (arm['name'],rate(s['first_without_repair'],s['n']),rate(s['first'],s['n']),rate(s['final'],s['n']),
         s['repaired_final'],s['attempts']-s['n'],s['attempt_lengths'],s['elapsed_median'],
         f'{s["prompt"]:,} / {s["completion"]:,} / {s["reasoning"]:,}')
        for arm in arms.values() for s in [arm['stats']]])
    lines.extend(['旧 r4.4 的 new20_01 第二遍按同样规则离线修复。',''])
    lines+=table(['尝试','可解析','实际转义引号','终止原因'],[
        (x['attempt'],x['parsed'] is not None,x['escaped_quote_count'],x['finish_reason']) for x in old['checks']])
    failures=[(arm['name'],a) for arm in arms.values() for a in arm['stats']['failed_final_cases']]
    if failures:
        lines+=table(['最终无法解析组','轨迹'],failures)
    lines.extend(['## P1、P3、P4、P12–P14',''])
    lines+=table(['组别','P1 宽松 / 严格 / 无引号≥40字','P3 待核数','P4 步通过 / 漏步 / 整份通过',
                  'P12 标记文本 / 专名','P13 凭记忆步 / 可能有依据','P14 触发 / 引文不足'],[
        (a['name'],f'{t.get("P1_loose",0)}/{t.get("P1_n",0)} / {t.get("P1_strict",0)}/{t.get("P1_n",0)} / {t.get("P1_unquoted40",0)}',
         t.get('P3_flags',0),f'{s["p4_ok"]}/{s["p4_n"]} / {s["missing"]} / {s["schema_ok"]}/{s["n"]}',
         f'{t.get("P12_text_items",0)} / {t.get("P12_missing_name_instances",0)}',
         f'{t.get("P13_memory_steps",0)} / {t.get("P13_possible_basis",0)}',
         f'{t.get("P14_checked_steps",0)} / {t.get("P14_failed",0)}')
        for (_,k,_),a in arms.items() if k!='locate' for s,t in [(a['stats'],a['evidence_totals'])]])
    locs={a['name']:group_locate(a) for (_,k,_),a in arms.items() if k=='locate'}
    lines.extend(['## 定位核验及与程序匹配的差异',''])
    lines+=table(['组别','可解析轨迹','通过答案文档 / 思考 / 环节','丢弃答案文档 / 思考 / 环节',
                  '仅定位 / 仅程序（文档）','仅定位 / 仅程序（思考）'],[
        (name,s['parsed_trajectories'], ' / '.join(str(s.get('verified_'+k,0)) for k in FIELDS),
        ' / '.join(str(s.get('rejected_'+k,0)) for k in FIELDS),
        f'{s.get("doc_locate_only",0)} / {s.get("doc_program_only",0)}',
        f'{s.get("thought_locate_only",0)} / {s.get("thought_program_only",0)}')
        for name,s in locs.items()])
    lines.extend(['差异表按文档位置 (step, doc) 或思考步去重，只统计返回了三个列表的定位轨迹。'
                  '机器明细另外保留所有轨迹的程序匹配和被丢弃原条目。',''])
    lines.extend(['## P15 两遍一致',''])
    lines+=table(['样本','总步数','holding 一致 / 双遍可比','same_as 一致 / 双遍可比','narrowing 有无一致 / 双遍可比'],[
        (c,x.get('expected_steps',0),*[rate(x.get(k+'_agree',0),x.get(k+'_paired',0))
         for k in ('holding','same_as','narrowing_presence')]) for c,s in summaries.items() for x in [s['describe_pair']]])
    lines+=table(['样本','定位类型','第一遍','第二遍','交集','并集'],[
        (c,k,x['pass1'],x['pass2'],x['intersection'],x['union'])
        for c,s in summaries.items() for k,x in s['locate_pair'].items()])
    lines.extend(['定位条目用步号、文档号、逐字引文以及适用的 stance 或 condition 去重并比较。',''])
    lines.extend(['## 派生标签','',
                  'L1 至 L9 与 L11 的主表按步计数，L7 的连续段另外列示。L10 取冻结结局。'
                  'L11 标为信用分配中性步，保留其他描述性信号以供复核。'
                  'NEW20B 的 r4.4 对照共享独立定位和程序产生的 L1 至 L3、L4 明确排除、L10 与 L11。'
                  'r4.4 不使用 holding，也没有从其旧字段推算 L5 至 L9。',''])
    lines+=table(['样本','标签','第一遍','第二遍','交集','并集'],[
        (c,tag,x['pass1'],x['pass2'],x['intersection'],x['union'])
        for c,s in summaries.items() for tag,x in s['label_counts'].items()])
    lines+=table(['样本','答对','答错','未交卷'],[(c,*[s['L10'].get(k,0) for k in 'CWN']) for c,s in summaries.items()])
    p=service['production']
    lines.extend(['## 吞吐、停服与核验','',
        f'正式请求 {p["receipts"]} 份，{p["attempts"]} 次尝试。共输出 {p["output_tokens_all_attempts"]:,} token。'
        f'预分词和生成 {p["wall_seconds"]:.1f} 秒，折合 {p["throughput_cases_per_hour"]:.1f} 条/小时，'
        f'生成期间输出 {p["generation_tokens_per_second"]:.1f} token/秒。MTP 接受率 {p["mtp_acceptance_rate"]:.2%}。'
        f'含切入和停服用时 {service["full_controller_wall_seconds"]:.1f} 秒。',
        '两种冻结提示词均通过真实端点请求自检。四张 A800 停服后均为 0 MiB，保留 205054 的常驻分配。',''])
    dump(ROOT/f'{REPORT}.md',lines)
    write(ROOT/f'{REPORT}.json',dict(manifests={c:s['manifest'] for c,s in cohorts.items()},frozen=baseline,
        input_validation=data,old_r44_quote_repair={k:v for k,v in old.items() if k!='checks'}|
            {'checks':[{key:x.get(key) for key in ('attempt','finish_reason','repaired','escaped_quote_count','error')}|
                {'parsed_available':x['parsed'] is not None} for x in old['checks']]},
        arms={a['name']:{k:x for k,x in a.items() if k!='cases'} for a in arms.values()},
        locate_summary=locs,derived_summary=summaries,derived_details=derived,spotcheck=picks,service=service,
        deadline=deadline))

def pack(target,entries):
    assert all(p.is_file() and p.stat().st_size for p in entries.values())
    assert not any('BLIND_AB_KEY' in n for n in entries) and KEY not in entries.values()
    temp=target.with_suffix('.zip.part')
    hashes={n:digest(p) for n,p in entries.items()}
    checksum=''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items()))
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for n,p in sorted(entries.items()):
            z.write(p,n)
        z.writestr('SHA256SUMS',checksum)
    with TemporaryDirectory(prefix='r45_zip_verify_',dir=ROOT) as tmp, zipfile.ZipFile(temp) as z:
        d=Path(tmp).resolve()
        assert d.parent==ROOT.resolve()
        assert set(z.namelist())==set(entries)|{'SHA256SUMS'}
        assert all((d/n).resolve().is_relative_to(d) for n in z.namelist())
        z.extractall(d)
        assert all(digest(d/n)==h for n,h in hashes.items())
        assert (d/'SHA256SUMS').read_text(encoding='ascii')==checksum
    temp.replace(target)
    return dict(path=str(target),sha256=digest(target),bytes=target.stat().st_size,
                entries=len(entries),verified_after_extract=True,includes_mapping=False)

def publish_local_archives(desktop):
    blind={p.relative_to(ROOT).as_posix():p for p in BLIND.glob('*.md')}
    assert len(blind)==20
    for p in blind.values():
        md=p.read_text(encoding='utf-8')
        assert not re.search(r'(?mi)^#{1,4} .*\br4[.][45]\b',md)
        assert set(re.findall(r'(?m)^\*\*([a-z_]+)\*\*$',md))==set(L3)
    blind_receipt=pack(desktop/'LedgerCredit_R45_BLIND_AB_FOR_CLAUDE.zip',blind)
    full={p.relative_to(ROOT).as_posix():p for sub in (FULL,ROOT/'NEW20_FULLDOCS',ROOT/'NEW20B_FULLDOCS')
          for p in sub.glob('*.md')}
    assert len(full)==80
    for n in (REPORT+'.md',REPORT+'.json','SPOTCHECK_FOR_CLAUDE.md','NEW20B_MANIFEST.json',
              'INPUT_VALIDATION_R45.json','OLD_R44_NEW20_01_REPAIR.json'):
        full[n]=ROOT/n
    full_receipt=pack(desktop/'LedgerCredit_R45_AFTER_BLIND.zip',full)
    write(ROOT/'PACKAGE_RECEIPT.json',dict(blind=blind_receipt,after_blind=full_receipt))
    files={p.relative_to(ROOT).as_posix():digest(p) for p in ROOT.rglob('*') if p.is_file() and
           p!=ROOT/'SHA256SUMS' and '__pycache__' not in p.parts and not p.name.endswith(('.part','.log'))}
    (ROOT/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(files.items())),encoding='ascii',newline='\n')
    assert all(digest(ROOT/n)==h for n,h in files.items())
    print('Written and verified blinded and complete review packages.',len(blind),len(full),len(files))

def main(desktop):
    groups=verify()
    service=read(ROOT/'R45_SPEED_RECEIPT.json')
    idle=read(ROOT/'GPU_IDLE_AFTER_R45.json')
    assert idle['four_idle'] and len(idle['hardware'])==4 and all(int(x[-1])==0 for x in idle['hardware'])
    service['gpu_cleanup']=idle
    ready=read(ROOT/'RESIDENT_READY_R45.json')
    assert set(ready['template_smokes'])=={'describe','locate'} and all(x['passes'] for x in ready['template_smokes'].values())
    service['readiness']=ready
    assert service['production']['receipts']==200
    cohorts=original_sources()
    print('Source trajectories verified.',flush=True)
    arms=arm_data(groups,cohorts)
    print('Audited 200 frozen receipts.',flush=True)
    merged,derived=comparison(cohorts,arms)
    review_files(cohorts,arms,derived)
    picks=spotcheck(cohorts['new20b']['meta'],arms['new20b','describe',1]['cases'])
    write_report(cohorts,arms,merged,derived,picks,service,
                 dict(prereg_sha256=SEALED_SHA,prompt_sha256={k:v for k,(_,v) in HASHES.items()}),
                 dict(allocation='205054',required_finish_before_utc='2026-12-01T14:20:00+00:00',
                      finished_utc=service['completed_utc']))
    publish_local_archives(desktop)

if __name__=='__main__':
    main(Path(sys.argv[1]))
