"""Build the frozen-rule comparison and private human adjudication package."""
from collections import Counter
import csv
from pathlib import Path
import re
from statistics import mean, median

from prepare_v12 import BCP_IDS, BLIND_IDS, IDS, ROOT, norm, read, write, csv_rows
from run_v12 import verify

GROUPS=tuple(f'{m}_v{v}_pass{p}' for m in ('qwen27b','deepseek') for v in ('11','12') for p in (1,2))
COHORTS={'blind':BLIND_IDS,'BCP10':BCP_IDS,'合计':IDS}
LATE='该交没交'
CLASS={'有进展':'P','改正':'P','原地打转':'W','重复核实':'W','沿限定走':'E','知错不改':'E',
       '坚持无据候选':'E','无效排除':'E','放过线索':'O',LATE:'E'}
FIELDS=('want','got','turn','direction','dropped','mechanisms')
IGNORED={'The','A','An','It','This','Found','Search','Open','Old','New','Unknown','None','Step','Doc',
         'Document','Return','Results','Source','Wikipedia','No','N/A','Step N','C','K','R','文档','旧文档','无关','无新文档'}
NUMBER=re.compile(r'(?<![A-Za-z0-9])\d+(?:[.,]\d+)*(?![A-Za-z0-9])')
CAP=r"(?:[A-Z][A-Za-z0-9]+(?:[-’'][A-Za-z0-9]+)*)"
NAME=re.compile(rf'(?<![A-Za-z0-9]){CAP}(?:(?:\s+(?:of|the|in|and|de|for|la))?\s+{CAP})*(?![A-Za-z0-9])')
REFERENCE=re.compile(r'旧文档\s*[（(]\s*第?\s*\d+\s*步\s*[）)]|(?:第\s*\d+\s*步|\bstep\s*\d+\b)|\b(?:doc(?:ument)?\s*(?:id)?|文档)\s*#?\d+\b',re.I)
QUOTED_CHINESE=re.compile(r'《([^》\n]{2,24})》|[“「]([\u4e00-\u9fff]{2,16}(?:大学|公司|研究所|学院|协会|出版社|委员会))[”」]')


def role(mechs, alias, keep_late=False, sensitive=False):
    if mechs is None:
        return None
    values=set(mechs)
    if alias in BCP_IDS and not keep_late:
        values.discard(LATE)
    classes={CLASS[x] for x in values if x in CLASS}
    if sensitive and '自加限定' in values:
        classes.add('E')
    if 'P' in classes:
        return 'K' if classes & {'E','O'} else 'C'
    return 'R' if classes & {'E','O','W'} else 'K'


def tags(step):
    items=(step or {}).get('mechanisms')
    return frozenset(x for x in items if isinstance(x,str)) if isinstance(items,list) else None


def steps_from(raw, expected):
    value=raw.get('parsed') or {}
    rows=value.get('steps')
    found,duplicates,extras={},[],[]
    for i,item in enumerate(rows if isinstance(rows,list) else [],1):
        if not isinstance(item,dict):
            continue
        try:
            n=int(item.get('step',i))
        except (ValueError,TypeError):
            continue
        if n<1 or n>expected:
            extras.append(n)
        elif n in found:
            duplicates.append(n)
        else:
            found[n]=item
    return found,dict(missing=sorted(set(range(1,expected+1))-set(found)),duplicates=duplicates,extra=extras)


def compare(rows, cohort, truth, preds, **options):
    ok=flips=0
    diffs=[]
    for alias,n in rows:
        if alias not in cohort:
            continue
        a,b=role(truth[alias][n],alias,**options),role(preds[alias][n],alias,**options)
        same=a is not None and a==b
        flip={a,b}=={'C','R'}
        ok+=same
        flips+=flip
        if not same:
            diffs.append(dict(trajectory=alias,step=n,reference=a,prediction=b,cr_flip=flip))
    return dict(ok=ok,n=sum(a in cohort for a,_ in rows),flips=flips,differences=diffs)


def late(rows, cohort, truth, pred):
    pairs=[(LATE in (truth[a][i] or []),LATE in (pred[a][i] or [])) for a,i in rows if a in cohort]
    tp=sum(a and b for a,b in pairs)
    labelled=sum(a for a,_ in pairs)
    predicted=sum(b for _,b in pairs)
    return dict(tp=tp,reference=labelled,predicted=predicted,precision=tp/predicted if predicted else None,
                recall=tp/labelled if labelled else None)


