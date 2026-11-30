"""Postprocess R4.1 receipts without opening the NEW10 human truth directory."""
from collections import Counter
from difflib import SequenceMatcher
import json
from pathlib import Path
import random
import re
from statistics import mean,median

from audit_r4 import answer_comparison,dump,quote_audit,rate,receipt_stats,stats_row,table,turns
from freeze_r41 import ROOT,OLD,ORIG,COHORTS
from p1_r41 import attribution
from prepare_v12 import read,write
from run_r4 import check_r4
from score_v12 import esc,steps_from,unsupported

CATEGORIES=('ok','no_quote','other_step','elsewhere','not_found','translated')
REPEAT=re.compile(r'和\s*第\s*[0-9０-９一二三四五六七八九十百〇零两]+\s*步\s*找的是同一个东西')


def before_map(path,rows):
    text=path.read_text(encoding='utf-8')
    blocks=re.split(r'(?m)^## 步 (\d+)[ \t]*\n',text)
    assert [int(blocks[i]) for i in range(1,len(blocks),2)]==list(range(1,len(rows)+1)),path.name
    result=[]
    for i,s in enumerate(rows):
        p=re.search(r'(?ms)^调用前思考: (.*?)(?=^查询: |^返回:)',blocks[2*(i+1)])
        result.append(p[1].rstrip('\n') if p else rows[i-1]['after'] if i and s.get('before_omitted') else '')
    return result


def verify_markers():
    old=read(OLD/'GOLD_MARKER_RECEIPT.json')['cases']
    new=read(ROOT/'GOLD_MARKER_RECEIPT.json')
    return {**old,**{a:dict(eligible=r['eligible'],hits=r['matched_documents']) for a,r in new.items()}}


def measure(g,metadata,markers,disagreements):
    group,cohort=g['name'],g['cohort']
    cases=g['cases']
    before_source={'new10':ROOT/'NEW10_INPUTS','fresh10':OLD/'FRESH10_INPUTS','orig20':ORIG/'INPUTS_20'}[cohort]
    stats=stats_row(len(cases))
    stats['p1']={k:Counter({x:0 for x in CATEGORIES}) for k in ('全部','短','长')}
    stats['head']=Counter()
    stats['repeat_steps']=0
    outputs={}
    for case,n in cases.items():
        ref=metadata[case]['steps']
        folder=OLD/'RAW'/g['reference'] if 'reference' in g else ROOT/'RAW'/group
        path=folder/f'{case}.json'
        row=read(path)
        assert (row['group'],row['trajectory_id'],row['expected_steps'])==(g.get('reference',group),case,n)
        receipt_stats(stats,row)
        mapped,coverage=steps_from(row,n)
        stats['missing']+=len(coverage['missing'])
        parsed=row['parsed'] or {}
        outputs[case]=dict(parsed=parsed,mapped=mapped,cohort=cohort)
        issues=check_r4(row['parsed'],n)
        stats['p4_n']+=1
        stats['p4_ok']+=row['parsed'] is not None and not any(x.startswith('steps') for x in issues)
        if issues:
            disagreements['P4'].append(dict(group=group,case=case,issues=issues,coverage=coverage))
        marker=markers[case]
        if marker['eligible']:
            seen=answer_comparison(parsed,marker,ref)
            stats['p2'].update(n=1,available=seen['available'],**{k:len(v) if isinstance(v,list) else v
                                                       for k,v in seen.items() if k!='available'})
            if not seen['available'] or any(v for k,v in seen.items() if k!='available'):
                disagreements['P2'].append(dict(group=group,case=case,**seen))
        before=before_map(before_source/f'{case}.md',ref)
        other_texts=before+[d.get('text','') for step in ref for d in step['docs'] if d.get('text')]
        all_after=[s['after'] for s in ref]
        for i,s in enumerate(ref,1):
            out=mapped.get(i,{})
            turn,got=out.get('turn'),out.get('got')
            strict=quote_audit(turn,s['after'])
            loose=attribution(turn,s['after'],all_after[:i-1]+all_after[i:],other_texts)
            for k in ('全部','长' if n>=15 else '短'):
                stats['p1'][k].update({loose['category']:1,'n':1,'strict':strict['passed'],
                    'empty_after':not bool(s['after'].strip()),'has_quote':bool(loose['quotes']),
                    'short_only':loose['short_only']})
            pos=loose['first_quote_offset']
            if pos is not None:
                stats['head'].update(n=1,first20=int(pos<20))
            if isinstance(turn,str):
                stats['repeat_steps']+=bool(REPEAT.search(turn))
            if loose['category']!='ok' or not strict['passed']:
                disagreements['P1'].append(dict(group=group,case=case,step=i,
                         category=loose['category'],strict=strict['passed'],first_quote_offset=pos,
                         quotes=loose['quotes'],turn=turn,after=s['after']))
            if isinstance(got,str):
                flags=unsupported(got,s)
                stats['p3']+=len(flags)
                disagreements['P3'].extend(dict(group=group,case=case,step=i,got=got,**f) for f in flags)
    return stats,outputs


