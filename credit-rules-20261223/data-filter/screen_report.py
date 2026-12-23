import json
from pathlib import Path

def read(name):
    return json.loads(Path(name).read_bytes())

stats = read("screen.json")
formats = read("format.json")
verify = stats["check"]
assert verify["hit"] == 98 and verify["diff"] == []
assert formats["train"]["rows"] == stats["train"]["n"]
assert formats["val"]["rows"] == stats["val"]["n"]
lines = [
    "# IS-FILTER-01 筛题",
    "",
    f"按原题首搜规则保留 {stats['kept']['n']:,} 道，训练 {stats['train']['n']:,} 道，验证 100 道。",
    "",
    f"在 16,303 道 WIKI23-E5-01 合格题上复用 DS-CMP-02 的 shortcut.py 核心逻辑、原题、16 题一批、Top-3、同一消歧和整词规范化。原 200 题中 98 道命中、102 道未命中，{verify['same_ids']}/200 道返回的段号与顺序完全一致。",
    "",
    "从未进入 DS-CMP-02 且首搜未命中的题中按题号排序，用随机种子 20261222 抽 100 题。已测过的 102 道保留题全部在训练集，Parquet 的 metadata.ds_cmp_02 为 true。",
    "",
    "|范围|题数|按线索树层数计数|题面含原样标准答案|共享答案的题数|重复答案种数|",
    "|---|---:|---|---:|---:|---:|",
]
for key, name in [('source','筛选前'),('hit','首搜命中'),('kept','筛选后'),('train','训练'),('val','验证')]:
    s = stats[key]
    depth = '、'.join(f"{k} 层 {v:,}" for k,v in s['depth'].items())
    lines.append(f"|{name}|{s['n']:,}|{depth}|{s['literal']:,}|{s['repeated_questions']:,}|{s['repeated_values']:,}|")
lines.extend([
    "",
    "原样出现按区分大小写的子串计数。共享答案按标准答案原串聚合，至少出现两次的组内每道题都计入。三项附加统计均未参与筛选。",
    "",
    "train.parquet 与 val.parquet 复用现有 Search-R1 预处理函数及输入字段。题号分别见 train.ids 和 val.ids。逐题首搜命中、保留状态及此前评测标记见 flags.json。原检索响应见 chunks/。",
    "",
    "文件散列见 SCREEN.sha256。Parquet 写入后逐表回读核验。",
])
if not 7200 <= stats["kept"]["n"] <= 9400:
    lines.extend([
        "",
        f"全池首搜命中率为 {stats['hit']['n']/stats['source']['n']:.2%}。原 200 题按旧库覆盖条件抽样，不能代表新库扩大后的全部题。前述区间来自原样本的外推。",
    ])
for key in ("train", "val"):
    m = formats[key]
    lines.append(f"{key} 的最长无工具模板输入为 {m['longest_prompt_without_tools']} token，超过 1,024 token 的有 {m['prompts_over_1024_without_tools']} 道。")
Path("SCREEN.md").write_text("\n".join(lines) + "\n")
