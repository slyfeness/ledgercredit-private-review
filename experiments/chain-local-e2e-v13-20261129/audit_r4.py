"""Audit r4 receipts offline and build Claude's review files."""
from collections import Counter
import re
from statistics import mean, median
import unicodedata

from prepare_r4 import ROOT, OLD, BLIND, CARD20
from prepare_v12 import read, write
from run_r4 import check_r4
from score_v12 import esc, steps_from, unsupported


def quote_audit(turn, after):
    normalized = ''.join(after.split())
    quotes = re.findall(r'「([^「」]*?)」',turn) if isinstance(turn,str) else []
    valid = [bool(q) and q in normalized for q in (''.join(s.split()) for s in quotes)]
    passed = all(valid) if quotes else isinstance(turn,str) and not normalized
    return dict(passed=passed, present=bool(quotes), quotes=quotes, valid=valid)


def canon(value):
    return unicodedata.normalize('NFKC',str(value)).casefold().strip()


def answer_comparison(parsed, marker, source):
    path = parsed.get('answer_path')
    seen = path.get('answer_seen') if isinstance(path,dict) else None
    if not isinstance(seen,list):
        return dict(available=False,missing_docs=[],extra_docs=[],missing_steps=[],extra_steps=[],invalid=0,duplicates=0)
    expected = {(h['step'],canon(h['docid'])) for h in marker['hits']}
    known = {s['step']:{canon(d['doc']) for d in s['docs']} for s in source}
    actual, invalid, duplicates = set(),0,0
    for r in seen:
        if not isinstance(r,dict) or type(r.get('step')) is not int or not isinstance(r.get('doc'),(str,int)):
            invalid += 1
            continue
        n,d = r['step'],canon(r['doc'])
        candidates = known.get(n,set())
        short = [key for key in candidates if key.rsplit(':',1)[-1]==d]
        if d not in candidates and len(short)==1:
            d=short[0]
        duplicates += (n,d) in actual
        actual.add((n,d))
    ea,aa = ({n for n,_ in pairs} for pairs in (expected,actual))
    return dict(available=True,missing_docs=sorted(expected-actual),extra_docs=sorted(actual-expected),
                missing_steps=sorted(ea-aa),extra_steps=sorted(aa-ea),invalid=invalid,duplicates=duplicates)


def dump(path, lines):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text('\n'.join(lines).rstrip()+'\n',encoding='utf-8',newline='\n')


def table(headers, rows):
    return ['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |',
            *('| '+' | '.join(esc(x) for x in row)+' |' for row in rows),'']


def rate(ok,n):
    return f'{ok}/{n} ({ok/n:.1%})' if n else '—'


def turns(parsed):
    values=parsed.get('key_turns')
    return [r for r in values if isinstance(r,dict) and type(r.get('step')) is int] if isinstance(values,list) else []


def stats_row(expected):
    return dict(n=expected,complete=0,first=0,final=0,attempts=0,length=0,attempt_lengths=0,missing=0,
                full_reasoning=0,prompt=0,completion=0,reasoning=0,reasoning_missing=0,usage_missing=0,
                elapsed=[],p1={k:Counter() for k in ('全部','短','长')},p2=Counter(),p3=0,p4_n=0,p4_ok=0,schema_ok=0)


def receipt_stats(stats, row):
    stats['complete']+=1
    stats['elapsed'].append(row['elapsed'])
    stats['full_reasoning']+=bool(row.get('reasoning_content'))
    stats['first']+=row['attempts'][0]['parsed'] is not None
    stats['final']+=row['parsed'] is not None
    stats['length']+=row.get('finish_reason')=='length'
    stats['attempts']+=len(row['attempts'])
    for attempt in row['attempts']:
        usage=attempt.get('usage') or {}
        stats['prompt']+=usage.get('prompt_tokens') or 0
        stats['completion']+=usage.get('completion_tokens') or 0
        stats['reasoning']+=attempt.get('reasoning_tokens') or 0
        stats['reasoning_missing']+=attempt.get('reasoning_tokens') is None
        stats['usage_missing']+=not usage
        stats['attempt_lengths']+=attempt.get('finish_reason')=='length'


