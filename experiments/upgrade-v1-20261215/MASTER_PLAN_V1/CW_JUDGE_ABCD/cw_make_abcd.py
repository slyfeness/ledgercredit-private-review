"""Write the public, aggregate-only report from the five paired replay records."""
import json,os
from pathlib import Path
dst=Path(os.environ['OUT'])
def read(n):return json.loads((dst/n).read_text())
s=read("STATS.json")
service=read("SERVICE.json")
hist=read("FIRST26.json")
h=hist['successful']
tags=read('TAG_VERIFICATION.json')
t=read("TOKENIZER.json")
def p(a,n=186):return f'{a}/{n}（{100*a/n:.2f}%）'
names={'A':'A 开思考，原分段','B0':'B 关思考，不分段','C':'C 空正文回读 reasoning','D':'D 开思考，不分段，唯一后缀','B':'旧 B 关思考，仍分段'}
def table(row):
 return '| '+' | '.join(map(str,row))+' |\n'
d=s['D']; n=d['counts']; b=s['B0']; v=b['counts']
total=tags['A']['calls']+tags['C']['calls']
squoted=sum(tags[arm]['successful_analysis_quotes_verified'] for arm in 'AC')
assert squoted==sum(tags[arm]['earlier_open_before_json'] for arm in 'AC')==142
assert n['raw_content_match']==d['attempts'] and v['raw_content_match']==b['attempts']
assert h['any_tag']==52 and h['calls']==170
assert all(r['source_tags'] is None for r in hist['failed_calls'])
assert all(s[k]['counts']['identical_templated_input']==s[k]['attempts'] for k in names)
report=f"""开思考并关闭服务端分段的 D 组，{d['success']}/186 份评分可解析，和原结果两项同时一致 {p(d['original']['both'])}，整批 {d['wall']:.2f} 秒。

# CW-GRPO 4B Judge 标签与重放

## A、B、C、D 在同一批请求上的表现

| 方案 | 解析成功 | 检索分一致 | 思考分一致 | 两项同时一致 | 乘积一致 | 整批秒 |
|---|---:|---:|---:|---:|---:|---:|
"""
for a,label in names.items():
 x=s[a];r=x['original']
 report+=table([label,p(x['success'])]+[p(r[k]) for k in ('retrieval','thinking','both','product')]+[f"{x['wall']:.2f}"])
report+=f"""
原始对照是成功完成两步的 CW-GRPO 4B attempt-3 第一步，38 条成功轨迹、186 个评分前缀。原版成功 {s['original']['success']}/186，{s['original']['attempts']} 次实际调用，耗时 {s['original']['wall']:.2f} 秒。每个方案独立运行，以同一前缀原始最终分为基准，检索与思考分别精确比较。三次均失败时沿用官方双零，计入一致率，单独报告解析率。分数一致不代表判分正确。

| 方案 | 首次成功 | 调用 | 最终回落 | 最长前缀秒 | 最长调用秒 | 第 185 份完成秒 | 生成 token | 双方解析成功时两项一致 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
"""
for a,label in names.items():
 x=s[a];r=x['original']
 report+=table([label,x['first'],x['attempts'],186-x['success']]+[f"{x[k]:.2f}" for k in ('max_prefix','max_call','through_185')]+[x['counts']['generated'],p(r['parsed_same'],r['parsed_both'])])
