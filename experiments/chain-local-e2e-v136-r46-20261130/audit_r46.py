"""Finish the local R46 audit, with an explicit offline-only delivery mode."""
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
from run_r46 import ROOT,COHORTS,verify,R451,R45
from audit_r46_core import DESC_FIELDS,audit,evidence_file
from rules_r46 import LABELS,rows

REPORT='REPORT_V13_R46'
FULL=ROOT/'FULL_FOR_CLAUDE'
DEPLOY='RUN_STATUS_R46.json'
A_FILE='LABELS_V21_OFFLINE.json'

def brief_labels(group):
    return {case:r['merged'] for case,r in group['rows'].items()}

def write_memory_sample(cohorts,groups):
    population=[]
    for c,source in cohorts.items():
        group=groups[c+'_r46']
        for alias,item in group['rows'].items():
            p=item['passes'][0]
            for r in p['audit']['P13']:
                population.append((c,alias,r['step'],r['index'],r))
    population.sort(key=lambda a:a[:4])
    sample=random.Random(46).sample(population,min(30,len(population)))
    lines=['# 凭记忆 claims 抽查','','第 1 遍，用种子 46。',f'总体 {len(population)} 条，抽取 {len(sample)} 条。','']
    for c,a,step,i,r in sample:
        meta=cohorts[c]['meta'][a]
        lines.extend([f'## {c} · {a} · 第 {step} 步 · claim {i}','','### 原引文','',block(r['claim'].get('quote')),'',
                      '### 调用后思考全文','',meta['steps'][step-1]['after'],'','### 截至当步所有已返回文档标题',''])
        used=set()
        for unit in meta['steps'][:step]:
            for d in unit['docs']:
                key=(d['doc'],d['title'])
                if key not in used:
                    used.add(key)
                    lines.extend([f'- {d["doc"]} · {d["title"]}'])
        lines.extend([''] if used else ['（无文档）',''])
    dump(ROOT/'MEMORY_CLAIMS_SAMPLE.md',lines)
    return dict(population=len(population),sample=[dict(cohort=c,alias=a,step=n,index=i) for c,a,n,i,_ in sample])

def originals_for_review(c,cohort):
    spec=COHORTS[c]
    dest=ROOT/(c.upper()+'_FULLDOCS')
    dest.mkdir(exist_ok=True)
    owner=spec['source']
    for alias,r in cohort['manifest']['roster'].items():
        path=owner/(c.upper()+'_FULLDOCS')/f'{alias}.md'
        assert digest(path)==r['fulldocs_sha256']
        shutil.copyfile(path,dest/path.name)

def arrange_chains(cohorts,groups):
    for c,source in cohorts.items():
        current=groups[c+'_r46']['rows']
        prior=groups[c+'_'+COHORTS[c]['prior']]['rows']
        originals_for_review(c,source)
        for a,raw in current.items():
            meta=source['meta'][a]
            trace=source['raw'][a]
            older=prior[a]
            lines=[f'# {a}','',f'题目 {meta["question"]}',f'标准答案 {meta["reference_answer"]}',
                   f'结局 {trace["truth"]["outcome"]}',f'全文返回见 [{a}.md](../{c.upper()}_FULLDOCS/{a}.md)。','']
            for i,p in enumerate(raw['passes'],1):
                lines.extend([f'## conditions · 第 {i} 遍','',block(p['parsed'].get('conditions')),''])
            for step,native in zip(meta['steps'],trace['steps']):
                n=step['step']
                lines.extend([f'## 第 {n} 步','','### 查询','',*native['query'],'','### 本步新文档',''])
                ds=[f'- {d["doc"]} · {d["title"]}' for d in step['docs'] if d['new']]
                lines.extend(ds or ['（无新文档）'])
                lines.extend(['','### 调用后思考全文','',step['after'],''])
                for i,(p,b) in enumerate(zip(raw['passes'],older['passes']),1):
                    model=p['mapped'].get(n,{})
                    lines.extend([f'### r4.6 第 {i} 遍','',block({k:model.get(k) for k in DESC_FIELDS}),'',
                                  f'### 旧描述第 {i} 遍 turn','',block(b['mapped'].get(n,{}).get('turn')),''])
            for i,p in enumerate(raw['passes'],1):
                lines.extend([f'## 第 {i} 遍 ending','',block(p['parsed'].get('ending')),''])
                if p['raw_content'] is not None:
                    lines.extend(['该遍未解析的原始返回','',block(p['raw_content']),''])
                f=p['audit']
                issues=dict(P18=[r for r in f['P18'] if not r['exact_quote'] or any(
                    not x['returned_by_step'] or not x['terms']['all_terms_found'] for x in r.get('document_checks',[]))
                    or ('source_references' in r and not r['source_references'])],
                    P19=[r for r in f['P19'] if not r['exact_quote'] or not r.get('condition_exists',True)],
                    P20=[r for r in f['P20'] if not r['exact']],
                    P21=f['P21'],wrong_step_quotes=f['wrong_step_quotes'],L12_comparison=f['L12_comparison'],
                    P13_memory_checks=f['P13'])
                lines.extend([f'## 第 {i} 遍问题清单','',block(issues),''])
            lines.extend(['## 标签 v2.1','',block(raw['merged']),''])
            dump(FULL/f'{a}.md',lines)

