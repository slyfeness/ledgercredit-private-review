"""Build an aggregate report. No prompts, traces, labels, individual questions or generated text."""
import json,os
from pathlib import Path
dest=Path(os.environ['OUT'])
def read(name):return json.loads((dest/name).read_text())
r=read('PAIRED.json')
def pct(k,n):return f'{k}/{n} ({100*k/n:.2f}%)'
def triplet(a):return ' | '.join(pct(a[k],a['count']) for k in ('retrieval','thinking','both'))
def joined(maps):return {k:sum(m[k] for m in maps) for k in maps[0]}
text="""## 客户端如何确定思考边界

最初 A/C 找回 53 次，是在生成序列中取第一个 `</think>` 之后的文本，再调用 CW 原正则。它只证明本批 54 次空正文中的 53 次可读。首个闭标签可能是思考里的引用，不能保证它就是模型结束思考的位置。词表把两种标签都注册为独立 added token，special=false。引用也使用相同 ID。详见[原检测脚本第 101 行](../CW_JUDGE_REPLAY/rj_summary.py#L101)和[后来按 ID 枚举严格后缀的复核](../CW_JUDGE_ABCD/REPORT.md)。

[逐个检查 428 次](FIRST_CUT.json)显示，69 次含多个闭标签，D 在 68 次成功解析时选择了晚于第一处的边界。只用第一个闭标签能读出 415 次，漏掉 A 行 25、轮索引 6、第 1 次调用。这次有两个闭标签，原服务与 D 均得到 (0,1)。在 54 次空正文这个子集里，两种方法的结果恰好全部一致。

本次处理保留开思考和原始生成 ID，临时 vLLM 服务不加载 reasoning parser。客户端去掉末尾 EOS，在结束原因是 stop 时枚举每一个 248069（闭标签）之后的原文，按方法验证候选。

- CW 逐个调用受保护的 `_parse_round_response`，保留原正则、字段和原有重试上限。前一版 D 另要求紧接 JSON 围栏，这会漏掉 C 回放的 batch 行 2、轮索引 1、尝试 1。其后缀有前言，原版能解析出 (0,1)。本次取消这条额外格式限制，此记录恢复为 (0,1)。
- EG 只在结局 Judge 的响应上调用同一分段函数，按 EG 原来的 correct 标签解析，合法的 no 仍按 0 接受，原重试与失败剔除逻辑不变。没有把策略回复中的思考送入 Judge，也没有开启证据 Judge。
- 多个候选解析出完全相同的结果时取靠后的切点，减少无关前言。CW 比较包括 analysis，EG 比较标签值。结果冲突、缺闭标签、没有合格候选或未正常结束时，交原重试机制处理。该规则能确定本批评分，不能无条件证明任意输出中哪个标记代表模型本意。对有意在思考中复述整份答案的输出仍有歧义。

## 离线配对核对

原始记录是同一批 186 个评分前缀的两次独立运行，含重试合计 428 次生成。先逐次用同一份原始生成对照，再按原尝试顺序取第一个成功结果，最多三次，全失败按原约定回落。A 的原始结果是这里的一致率基准，与 CW 训练第一步的历史分数分开。

| 配对 | 成功 | 检索分一致 | 思考分一致 | 两项同时一致 |
|---|---:|---:|---:|---:|
"""
for k in 'AC':
 text+=f"| {k} 原始生成改用 D，与原 A 比 | {pct(r[k]['counts']['final_ok'],186)} | {triplet(r['D_vs_A'][k])} |\n"