report+=f"""
A、C 与旧 B 复用此前 [在线重放](../CW_JUDGE_REPLAY/REPORT.md)。A 用原 content，C 仅在其为空时尝试 reasoning，A 与 C 的两项同时一致 {p(s['pairwise']['A_C']['both'])}。旧 B 只关思考，服务端仍装载解析器。本次按完整要求新增 D 和不装载解析器的 B，分别对应 STATS 中的 D、B0。D 与 A 的两项同时一致 {p(s['pairwise']['A_D']['both'])}。各组每份评分最多尝试三次，整批从第一份启动计时至最后一份返回，含重试，不含临时服务启动。每组仅测一次，时间受生成长度、并发和长尾影响，不能从总秒数直接推导解析器的开销。

## 早期 26 次失败能查到的事实

[Trace 核对](TRACES.json) 显示，本轮 186 份请求中，按前缀重复计数的 631 个 assistant 轮全部保留开、闭标签。CW 的 llm_judge.py 第 27、45、50、66 行明确要求评最新思考段。说明引用这些标签有输入来源，不能据此推断每次引用的动机。

这 26 次来自 attempt-2 的最前 174 份评分，共 196 次调用，涉及重试。这 174 份的 trace 哈希与重放的 186 份交集为 0。档案只留分段后的字段，token_ids 和 logprobs 都为空。对应服务日志和训练日志也没有分段前的完整生成记录。原始标签次数与原始位置只能记未知。[逐次结构表](FIRST26.json) 使用完成顺序和尝试编号定位，仅列保留下来的字段，标签计数的顺序为开、闭。

| 保留字段的结构 | 次数 | 每次可见开 / 闭 | 可核实的位置 |
|---|---:|---:|---|
| 空正文 | 17 | 0 / 0 | reasoning 只有评分尾部，原边界不可还原 |
| 无规定围栏且无标签 | 5 | 0 / 0 | 无法还原 |
| 无规定围栏但有标签 | 1 | 3 / 2 | 第 170 份第 2 次调用，全部在尾部裸 JSON 之前，保留的 analysis 里没有 |
| 围栏内缺左花括号 | 3 | 0 / 0 | analysis 键仍在，标签误切没有得到证实 |

部署版 vLLM 非流式解析函数只会丢弃分隔符及其之前的前缀，保留下来的 content 是连续后缀。因此它无法单独解释围栏起始仍在、紧随其后的左花括号缺失。不可把 26 次失败全部归因于引用标签。

早期 170 次成功调用中，content 任意位置含标签 {h['body_with_any_tag']} 次，analysis 里含标签 {p(h['any_tag'],170)}，共 {h['total_open']} 个开标签、{h['total_close']} 个闭标签。这里以 JSON 解码后的字段为准。该批原始采样 ID 未存，不从重新分词反推。

## 词表和原始生成证据

[实际 tokenizer](TOKENIZER.json) 中开、闭标签均为独立 added token，ID 分别是 248068 和 248069。tokenizer_config、实际部署的 Transformers tokenizer 均标记 special=false，两者都不在 all_special_ids，skip_special_tokens 仍保留它们。解析器另行赋予控制意义。

A、C 的 428 次真实生成里，使用部署版非流式函数回放，所有字段与 API 一致。54 次空正文的第一个开标签均在闭标签之后，且落在 JSON 围栏内。53 次可解析，其 analysis 均含开标签，剩下 1 次 JSON 本身非法。原 reasoning 字段无法找回任何一份。这个结论限于有完整生成 ID 的重放。

| 组 | 成功回答中 analysis 引用标签 | 引文开标签 ID 次数 | 引文闭标签 ID 次数 | 原始生成含多个闭标签 |
|---|---:|---:|---:|---:|
"""
for arm,label in names.items():
 z=tags[arm]
 report+=table([label,p(z.get('successful_analysis_quotes_verified',0),s[arm]['success']),z.get('in_analysis_open_ID',0),z.get('in_analysis_close_ID',0),s[arm]['counts']['multiclose']])
