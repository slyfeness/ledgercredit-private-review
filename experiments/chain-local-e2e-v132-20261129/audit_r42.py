"""Build literal R42 audit counts and Claude's readable chain files."""
from collections import Counter
import json
import random
import re
from statistics import mean,median

from audit_r4 import dump,quote_audit,rate,receipt_stats,stats_row,table
from checks_r42 import MEMORY,restriction_spans,route_sources,unquoted_span
from freeze_r42 import ROOT,COHORTS
from p1_r41 import attribution
from prepare_r4 import gold_value,header
from prepare_v12 import read,write
from run_r4 import check_r4
from score_v12 import steps_from,unsupported

CATEGORIES=('ok','no_quote','other_step','elsewhere','not_found','translated')
FENCE=chr(96)*3


def before_map(text,rows):
    blocks=re.split(r'(?m)^## 步 (\d+)[ \t]*\n',text)
    assert [int(blocks[i]) for i in range(1,len(blocks),2)]==list(range(1,len(rows)+1))
    result=[]
    for i,s in enumerate(rows):
        match=re.search(r'(?ms)^调用前思考: (.*?)(?=^查询: |^返回:)',blocks[2*(i+1)])
        result.append(match[1].rstrip('\n') if match else rows[i-1]['after'] if i and s.get('before_omitted') else '')
    return result


def source_record(cohort,case,meta):
    input_dir,_=COHORTS[cohort]
    text=(input_dir/f'{case}.md').read_text(encoding='utf-8')
    refs=meta['steps']
    before=before_map(text,refs)
    answers=meta.get('reference_aliases') or gold_value(meta.get('reference_answer') or header(text,'标准答案: '))
    return dict(ref=refs,before=before,answers=answers,
            elsewhere=before+[d.get('text','') for s in refs for d in s['docs'] if d.get('text')],
            after=[s['after'] for s in refs])


def block(value):
    if isinstance(value,str):
        return value
    return FENCE+'json\n'+json.dumps(value,ensure_ascii=False,indent=2)+'\n'+FENCE


def chain_file(g,a,parsed,mapped,n):
    lines=[f'# {a} {g["name"]}','','## answer_path','',block(parsed.get('answer_path')),'']
    for i in range(1,n+1):
        r=mapped.get(i,{})
        lines.extend([f'## 第 {i} 步',''])
        for key in ('want','got','turn'):
            lines.extend([f'### {key}','',block(r.get(key)),''])
    lines+=['## key_turns','',block(parsed.get('key_turns')),'',
            '## final_outcome','',block(parsed.get('final_outcome'))]
    dump(ROOT/'CHAINS_FOR_CLAUDE'/g['cohort']/a/f'{g["name"]}.md',lines)