def obj_md(value):
    fence=chr(96)*3
    return [fence+'json',json.dumps(value,ensure_ascii=False,indent=2),fence]


def write_review(outputs,metadata):
    lines=['# 答案路线和关键转折','', '按同一轨迹并排阅读各组。关键转折和编造由 Claude 裁定。','']
    relevant={'answer_path','key_turns','final_outcome'}
    for cohort, pool in metadata.items():
        lines.extend([f'## {cohort.upper()}',''])
        for case in pool:
            lines.extend([f'### {case}',''])
            for group,bycase in outputs.items():
                row=bycase.get(case)
                if row is None or row['cohort']!=cohort:
                    continue
                selected={k:v for k,v in row['parsed'].items() if k in relevant}
                lines.extend([f'#### {group}','',*obj_md(selected),''])
    dump(ROOT/'ROUTES_KEYTURNS_FOR_CLAUDE.md',lines)
    group='new10_qwen27b_r41_pass1'
    samples=sorted((a,s['step']) for a,v in metadata['new10'].items() for s in v['steps'])
    example=random.Random(41).sample(samples,30)
    lines=['# NEW10 逐步抽查','', '样本使用固定种子 41，从第一遍的 106 步中随机抽取 30 步。','']
    for case,n in example:
        row=outputs[group][case]['mapped'].get(n,{})
        source=metadata['new10'][case]['steps'][n-1]
        lines.extend([f'## {case} 第 {n} 步','',f'### got','',row.get('got') or '', '',
                      '### turn','',row.get('turn') or '','','### 调用后思考全文','',source['after'],'',
                      '### 本步新文档','',''])
        for d in source['docs']:
            if d['new']:
                lines.extend([f'#### {d["doc"]} {d["title"]}','',(d.get('text') or '')[:1500],''])
    dump(ROOT/'SPOTCHECK_FOR_CLAUDE.md',lines)
    return [dict(trajectory_id=a,step=n) for a,n in example]

