import json,os,re,hashlib
from pathlib import Path
def obj(name):return json.loads(Path(name).read_bytes())
cfg=obj('CPU.json')
step=os.environ['SLURM_JOB_ID']+'.'+os.environ['SLURM_STEP_ID']
probe=obj(f'logs/probe.{step}.json')
Path('STARTUP.json').write_text(json.dumps(probe,indent=1,ensure_ascii=False))
s=probe['health']['startup']
stats=obj('RESULT.json')
m=obj('INFOSEEK.json')
d=obj('alignment.json')
ix=obj('fast/layout.json')
a=obj('acceptance.json')
sp=obj('SPEED.json')
n=stats['unique']
rows=d['rows']
assert rows==ix['ends'][-1]==cfg['entries']==14177212
assert d['exact']==1000 and probe['identical'] and m['eligible']==len(obj('eligible.json'))
def ratio(x,y):return f'{x:,} / {y:,}（{x/y:.2%}）'
miss='\n'.join(f"- {x['query']} → {x['top1']}" for x in stats['examples']) or '未发现未命中。'
after=probe['released']['used_device_bytes_after']
before=probe['released']['used_device_bytes_before']
deltas=', '.join(f'{(x-y)/2**30:.2f}' for x,y in zip(before,after))
tot=sum(Path(f'parts/{i:03}.faiss').stat().st_size for i in range(256))
doc=f"""# WIKI23-E5-01

以原 TFDS 20230601.en 的 {rows:,} 段为单位，建成四卡 E5 检索服务。随机 1,000 段逐元素复核一致。InfoSeek-Hard 全部线索条目有标题覆盖的题目为 {ratio(m['eligible'],m['unique'])}。

## 语料与向量

|项目|结果|
|---|---|
|输入|{os.environ['F']}/passages，256 个只读分片，未重切|
|条目、段数、向量数|6,672,479、{rows:,}、{rows:,}|
|编码|{os.environ['Q']}/e5-base-v2，FP16 前向，768 维，masked mean + L2 归一化|
|文档|passage: "标题" 后换行接整段原文。含特殊标记的 E5 输入最多 512 token|
|查询|query: 后接查询，最长 256 token。复用 wiki-18 的 Encoder 和 HTTP 处理函数|
|E5 长度超过 512|{ratio(d['truncated'],rows)}，最长 {d['longest']}。只影响编码，服务仍返回完整切段|
|CPU 分词|{cfg['checked']} 例与原分词逻辑相同，先导四卡各 32 例与原 Encoder 完全相同|
|编码先导|{sp['rows']:,} 段，合计 {sp['rate']:.1f} 段/秒，外推 {60*sp['estimate_hours']:.1f} 分钟|
|向量校验|随机种子 20261222，{d['exact']}/1,000 完全一致。用原段重新分词，保持原批次和长度，逐元素比对持久化向量|
|存储|parts 下 256 份 FP32 FAISS IndexFlatIP 共 {tot:,} 字节。fast 下四份 FP16 共 {s['bytes']:,} 字节|
|复核|pack.py 逐片校验 SHA、核查 FP16 转回 FP32 后全部值一致。验收时复查 fast 每段文件范围的摘要并记录 SHA256SUMS。启动不重新扫描|
|工作目录|{Path.cwd()}|

## 检索验收

固定使用 DS-CMP-01 的 InfoSeek 200 道训练来源题目，直接检索各题的线索标题。标题口径沿用 HTML 解码、大小写、NFKD 去组合符、去双引号与首尾空格。Top-5 按段返回，比较段标题，不重排或去重。

|项目|结果|
|---|---|
|200 题线索标题全部存在|{m['old_200_eligible']}/200|
|去重标题 Top-5 命中|{ratio(stats['found'],n)}|
|按题内标题计 Top-5 命中|{ratio(stats['hits_with_multiplicity'],stats['with_multiplicity'])}|
|题内全部标题分别检索均命中|{stats['questions_all']}/200|
|题内至少一个标题命中|{stats['questions_any']}/200|
|精度对照 Top-1 段 ID 相同|{ratio(stats['top1_equal'],n)}|
|Top-3 段 ID 及顺序全部相同|{ratio(stats['ordered3_equal'],n)}|
|Top-3 段集合相同|{ratio(stats['set3_equal'],n)}|
|Top-3 共有段占比|{ratio(stats['overlap3'],3*n)}|

精度对照共用查询向量，分别使用 GPU FlatIP FP16 与 FP32 距离计算。FP32 文件保存的是半精度前向结果扩展为 FP32 的值。确认写回半精度无损后，从同一内存副本还原 FP32 值。这里没有改用全精度模型重新编码。逐条结果见 hits.json。

未命中示例，左边为线索标题，右边为首个返回标题。

{miss}

## InfoSeek 重新筛选

只用 InfoSeek-Hard-18K.jsonl。原始 {m['lines']:,} 行，按题文去重保留首条后 {m['unique']:,} 题，要求整棵线索树每个链接的标题都能匹配。

|语料|可用题数|
|---|---|
|wiki-18|{ratio(m['old'],m['unique'])}|
|wiki-23|{ratio(m['eligible'],m['unique'])}|
|二者均覆盖|{m['both']:,}|
|仅 wiki-23|{m['eligible']-m['both']:,}|
|仅 wiki-18|{m['old']-m['both']:,}|

eligible.json 为题号清单。标题覆盖只表示条目存在，不保证能检索出答案。

## 服务实测

|项目|结果|
|---|---|
|启动至 /health|{probe['seconds']:.2f} 秒，独立进程，从 Python 启动前计时|
|索引读取|{s['read_seconds']:.2f} 秒，{s['streams']} 路，并行加载 E5，O_DIRECT={s['direct_io']}|
|E5 加载及预热|{s['model']:.2f} 秒，与读盘有重叠|
|四卡装载|{s['load']['seconds']:.2f} 秒，含 FAISS add 接口要求的临时浮点展开|
|5 个固定问题，串行首次 / 同组复测|{probe['cold_qps']:.2f} / {probe['warm_qps']:.2f} 查询/秒，Top-3|
|一次请求 5 问|{probe['batch5_qps']:.2f} 查询/秒，Top-5 带分数|
|释放 / 从内存重新装载|{probe['released']['seconds']:.2f} / {probe['restored']['seconds']:.2f} 秒，5 问逐段复核内容与顺序一致|
|四卡释放量（GiB）|{deltas}|

旧服务 246580.108 读取 64,559,075,373 字节 FP32 单文件，第一次上卡用 22.20 秒。原脚本启动路径调用 faiss.read_index 并打开原语料缓存，没有额外的全库哈希扫描。旧启动约 11 分钟的其余部分包括共享盘读取、模型与依赖初始化，未独立计时。新测试使用本地内存保留四片，O_DIRECT 可绕过计算节点页缓存，无法排除共享存储服务端缓存。自检时未加载 4B，未恢复 DS-CMP-01。启动脚本及并行接口见 README.md。
"""
assert not re.search(r'sk-|hf_|ghp_|github_pat_|api_key|Authorization: Bearer',doc,re.I)
Path('REPORT.md').write_text(doc)
print('REPORT OK',step)