text+=f"""| 两批对原 A 汇总 | {pct(sum(r[a]['counts']['final_ok'] for a in 'AC'),372)} | {triplet(joined(list(r['D_vs_A'].values())))} |
| 原 C 与原 A 的跨运行波动 | — | {triplet(r['noise_C_vs_A'])} |
| 两批都用 D 后的跨运行一致率 | — | {triplet(r['D_A_vs_D_C'])} |
| 分别与各自原始最终结果比较 | — | {triplet(joined([r[k]['vs_native'] for k in 'AC']))} |

- 逐次核对原本可解析的 363 个回复，363 个结果完全相同，包括 analysis。同一回复分值差异为 0，原先有效而现在无效为 0。D 共读出 416/428 次，新增 A 26、C 27。67 次有多个可用切点，结果冲突为 0。与从前往后找到第一个可解析候选的分值差异为 0。
- 原 C 对 A 有 174 份同时一致。单改 C 后对原 A 为 172，少了 2 份。对应下表 C 的两条记录，均因更早拿到可用评分。两边改用同一 D 后为 175，较原来的 174 多 1。这次独立重放不能给出稳定性提升的统计保证。单侧 C 的下降不应掩盖，也不能等同于同一回复被改分。
- 与训练第一步原评分比较的读数另存 [PAIRED.json](PAIRED.json) 的 vs_original_step。汇总指标只衡量是否一致，不判定奖励的语义正确性。

### 所有最终分值发生变化的记录

行和轮索引按存档原值。每对数按检索分、思考分排列。下列差异来自调用次序或从回落中恢复，均非同一份回复解析出不同分数。

| 组 | batch 行 | 轮索引 | 原结果 | D | 原结果来源 | D 取第几次 |
|---|---:|---:|---|---|---|---:|
"""
for arm in 'AC':
 for a in r[arm]['differences_after_retries']:
  src='耗尽回落' if a['native_fallback'] else '第'+str(a['last_try'])+'次'
  text+=f"| {arm} | {a['row']} | {a['round']} | {a['native']} | {a['D']} | {src} | {a['new_try']} |\n"

runs=read('BENCHMARK.json')['runs']
service=read('SERVICE.json')
def combined(label):
 js=[s['judge'] for s in runs[label]['steps']]
 return {k:sum(j[k] for j in js) for k in ('prefixes','calls','retries','wall_s','tokens','request_errors','parser_failed','zero_fallback','both_zero_valid')}
def rate(j):return pct(j["zero_fallback"],j["prefixes"])
x,y=map(combined,['legacy','D'])
text=f"""CW-GRPO 4B 两步实测，重试耗尽后回落为零的比例从 {rate(x)} 变为 {rate(y)}，Judge 合计用时从 {x['wall_s']:.2f} 秒变为 {y['wall_s']:.2f} 秒。

# CW 与 EG 结局 Judge 的客户端分段 D

"""+text
text+="""
## CW-GRPO 4B 的两步重测

每步 16 题 × 8 条。训练侧 parse=native、stop=fixed、setting=per_method。2 卡策略，另 2 卡临时 Qwen3.8-27B TP2，开思考，温度 0，前缀评分并发上限 128。此处只改变 Judge 分段，未对策略的工具调用做过滤。

| 版本和步 | 回落为零 / 前缀 | 实际调用 | 重试 | 请求失败 | 解析失败 | 有效双零 | Judge 秒 | 单前缀中位秒 | 最长调用秒 | 生成 token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""
for name,run in runs.items():
 for s in run['steps']:
  j=s['judge']
  text+=f"| {name} {s['step']} | {rate(j)} | {j['calls']} | {j['retries']} | {j['request_errors']} | {j['parser_failed']} | {j['both_zero_valid']} | {j['wall_s']:.2f} | {j['prefix_median_s']:.2f} | {j['max_call_s']:.2f} | {j['tokens']:,} |\n"
 j=combined(name)
 text+=f"| {name} 两步 | {rate(j)} | {j['calls']} | {j['retries']} | {j['request_errors']} | {j['parser_failed']} | {j['both_zero_valid']} | {j['wall_s']:.2f} | — | — | {j['tokens']:,} |\n"
text+="""
计时从首个评分请求开始到最后一次返回，含等待与重试，排除服务启动。调用按客户端 SDK 计数。回落的分母为需打分的前缀，最多三次尝试，正常解析出双零单列。旧版第一步单个请求最长 646.59 秒。D 的第二步比旧版多用 14.89 秒。两次训练采样、评分前缀数和重试路径不同，不能把合计时间差归因于 D，也不能保证每步都提速。

### 对新生成结果复放旧解析器