def measure(g,source,audits):
    group=g['name']
    s=stats_row(len(g['cases']))
    s['p1']={where:Counter({k:0 for k in CATEGORIES}) for where in ('全部','短','长')}
    s['p5']=Counter()
    s['p6']=0
    s['p7']=0
    s['pass_a_inference']=0
    s['pass_a_memory']=0
    s['pass_b_judgments']=0
    s['final_output_tokens']=0
    output={}
    for a,n in g['cases'].items():
        path=ROOT/'RAW'/group/f'{a}.json'
        if g.get('kind')=='nothink' and not path.is_file():
            continue
        receipt=read(path)
        assert (receipt['group'],receipt['trajectory_id'],receipt['expected_steps'])==(group,a,n)
        receipt_stats(s,receipt)
        s['final_output_tokens']+=(receipt.get('usage') or {}).get('completion_tokens') or 0
        two=g.get('kind')=='two'
        if two:
            s['first']+=int(receipt['first_json_complete'])-int(receipt['attempts'][0].get('parsed') is not None)
            s['pass_b_judgments']+=len(receipt['pass_b_judgments'])
        record=source[g['cohort']][a]
        ref,before=record['ref'],record['before']
        mapped,coverage=steps_from(receipt,n)
        s['missing']+=len(coverage['missing'])
        parsed=receipt['parsed'] or {}
        output[a]=dict(mapped=mapped,parsed=parsed)
        quote_steps=steps_from({'parsed':receipt['pass_a_parsed']},n)[0] if two else mapped
        chain_file(g,a,parsed,mapped,n)
        issues=check_r4(receipt['parsed'],n)
        s['p4_n']+=1
        s['p4_ok']+=receipt['parsed'] is not None and not any(x.startswith('steps') for x in issues)
        if issues:
            audits['P4'].append(dict(group=group,case=a,issues=issues,coverage=coverage))
        path=parsed.get('answer_path')
        route=path.get('route') if isinstance(path,dict) else None
        named=route_sources(route,record['answers'],ref,before) if isinstance(route,str) else []
        bad=sum(row['source'] in ('thought_only','nowhere') for row in named)
        audits['P5_routes'].append(dict(group=group,case=a,route=route,unsupported_count=bad,entries=named))
        if isinstance(route,str):
            s['p5']['routes']+=1
        for entry in named:
            s['p5'][entry['source']]+=1
            if entry['source'] in ('thought_only','nowhere'):
                audits['P5'].append(dict(group=group,case=a,**entry))
        for i,unit in enumerate(ref,1):
            out=quote_steps.get(i,{})
            turn,got=out.get('turn'),out.get('got')
            strict=quote_audit(turn,unit['after'])
            loose=attribution(turn,unit['after'],record['after'][:i-1]+record['after'][i:],record['elsewhere'])
            unquoted=unquoted_span(turn,unit['after'])
            for bucket in ('全部','长' if n>=15 else '短'):
                s['p1'][bucket].update({loose['category']:1,'n':1,'strict':strict['passed'],
                                        'unquoted40':bool(unquoted),'short_only':loose['short_only']})
            if loose['category']!='ok' or not strict['passed'] or unquoted:
                audits['P1'].append(dict(group=group,case=a,step=i,category=loose['category'],strict=strict['passed'],
                     unquoted40=unquoted,quotes=loose['quotes'],turn=turn,after=unit['after']))
            if isinstance(got,str):
                flags=unsupported(got,unit)
                s['p3']+=len(flags)
                audits['P3'].extend(dict(group=group,case=a,step=i,got=got,**f) for f in flags)
            if two and isinstance(turn,str):
                s['pass_a_inference']+=bool(re.search(r'[（(]推断[）)]',turn))
                s['pass_a_memory']+=bool(MEMORY.search(turn))
            displayed=(mapped.get(i) or {}).get('turn',turn)
            if isinstance(displayed,str) and MEMORY.search(displayed):
                s['p6']+=1
                audits['P6'].append(dict(group=group,case=a,step=i,turn=displayed))
            clauses=restriction_spans(displayed)
            if clauses:
                s['p7']+=1
                audits['P7'].append(dict(group=group,case=a,step=i,matches=clauses,turn=displayed))
    return s,output


def spotcheck(source,outputs):
    group='new10b_qwen27b_r42_pass1'
    all_steps=sorted((a,s['step']) for a,r in source['new10b'].items() for s in r['ref'])
    picked=random.Random(42).sample(all_steps,30)
    lines=['# NEW10B 第一遍抽查','', '以种子 42 固定抽取 30 步。','']
    for a,i in picked:
        row=outputs[group][a]['mapped'].get(i,{})
        unit=source['new10b'][a]['ref'][i-1]
        lines.extend([f'## {a} 第 {i} 步','','### got','',block(row.get('got')),'',
                 '### turn','',block(row.get('turn')),'','### 调用后思考全文','',unit['after'],'',
                 '### 本步新文档',''])
        for d in unit['docs']:
            if d['new']:
                lines.extend([f'#### {d["doc"]} {d["title"]}','',(d.get('text') or '')[:1500],''])
    dump(ROOT/'SPOTCHECK_FOR_CLAUDE.md',lines)
    return [dict(trajectory_id=a,step=i) for a,i in picked]


