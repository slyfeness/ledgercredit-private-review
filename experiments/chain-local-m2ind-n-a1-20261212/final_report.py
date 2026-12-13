"""Generate the comparison report and an allowlisted result archive."""
import tarfile
from design import ROOT as p, read, sha, write
r=read(p/'RESULTS.json')
gpu=read(p/'runtime/GPU_IDLE_M2IND_SERVICE.json')
assert gpu['four_idle'] and gpu['model_stopped'] and gpu['exit_code']==0
write(p/'GPU_IDLE.json',dict(job=gpu['allocation'],step=gpu['step'],four_idle=True,idle_mib=[int(x[3]) for x in gpu['hardware']]))
names=['M2IND','A0','A1-C3','A1-C4','COMBINED']
titles=['M2IND 原版','A0','A1-C3','A1-C4','组合版']
lines=['# M2IND-N 专属提示词对照','',
'NEW20C 开发集 20 条，各跑两遍，每遍 173 步。C3 和 C4 分别替换专属提示词，原公共指令、输入片段、需求、输出字段及解析器沿用 A0。组合版直接组装。新版公共指令、C1、C2 只归档。','',
'已核验基线 [M2IND](https://github.com/slyfeness/ledgercredit-private-review/commit/9309ae3046bd79bfaa4293211eebf1056277d351) 与 [A0](https://github.com/slyfeness/ledgercredit-private-review/commit/2c54d6477eb563ffa7bde5d6211e3684055af842)。所有正式请求的模板均以空且已闭合的思考块起始。工程样例各 1 次，另存回执。','',
'## 主对照','',
'语义统计覆盖报告中的定点样本。整体精确率、忠实度与独立集效果仍待复核。完整方案 token 由实际回执合成，计入重试。完整墙钟估计将总请求时间按 A0 实测并发折算，包含调度近似。','']
def tab(head, rows):
    lines.extend(['|'+'|'.join(head)+'|','|'+'|'.join(['---']*len(head))+'|'])
    lines.extend('|'+'|'.join(map(str,row))+'|' for row in rows)
    lines.append('')
manual={}
for c in (3,4):
    manual[c]=[]
    for line in (p/f'MANUAL_C{c}.tsv').read_text().splitlines():
        tid,k,col,old,a0,new,why=line.split('|',6)
        assert int(col)==c and all(len(pair)==2 and set(pair)<=set('1mxp?') for pair in (old,a0,new))
        manual[c].append(dict(tid=tid,step=int(k),labels=dict(zip(('M2IND','A0',f'A1-C{c}'),(old,a0,new))),why=why))
write(p/'SEMANTIC_SAMPLE.json',manual)
def sample(c,name,both=False):
    arm=f'A1-C{c}'
    source=name if name in ('A0','M2IND',arm) else arm if name=='COMBINED' else 'A0'
    pairs=[x['labels'][source] for x in manual[c] if all('?' not in v for v in x['labels'].values())]
    if not pairs:return '待核'
    if both:return f"{sum(v=='11' for v in pairs)}/{len(pairs)}"
    return '、'.join(f"{sum(v[i]=='1' for v in pairs)}/{len(pairs)}" for i in (0,1))
stats=[]
for c in (3,4):
    stats+= [[f'C{c} 定点召回（一遍、二遍）',*[sample(c,n) for n in names]],
            [f'C{c} 同一命题两遍完整正确',*[sample(c,n,True) for n in names]],
            [f'C{c} 全量精确率',*['待逐项复核']*5]]
    for key, label in [('parsed','按字段解析'),('records','账本记录')]:
        stats.append([f'C{c} {label}',*[sum(r[n]['by_pass'][ps][str(c)].get(key,0) for ps in ('pass1','pass2')) for n in names]])
stats.append(['全量语义忠实度',*['待逐项复核']*5])
for key,title in [('calls','调用'),('attempts','请求含重试'),('input','输入 token'),('output','输出 token'),('body_tokens','正文 token'),('thinking_tokens','思考 token'),('retries','重试'),('truncated','截断')]:
    stats.append([f'完整方案{title}',*[f"{r[n]['full'].get(key,0):,}" for n in names]])
    if key in ('calls','input','output'):stats.append([f'本轮新增{title}',*[f"{r[n]['added'].get(key,0):,}" for n in names]])
stats += [['新增墙钟（秒）',*[f"{r[n]['new_wall']:.2f}" if n in ('A1-C3','A1-C4') else '0' for n in names]],
          ['完整墙钟（秒）',*[f"{r[n]['full_wall']:.2f}"+(' 估计' if n.startswith('A1') or n=='COMBINED' else ' 实测') for n in names]]]
tab(['指标',*titles],stats)
lines += [f"实际两列新增推理合计 {r['COMBINED']['new_wall']:.2f} 秒。组合版是同一批回执的派生产物。",'','## 逐遍结构核对','',
          '引文按字面、规范化与近似分别给出。省略号片段的匹配仅用于定位格式差异。','']
rows=[]
for n,title in zip(names,titles):
    for ps in ('pass1','pass2'):
        for c in (3,4):
            v=r[n]['by_pass'][ps][str(c)]
            rows.append([title,ps,c,*[v.get(k,0) for k in ('records','parsed','unknown_need','literal','exact','near','unmatched','quote_field_missing_or_short','ellipsis_fragments_found')]])