def scan(root,partial):
    matrix=read(root/'R4_MATRIX.json')['matrix']
    gold=read(root/'GOLD_MARKER_RECEIPT.json')['cases']
    meta={'fresh':read(root/'FRESH10_INPUTS/FRESH10_INPUTS_META.json'),'orig':read(OLD/'INPUTS_20_META.json')}
    baseline=[]
    for i in (1,2):
        g=f'qwen27b_v12_pass{i}'
        baseline.append(dict(name='orig20_'+g,backend='qwen27b',version='12',cohort='orig',
                     cases={k:len(v['steps']) for k,v in meta['orig'].items()},baseline=g))
    audits={k:[] for k in ('P1','P2','P3','P4')}
    stats,deepseek,parsed_groups = {},[],{}
    for g in [*matrix,*baseline]:
        name,cohort=g['name'],g['cohort']
        r4=g['version']=='13'
        data=stats[name]=stats_row(len(g['cases']))
        parsed_groups[name]={}
        for case,n in g['cases'].items():
            relative=f'RAW/{name}/{case}.json'
            if 'baseline' in g:
                src=OLD/'RAW'/g['baseline']/f'{case}.json'
                relative='../'+src.relative_to(root.parent).as_posix()
            else:
                src=root/relative
            if not src.is_file() and partial:
                continue
            row=read(src)
            assert row['trajectory_id']==case and row['group']==g.get('baseline',name) and row['expected_steps']==n
            receipt_stats(data,row)
            if g['backend']=='deepseek':
                deepseek.extend(dict(group=name,case=case,requested=row['requested_model'], model=x.get('response_model'),
                           fingerprint=x.get('system_fingerprint'),http_status=x.get('http_status')) for x in row['attempts'])
            parsed=row.get('parsed') or {}
            mapped,coverage=steps_from(row,n)
            data['missing']+=len(coverage['missing'])
            quote_status={}
            parsed_groups[name][case]=dict(parsed=parsed,mapped=mapped,quote_status=quote_status,path=relative,cohort=cohort,
                                           version=g['version'])
            if r4:
                errors=check_r4(row.get('parsed'),n)
                data['p4_n']+=1
                data['p4_ok']+=isinstance(row.get('parsed'),dict) and not any(e.startswith('steps') for e in errors)
                data['schema_ok']+=not errors
                if errors:
                    audits['P4'].append(dict(group=name,case=case,errors=errors,coverage=coverage,path=relative))
            originals=meta[cohort][case]['steps']
            if r4 and gold[case]['eligible']:
                a=answer_comparison(parsed,gold[case],originals)
                data['p2'].update(n=1,available=a['available'],
                     **{k:len(v) if isinstance(v,list) else v for k,v in a.items() if k!='available'})
                if not a['available'] or any(v for k,v in a.items() if k!='available'):
                    audits['P2'].append(dict(group=name,case=case,**a))
            for s in originals:
                i=s['step']
                x=mapped.get(i,{})
                if r4:
                    a=quote_audit(x.get('turn'),s['after'])
                    quote_status[i]=a
                    for bucket in ('全部','长' if n>=15 else '短'):
                        data['p1'][bucket].update(n=1,present=a['present'],passed=a['passed'],quotes=len(a['quotes']),
                                                   valid_quotes=sum(a['valid']))
                    if not a['passed']:
                        audits['P1'].append(dict(group=name,case=case,step=i,turn=x.get('turn'),after=s['after'],**a))
                if isinstance(x.get('got'),str):
                    flags=unsupported(x['got'],s)
                    data['p3']+=len(flags)
                    audits['P3'].extend(dict(group=name,case=case,step=i,got=x['got'],**f) for f in flags)
    return stats,deepseek,parsed_groups,audits,meta