def write_report(co,groups,deploy,evidence,sample=None,service=None):
    offline=service is None
    lines=['# r4.6 与标签 v2.1 复核报告','','链的质量由 Claude 通读判断。','',
           '## 范围与回执','']
    if offline:
        lines.extend(['已完成第 4 节可使用历史回执的离线部分。r4.6 新描述尚未运行。'
                      'P18–P20 和 r4.6 的新标签暂缺。','',deploy['blocker'],''])
    else:
        lines.extend(['已完成 120 个 r4.6 描述请求。60 条原轨迹的 NOGOLD 输入逐字节复用。定位使用 R45 与 R451 的封存回执。',''])
    lines.extend(['四份冻结文件和三套旧输入均通过 SHA-256 校验。条件先验只验指纹。'
                  '离线部分只用三个冻结的描述对照组复算。',''])
    if not offline:
        lines+=table(['r4.6 组','遍','首次原样 JSON','首次含修复 JSON','最终 JSON','靠修复恢复','重试','截断尝试',
                      'P4 完整步数 / 漏步 / 结构通过','时延中位数（秒）','输入 / 输出 / 思考 token'],[
            (name,p,rate(d['first_without_repair'],20),rate(d['first'],20),rate(d['final'],20),d['repaired_final'],
             d['attempts']-d['n'],d['attempt_lengths'],f'{d["p4_ok"]} / {d["missing"]} / {d["schema_ok"]}',d['elapsed_median'],
             f'{d["prompt"]:,} / {d["completion"]:,} / {d["reasoning"]:,}')
            for name,g in groups.items() if g['version']=='r46' for p,d in g['summary']['json'].items()])
    lines.extend(['## 标签 v2.1','',
        '候选与定位按逐步核对结果计算。L4 新标签用失败或未交卷轨迹中最后一个核对通过的「押它」或「提到但没押」步。'
        'L9 与 L7 在两遍均可信时取交集。单遍 P21 低置信时正式标签采用另一遍。'
        '两遍均低置信时，暂不纳入依赖描述的标签，保留定位及原始轨迹直接计算的标签。'
        'L13 按同一步同时有排除记录和来源标为「凭记忆」的 claim 计数，证据明细保留 P13 结果。',
        '错步引文影响 L8、L9、L13，该步不进入这些正式标签。',''])
    lines+=table(['组','标签','第一遍','第二遍','交集','并集','正式'],[
        (k,t,*[r[s] for s in ('pass1','pass2','intersection','union','accepted')])
        for k,g in groups.items() for t,r in g['summary']['tags'].items() if t!='L10'])
    lines+=table(['组','答对/答错/未交卷','两遍可用','采用第 1 遍','采用第 2 遍','两遍低置信'],[
        (k,' / '.join(str(s['tags']['L10'].get(t,0)) for t in 'CWN'),
         *[s['confidence'].get(t,0) for t in ('both_available','use_pass1','use_pass2','both_low_confidence')])
        for k,g in groups.items() for s in [g['summary']]])
    lines.extend(['## L12 显式算式与 turn 中「计算有误」',''])
    lines+=table(['组','遍','错误算式','错误步','排除的年份区间','无定义算式','从 turn 找到的步','两者均标',
                  '仅程序','仅 turn'],[
       (k,p,*[d.get('L12_'+t,0) for t in ('error_equations','error_steps','excluded_year_ranges','undefined',
                                       'turn_marker_steps','both','program_only','turn_only')])
       for k,g in groups.items() for p,d in g['summary']['audit_by_pass'].items()])
    lines.extend(['错误算式以 Decimal 按通常运算优先级计算。容差是 0.011 与右值绝对值的 0.1% 取较大值。'
        '每个显式算式计一次，标签按步去重。两遍共享同一原始轨迹，所以程序扫描出的算式不会因描述遍次改变。','',
        '## P1、P3、P13 与 P21',''])
    lines+=table(['组','遍','P1 宽松/严格/总步','P1 无引号 ≥40 字','P3 待核','P13 可能有依据/复核条数',
                  'P21 got 引用数/未来首次/从未返回','P21 holding 未出现/有名字步','错步引文涉及步','整遍低置信'],
       [(k,p,f'{d.get("P1_loose",0)} / {d.get("P1_strict",0)} / {d.get("P1_steps",0)}',
         d.get('P1_unquoted40',0),d.get('P3_flags',0),
         f'{d.get("P13_possible_basis",0)} / {d.get("P13_reviewed",0)}',
         f'{d.get("P21_got_references",0)} / {d.get("P21_future_first_return",0)} / {d.get("P21_never_returned",0)}',
         f'{d.get("P21_unsupported_holding_steps",0)} / {d.get("P21_named_holding_steps",0)}',
         d.get('wrong_step_quote_steps',0),d.get('P21_low_confidence_trajectory',0))
         for k,g in groups.items() for p,d in g['summary']['audit_by_pass'].items()])
    if not offline:
        lines.extend(['## P18–P20 · r4.6 结构化证据',''])
        lines+=table(['组','遍','P18 claims 引文','P18 文档已返回','P18 专名数字全找到',
                      'P19 dropped 引文','P19 reading 引文','P19 reading 条件存在','P20 题面原话'],[
         (k,p,*[rate(d.get(x,0),d.get(y,0)) for x,y in (
             ('P18_exact_quotes','P18_claims'),('P18_document_available','P18_document_claims'),
             ('P18_document_terms_found','P18_document_claims'),('P19_dropped_exact','P19_dropped'),
             ('P19_reading_exact','P19_reading'),('P19_reading_condition_exists','P19_reading'),
             ('P20_question_substrings','P20_conditions'))])
         for k,g in groups.items() if g['version']=='r46' for p,d in g['summary']['audit_by_pass'].items()])
        p=service['production']
        acceptance=p['mtp_acceptance_rate']
        acceptance_display=f'{acceptance:.2%}' if acceptance is not None else '无有效草稿计数'
        lines.extend(['## 吞吐与停服','',
            f'预分词与生成 {p["wall_seconds"]:.2f} 秒，{p["throughput_cases_per_hour"]:.1f} 请求/小时，'
            f'{p["generation_tokens_per_second"]:.1f} 输出 token/秒。'
            f'输出合计 {p["output_tokens_all_attempts"]:,} token，MTP 接受率 {acceptance_display}。',
            '四张卡停服后均实测为 0 MiB，常驻分配保留。',''])
    dump(ROOT/f'{REPORT}.md',lines)
    write(ROOT/f'{REPORT}.json',dict(status=deploy,frozen=read(ROOT/'FROZEN_INPUTS_R46.json'),
        groups={k:dict(cohort=g['cohort'],version=g['version'],summary=g['summary'],labels=brief_labels(g),
            audits={a:[p['audit'] for p in o['passes']] for a,o in g['rows'].items()}) for k,g in groups.items()},
        arithmetic={c:{a:r['arithmetic'] for a,r in q['raw'].items()} for c,q in co.items()},
        evidence_count=evidence,memory_sample=sample,service=service))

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
    with TemporaryDirectory(prefix='r46_zip_verify_',dir=ROOT) as tmp, zipfile.ZipFile(temp) as z:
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