tab(['方案','遍次','列','记录','解析','需求未明确','逐字','规范化','近似','未匹配','无可核引文','疑似省略拼接'],rows)
lines+=['## 离线解析修复','',
'旧解析器只把 Markdown 标题用作分隔，丢弃标题中的文档编号。离线修复仅把能与本次送达文档逐字匹配的编号转换为字段。下一行已有显式编号时维持原解析。统计限于受影响的轨迹和遍次。','']
tab(['方案','受影响轨迹遍数','修复标题','原记录','重建记录','原无编号','重建无编号'],
    [[title,*[r[n]['parser_patch'].get(k,0) for k in ('affected_tracks','headings','old_records','new_records','old_missing_doc','new_missing_doc')]] for n,title in zip(names,titles)])
x=r['A0']['ending']
lines+=['## 第四列生成边界','',
f"两遍累计 {x.get('final_cases',0)} 个已提交的末步，正式作答全文逐字出现在思考中 {x.get('answer_already_in_thought_literal',0)} 处，两段全文相同 {x.get('thought_equals_answer',0)} 处。请求分别标记思考和正式作答。账本使用基线的末步位置说明，逐条引用边界另见结构数据。",'',
'## 逐项核对','',
'以参考链选取命题并回查原片段。1 为完整正确，p 为缺重要限定，m 为原始输出遗漏，x 为存在冲突表述，? 为待复核。每格先第一遍后第二遍。','']
for c in (3,4):
    tab(['轨迹/步','原版','A0',f'A1-C{c}','复核结果'],
        [[f"new20c_{a['tid']}/s{a['step']}",a['labels']['M2IND'],a['labels']['A0'],a['labels'][f'A1-C{c}'],a['why']] for a in manual[c]])
lines+=['## 失败机制','',
'- **单一条件挤掉反证。** 06 s1 的新版第二遍保留子女关系，却漏掉同篇文档的出生年。错误始于筛选，账本无法补回未生成的命题。',
'- **需求归属改写材料含义。** 07 s1 的 A0 第二遍正确抄录 1940 年，却标成符合 1930 年代。新版在该点消除了矛盾。',
'- **表述意图与采用混用。** 认知字段要保留猜测、引用、排除、修正及未解问题，单写候选或最后结论会丢失时序。',
'- **引用和账本解析可分别出错。** 非连续摘录及省略可能降低匹配率。Markdown 标题丢编号是程序问题，使用同一原始响应即可复现和修复。','',
'## 独立样本','',
'模型调用前冻结 NEW20B 20 条。按题号、轨迹 ID、题目哈希与原始轨迹哈希和 NEW20C 校验零交集。历史 R4.5 盲评评估整链，缺少本次独立列输入所需的冻结需求清单和逐命题参考标注。完成了独立样本封存，未运行独立集推理或泛化验收。','',
'## 产物','',
'- [逐轨迹用量和结构明细](RESULTS.json) · [新增异常](FAILED_ATTEMPTS.json) · [独立样本](VALIDATION_MANIFEST.json) · [验收规则](SEMANTIC_PROTOCOL.md)',
'- [A1-C3 两遍](DERIVED/A1-C3/CHAINS/) · [A1-C4 两遍](DERIVED/A1-C4/CHAINS/) · [组合版两遍](DERIVED/COMBINED/CHAINS/) · [离线重建](OFFLINE_PARSER_PATCH/)',
'- [C3 原始请求及响应](C3/RAW_M2IND/) · [C4 原始请求及响应](C4/RAW_M2IND/) · [四卡回执](GPU_IDLE.json)','']
(p/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
files=set('INSTRUCTION.md JOBS.jsonl PREPARED.json BUDGETS.json SMOKES.json FREEZE.json SEMANTIC_PROTOCOL.md VALIDATION_MANIFEST.json GPU_IDLE.json REPORT.md RESULTS.json FAILED_ATTEMPTS.json SEMANTIC_SAMPLE.json REFERENCE_COVERAGE.json SEMANTIC_REVIEW_COVERAGE.json MANUAL_C3.tsv MANUAL_C4.tsv AUDIT_ANCHORS.tsv SEMANTIC_ANNOTATION_TEMPLATE.tsv'.split())
files.update(f.name for f in p.glob('PROMPT_*.md'))
files.update('assemble.py design.py drive_a1.py parser_patch.py review_packet.py m2ind.py narr44.py request_m2ind.py run_m2ind.py service_backend_m2ind.py stage_chain.py test_design.py test_m2ind.py test_parser_patch.py final_report.py'.split())
files.update(f'NEEDS_REF/{f.name}' for f in (p/'NEEDS_REF').glob('*.json'))
for folder in ('C3','C4','DERIVED','OFFLINE_PARSER_PATCH','DIAGNOSTICS'):
    files.update(str(f.relative_to(p)) for f in (p/folder).rglob('*') if f.is_file())
for d,expected in [('C3',346),('C4',336)]:
    assert len(list((p/d/'RAW_M2IND').rglob('*.json')))==expected
for n in names[2:]:
    for ps in ('pass1','pass2'):
        assert len(list((p/'DERIVED'/n/'CHAINS'/ps).glob('*.md')))==20
        assert len(list((p/'DERIVED'/n/'LEDGERS'/ps).glob('*.json')))==20
assert all((p/f).is_file() and not (p/f).is_symlink() and (p/f).stat().st_size>0 for f in files)
(p/'SHA256SUMS').write_text(''.join(sha(p/f)+'  '+f+'\n' for f in sorted(files)),encoding='utf-8')
with tarfile.open(p/'DEV.tar','w') as a:
    for f in sorted(files|{'SHA256SUMS'}):a.add(p/f,arcname=f,recursive=False)
print('SEALED',len(files)+1,(p/'DEV.tar').stat().st_size)