def render_report(stats,details,spot,outputs):
    gpu=read(ROOT/'GPU_IDLE_AFTER_R41.json')
    ready=read(ROOT/'RESIDENT_READY_R41.json')
    speed=read(ROOT/'R41_SPEED_RECEIPT.json')
    slurm=read(ROOT/'R41_SLURM_TIMING.json')
    performance=speed['production']
    smoke=speed['mtp_smoke_gate']
    assert gpu['four_idle'] and gpu['model_stopped'] and gpu['allocation']=='205054'
    assert all(int(x[-1])==0 for x in gpu['hardware']) and len(gpu['hardware'])==4
    primary=[g for g in stats if not g.startswith('r4_frozen_')]
    assert sum(stats[g]['complete'] for g in primary)==60
    both={}
    a=outputs['new10_qwen27b_r41_pass1']
    b=outputs['new10_qwen27b_r41_pass2']
    for case in a:
        x,y=[turns(o[case]['parsed']) for o in (a,b)]
        first,second=[{(t['step'],str(t.get('kind'))) for t in k} for k in (x,y)]
        both[case]=dict(a=x,b=y,identical_locations=sorted(first&second))
    body=['# e2e v1.3 r4.1','', '**关键转折和编造由 Claude 裁定。**','',
            '第一阶段已经固定 10 条新样本，共 106 步，19 项零重叠。第二阶段在同一四卡作业上跑完 27B 的 60 条请求。',
            'NEW10 的新文档无符合 C1 的答案字面命中，两份冻结输入的 10 对文件逐字节相同。',
            '真值封存只核验文件存在。实验输出和人工复核包在本机落盘。','',
            '## P1 引文对照','',
            '宽松口径按规范化后存活的片段检查，空思考且无引文计通过。全部片段短于 8 字符时按规则丢弃，并列数量。'
            '首引位置只对当前步里可定位的第一段引文计比例，使用原始思考字符位置。','']
    takes=performance['wall_seconds']
    baseline=speed['reference_cases_per_hour']
    now=performance['throughput_cases_per_hour']
    accept=performance['mtp_acceptance_rate']
    peaks=' / '.join('未返回' if v is None else f'{v:.1%}' for v in performance['peak_kv_fraction'])
    peak_gib=' / '.join('未返回' if v is None else f'{v:.2f} GiB'
                       for v in performance['estimated_peak_kv_gib_per_gpu'])
    speed_lines=['## 提速配置与实测','',
       f'两个 TP2 副本使用固定编译缓存。正式运行使用全局队列，总并发 24，每副本 12。解码模式 {speed["production"]["mode"]}。','',
       f'正式客户端总墙钟 {takes/60:.2f} 分钟（包含 tokenizer 预检），'
       f'{now:.1f} 条/小时，生成阶段聚合 {performance["generation_tokens_per_second"]:.1f} tok/s（计入重试输出）。','',
       f'从基线服务的 Slurm 步骤启动到正式停服共 {slurm["end_to_end_seconds"]/60:.2f} 分钟，包含两次启动和两组冒烟。'
       f'本机控制器墙钟 {speed["full_controller_wall_seconds"]/60:.2f} 分钟。'
       f'r4 参考为 {baseline:.1f} 条/小时，本轮为其 {now/baseline:.2f} 倍。两轮轨迹组合与并发不同。','',
       f'两个副本的采样峰值 KV 占用率 {peaks}，按各自 KV 容量估算单卡 {peak_gib}。'
       f'正式投机接受率 {f"{accept:.1%}" if accept is not None else "未启用"}。','',
       f'FRESH10 基线与 MTP 使用相同 3 条轨迹。冒烟结论 {"通过" if smoke["passed"] else "失败，已回退基线"}。','']
    if smoke['base'] and smoke['mtp']:
        tests=[]
        for alias,a in smoke['base']['cases'].items():
            b=smoke['mtp']['cases'][alias]
            tests.append([alias,a['valid_json'],b['valid_json'],a['steps_complete'],b['steps_complete'],
                          a['reasoning_tokens'],b['reasoning_tokens'],a['elapsed'],b['elapsed']])
        speed_lines+=table(['轨迹','基线 JSON','MTP JSON','基线步号完整','MTP 步号完整','基线思考 token',
                            'MTP 思考 token','基线秒','MTP 秒'],tests)
    ma=smoke['mtp_acceptance_rate']
    if ma is not None:
        speed_lines += [f'冒烟 MTP 草稿 token 接受率 {ma:.1%}。','']
    if smoke['reasons']:
        speed_lines+=['冒烟门槛未通过。'+ '。'.join(smoke['reasons'])+'。','']
    body[body.index('## P1 引文对照'):body.index('## P1 引文对照')]=speed_lines
    keys=['组','分层','宽松 ok','严格','无引文','来自别步','前思考或文档','找不到','中文为主','仅短片段']
    body+=table(keys,([name,scope,rate(p['ok'],p['n']),rate(p['strict'],p['n']),
                       p['no_quote'],p['other_step'],p['elsewhere'],p['not_found'],p['translated'],p['short_only']]
                      for name,g in stats.items() for scope,p in g['p1'].items()))
    body+=['## P2–P4 和其他计数','']
    body+=table(['组','P2 可核/适用','P2 漏/多列步','P2 少/多列文档','P3 待核项',
                 'P4 步格式','首引位于前 20 字符','显式同一目标步'],
        ([name,f'{p["available"]}/{p["n"]}',f'{p["missing_steps"]}/{p["extra_steps"]}',
          f'{p["missing_docs"]}/{p["extra_docs"]}',g['p3'],rate(g['p4_ok'],g['p4_n']),
          rate(g['head']['first20'],g['head']['n']),g['repeat_steps']]
         for name,g in stats.items() for p in (g['p2'],)))
    body+=['## NEW10 双遍关键转折','',
            '同一步与同一类别并排供定位，内容是否相同由 Claude 判断。','']
    body+=table(['轨迹','第一遍','第二遍','同一步同一类别'],
                ([k,v['a'],v['b'],v['identical_locations']] for k,v in both.items()))
    body+=['## 推理回执','']
    body+=table(['组','回执/尝试','平均 / 中位秒','输入 / 输出 / 思考 token','思考 token 缺计',
                 '首次 / 最终 JSON','最终截断 / 漏步','思考全文'],
        ([g,f'{x["complete"]}/{x["attempts"]}',f'{mean(x["elapsed"]):.1f} / {median(x["elapsed"]):.1f}',
          f'{x["prompt"]:,} / {x["completion"]:,} / {x["reasoning"]:,}',x['reasoning_missing'],
          f'{rate(x["first"],x["complete"])} / {rate(x["final"],x["complete"])}',
          f'{x["length"]} / {x["missing"]}',f'{x["full_reasoning"]}/{x["complete"]}']
         for g,x in stats.items()))
    body += [f'服务自检 2/2。步骤 {ready["job"]}.{ready["step"]} 已停，四卡显存 0 MiB。',
             '', '[答案路线和关键转折](ROUTES_KEYTURNS_FOR_CLAUDE.md) · [30 步抽查](SPOTCHECK_FOR_CLAUDE.md)',
             '', '[P1 明细](P1_QUOTE_AUDIT_R41.md) · [P2 明细](P2_ANSWER_SEEN_AUDIT_R41.md) · '
             '[P3 明细](P3_GOT_UNSUPPORTED_R41.md) · [P4 明细](P4_FORMAT_AUDIT_R41.md)']
    dump(ROOT/'REPORT_V13_R41.md',body)
    write(ROOT/'REPORT_V13_R41.json',dict(groups=stats,audits=details,spotcheck=spot,stability=both,
          inference=read(ROOT/'QWEN27B_DONE_R41.json'),speed=speed,slurm_timing=slurm,gpu=gpu,ready=ready,truth_contents_opened=False,
          review_status='pending_claude'))