def write_audits(audits):
    for code,title,columns in [
        ('P1','引文核对',['group','case','step','category','strict','unquoted40','quotes','turn','after']),
        ('P3','got 待核',['group','case','step','kind','token','got']),
        ('P4','步格式待核',['group','case','issues','coverage']),
        ('P5','路线专名来源',['group','case','name','source','stage','thought_field']),
        ('P6','凭记忆，文档未证',['group','case','step','turn']),
        ('P7','自行添加限定',['group','case','step','matches','turn']),
    ]:
        lines=[f'# {code} {title}','']
        if code=='P5':
            lines+=['## 路线逐条计数','', *table(['组','轨迹','未在答案或文档出现的专名','路线'],
                    ([r['group'],r['case'],r['unsupported_count'],r['route']] for r in audits['P5_routes'])),
                    '## 只在思考中出现或未找到的专名','']
        lines+=table(columns,([r.get(k) for k in columns] for r in audits[code]))
        dump(ROOT/f'{code}_AUDIT_R42.md',lines)

def report(stats,audits,picked):
    sample=read(ROOT/'NEW10B_MANIFEST.json')
    perf=read(ROOT/'R42_SPEED_RECEIPT.json')
    measured=perf['production']
    control_speed=read(ROOT/'R42_CONTROLS_SPEED_RECEIPT.json')
    control=control_speed['production']
    no_think_probe=read(ROOT/'NOTHINK_PROBE_R42.json')
    gpu=read(ROOT/'GPU_IDLE_AFTER_R42.json')
    ready=read(ROOT/'RESIDENT_READY_R42.json')
    assert measured['receipts']==70 and sum(x['complete'] for x in stats.values())==70+control['receipts']
    assert gpu['four_idle'] and gpu['model_stopped'] and len(gpu['hardware'])==4
    assert all(int(r[-1])==0 for r in gpu['hardware'])
    accept=measured['mtp_acceptance_rate']
    control_accept=control['mtp_acceptance_rate']
    peak=' / '.join('未返回' if x is None else f'{x:.2f} GiB' for x in measured['estimated_peak_kv_gib_per_gpu'])
    peak_ratio=' / '.join('未返回' if x is None else f'{x:.1%}' for x in measured['peak_kv_fraction'])
    lines=['# e2e v1.3 r4.2','','**链的质量由 Claude 通读原文后判断。**','',
           f'NEW10B 共 10 条、{sample["total_steps"]} 步、{sample["full_documents"]} 篇新文档全文。'
           f'≥15 步 {sample["long_count"]} 条。20 项防重叠和测试分片隔离检查均为 0。','']
    lines+=table(['NEW10B','原始轨迹 ID','数据集','步数','结局'],
        ([a,r['trajectory_id'],r['dataset'],r['steps'],r['outcome']] for a,r in sample['roster'].items()))
    lines+=['## 配置、吞吐和收尾','',
            '50 份输入均为无标记文本。双 TP2、98,304 上下文、思考开启、T=0.6、top-p=0.95，'
            '全局并发 24。固定缓存沿用 r4.1，MTP 投机 token 为 2。两副本真实请求自检 2/2。','',
            f'正式客户端 {measured["wall_seconds"]/60:.2f} 分钟（含 tokenizer 预检），'
            f'{measured["throughput_cases_per_hour"]:.1f} 条/小时，生成阶段 {measured["generation_tokens_per_second"]:.1f} tok/s。'
            f'计入启动与停服 {perf["full_controller_wall_seconds"]/60:.2f} 分钟。','',
            f'MTP 接受率 {f"{accept:.1%}" if accept is not None else "未获取"}。'
            f'两个副本采样峰值 KV 占用率 {peak_ratio}，估算单卡占用 {peak}。','',
            f'新增对照阶段用时 {control["wall_seconds"]/60:.2f} 分钟，'
            f'完成 {control["receipts"]} 条轨迹，共 {control["attempts"]} 次正式调用尝试，能力自检另计 1 次。'
            f'阶段聚合生成速度 {control["output_tokens_all_attempts"]/control["decode_seconds"]:.1f} tok/s。'
            f'MTP 接受率 {f"{control_accept:.1%}" if control_accept is not None else "未获取"}。','',
            f'主矩阵步骤 {ready["job"]}.{ready["step"]} 与新增对照步骤 {gpu["allocation"]}.{gpu["step"]} 均已停服。'
            '四张卡显存均为 0 MiB，常驻分配保留。','',
            '## P1 引文核对','',
            '宽松与严格沿用 r4.1 的定义。无引号原文只计本步骤无「」且匹配到至少 40 字符的情况，匹配时只折叠空白。','']
    lines+=table(['组','分层','宽松','严格','无引号原文 ≥40 字符','无引文','别步','思考或文档','找不到','中文为主'],
        ([g,b,rate(p['ok'],p['n']),rate(p['strict'],p['n']),p['unquoted40'],p['no_quote'],p['other_step'],
          p['elsewhere'],p['not_found'],p['translated']] for g,s in stats.items() for b,p in s['p1'].items()))
    lines+=['## P3–P7 待核统计','',
            'P5 按每条路线去重，依据包括标准答案及已有别名、文档正文与当时可见标题。'
            'P7 统计显式提及自行加限定或题面未要求的筛选动作。表中均为程序检索结果。','']
    lines+=table(['组','P3 待核项','P4 步格式','P5 可核路线','只在思考','哪里都没有','P5 两类合计','P6 步','P7 步'],
        ([g,s['p3'],rate(s['p4_ok'],s['p4_n']),f'{p["routes"]}/{s["complete"]}',p['thought_only'],p['nowhere'],
          p['thought_only']+p['nowhere'],s['p6'],s['p7']] for g,s in stats.items() for p in (s['p5'],)))
    lines+=['## 新增对照核对','',
            '两段式 P1 从 A 段原始 turn 统计，P5 从 B 段路线统计。P6/P7 按成链文本统计。','']
    lines+=table(['两段式组','A 标注推断步','A 标注凭记忆步','B 给出评判步'],
      ([g,s['pass_a_inference'],s['pass_a_memory'],s['pass_b_judgments']] for g,s in stats.items() if 'twopass' in g))
    nt=stats.get('new10b_qwen27b_r42_nothink')
    if nt and nt['complete']:
        lines+=[f'不开思考组能力自检通过，正式有效回执 {control["nothink_valid"]}/10。'
                f'平均单条耗时 {mean(nt["elapsed"]):.1f} 秒，最终输出平均 {nt["final_output_tokens"]/nt["complete"]:.1f} token。','']
    else:
        lines+=['不开思考组未运行。'+no_think_probe.get('reason','')+'。','']
    lines+=['## 推理回执','']
    lines+=table(['组','回执/尝试','均值/中位秒','输入/输出/思考 token','思考 token 缺计','首次/最终 JSON',
                  '最终截断/漏步','思考全文'],
        ([g,f'{s["complete"]}/{s["attempts"]}',f'{mean(s["elapsed"]):.1f} / {median(s["elapsed"]):.1f}',
          f'{s["prompt"]:,} / {s["completion"]:,} / {s["reasoning"]:,}',s['reasoning_missing'],
          f'{rate(s["first"],s["complete"])} / {rate(s["final"],s["complete"])}',f'{s["length"]} / {s["missing"]}',
          f'{s["full_reasoning"]}/{s["complete"]}'] for g,s in stats.items()))
    lines+=['[逐轨迹可读链](CHAINS_FOR_CLAUDE/) · [30 步抽查](SPOTCHECK_FOR_CLAUDE.md) · [NEW10B 全文](NEW10B_FULLDOCS/)',
             '',*[f'[{code} 明细]({code}_AUDIT_R42.md)' for code in ('P1','P3','P4','P5','P6','P7')]]
    dump(ROOT/'REPORT_V13_R42.md',lines)
    write(ROOT/'REPORT_V13_R42.json',dict(groups=stats,audits=audits,spotcheck=picked,speed=perf,
                                         control_speed=control_speed,gpu=gpu,
                                         ready=ready,claude_review='pending',external_calls=0))


def main():
    groups=read(ROOT/'R42_MATRIX.json')['groups']
    assert len(groups)==6
    groups.extend(read(ROOT/'R42_CONTROLS_MATRIX.json')['groups'])
    source={cohort:{a:source_record(cohort,a,m) for a,m in read(b).items()} for cohort,(_,b) in COHORTS.items()}
    audits={p:[] for p in ('P1','P3','P4','P5','P5_routes','P6','P7')}
    stats,outputs={},{}
    for group in groups:
        name=group['name']
        result,items=measure(group,source,audits)
        if result['complete']:
            stats[name],outputs[name]=result,items
    picked=spotcheck(source,outputs)
    write_audits(audits)
    report(stats,audits,picked)


if __name__=='__main__':
    main()