| 步 | 完整回复 | 原规则可解析 | 同回复双分一致 | D 新增可解析 | 原可用而 D 丢失 | 已解析但分值变化 | 候选冲突 |
|---|---:|---:|---:|---:|---:|---:|---:|
"""
for s in runs['D']['steps']:
 h=s['judge']['paired']
 text+=f"| {s['step']} | {h['replays']} | {h['native_parsed']} | {h['native_same']} | {h['newly_parsed']} | {h['old_parsed_new_lost']} | {h['both_ok_but_different']} | {h['conflicts']} |\n"
text+="""
用部署版 vLLM 原分段函数回放相同生成，只看实际返回的回复。两步 352 次调用，原分段可读 323 次，D 在这 323 次中无改分，另找回 22 次。7 次未解析中有 5 次缺少原正则所需的完整代码块，2 次框内 JSON 不合法，涉及 6 个评分前缀，重试后全部成功。36 份有效双零计入正常判分。D 提前成功后未发生的后续重试无法推断。

### 未成功的尝试

按原正则逐一检查每个闭标签后缀。no_fenced_json 表示没有与原正则匹配的完整 JSON 围栏，invalid_json 表示框内不是合法 JSON，missing_field 表示缺少原函数所需字段。以下仅描述返回结构。

| 步 | 行 | 轮索引 | 第几次 | 结束 | 后缀检查 |
|---|---:|---:|---:|---|---|
"""
for s in runs['D']['steps']:
 for z in s['judge']['paired']['failures']:
  text+=f"| {s['step']} | {z['row']} | {z['round']} | {z['attempt']} | {z['finish']} | {', '.join(z['candidate_status']) or z['status']} |\n"
text+="""
### 运行与检查 A

| 版本和步 | 采样秒 | 旧策略秒 | ref 秒 | 优势秒 | 更新秒 | 整步秒 | 生成 ID 匹配 | 位置错位 | Δlogp 均值 / P95 / 最大 | grad norm | GPU 1、2、3、7 峰值 MiB |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|---:|---|
"""
for name,run in runs.items():
 for s in run['steps']:
  t=s['timings']; a=s['gate']; rc=s['receipt']
  phases=' | '.join(f'{t[k]:.2f}' for k in ('gen','old_log_prob','ref','adv','update_actor','step'))
  gpu=' / '.join(str(s['peak_mib'].get(k,'—')) for k in ['1','2','3','7'])
  text+=f"| {name} {s['step']} | {phases} | {rc['matched_ids']}/{rc['native_ids']} | {rc['position']['misaligned_tokens']} | {a['mean']:.5f} / {a['p95']:.5f} / {a['max']:.5f} | {s['grad_norm']:.5f} | {gpu} |\n"
text+=f"""
检查 A 要求位置与生成 ID 全部对齐，旧策略 Δlogp 均值 ≤ 0.03、P95 ≤ 0.15。阶段未列出检索换入换出、导出等，整步含这些环节。新旧两次 Hydra 的差异仅为运行标识、路径与缓存目录，详见 [BENCHMARK.json](BENCHMARK.json)。本次还用了此前验证过的 CW 优势计算加速，不能把整步提速全归于 D。

## 部署与复核

- [兼容改动](JUDGE_D.patch)用于本项目 master-v1/bench/ 路径，保留原始 token 和输出，仅向判分函数传入独立副本。临时服务未配置 reasoning parser。EG 已接入，验证限于 8 个合成测试和 8 次模拟客户端请求，本轮没有运行 EG 训练。
- 18 项受保护代码的[哈希](HASHES.json)逐个匹配。[偏离清单](../DEVIATION_TABLE.md)记录范围和原因。复核脚本依赖集群中同一套环境和此前 [CW_JUDGE_ABCD](../CW_JUDGE_ABCD/) 的脚本。原始轨迹、Judge 文本与采样 ID 保留在集群。
- 作业 227951 内的临时服务与训练作业步都已结束。UTC 就绪时间 {service['judge_ready']}，关闭时间 {service['judge_ended']}。停服后显存读数见 [SERVICE.json](SERVICE.json)。常驻 Judge 保持关闭。
"""
(dest/'REPORT.md').write_text(text)