def main():
    groups=read(ROOT/'R41_MATRIX.json')['groups']
    assert len(groups)==5 and sum(len(g['cases']) for g in groups)==60
    meta={cohort:read(path) for cohort,(folder,path) in COHORTS.items()}
    marker=verify_markers()
    for cohort in ('fresh10','orig20'):
        prefix=cohort+'_qwen27b_r4_marked_pass1'
        groups.append(dict(name='r4_frozen_'+prefix,reference=prefix,cohort=cohort,
                           cases={a:len(r['steps']) for a,r in meta[cohort].items()}))
    stats,outputs={},{}
    audit={k:[] for k in ('P1','P2','P3','P4')}
    for group in groups:
        name=group['name']
        stats[name],outputs[name]=measure(group,meta[group['cohort']],marker,audit)
    spot=write_review(outputs,meta)
    for key,filename,fields in [
        ('P1','P1_QUOTE_AUDIT_R41.md',['group','case','step','category','strict','first_quote_offset','quotes','turn','after']),
        ('P2','P2_ANSWER_SEEN_AUDIT_R41.md',['group','case','available','missing_docs','extra_docs','missing_steps','extra_steps','invalid']),
        ('P3','P3_GOT_UNSUPPORTED_R41.md',['group','case','step','kind','token','got']),
        ('P4','P4_FORMAT_AUDIT_R41.md',['group','case','issues','coverage']),
    ]:
        dump(ROOT/filename,[f'# {key} 待核','',*table(fields,([r.get(k) for k in fields] for r in audit[key]))])
    render_report(stats,audit,spot,outputs)


if __name__=='__main__':
    main()


