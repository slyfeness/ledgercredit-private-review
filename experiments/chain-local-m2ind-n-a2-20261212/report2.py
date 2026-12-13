from prepare import *
from collections import Counter
import statistics
data=read(R/'METRICS.json')
summ=[d['total'] for d in data.values()]
check=read(R/'CHECKS.json')['summary']
assert len(summ)==4 and check['stages']==346
done=read(R/'C3/DONE.json')
assert len(read(R/'BUDGETS.json'))==346 and done['calls']==346 and not done['failed']
def pct(a,b):return f"{a}/{b} ({100*a/b:.1f}%)" if b else 'NA'
def line(k,values):
    return '|'+k+'|'+'|'.join(map(str,values))+'|'
def row(k,f):return line(k,[f(x) for x in summ])
def col(name):return [x[name] for x in summ]
head='|指标|M2IND|A0|A1-C3|A2-C3|\n|---|---:|---:|---:|---:|'
anchors=[l.split('\t') for l in Path('ANCHORS.tsv').read_text().splitlines()[1:] if l]
samples=[l.split('\t') for l in Path('RECORD_AUDIT.tsv').read_text().splitlines()[1:] if l]
spots=read(R/'SPOT_CHECKS.json')
assert len(samples)*4==len(spots)
for j,s in enumerate(samples):
    assert all(z['job_id'].split('/')[0].endswith(s[0]) for z in spots[4*j:4*j+4])
def an(i):return [a[1+i] for a in anchors if a[1+i]!='--']
def item(i):return [s[1+i] for s in samples]
def am(fn):return [fn(an(i)) for i in range(4)]
def im(fn):return [fn(item(i)) for i in range(4)]
def share(group,letter,idx):return pct(sum(g[idx]==letter for g in group),sum(g[idx]!='?' for g in group))
quality=[line('重要信息完整且正确 · 锚点×遍',am(lambda a:pct(''.join(a).count('1'),len(a)*2))),
line('同一锚点两遍均完整正确',am(lambda a:pct(a.count('11'),len(a)))),
line('语义忠实 · 抽样首项',im(lambda a:share(a,'Y',0))),
line('无关信息 · 抽样首项',im(lambda a:share(a,'N',1))),
line('文档支持 · 抽样首项（除未决）',im(lambda a:share(a,'Y',2))),
row('文档号属于当前返回 · 程序',lambda x:pct(x['same_step_ids'],x['records'])),
row('两遍引用文档集合相同 · 程序',lambda x:pct(x['same_docs'],173)),
row('其中双空步数',lambda x:x['both_empty']),
row('非双空步文档集合平均 Jaccard',lambda x:round(x['mean_doc_jaccard'],3)),
row('记录条数波动 ≥2 倍且较多一遍 ≥3 条',lambda x:x['large_swing']),
row('参考及返回共有四位数字在正文中重现（含编号）',lambda x:pct(x['years_present'],x['ref_years'])),
row('所引材料未字面出现正文某个四位数 · 待核记录',lambda x:x['year_review'])]
cost=[line(k,col(z)) for k,z in [('第三列输入 token','input'),('第三列输出 token（含思考）','output'),('思考 token','thinking'),('逻辑调用','calls'),('尝试','attempts'),('重试','retries'),('截断','truncated'),('最终失败','failed')]]
cost+=[row('第三列请求耗时之和（秒）',lambda x:round(x['latency'],2)),row('单请求平均秒',lambda x:round(x['latency']/x['calls'],2)),row('第三列独立实测墙钟秒',lambda x:round(x['wall'],3) if 'wall' in x else '未独立计时')]
idle=read(R/'GPU_IDLE.json')
main=f"""# A2-C3 · NEW20C 第三列单变量实验

[实际系统提示词](PROMPT_A2_C3.md) · [冻结配置](PREPARED.json) · [逐请求](C3/RAW_M2IND) · [第一遍](CHAINS/pass1) · [第二遍](CHAINS/pass2) · [账本](LEDGERS) · [质量复核](QUALITY.md) · [解析异常](ANOMALIES.json)

{head}
{chr(10).join(quality+cost)}

本次 A2-C3 计算量下降。预定核对点中漏提变少，点外仍发现核心关系漏提、把推测提升为事实、数字写错和同一输入从空到 39 条的波动。不能据此认定全量语义质量超过基线。\n\n## 读表范围

20 条、173 步、每步两遍。全量程序检查覆盖四版各 346 个输出。语义复核覆盖 {len(an(0))} 个预定锚点各两遍和 {len(samples)} 组同位置记录，每版各 {len(samples)} 条。两个样本框可能重叠。表内语义比例只描述有判定的局部样本，不能外推为全量准确率，未决不计入相应分母。详见 [锚点](ANCHORS.tsv)、[抽样判定](RECORD_AUDIT.tsv) 与 [记录原文及位置](SPOT_CHECKS.json)。

原版与 A0 混排四列，无法可靠拆出仅第三列墙钟。请求耗时之和含排队和同时发生的时间，只用于同列统计。A1-C3、A2-C3 墙钟取第一请求发出至末请求结束，排除加载、预检、停服与离线统计。A2 相对 A1-C3 输出 token 减少 {100*(1-summ[3]['output']/summ[2]['output']):.1f}%，墙钟变化 {100*(summ[3]['wall']/summ[2]['wall']-1):+.1f}%。[全量明细](METRICS.json) 按版、轨迹、遍、步列出检查，第三列 token 以服务 usage 计，思考用服务明细或同分词器。

## 工程回执

- 以 [A1 固定提交](https://github.com/slyfeness/ledgercredit-private-review/commit/0ca9c51d228d8b502abd293ec119116b4c8c8cb6) 的组合版为基线。A0 的第一、二列与 A1 第四列共 1,028 个回执原样复用，其余空片段保留跳过标记。四十份账本逐份核对第四列认知与未知项。仅第三列重跑，未向模型发送参考链、其他列或账本。
- 系统提示词 SHA-256 为 {sha(R/'PROMPT_A2_C3.md')}。346 份用户消息与基线逐字一致，包括原题、需求、实际返回边界。两遍独立缓存盐。每条实际模板均核对已闭合的思考段，响应核对空思考。Qwen3.8-27B 双 TP2、MTP 2、CUDA 图 512、每副本 16 并发，温度 0.6、top_p 0.95，输出上限按 98,304 减实际输入，最小剩余 {min(q['max_tokens'] for q in read(R/'BUDGETS.json'))}。无条目上限，无额外生成。
- A2 第三列共 {check['lines']} 条非空分点或待解析行，{check['no_info']} 次无相关信息。含格式变体的审计行 {check['issues']}，涉及 {len(read(R/'ANOMALIES.json'))} 次调用。按行保留原文，不做语义合并。每条只存编号、步号、文档编号、信息内容。原始响应可从同名回执追溯。
- 作业步 {idle['job']}.{idle['step']}。退出后显存读数 {idle['idle_mib']} MiB，保留常驻作业。无训练，无 M3 改动。
"""
Path('REPORT.md').write_text(main)
print('\n'.join(quality+cost))
