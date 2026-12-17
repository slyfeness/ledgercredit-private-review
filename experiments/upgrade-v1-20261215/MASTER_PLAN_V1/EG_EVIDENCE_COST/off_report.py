import os,json,re
from pathlib import Path
p=Path(os.environ['OUT'])
s=json.loads((p/'THINK_STATS.json').read_text())
a,b=s['on'],s['off']
def fraction(x,y):return f'{x}/{y}（{x/y:.1%}）' if y else '无可比项'
def timed(name,x):
 return f"| {name} | {fraction(x['success'],128)} | {fraction(x['structure'],128)} | {x['wall']:.2f} | {x['longest']:.2f} | {x['median_tokens']:,} / {x['max_tokens']:,} | {x['total_tokens']:,} |"
def row(name,x):
 def pct(z,k):return fraction(x[z],x[k])
 return f"| {name} | {pct('presence','claims')} | {pct('first_both','both')} | {pct('first','first_pairs')} | {pct('row_presence','rows')} | {pct('row_first','rows')} |"
def both(name,x):return f"| {name} | {x['yes_yes']} | {x['no_no']} | {x['yes_no']} | {x['no_yes']} |"
v=s['all_fields']; u=s['primary']
assert 'cleanup 227951 RUNNING' in (p/'off.log').read_text()
assert s['identical_user_payloads']==128 and len(json.loads((p/'HASHES.json').read_text()))==18
report=f"""关思考的证据匹配用时 {b['wall']:.2f} 秒，开思考为 {a['wall']:.2f} 秒。两者对是否支持的一致率为 {fraction(v['presence'],v['claims'])}，对共同判为支持且各有唯一有效编号的首次引用一致率为 {fraction(v['first_both'],v['both'])}。

关思考耗时减少 {1-b['wall']/a['wall']:.1%}。是否支持发生变化的 {v['yes_no']+v['no_yes']} 项里，{v['yes_no']} 项由支持变为不支持，{v['no_yes']} 项由不支持变为支持。共同判为支持的 {v['yes_yes']} 项中，{v['yes_yes']-v['both']} 项至少一边未给出唯一合法编号，不能将同号率外推到这些项。未观察到模仿工具调用。

## 原论文能确定什么

[阿里云百炼「支持的模型」](https://help.aliyun.com/zh/model-studio/deep-thinking)明确写明 `qwen-flash` 及所列 2025-07-28 起的快照默认不开启思考。这个结论限定于该模型名，不能套用所有带 Flash 的型号。[论文 §4.1](https://arxiv.org/html/2610.25269v1#S4.SS1) 与[附录 D](https://arxiv.org/html/2610.25269v1#A4) 指定 Qwen-Flash 做结局评分和证据核验，但没有交代具体快照或开关。默认行为不能证明作者实际配置。

[附录 E](https://arxiv.org/html/2610.25269v1#A5) 对 10 条轨迹、67 项证据做人审，报告支持判断准确率 91.0%，首次支持引用准确率 94.0%。这里没有使用人工真值，不能比较准确率。证据仍是训练题的支撑段落替身，不能据此推断最终数据上的效果。

## 相同输入与 32 并发

| 模式 | 解析成功 | 严格结构合法 | 整批秒 | 最长单条秒 | 生成 token 中位 / 最大 | 总生成 token |
|---|---:|---:|---:|---:|---:|---:|
{timed('开',a)}
{timed('关',b)}

关思考的整批加速为 {a['wall']/b['wall']:.2f} 倍。开思考数据直接复用 [32 并发完整批次](UNCAPPED.json)。两档均用 Qwen3.8-27B TP2、温度 0、不开客户端读取超时、不重发，整批墙钟含排队和解析，不含模型加载。每条轨迹一次请求，每条含两个 claim。原始输入集 SHA-256 为 `{s['request_set_sha']}`。

实测返回的 128 对 user 内容 token ID 完全一致。按模板和原始消息重建的完整输入逐 token 核验通过。开思考时模型自带 chat_template.jinja 第 46–55、84–86 行默认插入 42 token 的 xhigh 系统指令，第 167–173 行预填思考起始标签，生成后按 D 规则抽正文。关思考时原生模板不插入该指令。两档比较的是开关连同对应原生模板的整体效果。关思考只增加 `chat_template_kwargs.enable_thinking=false`，模板预填空思考段，直接对生成正文用相同 JSON 解析器。生成端含思考结束标记的请求数为开 {a['has_close']}、关 {b['has_close']}。两组工具调用样式标记在原始生成中分别有 {a['tool_generated']}、{b['tool_generated']} 条，在正文里分别有 {a['tool_body']}、{b['tool_body']} 条。API 工具调用字段非空分别为 {a['tool_api']}、{b['tool_api']} 条。扫描 tool_call、function、parameter、search、tool_response 和 tool_calls，以及 JSON 工具名与参数键，不执行工具。

解析成功沿用旧脚本的键和整数列表检查。严格结构另要求键唯一，每项为 [] 或只含一个 1 到本轨迹引用总数之间的整数，遵循[附录 F](https://arxiv.org/html/2610.25269v1#A6)取最早一项的要求。开思考结构统计 {a['issues']}，关思考 {b['issues']}。不自动修正。

## 逐项对照

| 左 → 右 | 支持状态 | 共同支持且编号唯一时同号 | 含双方均不支持时同值 | 两项支持状态均相同的轨迹 | 严格合法且两项完全一致的轨迹占可解析对 |
|---|---:|---:|---:|---:|---:|
{row('开32 → 关32',v)}
{row('开32 → 开128',s['on_repeat_fields'])}
{row('开128 → 关32',s['aux_fields'])}

| 左 → 右 | 都支持 | 都不支持 | 仅左支持 | 仅右支持 |
|---|---:|---:|---:|---:|
{both('开32 → 关32',v)}
{both('开32 → 开128',s['on_repeat_fields'])}

是否支持按解析出的列表是否非空比较。首次编号比较不对多编号取最小值，逐项排除无唯一合法编号的情况。若进一步要求整条轨迹左右都严格合法，则有 {u['n']} 对，支持状态一致 {fraction(u['presence'],u['claims'])}，共同支持时同号 {fraction(u['first_positive'],u['positive'])}。开128来自先前的并发测试，供观察同模式波动，无法替代同并发独立复测。

仅做证据匹配重放。正式开关待用户决定，未改 EG 结局、CW、训练或奖励。仅用 227951 内的临时 Judge，作业步 227951.2190 已结束。原始请求和回复留在集群，仓库只含脚本、匿名编号和统计。

[匿名逐条对照](THINK_PAIRS.json) · [统计明细](THINK_STATS.json) · [关思考计时](OFF.json) · [对照脚本](off_compare.py) · [同模式并发对照](REPORT.md)
"""
(p/'THINK_COMPARE.md').write_text(report)
