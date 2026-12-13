from pathlib import Path as P
from collections import Counter
from datetime import datetime,timezone
import re,json
from service_backend_m2ind import read,write,digest
cost=read(P('COST.json'))
seal=read(P('SEAL.json'))
src=read(P('INPUT_HASHES.json'))
if not P('GPU_IDLE.json').exists():
    write(P('GPU_IDLE.json'),read(P('runtime/GPU_IDLE_M2IND_SERVICE.json')))
gpu=read(P('GPU_IDLE.json'))
assert gpu['four_idle'] and gpu['model_stopped'] and gpu['exit_code']==0 and gpu['step']==cost['step']
review=read(P('LABELS.json'))
rows=review['judgments']
miss=review['missing_or_implicit']
pairs=sorted((k[-2:],k) for k in cost['requests'])
links={}
def link(i,n):
    return f'[L{n}](OUTPUTS/new20c_{i}.md#L{n})'
covered={}
for i,k in pairs:
    raw=read(P(f'RAW/{k}.json'))
    req=raw['request']
    assert req['temperature']==.6 and req['top_p']==.95 and req['model']==cost['model']
    assert raw['start']>seal['at'] and raw['raw_response']['choices'][0]['finish_reason']=='stop'
    lines=P(f'OUTPUTS/{k}.md').read_text().splitlines()
    actual={j for j,x in enumerate(lines,1) if x.startswith('|') and x.split('|')[1].strip() not in ('Stage / Final','发生位置','信息需求') and not x.startswith('|---')}
    labeled={z['line'] for z in rows if z['id']==i}
    assert actual==labeled,(i,actual-labeled,labeled-actual)
    covered[i]=len(actual)
    for z in rows:
        if z['id']!=i:continue
        cells=lines[z['line']-1].split('|')
        z['source_row']=lines[z['line']-1]
        z['location']=cells[1 if z['kind']!='状态' else 3].strip()
        if z['kind'] not in ['状态','转折']:assert z['kind'] in cells[2]
        if z['ref']!='-':
            assert z['ref'] not in links
            links[z['ref']]=z
before=P('REFERENCE/BEFORE.md').read_text()
refs=re.findall(r'(?<!\w)(?:01|02|05|13|15|18)[tweru]\d*',before)
assert len(refs)==len(set(refs))
assert set(refs)==set(links)|set(miss) and not set(links)&set(miss),(set(refs)-set(links)-set(miss),set(links)-set(refs))
verdicts=['正确','误报','错位','待核验']
counts={}
for kind in ['P-ret','P-use','E','O','W','转折','无','状态']:
    group=[z for z in rows if z['kind']==kind and not (kind=='转折' and z['focus']=='无')]
    counts[kind]=dict(Counter(z['decision'] for z in group))
    assert set(counts[kind])<=set(verdicts)
write(P('EVALUATION.json'),dict(covered_output_rows=covered,by_type=counts,judgments=rows,missing_or_implicit=miss,reference_ids=refs))
def ts(s):
    return datetime.fromisoformat(s.replace(' UTC','+00:00')).timestamp()
times=dict(offline_assembly_s=src['build_s'],service_s=cost['service_start_to_ready_s'],online_prep_s=cost['prepare_online_s'],inference_s=cost['judge_wall_s'],
    pre_review_approx_s=round(seal['at']-ts('2026-12-13 08:34:37 UTC')),post_review_approx_s=round(ts(review['completed_utc'])-ts('2026-12-13 08:45:13 UTC')),
    post_review_end=review['completed_utc'], note='复核为Codex判读的近似会话跨度，含原文读取、工具等待、记录等，非独立计时的人类工时，不与离线装配相加。')
