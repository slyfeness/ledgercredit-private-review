"""Audit R43 receipts offline and assemble the private reading bundle."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
import json
import random
import re
import shutil
import sys
from tempfile import TemporaryDirectory
import zipfile

from audit_r42 import block, source_record
from audit_r4 import answer_comparison, canon, dump, quote_audit, rate, receipt_stats, stats_row, table
from checks_r42 import MEMORY, clean, literal_pattern, restriction_spans, route_names, unquoted_span
from p1_r41 import attribution
from prepare_r4 import PERSON, matched_aliases
from prepare_v12 import read, write, digest
from render_new20 import seal_folder
from run_r43 import ROOT, verify
from score_v12 import steps_from, unsupported

INPUT=ROOT/'NEW20_INPUTS'
FULL=ROOT/'NEW20_FULLDOCS'
META=INPUT/'NEW20_INPUTS_META.json'
REPORT='REPORT_V13_R43_GEN20'
CHAINS=ROOT/'CHAINS_FOR_CLAUDE'
DIGITS=re.compile(r'(?<![A-Za-z0-9])\d+(?:[,.]\d+)*(?![A-Za-z0-9])')
DOC_MARKER=re.compile(r'(?:第\s*\d+\s*步\s*)?(?:文档\s*(?:号|ID)?|doc(?:ument)?\s*(?:\s*id)?)\s*[:：#]?\s*',re.I)


def unmarked_span(turn, after):
    if not isinstance(turn,str):
        return None
    for portion in re.split(r'「[^「」]*」',turn):
        if match:=unquoted_span(portion,after):
            return match
    return None


def cited_documents(basis, refs):
    matches,missing=[],[]
    if not basis.strip() or basis.strip() in {'无','无文档','不明','未写','无文档号','None'}:
        return matches, missing
    for part in re.split(r'[；;、，,]|\s+(?:and|以及|和)\s+',basis):
        part=part.strip()
        if not part:
            continue
        stage=re.search(r'第\s*(\d+)\s*步',part)
        step=int(stage[1]) if stage else None
        token=DOC_MARKER.sub('',part).strip(' []〔〕【】<>《》"'+"'")
        token=re.sub(r'^第\s*\d+\s*步\s*','',token).strip(' []〔〕【】<>《》"'+"'")
        found=[(n,d) for n,d in refs if canon(d['doc'])==canon(token)]
        if not found and token:
            by_base=[(n,d) for n,d in refs if canon(d['doc']).split('@',1)[0]==canon(token)]
            if len({d['doc'] for _,d in by_base})==1:
                found=by_base
        if found:
            matches.extend(found)
        elif token and (re.fullmatch(r'[\w.:-]+(?:@\d+)?',token,re.ASCII) or DOC_MARKER.search(part)):
            missing.append(token)
        if found and step is not None:
            relevant=[(n,d) for n,d in found if n==step]
            if relevant:
                del matches[-len(found):]
                matches.extend(relevant)
    return matches,missing


def verify_facts(parsed, ref):
    output=[]
    ap=parsed.get('answer_path')
    verified=ap.get('verified') if isinstance(ap,dict) else None
    if not isinstance(verified,list):
        return output
    docs=[(s['step'],d) for s in ref for d in s['docs']]
    original_text={(n,d['doc']):clean((d.get('title') or '')+' '+(d.get('text') or '')) for n,d in docs}
    for i,row in enumerate(verified,1):
        if not isinstance(row,dict):
            output.append(dict(entry=i,issues=['invalid_fact_item']))
            continue
        fact,basis=row.get('fact'),row.get('basis')
        if not isinstance(fact,str) or not isinstance(basis,str):
            output.append(dict(entry=i,fact=fact,basis=basis,issues=['invalid_fact_item']))
            continue
        selected,missing=cited_documents(basis,docs)
        marks=sorted(set(route_names(fact).values()) | set(DIGITS.findall(fact)), key=str.casefold)
        absent=[]
        checked=' '.join(original_text[n,d['doc']] for n,d in selected)
        if selected:
            absent=[m for m in marks if not literal_pattern(clean(m)).search(checked)]
        issues=[]
        if missing:
            issues.append('nonexistent_doc_id')
        if not selected and not missing:
            issues.append('no_doc_id')
        if absent:
            issues.append('name_or_number_absent')
        output.append(dict(entry=i,fact=fact,basis=basis,checked_tokens=marks,
                           missing_tokens=absent,unknown_doc_ids=missing,
                           referenced_docs=sorted({(n,d['doc']) for n,d in selected}),issues=issues))
    return output


def name_hits(meta):
    if meta['answer_type']!='name':
        return None
    aliases=[a for a in meta['reference_aliases'] if sum(c.isalpha() for c in a)>=4]
    if not aliases:
        return None
    shorten=bool(PERSON.search(meta['question']))
    hits=[]
    for step in meta['steps']:
        for doc in step['docs']:
            names=matched_aliases(doc['text'],aliases,shorten) if doc['new'] else []
            if names:
                hits.append(dict(step=step['step'],docid=doc['doc'],matched_aliases=names))
    return dict(aliases=aliases,allow_person_first_last=shorten,hits=hits)


def outcome(text):
    if not isinstance(text,str):
        return 'unknown'
    if re.search(r'未(?:有效|正式|能)?(?:交卷|提交|作答)|没有(?:交卷|提交|作答)|不(?:交卷|作答)|未给出(?:最终|正式)答案',text):
        return 'not_submitted'
    neg=r'答错|错答|错误(?:的)?(?:答案|交卷|提交)|答案(?:有误|错误|不正确)|(?:交卷|作答|提交|结论)(?:是|为|了)?(?:错(?:误)?|不正确|不对)|(?:与|和)标准答案不(?:符|一致|同)|最终(?:答|判断|结论).{0,30}?(?:错了|错误|不正确)'
    pos=r'答对|答正确|(?:正确|准确)(?:交卷|提交|作答|回答)|(?:交卷|作答|提交|结论|答案)(?:是|为|了)?(?:正确|准确)|(?:与|和)标准答案(?:一致|相符|相同)|最终(?:答|判断|结论).{0,30}?(?:正确|答对)'
    # Recognize an explicit verdict after the submitted answer.
    trailing=re.compile(r'(?:交卷|提交|作答)[^。；！？\n]{0,100}?(?:错误|不正确|答错|正确|答对)(?=[。；，,！？\s]|$)')
    signals=set()
    for clause in re.split(r'[。；！？\n]',text):
        if re.search(neg,clause):
            signals.add('wrong')
        elif re.search(pos,clause) or re.search(r'(?:与|和)标准答案(?:的)?(?:核心要素|核心内容|主要内容)一致',clause):
            signals.add('correct')
        elif found:=trailing.search(clause):
            signals.add('wrong' if found[0].endswith(('错误','不正确','答错')) else 'correct')
    return signals.pop() if len(signals)==1 else 'unknown'


def output_chain(group, alias, parsed, mapped, n, receipt):
    lines=[f'# {alias} {group}', '', '## answer_path', '', block(parsed.get('answer_path')), '']
    for i in range(1,n+1):
        fields=mapped.get(i,{})
        lines.extend([f'## 第 {i} 步',''])
        for key in ('want','got','turn'):
            lines.extend([f'### {key}','',block(fields.get(key)),''])
    lines.extend(['## key_turns','',block(parsed.get('key_turns')),'',
                  '## final_outcome','',block(parsed.get('final_outcome')),''])
    if receipt['parsed'] is None:
        lines.extend(['## 原始未解析输出','',block(receipt.get('content')),''])
    dump(CHAINS/alias/f'{group}.md',lines)


def measure(group, source, meta, audits):
    name=group['name']
    stats=stats_row(len(meta))
    stats.update(p5=Counter(),p6=0,p7=0,p1=Counter(),output_tokens=0)
    outputs={}
    for alias,n in group['cases'].items():
        receipt=read(ROOT/'RAW'/name/f'{alias}.json')
        assert (receipt['group'],receipt['trajectory_id'],receipt['expected_steps'])==(name,alias,n)
        receipt_stats(stats,receipt)
        stats['output_tokens']+=(receipt.get('usage') or {}).get('completion_tokens') or 0
        parsed=receipt['parsed'] or {}
        mapped,coverage=steps_from(receipt,n)
        stats['missing']+=len(coverage['missing'])
        stats['p4_n']+=1
        stats['p4_ok']+=receipt['parsed'] is not None and not any(e.startswith('steps') for e in receipt['format_errors'])
        stats['schema_ok']+=not receipt['format_errors']
        identity=dict(group=name,case=alias)
        audits['P4'].append(dict(identity,issues=receipt['format_errors'],coverage=coverage,
                                 finish_reason=receipt.get('finish_reason')))

        record=source[alias]
        refs=record['ref']
        outputs[alias]=dict(parsed=parsed,mapped=mapped)
        output_chain(name,alias,parsed,mapped,n,receipt)
        for row in verify_facts(parsed,refs):
            audits['P5prime'].append(dict(identity,**row))
            stats['p5']['entries']+=1
            stats['p5'].update(row['issues'] or ['literal_pass'])
        marker=name_hits(meta[alias])
        if marker:
            diff=answer_comparison(parsed,marker,refs)
            audits['P2'].append(dict(identity,aliases=marker['aliases'],corpus_hits=marker['hits'],**diff))
            stats['p2']['name_cases']+=1
            stats['p2']['answer_seen_readable']+=diff['available']
            stats['p2']['cases_with_doc_difference']+=diff['available'] and bool(diff['missing_docs'] or diff['extra_docs'])
            stats['p2']['cases_with_step_difference']+=diff['available'] and bool(diff['missing_steps'] or diff['extra_steps'])
            for key in ('missing_docs','extra_docs','missing_steps','extra_steps'):
                stats['p2'][key]+=len(diff[key])

        for i,unit in enumerate(refs,1):
            step=mapped.get(i,{})
            turn,got=step.get('turn'),step.get('got')
            strict=quote_audit(turn,unit['after'])
            loose=attribution(turn,unit['after'],record['after'][:i-1]+record['after'][i:],record['elsewhere'])
            unquoted=unmarked_span(turn,unit['after'])
            stats['p1'].update(dict(n=1,strict=strict['passed'],loose=loose['category']=='ok',unquoted40=bool(unquoted)))
            stats['p1'][loose['category']]+=1
            key=dict(identity,step=i)
            if loose['category']!='ok' or not strict['passed'] or unquoted:
                audits['P1'].append(dict(key,category=loose['category'],strict=strict['passed'],
                     unquoted40=unquoted,quotes=loose['quotes'],turn=turn,after=unit['after']))
            if isinstance(got,str):
                flags=unsupported(got,unit)
                stats['p3']+=len(flags)
                audits['P3'].extend(dict(key,got=got,**f) for f in flags)
            if isinstance(turn,str) and MEMORY.search(turn):
                stats['p6']+=1
                audits['P6'].append(dict(key,turn=turn))
            if clauses:=restriction_spans(turn):
                stats['p7']+=1
                audits['P7'].append(dict(key,matches=clauses,turn=turn))
    stats['elapsed_median']=round(median(stats['elapsed']),3)
    return stats,outputs


def comparisons(left,right,aliases):
    result=[]
    for alias in aliases:
        first,second=[arm[alias]['parsed'] for arm in (left,right)]
        sides=[dict(key_turns=r.get('key_turns'),final_outcome=r.get('final_outcome'),verdict=outcome(r.get('final_outcome')))
               for r in (first,second)]
        result.append(dict(alias=alias,pass1=sides[0],pass2=sides[1],
                      opposite_correctness={r['verdict'] for r in sides}=={'correct','wrong'}))
    return result


def spotcheck(source,first):
    order=sorted((a,s['step']) for a,r in source.items() for s in r['ref'])
    picked=random.Random(43).sample(order,30)
    lines=['# 第一遍随机抽 30 步','','固定种子 43。','']
    for a,i in picked:
        row=first[a]['mapped'].get(i,{})
        unit=source[a]['ref'][i-1]
        lines.extend([f'## {a} 第 {i} 步','','### got','',block(row.get('got')),'',
                     '### turn','',block(row.get('turn')),'','### 调用后思考全文','',unit['after'],'',
                     '### 本步新文档',''])
        docs=[d for d in unit['docs'] if d['new']]
        if not docs:
            lines.extend(['本步无新文档。',''])
        for d in docs:
            lines.extend([f'#### {d["doc"]} {d["title"]}','',d['text'][:1500],''])
    dump(ROOT/'SPOTCHECK_FOR_CLAUDE.md',lines)
    return [dict(case=a,step=i) for a,i in picked]


def report(manifest, stats, audits, paired, empty, perf, picked):
    lines=['# r4.3 泛化验证','', '链的质量由 Claude 通读后判断。以下只列程序核对结果。','',
           '## 样本和范围','',
           f'20 条、每遍 {manifest["total_steps"]} 步。数据集 {manifest["dataset_counts"]}。结局 {manifest["outcome_counts"]}。'
           f'{manifest["long_count"]} 条至少 15 步。答案类型 {manifest["answer_type_counts"]}。'
           f'{len(manifest["overlap"])} 项排重交集均为 0。',
           f'DSW 有训练来源证明的题目 {manifest["dsw_availability"]["verified_training_questions"]} 道，'
           f'和历史重叠 {manifest["dsw_availability"]["overlap_with_historical_train_questions"]} 道，'
           f'可用未见题 {manifest["dsw_availability"]["eligible_unseen_questions"]} 道。','']
    lines+=table(['样本','原始轨迹 ID','数据集','步数','结局','答案类型','全空'],[
        (a,r['trajectory_id'],r['dataset'],r['steps'],r['outcome'],r['answer_type'],r['all_returns_empty'])
        for a,r in manifest['roster'].items()])
    lines.extend(['## 逐遍程序核对',''])
    lines+=table(['指标','第一遍','第二遍'],[(label,*[f(data) for data in stats]) for label,f in [
      ('JSON 首次有效',lambda x:rate(x['first'],x['n'])),
      ('JSON 最终有效',lambda x:rate(x['final'],x['n'])),
      ('截断回执 / 含重试的截断',lambda x:f'{x["length"]} / {x["attempt_lengths"]}'),
      ('重试次数',lambda x:x['attempts']-x['n']),
      ('P1 宽松',lambda x:rate(x['p1']['loose'],x['p1']['n'])),
      ('P1 严格',lambda x:rate(x['p1']['strict'],x['p1']['n'])),
      ('P1 ≥40 字未加「」',lambda x:x['p1']['unquoted40']),
      ('P5′ 核对条数',lambda x:x['p5']['entries']),
      ('P5′ 引用不存在',lambda x:x['p5']['nonexistent_doc_id']),
      ('P5′ 专名或数字不在文档',lambda x:x['p5']['name_or_number_absent']),
      ('P5′ 没写文档号',lambda x:x['p5']['no_doc_id']),
      ('P2 名字类轨迹',lambda x:x['p2']['name_cases']),
      ('P2 文档有差异的轨迹',lambda x:x['p2']['cases_with_doc_difference']),
      ('P2 步号有差异的轨迹',lambda x:x['p2']['cases_with_step_difference']),
      ('P2 程序独有 / 模型独有步数',lambda x:f'{x["p2"]["missing_steps"]} / {x["p2"]["extra_steps"]}'),
      ('P3 got 待核条目',lambda x:x['p3']),
      ('P4 步格式与覆盖均通过',lambda x:rate(x['p4_ok'],x['n'])),
      ('P4 整份结构通过（含 key_turns）',lambda x:rate(x['schema_ok'],x['n'])),
      ('P4 漏步',lambda x:x['missing']),
      ('P6 凭记忆，文档未证',lambda x:x['p6']),
      ('P7 自加限定',lambda x:x['p7']),
      ('输入 token（含重试）',lambda x:x['prompt']),
      ('输出 token（含重试）',lambda x:x['completion']),
      ('思考 token（含重试）',lambda x:x['reasoning']),
      ('单条时延中位数（秒）',lambda x:x['elapsed_median']),
    ] ])
    lines.extend(['P2 只比较新文档正文的字面命中。P5′ 通过引号和英文大写词组提取待核专名，再与引用文档的标题及正文逐字对照。P2、P5′ 的差异与 P3、P7 的命中均留给人工核对。','',
                  '## 两遍交卷判断',''])
    opposed=[x['alias'] for x in paired if x['opposite_correctness']]
    unknown=[x['alias'] for x in paired if any(x[k]['verdict']=='unknown' for k in ('pass1','pass2'))]
    lines.extend([f'明确一遍判对、另一遍判错 {len(opposed)} 条。{", ".join(opposed)}',
                  f'至少一遍未读出明确结论 {len(unknown)} 条。{", ".join(unknown)}',
                  '两遍原文并排见 TWO_PASS_COMPARISON.md。','', '## 训练轨迹的空返回','',
                  '并行调用按原始轮次合并。主表计 search/open，同一轮全部无文档才算空。无检索日志的轨迹只进入轨迹分母。',''])
    lines+=table(['数据集','至少 1 步空','全部检索步空','空步比例','无检索轮次'],[
       (name,rate(r.get('any_empty',0),r['trajectories']),rate(r.get('all_empty',0),r['trajectories']),
        rate(r.get('empty_stages',0),r['stages']),r.get('without_recorded_retrieval',0))
       for name,d in empty['datasets'].items() for r in [d['retrieval']]])
    lines+=table(['数据集（只算 search）','至少 1 步空','全部搜索步空','空步比例'],[
       (name,rate(r.get('any_empty',0),r['trajectories']),rate(r.get('all_empty',0),r['trajectories']),
        rate(r.get('empty_stages',0),r['stages'])) for name,d in empty['datasets'].items() for r in [d['search_only']]])
    examples=[(name,r) for i in range(5) for name,d in empty['datasets'].items()
              for r in d['examples'][i:i+1]][:5]
    lines+=table(['数据集','轨迹 ID','检索步','原始轮次'],[
       (name,r['trajectory_id'],r['stage'],r['original_round_id']) for name,r in examples])
    lines.extend(['扫描范围为带有可核实训练来源和可读返回日志的现存归档。历史目录没有有效归档或无法证明训练来源的记录未进入分母。初始归档和续跑版本的核对计数在 JSON 中同时保留。',''])
    for name,d in empty['datasets'].items():
        for path,c in d['pools'].items():
            if c:
                lines.append(f'- {name} / `{path}` · {c}')
        if extra:=d.get('continuation_snapshot_audit'):
            counts=extra.get('decisions') or {'去除旧快照':extra.get('removed_count',0)}
            lines.append(f'- {name} 续跑去重 · {counts}')
    p=perf['production']
    lines.extend(['','## 运行与回执','',
       f'{p["receipts"]} 条回执。服务启动、推理和清理总用时 {perf["full_controller_wall_seconds"]:.1f} 秒。'
       f'预分词和生成用时 {p["wall_seconds"]:.1f} 秒，{p["throughput_cases_per_hour"]:.1f} 条/小时。'
       f'解码期间合计输出 {p["generation_tokens_per_second"]:.1f} token/秒。'
       f'MTP 接受率 {rate(p["mtp_accepted_tokens"],p["mtp_draft_tokens"])}。','',
       '两副本请求自检 2/2。实验结束后四卡显存均为 0 MiB，常驻分配保留。','',
       '详见同名 JSON 及 P1–P7 核对明细。',''])
    dump(ROOT/f'{REPORT}.md',lines)
    write(ROOT/f'{REPORT}.json',dict(roster=manifest,passes=stats,checks=audits,comparison=paired,
                                   empty_retrieval=empty,performance=perf,spotcheck=picked))


def package(desktop):
    # Raw receipts remain in the experiment directory. The manual review ZIP contains the readable materials.
    files=[*sorted(CHAINS.rglob('*.md')), ROOT/'SPOTCHECK_FOR_CLAUDE.md',
           ROOT/'TWO_PASS_COMPARISON.md',ROOT/f'{REPORT}.md',ROOT/f'{REPORT}.json',
           ROOT/'NEW20_MANIFEST.json',ROOT/'EMPTY_RETRIEVAL_SCAN.json']
    assert len(list(CHAINS.iterdir()))==20 and len(list(CHAINS.rglob('*.md')))==80
    assert all(p.is_file() and p.stat().st_size for p in files)
    checksum=''.join(f'{digest(p)}  {p.relative_to(ROOT).as_posix()}\n' for p in files)
    target=desktop/'LedgerCredit_R43_GEN20_CLAUDE_REVIEW.zip'
    temp=target.with_suffix('.zip.part')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in files:
            z.write(p,p.relative_to(ROOT).as_posix())
        z.writestr('SHA256SUMS',checksum)
    with TemporaryDirectory(prefix='verify_r43_',dir=ROOT) as work, zipfile.ZipFile(temp) as z:
        extracted=Path(work).resolve()
        assert extracted.parent==ROOT.resolve()
        assert all((extracted/name).resolve().is_relative_to(extracted) for name in z.namelist())
        assert z.testzip() is None
        z.extractall(extracted)
        for line in (extracted/'SHA256SUMS').read_text(encoding='ascii').splitlines():
            expected,name=line.split('  ',1)
            assert digest(extracted/name)==expected
    temp.replace(target)
    all_files=[p for p in sorted(ROOT.rglob('*')) if p.is_file() and not p.name.endswith(('.part','.log'))
               and p!=ROOT/'SHA256SUMS' and '__pycache__' not in p.parts and p.name!='PACKAGE_RECEIPT.json']
    inventory={p.relative_to(ROOT).as_posix():digest(p) for p in all_files}
    write(ROOT/'PACKAGE_RECEIPT.json',dict(path=str(target),size=target.stat().st_size,file_count=len(files),
        zip_sha256=digest(target),zip_contents_verified=True,zip_extracted_sha256_verified=True,local_sha256_entries=len(inventory)+1))
    inventory['PACKAGE_RECEIPT.json']=digest(ROOT/'PACKAGE_RECEIPT.json')
    (ROOT/'SHA256SUMS').write_text(''.join(f'{h}  {name}\n' for name,h in sorted(inventory.items())),
                                  encoding='ascii',newline='\n')
    assert all(digest(ROOT/name)==h for name,h in inventory.items())
    print(target)


def main(desktop):
    groups=verify()
    meta=read(META)
    manifest=read(ROOT/'NEW20_MANIFEST.json')
    empty=read(ROOT/'EMPTY_RETRIEVAL_SCAN.json')
    perf=read(ROOT/'R43_SPEED_RECEIPT.json')
    idle=read(ROOT/'GPU_IDLE_AFTER_R43.json')
    assert idle['four_idle'] and len(idle['hardware'])==4 and all(int(r[-1])==0 for r in idle['hardware'])
    perf['gpu_cleanup']=idle
    source={a:source_record('new20',a,m) for a,m in meta.items()}
    for a in meta:
        target=CHAINS/a
        target.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(INPUT/f'{a}.md',target/'ORIGINAL_INPUT.md')
        shutil.copyfile(FULL/f'{a}.md',target/'FULLDOCS.md')
    audits=defaultdict(list)
    results=[measure(g,source,meta,audits) for g in groups]
    stats,outputs=zip(*results)
    paired=comparisons(*outputs,meta)
    comparison=['# 两遍 key_turns 和 final_outcome','','“unknown” 留给人工核读。','']
    for row in paired:
        comparison.extend([f'## {row["alias"]}','','明确判反：'+str(row['opposite_correctness']),''])
        comparison+=table(['字段','第一遍','第二遍'],[(k,*[block(row[p][k]).replace(chr(10),' ') for p in ('pass1','pass2')])
                                                        for k in ('verdict','final_outcome','key_turns')])
    dump(ROOT/'TWO_PASS_COMPARISON.md',comparison)
    picked=spotcheck(source,outputs[0])
    for tag in ('P1','P2','P3','P4','P5prime','P6','P7'):
        write(ROOT/f'{tag}_AUDIT_R43.json',audits[tag])
    report(manifest,stats,dict(audits),paired,empty,perf,picked)
    package(desktop)

if __name__=='__main__':
    main(Path(sys.argv[1]))
