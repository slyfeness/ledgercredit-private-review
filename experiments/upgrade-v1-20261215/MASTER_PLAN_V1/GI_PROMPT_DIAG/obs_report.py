"""Length-only diagnostics. No raw content is exported."""
from pathlib import Path
import json,os
p=Path(os.environ['OUT'])
def read(k):return json.loads((p/k).read_text())
s=read('OBS_STATS.json')
c=read('CORPUS_CHECK.json')
f=read('FORMAT_CHECK.json')
assert len(c['hits'])==3 and all(x['same'] for x in c['hits'])
assert all(f[k]['byte_identical'] for k in ('gi','cw'))
assert s['docs']['n']==225 and s['docs']['min']==s['docs']['max']==100
x=s['row128']
assert x['actual']==9396 and x['unescaped']==1697 and s['over']==[14,128] and not s['over_unescaped']
def row(label,group,key):
 v=s[group][key]
 return f"| {label} | {v['n']} | {v['median']} | {v['p95']} | {v['max']} |"
ids={y['rank']:y['doc_id'] for y in c['hits']}
lines='\n'.join(f"| {d['rank']} | {ids[d['rank']]} | {d['words']} | {d['text_tokens']} | {d['escapes']} | {d['labeled_tokens']} | {d['actual']} |" for d in x['docs'])
gurl='https://github.com/langfengQ/verl-agent/blob/'+f['gi']['commit']+'/agent_system/environments/env_package/search/third_party/skyrl_gym'
curl='https://github.com/zsxmwjz/CW-GRPO/blob/'+f['cw']['commit']+'/'+f['cw']['path']
report=f"""第 128 条命中三段各 100 词的 Wiki-18 卡纳达文，GiGPO 上游 JSON 转义让返回多占 7,699 token，占实际返回的 81.9%。没有证据支持重切语料。

## 第 128 条

来源为 227951.2138 重放，批内序号从 1 起。原先 227951.2009 的 5,331 token 提示没有原始返回，不能套用本次归因。离线复核读取保存的原文，未重新检索、调模型、更新参数或修改设置。

| 排名 | Wiki-18 ID | 正文按空白计词 | 标题和正文单独编码 | 转义次数 | 保留 Unicode 含 Doc 标记 | 实际含 Doc 标记 |
|---|---:|---:|---:|---:|---:|---:|
{lines}
| 三段 | | 300 | 1,673 | 2,274 | 1,688 | 9,387 |
| 加包装 | | | | | 1,697 | 9,396 |

三段标题均为 Uppar，正文主要使用卡纳达文。已扫描 [Wiki-18](https://huggingface.co/datasets/PeterJinGo/wiki-18-corpus) 的 {c['lines']:,} 行，文件 SHA-256 与集群资产清单一致，三个返回的内容与对应语料字段按官方 strip 后逐字节一致。原文件 revision 为 {c['revision']}。见 [文档指纹](CORPUS_CHECK.json)。

空查询经过普通检索路径。原生动作解析将首个块提取成 `<search></search>`，有效性标记为 0，仍交给环境。[SearchEnv 43–47 行]({gurl}/envs/search/env.py#L43-L47) 取到空串，[工具 182–197 行]({gurl}/tools/search.py#L182-L197) 仅对 None 直接返回，空串继续送检。服务端 retrieval_server.py:327–333 将单数 query 包成列表，:83–85 加 E5 的 query 前缀，:248–257 走向量检索，取回三个真实段落。未发现空查询专用的错误文本或整篇回退。有效性判罚与是否执行检索是两件事。

## 首轮长度分布

| 口径 | 数量 | 中位 | P95 | 最大 |
|---|---:|---:|---:|---:|
{row('实际返回，全部含空','all','actual')}
{row('实际有文档','nonempty','actual')}
{row('有文档且原生动作有效','nonempty_valid','actual')}
{row('仅离线取消 ASCII 转义，全部含空','all','unescaped')}
{row('仅离线取消 ASCII 转义，有文档','nonempty','unescaped')}

128 条里有 75 条收到文档，53 条返回为空，其中 43 条投影为 answer，9 条未抽到动作，1 条投影为 search 且已终止。75×3 共 225 段正文按空白切分均为 100 词。P95 取升序第 ceil(0.95 × n) 项。与[前次诊断](REPORT.md)一致，用 Qwen3.5-4B 对完整第二轮提示一次分词，按 token 起始字符归段。单独编码整个返回因边界差异最多相差一个 token，第 128 条独立编码为 9,397。

## 格式核对与处理建议

- [Search-R1 上游](https://github.com/PeterGriffinJin/Search-R1/blob/main/search_r1/llm_agent/generation.py#L421-L429)直接拼文档标题和正文。[GiGPO 固定提交]({gurl}/tools/search.py#L221-L233)将 Doc 字符串再封装成 JSON，默认转义非 ASCII。对照上游代码复原了 75/75 份非空返回。[CW 固定提交]({curl}#L214-L224)显式关闭这层转义。两份检索工具源码分别与各自固定提交逐字节相同。仅比较同三段的 JSON 载荷，GiGPO 为 9,392 token，CW 为 1,703，保留 GiGPO 格式仅不转义为 1,693。此处未含外层模板，不能当成其他方法的实测整条提示。见[源码核对](FORMAT_CHECK.json)。
- 离线只换 JSON 转义，全部返回合计 57,636 → 38,819。第 128 条提示从 229 + 4 + 9,396 = 9,629 降为 1,930，第 14 条从 4,943 降为 2,547。整批第二轮最长从 9,629 降到 3,776，超过 4,096 的从 2 条降为 0。模拟只说明原因，不代表后续轮次不会超长。
- 建议保留共用原语料和各方法原生格式。若优先保住完整题面，可将 GiGPO 提示上限设为 55,536，超过时停报，给生成保留 10,000。8,192 对当前最长提示仍缺 1,437。修改转义会改变官方可见输入，扩窗也会改变被截断的样本，两者均未应用，待用户决定。

[128 条匿名统计](OBS_ROWS.json) · [汇总](OBS_STATS.json) · [分词程序](obs_lengths.py) · [源码对照程序](obs_format.py) · [语料核对程序](obs_source.py)
"""
assert all(abs(y['alone']-y['actual'])<=1 for y in read('OBS_ROWS.json'))
(p/'RETRIEVAL.md').write_text(report)