def write_readable(root, groups, meta, audit):
    by_case={c:{} for pool in meta.values() for c in pool}
    for name, cases in groups.items():
        if not cases:
            continue
        lines=[f'# {name}','']
        for case,row in cases.items():
            by_case[case][name]=row
            p=row['parsed']
            fields=['want','got','turn']
            columns=['#','想做什么','拿到什么','转折']
            if row['version']=='12':
                fields.append('mechanisms')
                columns.append('机制')
            lines += [f'## {case}','',f'[原始结果及思考全文](../{row["path"]})','',
                      f'答案路径　{esc(p.get("answer_path"))}','',f'关键转折　{esc(p.get("key_turns"))}','',
                      f'最终结果　{esc(p.get("final_outcome"))}','']
            n=len(meta[row['cohort']][case]['steps'])
            lines+=table(columns,([i,*[row['mapped'].get(i,{}).get(f) for f in fields]] for i in range(1,n+1)))
        dump(root/'CHAINS'/f'{name}.md',lines)
    cards=['# 关键转折人工复核','','逐项判断点出、答案路径质量和关键步定位。','']
    fabrication=['# 编造人工抽查','','至少抽查 30 步。新文档列出标题和开头 320 字符，全文见对应输入。','']
    for cohort,path in [('fresh',BLIND/'KEY_TURNS_FRESH10.md'),('orig',CARD20)]:
        text=path.read_text(encoding='utf-8-sig')
        cards += [f'## {cohort.upper()}','',text,'']
        for case in meta[cohort]:
            cases=by_case[case]
            cards += [f'### {case}','',*[l for l in text.splitlines()
                                      if l.startswith('|') and l.split('|')[1].strip().strip(chr(96))==case],'']
            cards += table(['组','答案路径','关键转折及对应步','最终结果'],
                     ([name,p.get('answer_path'),[dict(turn=t,step=row['mapped'].get(t['step'])) for t in turns(p)],
                       p.get('final_outcome')] for name,row in cases.items() for p in [row['parsed']]))
            fabrication += [f'## {case}','']
            for s in meta[cohort][case]['steps']:
                i=s['step']
                docs=[f'{d["doc"]} {d["title"]} {(d.get("text") or "")[:320]}' for d in s['docs'] if d['new']]
                fabrication += [f'### 第 {i} 步','',f'新文档摘录　{esc(docs)}','',
                                f'调用后思考原文　{esc(s["after"])}','']
                fabrication += table(['组','got','turn','P1','原始思考 JSON'],
                  ([name,m.get('got'),m.get('turn'),row['quote_status'].get(i),row['path']]
                    for name,row in cases.items() for m in [row['mapped'].get(i,{})]))
    dump(root/'KEY_TURNS_FOR_CLAUDE.md',cards)
    dump(root/'FABRICATION_SPOTCHECK_FOR_CLAUDE.md',fabrication)
    for key,path,fields in [
        ('P1','P1_QUOTE_AUDIT.md',['group','case','step','quotes','valid','turn','after']),
        ('P2','P2_ANSWER_SEEN_AUDIT.md',['group','case','available','missing_docs','extra_docs','missing_steps','extra_steps','invalid','duplicates']),
        ('P3','P3_GOT_UNSUPPORTED.md',['group','case','step','kind','token','got']),
        ('P4','P4_FORMAT_AUDIT.md',['group','case','errors','coverage','path']),
    ]:
        dump(root/path,[f'# {key} 待核','',*table(fields,([r.get(k) for k in fields] for r in audit[key]))])


def compare_passes(groups):
    result={}
    for name,cases in groups.items():
        b=name.replace('pass1','pass2')
        if '_r4_' not in name or not name.endswith('pass1') or b not in groups:
            continue
        result[name]={}
        for case,a in cases.items():
            if case not in groups[b]:
                continue
            first,second=turns(a['parsed']),turns(groups[b][case]['parsed'])
            x,y=[{(t['step'],str(t.get('kind'))) for t in ts} for ts in (first,second)]
            result[name][case]=dict(a=first,b=second,match=sorted(x&y),a_only=sorted(x-y),b_only=sorted(y-x))
    return result