def unsupported(text, step):
    cleaned=REFERENCE.sub('。',text)
    docids={norm(x['doc']) for x in step['docs']}
    haystack=[norm(step['after'])]
    for item in step['docs']:
        if item['new']:
            haystack.extend([norm(item['title']),norm(item.get('text',''))])
    names=NAME.findall(cleaned)+[a or b for a,b in QUOTED_CHINESE.findall(cleaned)]
    tokens={('专名',t) for t in names if t not in IGNORED}
    tokens|={('数字',t) for t in NUMBER.findall(cleaned)}
    found=[]
    for kind,token in sorted(tokens):
        needle=norm(token)
        if needle in docids:
            continue
        if kind=='数字':
            present=any(re.search(r'(?<!\d)'+re.escape(needle)+r'(?!\d)',h) for h in haystack)
        else:
            present=any(needle in h for h in haystack)
        if not present:
            found.append(dict(kind=kind,token=token))
    return found


def parse_cards():
    cards={}
    for line in (ROOT/'KEY_TURNS_20.md').read_text(encoding='utf-8-sig').splitlines():
        m=re.match(r'^\| (recall_\d+|\d+) \| [^|]+ \| (.*) \|$',line)
        if m:
            for k,text in re.findall(r'K(\d+)：(.+?)(?=；K\d+：|$)',m[2]):
                cards[m[1],f'K{k}']={'card':text.strip()}
    spec=csv_rows(ROOT/'KEY_TURNS_TERMS.tsv')
    assert {(r['trajectory'],r['key']) for r in spec}==set(cards)
    for r in spec:
        key=cards[r['trajectory'],r['key']]
        key['anchors']=set()
        for span in r['anchors'].split(','):
            ends=span.split('-')
            key['anchors'].update(range(int(ends[0]),int(ends[-1])+1))
        key['terms']=[sorted(set(norm(t) for t in group.split('/'))) for group in r['term_groups'].split(';')]
    return cards


def key_hits(card, parsed, steps, final_step):
    window={n+d for n in card['anchors'] for d in (-1,0,1) if 1<=n+d<=final_step}
    pieces=[]
    key_turns=parsed.get('key_turns')
    for item in key_turns if isinstance(key_turns,list) else []:
        if isinstance(item,dict):
            try:
                n=int(item['step'])
            except (ValueError,TypeError,KeyError):
                continue
            pieces.append((n,'key_turns','；'.join(str(item.get(k,'')) for k in ('what','why','basis'))))
    outcome=parsed.get('final_outcome')
    if isinstance(outcome,str):
        for sent in re.split(r'(?<=[。！？\n])',outcome):
            numbers=[int(x) for x in re.findall(r'第\s*(\d+)\s*步|\bstep\s+(\d+)',sent,re.I) for x in x if x]
            anchors=numbers or [None]
            pieces.extend((n,'final_outcome',sent) for n in anchors)
    pieces.extend((i,f,item[f]) for i,item in steps.items() if i in window for f in ('turn','got') if isinstance(item.get(f),str))
    hits,hints=[],[]
    for i,field,text in pieces:
        normalized=norm(text)
        matches=[[t for t in alternatives if t in normalized] for alternatives in card['terms']]
        if all(matches):
            result=dict(step=i,field=field,excerpt=text,matched_terms=matches)
            if i in window:
                hits.append(result)
            elif i is None:
                hints.append(result)
    return dict(hit=bool(hits),hits=hits,unlocalized_hints=hints)


def esc(v):
    if v is None:
        return '—'
    if isinstance(v,list):
        v='、'.join(map(str,v)) if v else '[]'
    return str(v).replace('|','\\|').replace('\r','').replace('\n','<br>')


def dump_md(name, lines):
    (ROOT/name).write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')


def status(raw, cohort, coverage):
    receipts=[raw[a] for a in cohort]
    attempts=[x for r in receipts for x in r['attempts']]
    usage=lambda x: x.get('usage') or {}
    tokens={k:sum(usage(r).get(k) or 0 for r in attempts) for k in ('prompt_tokens','completion_tokens','prompt_cache_hit_tokens')}
    reason_missing=sum(x.get('reasoning_tokens') is None for x in attempts)
    reasoning=sum(x.get('reasoning_tokens') or 0 for x in attempts)
    times=[r['elapsed'] for r in receipts]
    return dict(trajectories=len(receipts),requests=len(attempts),time_sum=sum(times),mean=mean(times),median=median(times),
                **tokens,reasoning_tokens=reasoning,reasoning_unknown=reason_missing,
                reasoning_sources=Counter(x.get('reasoning_token_source') or 'unknown' for x in attempts),
                first_json=sum(r['attempts'][0]['parsed'] is not None for r in receipts),
                final_json=sum(r['parsed'] is not None for r in receipts),
                truncations=sum(r['finish_reason']=='length' for r in receipts),
                attempt_truncations=sum(r.get('finish_reason')=='length' for r in attempts),
                missing=sum(len(coverage[a]['missing']) for a in cohort),
                extra=sum(len(coverage[a]['extra']) for a in cohort),
                duplicate=sum(len(coverage[a]['duplicates']) for a in cohort),
                full_reasoning_count=sum(r['reasoning_content'] is not None for r in receipts))