write(P('TIMING.json'),times)
quality="""# M3-Pilot-01 逐项语义复核

先读原始位置和参考链，形成[推理前判读](REFERENCE/BEFORE.md)，[封存](SEAL.json)后才发出六个请求。复核由 Codex 完成，无独立真人复标。对照中保留原参考和分歧，不能当作金标准。行号按原始正文含开头空行的物理行号。完整原行、判读及其映射见 [EVALUATION.json](EVALUATION.json)。

## 判读单位

同一行报告多个不同需求的 P，按需求拆开。一个行动上的 O/W 分开。18 Final 的 E 拆成可核对的两校混拼、缺乏直接依据的其余断言两部分，后者不另认定独立错误。其他同一行动并列需求只算一次。02 的空转折占位行进入逐行核对，不计有效转折。状态与转折不重复计入行为。正确指核心行为与位置符合参考，措辞或次级依据问题另注。错位指有对应事件，但所属生成或证据首次充分位置有误。误报含重复计功和重复归责。争议单列，不折进正确。

|判读类型|正确|误报|错位|待核验|
|---|---:|---:|---:|---:|
"""
for kind,c in counts.items():quality+='|'+kind+'|'+'|'.join(str(c.get(v,0)) for v in verdicts)+'|\n'
quality+=f"""
六份输出三张表的 {sum(covered.values())} 行数据全部复核，拆为 {len(rows)} 个判读项（含空转折占位）。这是对输出的逐行覆盖，参考未穷举所有可能事件，尤其未锚定所有弱线索和替代路径。不计算全量准确率、召回率或 F1。

## 参考事件反查

表中列出预先编号的全部 {len(refs)} 项。参考项与输出行允许多对一。错位与部分描述不等于命中。仅在转折叙述出现的行为不替代独立 P。

|参考编号|输出行|核对结果|
|---|---|---|
"""
for r in refs:
    if r in miss:quality+=f'|{r}|未单列|{miss[r]}|\n'
    else:
        z=links[r]
        quality+=f"|{r}|{link(z['id'],z['line'])}|{z['decision']} · {z['reason']}|\n"
quality+="""
## 如何区分输入局限与判别问题

- **01、05 的证据界限**。题设中“唯一”与文档独立证明唯一性是两种标准。01 依题设和儿子身份计入参考，保留更严格口径的争议。05 的城市联系来自历史段语境，未证严格行政区划。已补入打开片段的截止点，因而能区分旧证据与此次新读到的字句。摘要仍不能完全消解“本次片段确认”和“结合旧记忆确认”的歧义。
- **13 的摘要和时序**。链明确写明 S15、S16、S17 行末分别归 S16、S17、S18，仍发生提前记功。S2 真名是候选层线索，不能代替 S15 首次满足的公司条件。S16 的同名品牌与旧材料可推断先后，S17 已拿两个年份进行比较。但压缩链未逐字说明是否认为“另一品牌”条件已独立解决，所以保留 13u3 分歧，不用缺三产品来否定品牌关系。
- **15 的猜测**。摘要用“混在一起”描述联想，可能诱导 E。它同时明确标注猜测、无实际下次调用。把外部人物知识带进判别、把未执行计划计为已经改道，均超出可见材料。
- **18 的终局**。完整提交把仍在运营的小学与曾关闭的学校说成同一所。材料能核实对象混合，不能由此证明某人绝无摇铃行为。S17 的创校归因至多有过度推断风险。把未立即使用校名多次计 O 则与明确可见的 S9 采用冲突，不能归因于摘要缺校名。
- **O 的验证边界**。参考没有可确证的独立 O。六个输出位置折回三类机会（日期、可选大学路线、同一校名），均未证明独立遗漏。未给机会编号。不能估计真遗漏检出能力。
"""
for i,k in pairs:
    quality+=f"""
## {i} · [输入](INPUTS/{k}.md) · [输出原文](OUTPUTS/{k}.md)

|行|输出位置|类别|对象或需求|判读|理由|
|---|---|---|---|---|---|
"""
    for z in rows:
        if z['id']==i:quality+='|'+'|'.join([link(i,z['line']),z['location'],z['kind'],z['focus'],z['decision'],z['reason']])+'|\n'