report+=f"""
原始 token 按每一次标签 ID 的位置切段后重新解码，逐个与字面量的字符偏移核对，再核对 JSON 中 analysis 的字符范围和真实采样 ID。结果见 [标签核验](TAG_VERIFICATION.json)。A、C 的 363 次成功评分里，142 次在 analysis 引用了标签，145 个开标签均使用 ID 248068。这 142 次在评分 JSON 之前都已经出现过一次开标签，因此没有触发同样的丢头现象。

## D 能做到什么

部署环境 vLLM 0.19.1 的 `reasoning/qwen3_reasoning_parser.py:75–93` 先按字符串找第一个开标签并丢弃此前内容，再在剩余文本里找第一个闭标签。实际开思考模板已预填开标签。D 去掉临时服务上的 reasoning parser，不改模板和采样。客户端核对原始 token 后枚举闭标签。只接受 finish_reason 为 stop，且剔除首尾空白后从 json 围栏起、在围栏结束，并能通过 CW 原版 `llm_judge.py:112–146` 的 `r"```json(.*)```"` 与字段解析的唯一后缀。无唯一候选仍按原策略重试。没有扫描思考段中的任意评分草稿来替代最终回答。

- 仅凭 token ID 无法保证识别模型本意。D 组有 {n['multiclose']} 次生成包含多个闭标签，成功解析中 {n['not_first_end']} 次用到的边界不是第一个闭标签，{n['not_final_end']} 次不是最后一个。{n['no_terminal']} 次没有合格后缀，{n['ambiguous_terminal']} 次出现多个合格后缀。格式唯一是可执行约定，不保证任意未见输出都有唯一解释。
- D 的全部 {d['attempts']} 次调用，服务返回的未分段正文与原始 ID 解码逐字一致。对同一批生成反向套用原分段器，会得到 {n['would_empty_native']} 次空正文。D 找回其中 {n['rescued_native_empty']} 次。同时能解析的 {n['both_ok']} 次中，{n['both_ok_same_values']} 次两项分值均相同。原分段可用而 D 失败 {n['native_success_lost']} 次。这是逐次比较，不假设未发生的额外重试。
- 不分段的 B 共 {b['attempts']} 次调用，{v['raw_content_match']} 次正文与整段解码一致。对同批输出套原分段器，可直接解析 {v['would_parse_native']} 次，移除分段后新增可解析 {v['rescued_any_native_failure']} 次。即使移除分段，关闭思考的输出仍会受任务格式偏离影响。

D 组 [8 次未解析调用](D_FAILURES.json) 中，7 次正文以工具调用标签起头，1 次为未加围栏的 JSON。最终未通过的 1 个前缀连续三次都输出工具调用，均未被执行。所有失败调用都没有规定的 json 围栏。它们和分段器切掉评分开头的情形可以分开计数。

在当前模型和模板下，D 适合作为拟采用的兼容方式。保留思考、原始评分正则、三次尝试和失败回落。缺失结束标记、无有效候选或候选不唯一时，不从草稿中选分。该建议尚未写入训练流程，是否改善语义判分须另行验收。

## 实施与限制

D、B 在现有分配 227951 内用临时作业步 227951.1713 依次完成。服务在 {service['ready_utc']} 就绪，{service['stopped_utc']} 停止。回收后显存按 GPU 编号为 {service['idle_mib']} MiB，分配仍为 RUNNING。Qwen3.8-27B，TP2，MTP 2，98,304 上下文，显存比例 0.78，温度 0，128 线程，每组独立盐。对所有尝试核对请求与 trace 哈希，开思考的模板输入 ID 与 A 一致，关思考的与旧 B 一致。未启动常驻 Judge、未训练、未回填分数、未改变生产代码。公开材料仅含聚合计数、26 次结构记录、代码和哈希，不含请求正文、模型思考或答案。

脚本依赖集群已有的 CW 代码、五组存档和隔离环境。运行入口由 cw_db_setup.py 从 [原重放脚本](../CW_JUDGE_REPLAY/replay186.py) 和原调度脚本生成。服务启动前的准备过程先修正一处生成器字符串匹配计数，再为无鉴权回环客户端补齐 SDK 要求的占位值。两次均未发出请求。源文件和受保护算法分别见 STATS.json、HASHES.json。

[分组及两两一致率](STATS.json) · [边界处理](cw_db.py) · [逐次标签复核](cw_verify_tags.py) · [校验清单](SHA256SUMS)
"""
(dst/'REPORT.md').write_text(report)