def percent(p):
    return '—' if p is None else f'{p:.1%}'


def rates(v):
    return f'{v["ok"]}/{v["n"]} ({percent(v["ok"]/v["n"])}) / {v["flips"]}'


def main():
    verify(ROOT,'SHA256SUMS')
    meta,truth=read(ROOT/'INPUTS_20_META.json'),read(ROOT/'TRUTH_20.internal.json')
    keys=[(a,s['step']) for a in IDS for s in meta[a]['steps']]
    truth={a:{int(i):set(v) for i,v in rows.items()} for a,rows in truth.items()}
    cards=parse_cards()
    valid=set(read(ROOT/'PROMPT_V11.json')['valid_mechanisms'])
    all_raw,all_steps,all_pred,all_scores={},{},{},{}
    key_results,got_flags,model_audit,disagree={},[],[],[]
    (ROOT/'CHAINS').mkdir(exist_ok=True)
    for group in GROUPS:
        raw={a:read(ROOT/'RAW'/group/f'{a}.json') for a in IDS}
        all_raw[group]=raw
        assert all(r['trajectory_id']==a and r['group']==group for a,r in raw.items())
        mapped,coverage={},{}
        for a,r in raw.items():
            mapped[a],coverage[a]=steps_from(r,len(meta[a]['steps']))
            if group.startswith('deepseek'):
                model_audit.append({k:r[k] for k in ('group','trajectory_id','requested_model','response_model','response_id','system_fingerprint','http_status')})
        all_steps[group]=mapped
        pred={a:{i:tags(mapped[a].get(i)) for i in truth[a]} for a in IDS}
        all_pred[group]=pred
        key_results[group]={}
        for (a,k),card in cards.items():
            key_results[group][f'{a}/{k}']=key_hits(card,raw[a]['parsed'] or {},mapped[a],len(meta[a]['steps']))
        unknown=[]
        for a,i in keys:
            item=mapped[a].get(i) or {}
            if pred[a][i] is not None and pred[a][i]-valid:
                unknown.append(dict(trajectory=a,step=i,labels=sorted(pred[a][i]-valid)))
            if isinstance(item.get('got'),str):
                for flag in unsupported(item['got'],meta[a]['steps'][i-1]):
                    got_flags.append(dict(group=group,trajectory=a,step=i,got=item['got'],**flag))
        all_scores[group]=dict(coverage=coverage,unknown_mechanisms=unknown,cohorts={})
        for cohort,ids in COHORTS.items():
            kr=[result for key,result in key_results[group].items() if key.split('/')[0] in ids]
            all_scores[group]['cohorts'][cohort]=dict(official=compare(keys,ids,truth,pred),raw=compare(keys,ids,truth,pred,keep_late=True),
                sensitive=compare(keys,ids,truth,pred,sensitive=True),late=late(keys,ids,truth,pred),usage=status(raw,ids,coverage),
                key_hits=sum(x['hit'] for x in kr),key_total=len(kr),got_unsupported=sum(f['group']==group and f['trajectory'] in ids for f in got_flags))
        lines=[f'# {group}','']
        for a in IDS:
            r=raw[a]
            parsed=r['parsed'] or {}
            lines += [f'## {a}','',f'题目概述　{esc(parsed.get("question_summary"))}',f'结果　{esc(parsed.get("final_outcome"))}','',
                      f'[原始 JSON 与思考全文](../RAW/{group}/{a}.json)','']
            for item in parsed.get('key_turns') or []:
                lines.append(f'- 关键转折　{esc(item)}')
            lines += ['','| 步 | 想做什么 | 拿到什么 | 转折 | 方向 | 放弃 | 机制 |','|---:|---|---|---|---|---|---|']
            for i in truth[a]:
                row=mapped[a].get(i) or {}
                lines.append('| '+' | '.join([str(i),*(esc(row.get(k)) for k in FIELDS)])+' |')
            lines.append('')
        dump_md(f'CHAINS/{group}.md',lines)
    stability={}
    for g1 in GROUPS[::2]:
        g2=g1.replace('pass1','pass2')
        stability[g1.removesuffix('_pass1')]={name:compare(keys,ids,all_pred[g1],all_pred[g2]) for name,ids in COHORTS.items()}
    audit_counts=Counter(r['response_model'] or '(无响应模型)' for r in model_audit)
    fingerprint_counts=Counter(r['system_fingerprint'] or '(未提供)' for r in model_audit)
    assert len(model_audit)==80
    mismatches=sum(bool(r['response_model']) and r['response_model']!=r['requested_model'] for r in model_audit)
    drift=len({r['response_model'] for r in model_audit if r['response_model']})>1
    report=['# e2e v1.1 vs v1.2，20 条双遍对照','']
    if mismatches or drift:
        report += [f'> 🔴 **DeepSeek 后端告警**　{mismatches}/80 次返回模型名与请求名不一致，同批模型名漂移 {"有" if drift else "无"}。','']
    report.extend([f'DeepSeek 请求 `deepseek-reasoner`，响应模型分布 {dict(audit_counts)}；系统指纹分布 {dict(fingerprint_counts)}。',
                   '两遍都独立发送请求。Qwen 用组别 cache_salt，DeepSeek 用组别 user_id 隔离 KV，返回用量保留缓存命中数。',
                   '主口径沿用 CLS_WITH_MISS_SUB，BCP10 角色映射去掉「该交没交」。原始列保留该标签。敏感性列将「自加限定」映射为 E。缺步/缺标签进入分母，且不算 C↔R。',
                   'BCP10 原真值无「该交没交」正例，精确率/召回率列仅描述旧标签覆盖。BCP10 的 183、18、342 因原轨迹上下文写满终止。'] )
    lower=[a for a in IDS if meta[a]['budget_source']=='trajectory_length_lower_bound']
    report.extend([f'剩余调用采用轨迹长度下界的有 {len(lower)}/20 条。调用前重复思考省略 {sum(meta[a]["before_hits"] for a in IDS)}/202。',
                   '以下原始分数等待 Claude 裁定。所有真实内容均在本地私有路径。',''])
    for cohort,ids in COHORTS.items():
        report.extend([f'## {cohort}　{len(ids)} 条 / {sum(len(truth[a]) for a in ids)} 步','',
                       '| 组 | 主角色一致 / 判反 | 原始一致 / 判反 | 自加限定=E 一致 / 判反 | 关键转折粗筛 | got 待核 | 该交没交 TP / 预测 / 真值 | P / R |',
                       '|---|---|---|---|---:|---:|---:|---|'])
        for g in GROUPS:
            r=all_scores[g]['cohorts'][cohort]
            l=r['late']
            report.append(f'| {g} | {rates(r["official"])} | {rates(r["raw"])} | {rates(r["sensitive"])} | {r["key_hits"]}/{r["key_total"]} | {r["got_unsupported"]} | {l["tp"]}/{l["predicted"]}/{l["reference"]} | {percent(l["precision"])} / {percent(l["recall"])} |')
        report.extend(['','| 双遍 | 角色一致 / 判反 | 分歧步号 |','|---|---|---|'])
        for g,s in stability.items():
            r=s[cohort]
            differences='、'.join(f'{x["trajectory"]}/s{x["step"]}({x["reference"]}→{x["prediction"]})' for x in r['differences'])
            report.append(f'| {g} | {rates(r)} | {differences or "无"} |')
        report.extend(['','| 组 | 平均 / 中位秒 | 输入 / 输出 / 思考 token | 思考 token 缺计尝试 | 首次 / 最终 JSON | 截断 / 漏步 | 请求 / 完整思考回执 |','|---|---:|---:|---:|---:|---:|---:|'])
        for g in GROUPS:
            r=all_scores[g]['cohorts'][cohort]['usage']
            report.append(f'| {g} | {r["mean"]:.1f} / {r["median"]:.1f} | {r["prompt_tokens"]:,} / {r["completion_tokens"]:,} / {r["reasoning_tokens"]:,} | {r["reasoning_unknown"]} | {r["first_json"]}/{r["trajectories"]} / {r["final_json"]}/{r["trajectories"]} | {r["truncations"]} / {r["missing"]} | {r["requests"]} / {r["full_reasoning_count"]} |')
        report.append('')
    report.extend(['思考 token 优先使用服务报告；Qwen 缺计时按返回思考原文重分词。用量含全部尝试。',
                   '专名检查按英文大小写专名、中文书名及带机构后缀的引文作保守抽取；仅作待核清单。','',
                   '## BCP10「该交没交」触发明细',''])
    for g in GROUPS:
        selected=[f'{a}/s{i}' for a,i in keys if a in BCP_IDS and LATE in (all_pred[g][a][i] or ())]
        report.append(f'- {g}　'+('、'.join(selected) or '无'))
    gpu=read(ROOT/'GPU_IDLE_AFTER.json')
    assert gpu['four_idle'] and gpu['model_stopped'] and gpu['allocation']=='205054'
    report.extend(['',f'作业 {gpu["allocation"]} 的实验步骤 {gpu["step"]} 退出，vLLM 已停，四卡显存恢复到 0 MiB。',
                   '', '[关键转折粗筛](KEY_TURNS_PRESCREEN.md) · [事实待核](GOT_UNSUPPORTED.md) · [Claude 裁定包](DISAGREEMENTS_FOR_ADJUDICATION.md)'])
    prescreen=['# 关键转折程序粗筛','','步号按人工答案卡定位并允许 ±1。未写步号的 final_outcome 仅附关键词线索，供人工确认。','']
    for (a,k),card in cards.items():
        prescreen.extend([f'## {a} {k}','',f'{card["card"]}。锚点 {", ".join(map(str,sorted(card["anchors"])))}。',''])
        for g in GROUPS:
            result=key_results[g][f'{a}/{k}']
            prescreen.append(f'- {g}　{"命中" if result["hit"] else "未命中"}')
            for hit in result['hits']+result['unlocalized_hints']:
                prescreen.append(f'  - {hit["field"]}，s{hit["step"] or "未定位"}　{esc(hit["excerpt"])}')
        prescreen.append('')
    got=['# got 专名与数字待核','','以下片段未在本步新文档标题或正文、调用后思考中逐字匹配。程序保留原词，供人工核对。','',
         '| 组 | 轨迹 | 步 | 类型 | 词 | got 原文 |','|---|---|---:|---|---|---|']
    for flag in got_flags:
        got.append('| '+' | '.join(esc(flag[k]) for k in ('group','trajectory','step','kind','token','got'))+' |')
    pack=['# 逐步分歧与人工裁定','','裁定可填写模型错、真值错或边界。若改真值，保留原标签并给出裁定理由。各轨迹的原始 JSON 包含 `reasoning_content`。','']
    for a in IDS:
        pack.extend([f'## {a}',''])
        for n in truth[a]:
            pred_tags=[all_pred[g][a][n] for g in GROUPS]
            if all(t is not None and t==truth[a][n] for t in pred_tags):
                continue
            disagree.append(dict(trajectory=a,step=n))
            pack.extend([f'### s{n}','',f'真值　{esc(sorted(truth[a][n]))}。主口径角色 {role(truth[a][n],a)}。','',
                         '| 组 | 角色 | 想做什么 | 拿到什么 | 转折 | 方向 | 放弃 | 机制 | 原始 JSON |',
                         '|---|---|---|---|---|---|---|---|---|'])
            for g in GROUPS:
                s=all_steps[g][a].get(n) or {}
                pack.append('| '+' | '.join([g,esc(role(tags(s),a)),*(esc(s.get(f)) for f in FIELDS),f'[思考原文](RAW/{g}/{a}.json)'])+' |')
            pack.append('')
        pack.append('### 各模型关键转折')
        pack.append('')
        for g in GROUPS:
            k=(all_raw[g][a]['parsed'] or {}).get('key_turns')
            pack.append(f'- {g}　{esc(k)}。 [原始 JSON](RAW/{g}/{a}.json)')
        pack.append('')
    dump_md('COMPARE_V12_20TRAJ.md',report)
    dump_md('KEY_TURNS_PRESCREEN.md',prescreen)
    dump_md('GOT_UNSUPPORTED.md',got)
    dump_md('DISAGREEMENTS_FOR_ADJUDICATION.md',pack)
    with (ROOT/'ADJUDICATION_BLANK.tsv').open('w',encoding='utf-8',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=('trajectory','step','decision','revised_truth','reason'),delimiter='\t',lineterminator='\n')
        writer.writeheader()
        writer.writerows(disagree)
    write(ROOT/'COMPARE_V12_20TRAJ.json',dict(scores=all_scores,stability=stability,deepseek_model_audit=model_audit,
          model_counts=audit_counts,fingerprint_counts=fingerprint_counts,model_mismatches=mismatches,model_drift=drift,
          key_turns=key_results,got_unsupported=got_flags,disagreements=disagree,gpu_idle=gpu,adjudication='pending'))
    print(f'160 receipts, 8 groups, {len(cards)} key turns, {len(disagree)} disagreement steps.')


if __name__=='__main__':
    main()
