from report import main as base_report,read,P,write,iso,dist,dump
from diagnose import diagnose,rules
import statistics,json
def main():
    base_report()
    counts,extra=diagnose()
    summary=read('COST/SUMMARY.json')
    costs=[read('COST/'+item['alias']+'.json') for item in read('MANIFEST.json')]
    cfg=read('CONFIG.json')
    slots=[read('VERIFY/slot'+str(i)+'.json')['before'] for i in range(2)]
    after=read('VERIFY/INFERENCE_DONE.json')['after']
    samples=[json.loads(l) for l in P('COST/resources.jsonl').read_text().splitlines()]
    peaks=[max(t['stats'][i]['kv_cache_usage_perc'] for t in samples) for i in range(2)]
    preempts=[int(a['num_preemptions_total']-b['num_preemptions_total']) for a,b in zip(after,slots)]
    durations=[c['seconds'] for c in costs]
    summary.update(intra_stage=counts,kv_peaks=peaks,preemptions=preempts,noncontiguous_stage_count=len(extra),seconds=dist(durations),
                   empty_bodies=sum(c['empty'] for c in costs),dispatch=read('VERIFY/dispatch.json'))
    dump('COST/SUMMARY.json',summary)
    report=P('REPORT.md').read_text()
    report=report.replace('两次分词的输入 ID 逐条一致','本地、服务端分词和每份响应返回的提示词元 ID 逐条一致')
    baseline='https://github.com/slyfeness/ledgercredit-private-review/tree/1be761ebf866285de8457ea0453c2900a63a9ff6/experiments/Direct-40-P2'
    comparison=f"""## P2 与 P3 的输入和部署

本轮直接以完整轨迹标注 P-ret、P-use、E 和 W，保留 P-use 和 E 供独立复核。沿用 [P2 固定提交]({baseline}) 的全部 40 条输入，含 B13_4。已核对 P2 公开 ZIP 的 SHA-256 为 0f1b768c1d088211b1eb442f50abaf23ca0ee6bc6a4f14fd18067766250c6436 和全部展开文件。来源见 [校验记录](VERIFY/source.log)。

[40 条请求比对](VERIFY/P2_P3_INPUT_DIFF.json) 全部通过。40 份轨迹、40 份用户消息、40 份位置映射、10 份需求和用户模板逐字节一致。正式 HTTP 请求体只替换了[系统提示词](PROMPT_DIRECT_P3.md)及按 98,304 预算重算的 max_tokens。每条仅取第一次正式响应。实际分词和生成预算见[分词核验](VERIFY/tokenization.json)，18 个模型分片、分词器及模板与 P2 一致，见[权重核验](VERIFY/weights.json)。

P2、P3 复用了同一对常驻服务，采用相同的并发分配和采样设置，两次均不设随机种子。下表时间包含各轮实际准备开销，推理时间从首条请求发出算至最后一条返回。

| 设置 | P2 | P3 |
|---|---:|---:|
| MTP 推测词元数 | 3 | 3 |
| 每副本服务并发上限 | 32 | 32 |
| 发出方式 | 各 20 条同时发出 | 各 20 条同时发出 |
| 常驻服务加载时间（本轮额外） | 158 秒（0） | 158 秒（0） |
| 正式推理 | 1,036.4 秒 | {summary['clocks']['inference']:.1f} 秒 |
| 建目录至工程报告 | 1,201.3 秒 | {summary['clocks']['to_report']:.1f} 秒 |

硬件及两个服务的完整命令见 [CONFIG.json](CONFIG.json)。副本输入分别为 {summary['dispatch']['inputs'][0]:,} 和 {summary['dispatch']['inputs'][1]:,} 词元。KV 使用率观测峰值分别为 {peaks[0]:.1%}、{peaks[1]:.1%}，抢占计数增量为 {preempts[0]}、{preempts[1]}。40 条均完成 HTTP 调用，其中空正文 {summary['empty_bodies']} 条。"""
    report=report.replace('## 范围与配置',comparison+'\n\n## 范围与配置')
    report+='\n## 独立工程诊断\n\n[原始诊断明细](VERIFY/INTRA_STAGE_REFERENCES.jsonl) · [阶段顺序补查](VERIFY/structural_supplement.json)\n\n'
    report+='按 LOCATIONS 查每个显式 D 编号的所属阶段。查行为、责任位置、证据和理由四栏。引用类和责任不唯一按事件行计，共存类按阶段计。并行阶段责任栏写明的本阶段 Q 数为 0 或大于 1 时均列出，含只指向思考的事件。各项可能重合，保留 P2 原解析和计数。另有 '+str(len(extra))+' 处离开某阶段后再次出现该阶段的情况。\n\n'
    report+='| 观察项 | 数量 |\n|---|---:|\n'+''.join(f'| {rules[k]} | {n} |\n' for k,n in counts.items())
    report+='\n## 每条轨迹\n\n| 审查 | 副本 | 输入词元 | 生成词元 | 秒 | 结束原因 | 空正文 | 异常记录数 |\n|---|---:|---:|---:|---:|---|---|---:|\n'
    for c in costs:
        a=c['id']
        report+=f"| [{a}](READ/{a}.md) | {c['replica']} | {c['input']} | {c['output']} | {c['seconds']:.2f} | {c['finish']} | {'是' if c['empty'] else '否'} | {len(read('PARSED/'+a+'.json')['exceptions'])} |\n"
    report+='\n## 归档\n\n[工程核验](VERIFY/FINAL.json) 覆盖 40 份响应、329 个阶段、1,715 个文档位置和 15 次不可见返回。公开归档包含 [全部事件](ALL_EVENTS.jsonl)、[逐文件清单](SHA256SUMS) 和[发布说明](PUBLICATION.md)。ZIP 与展开文件逐项校验，压缩包自身大小和摘要单列在交付回执。\n'
    write('REPORT.md',report)
if __name__=='__main__':main()
