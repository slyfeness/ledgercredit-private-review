"""Format aggregate results without exporting prompts, token IDs or individual scores."""
import os,json
from pathlib import Path
dst=Path(os.environ["OUT"])
s=json.loads((dst/"STATS.json").read_text())
g=s["groups"]
ac=g["AC"]
c=ac["counters"]
assert c['attempts']==c['reproduced']==428 and c['empty']==c['loss_due_to_new_open']==54
assert c['empty_terminal']==c['empty_analysis_open']==53 and c['empty_invalid_json']==1
m=ac['methods']
assert m['fallback_terminal']['ok']==m['after_single']['ok']==370
assert m['after_single']['changed_known_success']==0 and m['after_single']['used']==428
assert m['fallback_terminal']['used']==382 and m['fallback_terminal']['changed_known_success']==3
assert c['close_multi']==69 and c['any_end_inside_fence']==9
text="""开思考的两批重放中，54 次空正文均能复现为 vLLM 将评分 JSON 中的引文当作思考标签。保留官方三次尝试并在全部失败后保守恢复，可将解析成功数从 363 提高到 370，原先成功的 363 份评分全部保留。

# CW Judge 分段与重试复核

## 如何识别边界

- vLLM 0.19.1 的 `vllm/reasoning/qwen3_reasoning_parser.py:75–93` 非流式分段先丢弃首个 `<think>` 以前的内容，再从剩余文本寻找 `</think>`。本模板把思考起始标记预填在输入里。若输出中第一个开标签恰好是评分里的引文，第一次切分便会丢掉此前的结束标记和 JSON 开头。部署函数在 A、C 的 428 次及 B 的 395 次响应上均逐字段重现服务返回。
- 对 A、C 的 54 次空正文，54 次均以 stop 结束、先有结束标记，后有评分围栏中的开标签。重建分段前的文本后，53 份通过 CW 原解析器，且开标签位于 analysis 字段。另 1 份 JSON 本身不合法。若仅对 reasoning 字段再解析，恢复 0 份。早期无 token 存档的故障不能据此逐份定因。
- **不能仅从 token ID 无歧义地判断。** 本批开、闭标签 ID 分别为 248068、248069，ID 计数与字面量计数始终相同。69/428 次含多个闭标签，9 次在 JSON 围栏里也有闭标签。67 次有多个切点能被原解析器接受，本批给出的二元得分相同。另有 1 次在首个闭标签前就出现完整可读的评分围栏。无条件取第一处会丢掉 1 次本来可用的正文。无条件取最后一处也缺乏协议保证。
- 严格后缀要求结束原因是 stop，逐个枚举闭标签，去除首尾空白后剩余文本必须从 json 围栏开始、在围栏结束，且通过原解析器。415 次有唯一符合条件的切点，13 次没有，0 次有多个。这是本批可核验的格式约束，不能证明所有未来输出都能唯一分段。

## 同一批响应的离线对照

A、C 两次独立生成同一批 186 个前缀，合计 372 份评分、428 次调用。按原尝试顺序取第一个成功结果。原三次均失败记双零。统一将两项得分与 CW-GRPO 4B 原第一步同一前缀比较，计入最终回落双零。最后一列比较 A、C 两次独立重放。仅统计一致性，不判定分数对错。

| 解析方式 | 首次成功 / 372 | 最终成功率 | 检索一致率 | 思考一致率 | 两项同时一致 | A 与 C 两项同时一致 |
|---|---:|---:|---:|---:|---:|---:|
"""
names=dict(native='原 content',reason='空正文读 reasoning',raw='全部原始文本交原解析器',last_json='取最后一个 JSON 围栏',last_valid='取最后一个可解析围栏',first_end='首个闭标签后',last_end='最后闭标签后',strict='只用严格后缀',empty_raw='空正文读原始全文',fallback_last_json='空正文取最后一个围栏',fallback_first='空正文取首个闭标签后',fallback_single='空正文仅单闭标签＋严格后缀',fallback_terminal='空正文用唯一严格后缀',fallback_invalid='任意失败用唯一严格后缀',after_retries='重试耗尽再用唯一严格后缀',after_single='重试耗尽仅单闭标签＋严格后缀')
def pct(n,d):return f'{n}/{d} ({100*n/d:.2f}%)'
for k,name in names.items():
 r=m[k];a=s['A_vs_C'][k]
 text+='| '+' | '.join([name,str(r['first_ok'])]+[pct(r[f],r['known']) for f in ('ok','retrieval','thinking','both')]+[pct(a['both'],a['n'])])+' |\n'
text+="""
直接替换所有响应的解析方式时，若原版已提前成功、替代方案失败，则缺少本应追加的重试。表中最终指标只纳入可判定项，分母不足 372 的行不能直接与全量排名。首轮分母统一为 372。所有计数基于存档，仅推算省下的调用，未测新的墙钟。

## 两种可选策略

| 处理 | 使用调用 | 原成功评分改变 | 新恢复评分 | 双零回落余数 | 相对同批原解析的乘积变化 |
|---|---:|---:|---:|---:|---:|
"""
for k in ('native','fallback_terminal','after_single'):
 r=m[k]
 text+='| '+' | '.join([names[k]]+[str(r[f]) for f in ('used','changed_known_success','rescued_final','fallback_zero','change_to_native_product')])+' |\n'
text+="""
若以保留上游行为为先，建议仅当三次尝试都失败，再检查曾经空正文的响应，限定只有一个闭标签且满足严格后缀。多份候选若给出冲突分数，建议放弃恢复。本批 7 个可救回的前缀均有多个严格候选，未观察到分数冲突，4 个恢复值至少一项非零。这个建议仍会改变部分原回落奖励，尚未启用。

若优先减少请求，空正文立刻用唯一严格后缀可少调用 46 次（10.75%），但有 3 个原本靠重试成功的前缀会得到另一份分数。仅凭成功率不足以选择这一方案。

## 分组结果

| 组别 | 方式 | 最终成功率 | 检索一致率 | 思考一致率 | 两项同时一致 |
|---|---|---:|---:|---:|---:|
"""
for arm in 'ACB':
 for k in (('native','raw','last_valid') if arm=='B' else ('native','fallback_terminal','after_single')):
  r=g[arm]['methods'][k]
  text+='| '+' | '.join([arm,names[k]]+[pct(r[f],r['known']) for f in ('ok','retrieval','thinking','both')])+' |\n'
text+="""
B 关闭思考，全程没有闭标签，原始全文按正文处理。原分段造成部分损失，但直接使用原始全文仍有 86/186 个前缀无法判分。B 组不可作为开思考组的解析修复。

## 可复核范围

仅在 227951 内用 CPU 对 [CW_JUDGE_REPLAY](../CW_JUDGE_REPLAY/REPORT.md) 存档做离线重放，核对 186 份原请求、trace 哈希、评分键和原判分。调用本机原始 `verl/workers/reward_manager/llm_judge.py:112–146` 的解析函数。A、C 均开思考，C 的原 reasoning 回退没有恢复任何响应。关闭服务端分段的对照通过直接解码存档生成 ID 模拟。没有发起新推理、改变提示词、写回分数或修改生产程序。汇总中的成功只表示原解析器读到了所需字段。

[完整统计](STATS.json) · [重放脚本](cw_boundary.py) · [报告脚本](make_boundary_report.py) · [SHA256SUMS](SHA256SUMS)
"""
(dst/'REPORT.md').write_text(text)