def report(root,stats,deepseek,stability,audit,gold):
    gp=root/'GPU_IDLE_AFTER.json'
    gpu=read(gp) if gp.is_file() else None
    mismatch=sum(bool(r['model']) and r['model']!=r['requested'] for r in deepseek)
    models=Counter(r['model'] or '未返回' for r in deepseek)
    fingerprints=Counter(r['fingerprint'] or '未返回' for r in deepseek)
    drift=len({r['model'] for r in deepseek if r['model']})>1 or len({r['fingerprint'] for r in deepseek if r['fingerprint']})>1
    n=sum(r['complete'] for g,r in stats.items() if not g.startswith('orig20_qwen27b_v12'))
    lines=['# e2e v1.3 r4 对照','']
    if mismatch or drift:
        lines += [f'> 🔴 **DeepSeek 后端告警**　响应模型与请求名不符 {mismatch} 次。响应模型名或系统指纹漂移 {"有" if drift else "无"}。','']
    lines += [f'本轮回执 {n}/100。DeepSeek 响应模型 {dict(models)}，系统指纹 {dict(fingerprints)}。','',
              f'停服后四卡状态　{esc(gpu) if gpu else "尚无核验回执"}。','',
              '关键转折达到 24/30、原 20 条不退化、答案路径判断和至少 30 步编造抽查，由 Claude 裁定。','',
              'P1 步级通过要求本步引文逐字匹配。非空思考未引文计不通过，空思考无引文计通过，缺输出计不通过。','',
              'P2 按文档及步号记录字面差异。对作品等专名只用全称和冻结别名，对题干指向人名的答案加首词与末词匹配。','',
              '## P1 引文','']
    rows=[]
    for g,s in stats.items():
        if not s['p4_n']:
            continue
        for k,p in s['p1'].items():
            rows.append([g,k,rate(p['present'],p['n']),rate(p['passed'],p['n']),rate(p['valid_quotes'],p['quotes']),
                         '是' if p['n'] and p['passed']/p['n']>=.9 else '否'])
    lines += table(['组','分层','有引文步','通过步','逐条引文通过','步级 ≥90%'],rows)
    for g,s in stats.items():
        a,b=s['p1']['短'],s['p1']['长']
        if a['n'] and b['n']:
            gap=a['passed']/a['n']-b['passed']/b['n']
            lines.append(f'- {g} 短轨迹减长轨迹 {gap*100:+.1f} 个百分点，{"触及" if gap>=.2 else "未触及"} D7 20 点后备阈值。')
    lines += ['', '## P2–P4 与答案标记消融','']
    lines += table(['组','P2 可核/适用','P2 漏/多列步','P2 漏/多列文档','P3 待核项','P4 步格式','完整 r4 格式'],
                   ([g,f'{p["available"]}/{p["n"]}',f'{p["missing_steps"]} / {p["extra_steps"]}',
                     f'{p["missing_docs"]} / {p["extra_docs"]}',s['p3'],rate(s['p4_ok'],s['p4_n']),rate(s['schema_ok'],s['p4_n'])]
                    for g,s in stats.items() for p in [s['p2']]))
    lines += table(['FRESH10 消融','P1 步通过','P2 漏/多列步','P3 待核项','P4 严格格式'],
                   ([g,rate(p['passed'],p['n']),f'{s["p2"]["missing_steps"]} / {s["p2"]["extra_steps"]}',
                     s['p3'],rate(s['p4_ok'],s['p4_n'])]
                    for k in ('marked','unmarked') for g in [f'fresh10_qwen27b_r4_{k}_pass1']
                    for s in [stats[g]] for p in [s['p1']['全部']]))
    lines += ['## 两遍关键转折逐项并排','','相同步号与 kind 用于定位。关键转折是否相同及是否命中，按原文人工判断。','']
    for g,cases in stability.items():
        lines += [f'### {g}','',*table(['轨迹','a 遍','b 遍','同一步同一类别','仅 a','仅 b'],
                   ([case,r['a'],r['b'],r['match'],r['a_only'],r['b_only']] for case,r in cases.items()))]
    lines += ['## 推理回执','']
    lines += table(['组','回执/计划/尝试','均值 / 中位秒','输入 / 输出 / 思考 token','思考 token 缺计','JSON 首次 / 最终',
                    '截断 / 漏步','思考全文'],
                   ([g,f'{s["complete"]}/{s["n"]}/{s["attempts"]}',
                     f'{mean(s["elapsed"]):.1f} / {median(s["elapsed"]):.1f}' if s['elapsed'] else '—',
                     f'{s["prompt"]:,} / {s["completion"]:,} / {s["reasoning"]:,}',s['reasoning_missing'],
                     f'{rate(s["first"],s["complete"])} / {rate(s["final"],s["complete"])}',
                     f'{s["length"]} / {s["missing"]}',f'{s["full_reasoning"]}/{s["complete"]}'] for g,s in stats.items()))
    lines += ['[P1](P1_QUOTE_AUDIT.md) · [P2](P2_ANSWER_SEEN_AUDIT.md) · [P3](P3_GOT_UNSUPPORTED.md) · [P4](P4_FORMAT_AUDIT.md)',
              '', '[关键转折](KEY_TURNS_FOR_CLAUDE.md) · [编造抽查](FABRICATION_SPOTCHECK_FOR_CLAUDE.md) · [答案标记](GOLD_MARKER_RECEIPT.json)']
    dump(root/'REPORT_V13_R4.md',lines)
    write(root/'REPORT_V13_R4.json',dict(groups=stats,deepseek_models=models,deepseek_fingerprints=fingerprints,
          deepseek_calls=deepseek,mismatch=mismatch,drift=drift,gpu=gpu,stability=stability,audit=audit,
          marker_counts=Counter(x['decision'] for x in gold.values()),new_receipts=n,human_review='pending'))


def main(partial=False):
    stats,deepseek,groups,audit,meta=scan(ROOT,partial)
    write_readable(ROOT,groups,meta,audit)
    gold=read(ROOT/'GOLD_MARKER_RECEIPT.json')['cases']
    report(ROOT,stats,deepseek,compare_passes(groups),audit,gold)


if __name__=='__main__':
    import sys
    main('--partial' in sys.argv)
