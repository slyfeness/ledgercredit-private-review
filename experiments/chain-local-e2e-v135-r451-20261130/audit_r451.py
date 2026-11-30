"""Render and verify the r4.5.1 result package."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import random
import shutil
import sys
import zipfile

from prepare_v12 import digest,read,write
from audit_r4 import dump,rate,table
from audit_r43 import block
from audit_r45 import DESC,readable_row
from labels_v2 import TAGS,frozen_hashes,render_evidence
from audit_b_core import arm_stats,load_sources,old_b_arms,run_comparisons
from run_r451 import ROOT,PRIOR,part_a,verify,fingerprints

REPORT='REPORT_V13_R451'
FULL=ROOT/'FULL_FOR_CLAUDE'
A_NAMES=('LABELS_V2_NEW20B.json','LABELS_V2_NEW20.json','LABELS_V2_EVIDENCE.md','LABELS_V1_V2_DIFF.md')

def add_sources(cohorts):
    new=ROOT/'NEW20B_FULLDOCS'
    new.mkdir(exist_ok=True)
    hashes={}
    for a,r in cohorts['new20b']['manifest']['roster'].items():
        folder=PRIOR/'NEW20B_FULLDOCS'
        src=folder/f'{a}.md'
        assert digest(src)==r['fulldocs_sha256']
        target=new/src.name
        shutil.copyfile(src,target)
        hashes[target.name]=digest(target)
        assert hashes[target.name]==r['fulldocs_sha256']
    side=new/'SHA256SUMS'
    side.write_text(''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items())),encoding='ascii',newline='\n')
    return hashes

def render_full(cohorts,arms,old_describe,locators,labels,holding):
    for c,cohort in cohorts.items():
        for a,m in cohort['meta'].items():
            source=cohort['raw'][a]
            truth=source['truth']
            row=labels[c][a]
            full=[f'# {a}','',f'题目 {m["question"]}',f'标准答案 {m["reference_answer"]}',
                  f'结局 {truth["outcome"]}','交卷内容','',block(truth['submission']),'',
                  '空返回步 '+', '.join(map(str,row['accepted_labels']['L11'])),'',
                  f'全文返回见 [{a}.md](../{c.upper()}_FULLDOCS/{a}.md)。','']
            new=[arms[c,'describe',p]['cases'][a] for p in (1,2)]
            old=[old_describe[a][p] for p in (1,2)] if c=='new20b' else []
            for step,raw in zip(m['steps'],source['steps']):
                n=step['step']
                full.extend([f'## 第 {n} 步','','### 查询','',*raw['query'],'','### 本步新文档',''])
                docs=[d for d in step['docs'] if d['new']]
                full.extend([f'- {x["doc"]} · {x["title"]}' for x in docs] or ['（无新文档）'])
                full.extend(['','### 调用后思考全文','',step['after'],''])
                for version,reg in [('r4.5.1',new),('r4.5',old)]:
                    for p,data in enumerate(reg,1):
                        full.extend([f'### {version} 描述第 {p} 遍','',
                                     *readable_row(data['mapped'].get(n,{}),DESC)])
            for p,data in enumerate(new,1):
                loc=locators[c][p]['locate'][a]
                full.extend([f'## 定位核对第 {p} 遍','',block(loc),'',
                             f'## 标签 v2 第 {p} 遍','',block(row[f'pass{p}']),'',
                             f'## r4.5.1 ending 第 {p} 遍','',block((data['parsed'] or {}).get('ending')),''])
                if data['parsed'] is None:
                    full.extend(['该遍描述未解析的原始内容','',block(data['content']),''])
                if c=='new20c' and not loc['parsed_available']:
                    loc_raw=arms[c,'locate',p]['cases'][a]
                    full.extend(['该遍定位未解析的原始内容','',block(loc_raw['content']),''])
                if old:
                    full.extend([f'## r4.5 ending 第 {p} 遍','',block((old[p-1]['parsed'] or {}).get('ending')),''])
            full.extend(['## 程序匹配与标签 v2 合并','',block(dict(program=source['program'],
                       **{k:row[k] for k in ('intersection','union','accepted_labels')})),'',
                       '## P15 定位回执交集与并集','',block(row['locator_agreement']),'',
                       '## P12–P14 与 P16',''])
            for p in (1,2):
                result=arms[c,'describe',p]
                proof={k:result['audit'][a][k] for k in ('P12','P13','P14')}
                proof['P16']=result['P16'][a]
                full.extend([f'### 第 {p} 遍','',block(proof),''])
            full.extend(['## P17 两遍 holding','',block(holding[c][a]),''])
            dump(FULL/f'{a}.md',full)

def spotcheck(cohort,arm):
    samples=sorted((a,step['step']) for a,r in cohort['meta'].items() for step in r['steps'])
    picked=random.Random(451).sample(samples,30)
    lines=['# NEW20C 描述第一遍 · 抽查 30 步','','固定种子 451。','']
    for a,n in picked:
        step=cohort['meta'][a]['steps'][n-1]
        frame=arm['cases'][a]['mapped'].get(n,{})
        lines.extend([f'## {a} 第 {n} 步','',*readable_row(frame,('got','turn')),
                      '### 调用后思考全文','',step['after'],'','### 本步新文档',''])
        docs=[d for d in step['docs'] if d['new']]
        if not docs:
            lines.extend(['（无新文档）',''])
        for d in docs:
            lines.extend([f'#### {d["doc"]} · {d["title"]}','',d['text'][:1500],''])
    dump(ROOT/'SPOTCHECK_FOR_CLAUDE.md',lines)
    return [dict(trajectory=a,step=n) for a,n in picked]

def report(cohorts,arms,labels,holding,summary,a,picked,service,ready):
    names={'L3':'错过','L4_explicit':'明确排除','L4_unheld':'提到但没押','L5':'有证据不交卷',
           'L6':'押中后到交卷前','L7':'空转步','L9':'自加限定','L11':'空返回'}
    lines=['# 标签 v2 离线重算与 r4.5.1 运行报告','','链的质量由 Claude 通读判断。以下为程序记录和核对清单。','',
           '## A 部分 · CPU 离线重算','',
           '40 条轨迹共复用 160 份原始回执，80 份定位回执的引文核验逐字段复现。未启动模型或 GPU。'
           '下表对比旧两遍并集与新版正式标签，L7 和 L9 的正式标签要求双遍标记。逐遍以及同口径的增删变化见差异明细。','']
    lines+=table(['样本','标签','第一遍','第二遍','交集','并集','正式标签','相对旧并集新增','相对旧并集去掉'],[
        (c,names.get(t,t),*[v['counts'][t][k] for k in ('pass1','pass2','intersection','union','accepted_labels')],
         v['changes_from_old_union'][t]['added'],v['changes_from_old_union'][t]['removed'])
        for c,v in a['summary'].items() for t in TAGS])
    lines+=table(['样本','第一遍仅字面重合 文档/思考','第二遍仅字面重合 文档/思考','两遍去重 文档/思考'],[
        (c,*[f'{v["only_literal"][k]["answer_hits"]} / {v["only_literal"][k]["agent_mentions"]}'
         for k in ('pass1','pass2','both_deduplicated')]) for c,v in a['summary'].items()])
    m=cohorts['new20c']['manifest']
    inputs=read(ROOT/'R451_INPUT_VALIDATION.json')
    lines.extend(['## B 部分 · 数据、渲染与矩阵','',
        f'NEW20C 共 20 条、{m["total_steps"]} 步，来源 {m["dataset_counts"]}，结局 {m["outcome_counts"]}。'
        f'{m["long_count"]} 条至少 15 步。题面计算或推算指示 {m["calculation_selected"]} 条。'
        f'{len(m["overlap"])} 项排重均为零，DSW 经核实的 16 道训练题均在排除范围内。'
        '计算题指示由预先写好的题面词法规则生成。'
        'NEW20B 的 20 份 NOGOLD 输入和 40 份定位回执复用。','',
        f'NEW20C 逐字节核对通过 {inputs["new20c_cases"]} 条，首查询标签改写 '
        f'{sum(x["query_labels_changed"] for x in inputs["new20c"])} 处，各删一行标准答案生成 NOGOLD。',''])
    lines+=table(['样本','数据集','原始轨迹','步数','结局','类型','计算指示','空返回步'],[
        (v,r['dataset'],r['trajectory_id'],r['steps'],r['outcome'],r['answer_type'],
         r['calculation_question_indicator'],r['empty_return_steps']) for v,r in m['roster'].items()])
    lines.extend(['## 正式回执及用量',''])
    lines+=table(['组','首次原样 JSON','首次含修复 JSON','最终 JSON','靠修复的最终回执','重试','截断尝试','时延中位数（秒）','输入 / 输出 / 思考 token'],[
        (d['name'],rate(s['first_without_repair'],s['n']),rate(s['first'],s['n']),rate(s['final'],s['n']),
         s['repaired_final'],s['attempts']-s['n'],s['attempt_lengths'],s['elapsed_median'],
         f'{s["prompt"]:,} / {s["completion"]:,} / {s["reasoning"]:,}')
        for d in arms.values() for s in [d['stats']]])
    lines.extend(['## P1、P3、P4、P12–P14 与 P16',''])
    lines+=table(['描述组','P1 宽松/严格/总步','P1 ≥40字无引号','P3 条目','P4 步通过/漏步/整份通过',
                  'P12 专名','P13 凭记忆/可能有依据','P14 触发/引文不足','P16 标记步/出现次数/含算式未标记'],[
        (d['name'],f'{t["P1_loose"]} / {t["P1_strict"]} / {t["P1_steps"]}',t['P1_unquoted40'],t['P3_flags'],
         f'{s["p4_ok"]} / {s["missing"]} / {s["schema_ok"]}',t['P12_names'],
         f'{t["P13_steps"]} / {t["P13_possible"]}',f'{t["P14_checked"]} / {t["P14_failed"]}',
         f'{t["P16_marked_steps"]} / {t["P16_mark_occurrences"]} / {t["P16_equations_without_mark"]}')
        for (_,k,_),d in arms.items() if k=='describe' for s,t in [(d['stats'],d['evidence_counts'])]])
    lines.extend(['P16 的含算式未标记列表按算术符号与数字筛选，用于人工核对。','',
                  '## 定位核对、P15 和 P17',''])
    lines+=table(['样本','遍','定位来源','通过 文档/思考/题目环节','丢弃','仅定位/仅程序 文档','仅定位/仅程序 思考'],[
        (c,p,'复用 R45' if c=='new20b' else '本轮',
         ' / '.join(str(x.get('verified_'+f,0)) for f in ('answer_hits','agent_mentions','path_facts')),
         x['rejected_total'],f'{x.get("doc_locate_only",0)} / {x.get("doc_program_only",0)}',
         f'{x.get("thought_locate_only",0)} / {x.get("thought_program_only",0)}')
        for c,v in summary.items() for p,x in v['locates'].items()])
    lines+=table(['样本','P15 holding','P15 same_as','P15 narrowing 有无','P17 轨迹／步／非空取值'],[
        (c,*[rate(v['P15_describe'][k+'_agree'],v['P15_describe'][k+'_paired']) for k in ('holding','same_as','narrowing')],
         f'{v["P17_trajectories"]} / {v["P17_paired_steps"]} / {v["P17_nonempty_values"]}')
        for c,v in summary.items()])
    lines+=table(['样本','P15 定位类型','第一遍','第二遍','交集','并集'],[
        (c,f,v['pass1'],v['pass2'],v['intersection'],v['union'])
        for c,row in summary.items() for f,v in row['P15_locate'].items()])
    lines.extend(['## B 部分 · 标签 v2',''])
    lines+=table(['样本','标签','第一遍','第二遍','交集','并集','正式标签'],[
        (c,names.get(t,t),*[v[k] for k in ('pass1','pass2','intersection','union','accepted_labels')])
        for c,g in summary.items() for t,v in g['labels'].items() if t!='L10'])
    lines+=table(['样本','答对','答错','未交卷'],[(c,*[v['labels']['L10'].get(o,0) for o in 'CWN']) for c,v in summary.items()])
    p=service['production']
    lines.extend(['## 吞吐与停服','',
        f'正式回执 {p["receipts"]} 份，{p["attempts"]} 次尝试，输出 {p["output_tokens_all_attempts"]:,} token。'
        f'预分词和生成耗时 {p["wall_seconds"]:.2f} 秒，{p["throughput_cases_per_hour"]:.1f} 请求/小时，'
        f'{p["generation_tokens_per_second"]:.1f} 输出 token/秒。MTP 接受率 {p["mtp_acceptance_rate"]:.2%}。'
        f'含服务启动、自检和停服共 {service["full_controller_wall_seconds"]:.2f} 秒。',
        '四张 A800 均核验为 0 MiB，常驻分配 205054 保留。',''])
    dump(ROOT/f'{REPORT}.md',lines)
    write(ROOT/f'{REPORT}.json',dict(fingerprints=fingerprints(),A=a,cohorts={c:r['manifest'] for c,r in cohorts.items()},
        input_check=inputs,groups={r['name']:{k:v for k,v in r.items() if k!='cases'} for r in arms.values()},
        B=summary,B_labels=labels,P17=holding,spotcheck=picked,service=service,smoke=ready))

def pack(target,entries):
    assert all(p.is_file() and p.stat().st_size for p in entries.values())
    assert not any('BLIND_AB_KEY' in n or 'PREREG' in n for n in entries)
    temp=target.with_suffix('.zip.part')
    hashes={n:digest(p) for n,p in entries.items()}
    checksum=''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items()))
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for n,p in sorted(entries.items()):
            z.write(p,n)
        z.writestr('SHA256SUMS',checksum)
    with TemporaryDirectory(prefix='r451_zip_verify_',dir=ROOT) as tmp, zipfile.ZipFile(temp) as z:
        dest=Path(tmp).resolve()
        assert dest.parent==ROOT.resolve()
        assert set(z.namelist())==set(entries)|{'SHA256SUMS'}
        assert all((dest/n).resolve().is_relative_to(dest) for n in z.namelist())
        z.extractall(dest)
        assert all(digest(dest/n)==h for n,h in hashes.items())
        assert (dest/'SHA256SUMS').read_text(encoding='ascii')==checksum
    temp.replace(target)
    return dict(path=str(target),sha256=digest(target),bytes=target.stat().st_size,
                entries=len(entries),verified_after_extract=True)

def package(desktop):
    entries={p.relative_to(ROOT).as_posix():p for base in (FULL,ROOT/'NEW20C_FULLDOCS',ROOT/'NEW20B_FULLDOCS')
             for p in base.glob('*.md')}
    assert len(entries)==80
    names=(*A_NAMES,'A_PART_DONE.json',REPORT+'.md',REPORT+'.json','SPOTCHECK_FOR_CLAUDE.md',
           'R451_LABELS_V2_NEW20B.json','R451_LABELS_V2_NEW20C.json','R451_LABELS_V2_EVIDENCE.md',
           'P16_ARITHMETIC.json','P17_HOLDING.json','R451_INPUT_VALIDATION.json','NEW20C_MANIFEST.json')
    entries.update({n:ROOT/n for n in names})
    receipt=pack(desktop/'LedgerCredit_R451_FOR_CLAUDE.zip',entries)
    write(ROOT/'PACKAGE_RECEIPT.json',receipt)
    files={p.relative_to(ROOT).as_posix():digest(p) for p in ROOT.rglob('*') if p.is_file() and p!=ROOT/'SHA256SUMS'
           and '__pycache__' not in p.parts and not p.name.endswith(('.part','.log'))}
    (ROOT/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(files.items())),encoding='ascii',newline='\n')
    assert all(digest(ROOT/n)==h for n,h in files.items())
    print('Review ZIP extracted and verified:',len(entries),'archive entries,',len(files),'local checksums.')

def main(desktop):
    groups=verify()
    a=read(ROOT/'A_PART_DONE.json')
    part_a()
    service=read(ROOT/'R451_SPEED_RECEIPT.json')
    idle=read(ROOT/'GPU_IDLE_AFTER_R451.json')
    ready=read(ROOT/'RESIDENT_READY_R451.json')
    assert idle['four_idle'] and len(idle['hardware'])==4 and all(int(r[-1])==0 for r in idle['hardware'])
    assert service['production']['receipts']==120 and set(ready['template_smokes'])=={'describe','locate'}
    assert all(v['passes'] for v in ready['template_smokes'].values())
    service['gpu_cleanup']=idle
    cohorts=load_sources()
    expected=frozen_hashes()
    assert digest(PRIOR/'REPORT_V13_R45.json')==expected['REPORT_V13_R45.json']
    old_desc,old_loc=old_b_arms(cohorts,expected)
    print('Frozen inputs and 40 reused locator receipts verified.',flush=True)
    add_sources(cohorts)
    arms=arm_stats(groups,cohorts)
    labels,holding,locators,evidence,summary=run_comparisons(cohorts,arms,old_loc)
    for c in labels:
        write(ROOT/f'R451_LABELS_V2_{c.upper()}.json',dict(cohort=c,summary=summary[c],labels=labels[c]))
    render_evidence(ROOT/'R451_LABELS_V2_EVIDENCE.md',evidence)
    write(ROOT/'P16_ARITHMETIC.json',{r['name']:r['P16'] for r in arms.values() if r['P16']})
    write(ROOT/'P17_HOLDING.json',holding)
    render_full(cohorts,arms,old_desc,locators,labels,holding)
    picked=spotcheck(cohorts['new20c'],arms['new20c','describe',1])
    report(cohorts,arms,labels,holding,summary,a,picked,service,ready)
    package(desktop)

if __name__=='__main__':
    main(Path(sys.argv[1]))
