"""Build the offline comparison and the blinded GEN20 archives."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
import random
import re
import shutil
import sys
import zipfile

from run_r44 import ROOT,PRIOR,INPUT,COHORTS,PROMPT_SHA,PRIOR_SHA,audit_baseline,verify
from prepare_v12 import read,write,digest
from audit_r43 import block,source_record,unmarked_span
from audit_r4 import answer_comparison,dump,quote_audit,rate,receipt_stats,stats_row,table
from checks_r42 import MEMORY,restriction_spans
from p1_r41 import attribution
from score_v12 import steps_from,unsupported
from checks_r44 import (directions,get_list,match_directions,name_hits,missed_turns,outcome,
                        verified_facts,verify_facts)

REPORT='REPORT_V13_GEN20'
META=COHORTS['new20'][1]
CHAINS=ROOT/'CHAINS_FOR_CLAUDE'
BLIND=ROOT/'BLIND_AB_FOR_CLAUDE'
KEY=ROOT/'BLIND_AB_KEY.json'
VERDICTS={'C':'correct','W':'wrong','N':'not_submitted'}

def outcome_by_program(manifest,meta):
    import sample_stage1 as native
    convert=native.load_native_functions()['convert']
    result={}
    for a,r in manifest['roster'].items():
        raw=read(INPUT/f'{a}.json')
        terminal=read(PRIOR/'SOURCE_TERMINALS'/f'{a}.json')
        source=convert(r['dataset'],r['trajectory_id'],raw,terminal,meta[a]['question'])
        assert len(source)==r['steps']
        final=[dict(step=s['step'],text=''.join(x['text'] for x in s['answer']).strip())
               for s in source if s.get('answer')]
        final=[x for x in final if x['text']]
        assert bool(final)==(r['outcome'] in ('C','W'))==meta[a]['submitted'],a
        result[a]=dict(trajectory_id=r['trajectory_id'],dataset=r['dataset'],outcome_code=r['outcome'],
                       program_verdict=VERDICTS[r['outcome']],submitted=bool(final),
                       final_submission=final[-1] if final else None,recorded_submissions=final,
                       adjudication_source='frozen NEW20 manifest',termination=r['stop'])
    write(ROOT/'OUTCOME_BY_PROGRAM.json',result)
    return result

def states(meta):
    empty={a:[s['step'] for s in r['steps'] if not s['docs'] and not s['has_new_doc']] for a,r in meta.items()}
    write(ROOT/'EMPTY_RETURN_STEPS.json',dict(criterion='no new documents and empty returned-document list',
        by_trajectory=empty,total_steps=sum(map(len,empty.values()))))
    return empty

def arm_result(version,pass_id,group,meta,source,program):
    parent=PRIOR if version=='r43' else ROOT
    stats=stats_row(len(meta))
    stats.update(p1=Counter(),p5_legacy=Counter(),p5_normalized=Counter(),p6=0,p7=0,
                 p8=Counter(),p9=Counter(),p10=Counter())
    rows={}
    for a,n in group['cases'].items():
        receipt=read(parent/'RAW'/group['name']/f'{a}.json')
        assert (receipt['group'],receipt['trajectory_id'],receipt['expected_steps'])==(group['name'],a,n)
        receipt_stats(stats,receipt)
        parsed=receipt['parsed'] or {}
        mapped,coverage=steps_from(receipt,n)
        stats['missing']+=len(coverage['missing'])
        stats['p4_n']+=1
        stats['p4_ok']+=receipt['parsed'] is not None and not any(x.startswith('steps') for x in receipt['format_errors'])
        stats['schema_ok']+=not receipt['format_errors']
        result=dict(parsed=parsed,mapped=mapped,raw_available=receipt['parsed'] is not None,
                    raw_content=receipt.get('content'),p1=[],p3=[],p6=[],p7=[],
                    p4=dict(format_errors=receipt['format_errors'],coverage=coverage))
        record=source[a]
        refs=record['ref']
        for key,judge in (('p5_legacy',verify_facts),('p5_normalized',verified_facts)):
            facts=judge(parsed,refs)
            result[key]=facts
            stats[key]['entries']+=len(facts)
            for f in facts:
                stats[key].update(f['issues'] or ['literal_pass'])
        hit=name_hits(meta[a])
        result['p2']=None
        if hit is not None:
            diff=answer_comparison(parsed,hit,refs)
            result['p2']=dict(corpus_hits=hit['hits'],**diff)
            stats['p2'].update(dict(name_cases=1,answer_seen_readable=diff['available'],
                cases_with_doc_difference=diff['available'] and bool(diff['missing_docs'] or diff['extra_docs']),
                cases_with_step_difference=diff['available'] and bool(diff['missing_steps'] or diff['extra_steps'])))
            for key in ('missing_docs','extra_docs','missing_steps','extra_steps'):
                stats['p2'][key]+=len(diff[key])
        for i,unit in enumerate(refs,1):
            part=mapped.get(i,{})
            turn,got=part.get('turn'),part.get('got')
            strict=quote_audit(turn,unit['after'])
            loose=attribution(turn,unit['after'],record['after'][:i-1]+record['after'][i:],record['elsewhere'])
            unquoted=unmarked_span(turn,unit['after'])
            stats['p1'].update(dict(n=1,strict=strict['passed'],loose=loose['category']=='ok',unquoted40=bool(unquoted)))
            stats['p1'][loose['category']]+=1
            if loose['category']!='ok' or not strict['passed'] or unquoted:
                result['p1'].append(dict(step=i,category=loose['category'],strict=strict['passed'],
                                         unquoted40=unquoted,quotes=loose['quotes'],turn=turn,after=unit['after']))
            if isinstance(got,str):
                flags=unsupported(got,unit)
                stats['p3']+=len(flags)
                result['p3'].extend(dict(step=i,got=got,**f) for f in flags)
            if isinstance(turn,str) and MEMORY.search(turn):
                stats['p6']+=1
                result['p6'].append(dict(step=i,turn=turn))
            if clauses:=restriction_spans(turn):
                stats['p7']+=1
                result['p7'].append(dict(step=i,turn=turn,matches=clauses))
        if version=='r44':
            result['p8']=directions(parsed,refs,meta[a],result['p5_normalized'])
            stats['p8']['entries']+=len(result['p8'])
            stats['p8']['with_any_audit_flag']+=sum(bool(r['issues']) for r in result['p8'])
            for r in result['p8']:
                stats['p8'].update(r['issues'])
        text=parsed.get('final_outcome')
        model=outcome(text)
        truth=program[a]['program_verdict']
        status='unclassified' if model=='unknown' else 'agrees' if model==truth else 'disagrees'
        result['p9']=dict(model_verdict=model,program_verdict=truth,final_outcome=text,status=status)
        stats['p9'][status]+=1
        result['p10']=missed_turns(parsed,meta[a])
        stats['p10'].update(dict(entries=len(result['p10']),low_confidence=sum(x['low_confidence'] for x in result['p10'])))
        rows[a]=result
    stats['elapsed_median']=round(median(stats['elapsed']),3)
    return dict(version=version,pass_id=pass_id,pass_name=group['name'],stats=stats,rows=rows)

def stable_arms(arms):
    result={}
    for version,items in arms.items():
        left,right=(item['rows'] for item in items)
        rows=[]
        for a in left:
            sides=[dict(key_turns=s[a]['parsed'].get('key_turns'),final_outcome=s[a]['parsed'].get('final_outcome'),
                        verdict=s[a]['p9']['model_verdict']) for s in (left,right)]
            rows.append(dict(alias=a,pass1=sides[0],pass2=sides[1],
                opposite_correctness={r['verdict'] for r in sides}=={'correct','wrong'}))
        result[version]=rows
    return result

def turns_by_step(row,kind):
    out=defaultdict(list)
    for key in get_list(row['parsed'],'key_turns'):
        if type(key.get('step')) is int and key.get('kind')==kind:
            out[key['step']].append(key)
    return out

def merged_arms(arms):
    result={}
    for v,items in arms.items():
        rows={}
        totals=defaultdict(lambda:Counter(pass1=0,pass2=0,merged=0))
        left,right=(item['rows'] for item in items)
        for a in left:
            x,y=left[a],right[a]
            agree={}
            for key in ('p6','p7'):
                p,q=[{r['step']:r for r in side[key]} for side in (x,y)]
                merged=[dict(step=step,pass1=p.get(step),pass2=q.get(step)) for step in sorted(p.keys()|q.keys())]
                totals[key].update(pass1=len(p),pass2=len(q),merged=len(merged))
                agree[key]=merged
            merged_turns=[]
            for kind in ('错过','分岔'):
                p,q=(turns_by_step(r,kind) for r in (x,y))
                inter=[dict(step=step,kind=kind,pass1=p[step],pass2=q[step]) for step in sorted(p.keys()&q.keys())]
                totals[kind].update(pass1=sum(map(len,p.values())),pass2=sum(map(len,q.values())),merged=len(inter))
                merged_turns.extend(inter)
            agree['key_turns']=sorted(merged_turns,key=lambda r:(r['step'],r['kind']))
            if v=='r44':
                p,q=(get_list(side['parsed'],'directions') for side in (x,y))
                matched=match_directions(p,q)
                totals['directions'].update(pass1=len(p),pass2=len(q),merged=len(matched))
                agree['directions']=matched
            rows[a]=agree
        payload=dict(version=v,counts={k:dict(z) for k,z in totals.items()},trajectories=rows)
        write(ROOT/f'MERGED_{v.upper()}.json',payload)
        result[v]=payload['counts']
    return result

def direction_text(parsed,blind):
    rows=get_list(parsed,'directions')
    if not rows:
        return ['（无）']
    if not blind:
        return [block(rows)]
    return [f'- {r.get("kind","")} · {r.get("what","")} · 第 {r.get("from_step","?")}–{r.get("to_step","?")} 步'
            f' · {r.get("yield","")} · 标准答案 {r.get("is_gold","不适用")}' for r in rows]

def render_chain(row,n,empty,blind=False):
    p=row['parsed']
    heading='###' if blind else '##'
    out=[f'{heading} 已证实环节和答案出现','',block(p.get('answer_path')),'']
    if blind or 'directions' in p:
        out.extend([f'{heading} 方向与产出','',*direction_text(p,blind),''])
    for step in range(1,n+1):
        line=row['mapped'].get(step,{})
        out.extend([f'{heading} 第 {step} 步',''])
        if step in empty:
            out.extend(['**本步检索返回为空**',''])
        for key in ('want','got','turn'):
            out.extend([f'**{key}**','',block(line.get(key)),''])
    out.extend([f'{heading} 关键转折','',block(p.get('key_turns')),'',
                f'{heading} 最终结局','',block(p.get('final_outcome')),''])
    if not row['raw_available']:
        out.extend([f'{heading} 原始未解析输出','',block(row['raw_content']),''])
    return out

def chains_and_blind(arms,meta,empty):
    seed=random.Random(4444)
    hidden={}
    for a,row in meta.items():
        n=len(row['steps'])
        case=CHAINS/a
        case.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(INPUT/f'{a}.md',case/'ORIGINAL_INPUT.md')
        shutil.copyfile(PRIOR/'NEW20_FULLDOCS'/f'{a}.md',case/'FULLDOCS.md')
        for v,passes in arms.items():
            for p in passes:
                num=p['pass_id']
                dump(case/f'{v}_pass{num}.md',[f'# {a} {v} 第 {num} 遍','',
                     *render_chain(p['rows'][a],n,empty[a])])
        versions=['r43','r44']
        seed.shuffle(versions)
        hidden[a]=dict(zip(('A','B'),versions))
        parts=[f'# {a} 盲评','','对照原轨迹和全文返回逐步核读，分别评价以下两个版本。','']
        for letter,version in zip(('A','B'),versions):
            parts.extend([f'## {letter}','',*render_chain(arms[version][0]['rows'][a],n,empty[a],blind=True)])
        dump(BLIND/f'{a}.md',parts)
    write(KEY,dict(seed=4444,passes='pass1 only',mapping=hidden))
    return len(hidden)

def spotcheck(meta,rows):
    all_steps=sorted((a,s['step']) for a,r in meta.items() for s in r['steps'])
    picked=random.Random(44).sample(all_steps,30)
    lines=['# r4.4 第一遍随机抽查','', '固定种子 44，抽取 30 步。','']
    for a,i in picked:
        unit=meta[a]['steps'][i-1]
        step=rows[a]['mapped'].get(i,{})
        lines.extend([f'## {a} 第 {i} 步','','### got','',block(step.get('got')),'',
                      '### turn','',block(step.get('turn')),'','### 调用后思考全文','',unit['after'],'',
                      '### 本步新文档',''])
        docs=[d for d in unit['docs'] if d['new']]
        if not docs:
            lines.extend(['本步无新文档。',''])
        for d in docs:
            lines.extend([f'#### {d["doc"]} {d["title"]}','',d['text'][:1500],''])
    dump(ROOT/'SPOTCHECK_FOR_CLAUDE.md',lines)
    return [dict(case=a,step=i) for a,i in picked]

def pairing_report(pairs):
    lines=['# 两遍 key_turns 和 final_outcome','']
    for version,rows in pairs.items():
        lines.extend([f'## {version}',''])
        for r in rows:
            lines.extend([f'### {r["alias"]}','',f'明确判反 {r["opposite_correctness"]}。',''])
            lines+=table(['字段','第一遍','第二遍'],[(k,*[block(r[p][k]).replace(chr(10),' ')
                         for p in ('pass1','pass2')]) for k in ('verdict','final_outcome','key_turns')])
    dump(ROOT/'TWO_PASS_COMPARISON.md',lines)

def summarize(manifest,arms,pairs,merged,empty,scan,perf,picked,program,baseline):
    lines=['# GEN20 r4.3 与 r4.4 并排核对','','链的质量由 Claude 通读判断。以下只列程序核对结果。','',
           f'同一批 20 条共 {manifest["total_steps"]} 步，每组两遍。来源 {manifest["dataset_counts"]}，'
           f'结局 {manifest["outcome_counts"]}。DSW 有可验证训练来源的 16 道题均与历史重叠，未纳入本轮选样。'
           '新增 40 个 r4.4 正式请求，r4.3 的 40 份回执全部复用。','']
    lines+=table(['样本','原始轨迹 ID','数据集','步数','结局','空步'],[
        (a,r['trajectory_id'],r['dataset'],r['steps'],r['outcome'],','.join(map(str,empty[a])))
        for a,r in manifest['roster'].items()])
    stats_rows=[
        ('JSON 首次有效',lambda s:rate(s['first'],s['n'])),
        ('JSON 最终有效',lambda s:rate(s['final'],s['n'])),
        ('最终截断 / 含重试截断 / 重试次数',lambda s:f'{s["length"]} / {s["attempt_lengths"]} / {s["attempts"]-s["n"]}'),
        ('P1 宽松',lambda s:rate(s['p1']['loose'],s['p1']['n'])),
        ('P1 严格',lambda s:rate(s['p1']['strict'],s['p1']['n'])),
        ('P1 ≥40 字未加「」',lambda s:s['p1']['unquoted40']),
        ('P2 名字类 / 文档有差异 / 步号有差异',lambda s:f'{s["p2"]["name_cases"]} / {s["p2"]["cases_with_doc_difference"]} / {s["p2"]["cases_with_step_difference"]}'),
        ('P3 got 待核条目',lambda s:s['p3']),
        ('P4 步格式与覆盖均通过',lambda s:rate(s['p4_ok'],s['n'])),
        ('P4 整份结构通过',lambda s:rate(s['schema_ok'],s['n'])),
        ('P4 漏步',lambda s:s['missing']),
        ('P5′ 已证实事实条数',lambda s:s['p5_normalized']['entries']),
    ]
    p5_flags=('nonexistent_doc_id','name_or_number_absent','no_doc_id')
    for col,title in (('p5_legacy','旧'),('p5_normalized','新')):
        stats_rows.append((f'P5′ {title}口径 文档不存在 / 专名数字找不到 / 未给文档号',
                           lambda s,k=col:' / '.join(str(s[k][flag]) for flag in p5_flags)))
    stats_rows.extend([
        ('P6 凭记忆，文档未证',lambda s:s['p6']),
        ('P7 自加限定',lambda s:s['p7']),
        ('P9 与程序结局不符 / 读不出明确说法',lambda s:f'{s["p9"]["disagrees"]} / {s["p9"]["unclassified"]}'),
        ('P10 错过总数 / 低置信',lambda s:f'{s["p10"]["entries"]} / {s["p10"]["low_confidence"]}'),
        ('请求时延中位数（秒）',lambda s:s['elapsed_median']),
        ('总输入 / 输出 / 思考 token（含重试）',lambda s:f'{s["prompt"]:,} / {s["completion"]:,} / {s["reasoning"]:,}'),
    ])
    ordered=[p for cols in arms.values() for p in cols]
    lines+=table(['指标','r4.3 第一遍','r4.3 第二遍','r4.4 第一遍','r4.4 第二遍'],
        [(label,*[f(p['stats']) for p in ordered]) for label,f in stats_rows])
    lines.extend(['## 检查口径','',
        'P5′ 新口径统一文档命名空间与中英文日期，显式年份仍须一致。引用多篇时按这些文档的合并内容做字面核验。'
        'P8 的无产出仅标记区间内出现已证实事实的可能性。is_gold 按 P2 的名字规则核验，非名字类答案单列为无法核验。'
        'P10 的命中只检查新文档是否含标准答案名字或已证实事实用词。','',
        '## P8 方向核对（r4.4）',''])
    flags_cn={
        'entries':'方向总条目','with_any_audit_flag':'至少有一项核对标记',
        'invalid_direction_item':'条目格式无效','invalid_interval':'方向区间无效','yield_without_document':'有产出但无可读文档号',
        'yield_missing_or_invalid_step':'步号缺失或不合法','yield_nonexistent_document':'引用文档不存在',
        'yield_document_not_at_step':'文档存在但不在所引步','yield_name_or_number_absent':'引用文档找不到产出的专名或数字',
        'yield_missing_or_malformed':'产出字段无效','potential_yield_despite_none':'可能有产出却写无产出',
        'gold_label_disagrees_with_name':'is_gold 与标准答案名字匹配不一致','gold_not_verifiable_as_name':'is_gold 无法按名字口径核验',
    }
    lines+=table(['检查项','第一遍','第二遍'],[(label,*[p['stats']['p8'][key] for p in arms['r44']])
         for key,label in flags_cn.items()])
    lines.extend(['## P9 交卷判定',''])
    for v,passes in arms.items():
        for p in passes:
            s=p['stats']['p9']
            bad=[a for a,r in p['rows'].items() if r['p9']['status']=='disagrees']
            lines.append(f'- {v} 第 {p["pass_id"]} 遍不符 {s["disagrees"]} 条，未分类 {s["unclassified"]} 条。'
                         +('不符轨迹 '+', '.join(bad)+'。' if bad else ''))
        unique_bad={a for p in passes for a,r in p['rows'].items() if r['p9']['status']=='disagrees'}
        flipped=[r['alias'] for r in pairs[v] if r['opposite_correctness']]
        lines.append(f'- {v} 至少一遍与程序不符的轨迹共 {len(unique_bad)} 条。两遍明确判反 {len(flipped)} 条。'
                     +(' '.join(flipped) if flipped else ''))
    lines.extend(['','## P11 两遍合并',''])
    lines+=table(['版本','项目','第一遍','第二遍','合并后'],[
        (v,k,row['pass1'],row['pass2'],row['merged']) for v,data in merged.items() for k,row in data.items()])
    lines.extend(['## 检索为空','',
        f'NEW20 共 {sum(map(len,empty.values()))} 步确实没有返回文档，逐步标记见链和 EMPTY_RETURN_STEPS.json。',''])
    for name,field in [('搜索与打开文档','retrieval'),('仅搜索','search_only')]:
        lines+=table([name,'至少一步空','全部检索步空','空步比例'],[
            (g,rate(x.get('any_empty',0),x['trajectories']),rate(x.get('all_empty',0),x['trajectories']),
             rate(x.get('empty_stages',0),x['stages'])) for g,d in scan['datasets'].items() for x in [d[field]]])
    examples=[(g,r) for i in range(5) for g,d in scan['datasets'].items() for r in d['examples'][i:i+1]][:5]
    lines+=table(['数据集','轨迹 ID','检索步','原始轮次'],[
        (g,r['trajectory_id'],r['stage'],r['original_round_id']) for g,r in examples])
    lines.extend(['## 运行数据',''])
    lines+=table(['版本','回执 / 尝试次数','含启停耗时（秒）','预分词及生成（秒）','条/小时','输出 token/秒',
                  '总输出 token','MTP 接受率'],[
        (v,f'{p["receipts"]} / {p["attempts"]}',r['full_controller_wall_seconds'],p['wall_seconds'],
         f'{p["throughput_cases_per_hour"]:.1f}',f'{p["generation_tokens_per_second"]:.1f}',
         p['output_tokens_all_attempts'],f'{p["mtp_acceptance_rate"]:.2%}') for v,r in perf.items() for p in [r['production']]])
    lines.extend(['r4.4 停服后 4 张卡核验均为 0 MiB，作业分配保留。'])
    dump(ROOT/f'{REPORT}.md',lines)
    checks={}
    for v,passes in arms.items():
        checks[v]=[dict(stats=p['stats'],group=p['pass_name'],cases={
            a:{k:z for k,z in r.items() if k.startswith('p') and k!='parsed'} for a,r in p['rows'].items()}) for p in passes]
    write(ROOT/f'{REPORT}.json',dict(roster=manifest,baseline_integrity=baseline,checks=checks,paired=pairs,merged=merged,
        empty_step_flags=empty,empty_retrieval=scan,outcome_by_program=program,performance=perf,spotcheck=picked,
        prompt_sha256=dict(r43=PRIOR_SHA,r44=PROMPT_SHA)))

def package(target,entries):
    assert all(p.is_file() and p.stat().st_size for p in entries.values())
    assert all('BLIND_AB_KEY' not in name and p!=KEY for name,p in entries.items())
    temporary=target.with_suffix('.zip.part')
    checksum=''.join(f'{digest(p)}  {name}\n' for name,p in sorted(entries.items()))
    with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name,p in sorted(entries.items()):
            z.write(p,name)
        z.writestr('SHA256SUMS',checksum)
    with TemporaryDirectory(prefix='verify_r44_',dir=ROOT) as work, zipfile.ZipFile(temporary) as z:
        dest=Path(work).resolve()
        assert dest.parent==ROOT.resolve()
        assert set(z.namelist())==set(entries)|{'SHA256SUMS'}
        assert all((dest/name).resolve().is_relative_to(dest) for name in z.namelist())
        z.extractall(dest)
        for line in (dest/'SHA256SUMS').read_text(encoding='ascii').splitlines():
            expected,name=line.split('  ',1)
            assert digest(dest/name)==expected,name
    temporary.replace(target)
    return dict(path=str(target),bytes=target.stat().st_size,file_count=len(entries),sha256=digest(target),
                extracted_hashes_verified=True,mapping_included=False)

def outputs(desktop):
    files={p.relative_to(ROOT).as_posix():p for p in BLIND.glob('*.md')}
    assert len(files)==20 and len({p.parent for p in CHAINS.glob('*/ORIGINAL_INPUT.md')})==20
    for p in CHAINS.glob('*/ORIGINAL_INPUT.md'):
        for name in ('ORIGINAL_INPUT.md','FULLDOCS.md'):
            files[f'BLIND_SOURCE/{p.parent.name}/{name}']=p.parent/name
    assert len(files)==60 and all(name.startswith(('BLIND_AB_FOR_CLAUDE/','BLIND_SOURCE/')) for name in files)
    assert all(not re.search(r'(?mi)^#{1,4} .*\br4[.][34]\b',p.read_text(encoding='utf-8')) for p in BLIND.glob('*.md'))
    blind=package(desktop/'LedgerCredit_GEN20_BLIND_AB_FOR_CLAUDE.zip',files)
    manual={p.relative_to(ROOT).as_posix():p for p in CHAINS.rglob('*.md')}
    assert len(manual)==120
    for name in ('SPOTCHECK_FOR_CLAUDE.md','TWO_PASS_COMPARISON.md',f'{REPORT}.md',f'{REPORT}.json',
                 'OUTCOME_BY_PROGRAM.json','EMPTY_RETURN_STEPS.json','MERGED_R43.json','MERGED_R44.json'):
        manual[name]=ROOT/name
    post=package(desktop/'LedgerCredit_GEN20_AFTER_BLIND.zip',manual)
    write(ROOT/'PACKAGE_RECEIPT.json',dict(blind=blind,unblinded_after_review=post,baseline_modified=False))
    inventory={p.relative_to(ROOT).as_posix():digest(p) for p in ROOT.rglob('*')
               if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts and not p.name.endswith(('.part','.log'))}
    (ROOT/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(inventory.items())),encoding='ascii',newline='\n')
    assert all(digest(ROOT/n)==h for n,h in inventory.items())
    return blind,post

def main(desktop):
    baseline=audit_baseline()
    assert baseline==read(ROOT/'R44_MATRIX.json')['baseline']
    groups={'r43':read(PRIOR/'R43_MATRIX.json')['groups'],'r44':verify()}
    perf={v:read(parent/f'{v.upper()}_SPEED_RECEIPT.json') for v,parent in [('r43',PRIOR),('r44',ROOT)]}
    idle=read(ROOT/'GPU_IDLE_AFTER_R44.json')
    assert idle['four_idle'] and len(idle['hardware'])==4 and all(int(r[-1])==0 for r in idle['hardware'])
    perf['r44']['gpu_cleanup']=idle
    assert all(perf[v]['production']['receipts']==40 for v in groups)
    manifest=read(PRIOR/'NEW20_MANIFEST.json')
    meta=read(META)
    assert set(meta)==set(manifest['roster']) and len(meta)==20
    program=outcome_by_program(manifest,meta)
    empty=states(meta)
    source={a:source_record('new20',a,m) for a,m in meta.items()}
    arms={v:[arm_result(v,p,g,meta,source,program) for p,g in enumerate(matrix,1)] for v,matrix in groups.items()}
    prior_stats=read(PRIOR/'REPORT_V13_R43_GEN20.json')['passes']
    for p,old in zip(arms['r43'],prior_stats):
        for now,then in [('p5_legacy','p5'),('p1','p1'),('p3','p3'),('p4_ok','p4_ok'),('p6','p6'),('p7','p7')]:
            assert p['stats'][now]==old[then],(now,then)
    pairs=stable_arms(arms)
    pairing_report(pairs)
    merged=merged_arms(arms)
    assert chains_and_blind(arms,meta,empty)==20
    picked=spotcheck(meta,arms['r44'][0]['rows'])
    scan=read(PRIOR/'EMPTY_RETRIEVAL_SCAN.json')
    summarize(manifest,arms,pairs,merged,empty,scan,perf,picked,program,baseline)
    assert audit_baseline()==baseline
    blind,post=outputs(desktop)
    print('Verified private packages and immutable baseline.',blind['file_count'],post['file_count'])

if __name__=='__main__':
    main(Path(sys.argv[1]))