def main(desktop,online):
    co,groups=audit(online)
    evidence=evidence_file(co,groups)
    a={k:g for k,g in groups.items() if g['version']!='r46'}
    write(ROOT/A_FILE,dict(groups={k:dict(cohort=v['cohort'],version=v['version'],summary=v['summary'],
           trajectories=brief_labels(v)) for k,v in a.items()},evidence_rows={k:evidence[k] for k in a}))
    status=read(ROOT/DEPLOY)
    package_name='LedgerCredit_R46_V21_OFFLINE_FOR_CLAUDE.zip'
    names=[A_FILE,'LABELS_V21_EVIDENCE.md',REPORT+'.md',REPORT+'.json','FROZEN_INPUTS_R46.json',DEPLOY]
    extra={}
    ready=None
    sample=None
    service=None
    if online:
        service=read(ROOT/'R46_SPEED_RECEIPT.json')
        idle=read(ROOT/'GPU_IDLE_AFTER_R46.json')
        assert idle['four_idle'] and len(idle['hardware'])==4 and all(int(r[-1])==0 for r in idle['hardware'])
        service['gpu_cleanup']=idle
        status=dict(status,mode='completed',gpu_started=True,requests=120)
        write(ROOT/DEPLOY,status)
        arrange_chains(co,groups)
        sample=write_memory_sample(co,groups)
        names.append('MEMORY_CLAIMS_SAMPLE.md')
        extra={p.relative_to(ROOT).as_posix():p for folder in (FULL,*(ROOT/(c.upper()+'_FULLDOCS') for c in co))
               for p in folder.glob('*.md')}
        assert len(extra)==120
        package_name='LedgerCredit_R46_FOR_CLAUDE.zip'
    write_report(co,groups,status,evidence,sample,service)
    entries={n:ROOT/n for n in names}|extra
    archive=pack(desktop/package_name,entries)
    write(ROOT/'PACKAGE_RECEIPT.json',archive)
    files={p.relative_to(ROOT).as_posix():digest(p) for p in ROOT.rglob('*') if p.is_file()
           and p!=ROOT/'SHA256SUMS' and '__pycache__' not in p.parts and not p.name.endswith(('.part','.log'))}
    (ROOT/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(files.items())),encoding='ascii',newline='\n')
    assert all(digest(ROOT/n)==h for n,h in files.items())
    print('ZIP verified after extract:',archive['entries'],'entries and',len(files),'local checksums')

if __name__=='__main__':
    main(Path(sys.argv[1]),'--online' in sys.argv[2:])