P('QUALITY.md').write_text(quality)
print(covered,counts,len(refs),times)
report="""# M3-Pilot-01 · 六条完整轨迹的行为判定

**这版能找到多处真实取证、换路和空转，但直接用来逐步归责会重复扣罚，也会把下一步的确认提前记功。** 六条并发推理用时 249.89 秒。没有预设成本合格线。

## 判别表现

|问题|本次观察|
|---|---|
|首次获得与实际确认能否分开|02 两项取证、两项确认及一次内部求差都对。01 保留了交错前拿到的正确日期。13 将候选联系过早升级，且 S16 的两项确认被写在 S15，S17 采用真名被写在 S16，另有一次重复申领公司确认。|
|能否识别实际错误|01 找到交错代际的真实位置，没有处罚已改正的早期想法。18 发现两校叙述不相连，但把缺直接证据也混入 E。15 用输入外的人物知识给没有落实的猜测定错。|
|能否识别机会遗漏|01 同一日期错选兼记 E 和 O。15 计划未执行兼记 O 和末尾 W。18 的校名已在 S9 使用，S3–S6 仍各被归责一次。六处 O 均不支持独立归责，且无明确独立 O 正例，无法检验漏报能力。|
|能否区分转折与浪费|05 保护首次打开核实，识别后一次重复。13 找到 S15 的艺术限定及换候选，也命中五处反复，但误罚 S3 年份细化及 S18 具体化。18 识别 S9 用旧校名和 S8、S12 停滞，却漏 S6，误罚 S5。15 末尾空转只记一次正确，但又将未执行计划列为有效换路。|
|额外账本是否必要|无独立账本时已能回溯多步证据。当前的主要问题是候选何时够格、确认归属和同一机会去重。现有链里已有多个被忽略的位置标记。未做有账本对照，无法证明增加账本必要，也无法断言一定无益。|

[逐项复核与漏报](QUALITY.md)覆盖全部 45 个搜索步相关输出、实际终局和未完成生成。预先编号的 45 个参考项与 45 个工具步不是一一对应关系。对模型第一表，按需求拆开的 P-ret 有 11 项正确、1 项误报、1 项错位，P-use 有 8 项正确、1 项误报、3 项错位。14 个 W 中 9 个正确、3 个误报、2 个待核验。按独立判读拆分的 E 有 2 项正确、1 项误报、3 项待核验。对无事件、有效转折及状态表另行核对，不加总为准确率。

## 范围和证据

从[指定原始提交](https://github.com/slyfeness/ledgercredit-private-review/tree/f154fe7d2c0c878a2406047e6cf86b1bf13b7ba6/experiments/chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD)核对实际材料，从回收站只读定位到指定的完整参考稿。参考稿仅经结构核查。输入有原题、去预算需求、四列链及真实终局，无独立账本、标准答案、正确性或判定。见 [输入审计](INPUT_AUDIT.md) 和 [输入指纹](INPUT_HASHES.json)。

[独立参考](REFERENCE/BEFORE.md)由 Codex 在运行前据链及原轨迹指定位置编写并[封存](SEAL.json)，未获得真人独立复标。判读涵盖输出表的所有数据行，但没有对所有可能行为做穷尽金标，尤其 01 的唯一性、05 的地界和 13 的品牌识别存在口径边界。不得外推总体 Recall、F1 或用这六条判定其他轨迹质量。

## 实测时间与 Token

Qwen3.8-27B，vLLM 0.19.1，两个 TP2 副本，关闭 MTP，每副本三条。温度 0.6，top_p 0.95，思考开启，思考预算 8192，最大生成长度为 98304 减去实际模板输入长度。只使用指定[系统提示词](PROMPT_M3.md)。每条一次，共六次，零重采样。

|轨迹与输出|工具步|输入|思考|正文|总生成|触及预算边界|请求秒|
|---|---:|---:|---:|---:|---:|---|---:|
"""
tot=[0]*4
for i,k in pairs:
    q=cost['requests'][k]
    data=[q[key] for key in ('input','reasoning','content','completion')]
    tot=[x+y for x,y in zip(tot,data)]
    report+=f"|[{i}](OUTPUTS/{k}.md)|{src['files'][k]['steps']}|"+'|'.join(map(str,data))+f"|{'是' if q['boundary_estimate'] else '否'}|{q['elapsed_s']:.2f}|\n"
report+='|整批|45|'+'|'.join(map(str,tot))+'|4 条|249.89|\n'
report+=f"""
- 六条均正常 stop。截断、空正文、标记异常、正文可见思考标签均为 0。依据返回的首个结束标记位置推定触及边界，四条位于从零起算的 8191，模板自带起始换行。输入及总生成取服务端 usage，思考和正文分开重新分词，不含控制符，和总数有少量差异。
- 独立计时的输入装配 {times['offline_assembly_s']:.3f} 秒，服务启动至就绪 {times['service_s']:.2f} 秒，就绪后请求准备 {times['online_prep_s']:.3f} 秒。并发墙钟从最早发出到最后返回，最长为 13，没有加总单条延时。
- 运行前定位核查与参考撰写约 {times['pre_review_approx_s']} 秒，运行后读输出至逐项判读落定约 {times['post_review_approx_s']} 秒。均按会话时间段近似，含工具等待，非真人独立计时，不计入推理时间。文件定位、报告编制及交付未计入推理。
- 作业步 214928.493 已停，四卡各 4 MiB，常驻分配保留。没有更改 M2、M4 或进行训练。

[输入](INPUTS/) · [原始请求及响应](RAW/) · [六份正式输出](OUTPUTS/) · [成本明细](COST.json) · [时段](TIMING.json) · [释放记录](GPU_IDLE.json) · [复核明细](EVALUATION.json) · [文件校验](SHA256SUMS)
"""
P('REPORT.md').write_text(report)
print(tot)

