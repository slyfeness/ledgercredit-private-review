from pathlib import Path
p=Path.cwd().parent/"chain-v13-scale-20261125"
s=(Path("adapt_delivery_v131.py").read_text(encoding="utf-8"))
s=s[:s.index("b=s.index('groups={}',a)")]
exec(compile(s,"adapt_delivery_prefix","exec"))
b=s.index('    "| 分组',a)
s=s[:a]+'''cache=run["prefix_cache"]
def pct(value):
    return "—" if value is None else f"{value:.2%}"

report += [
    "",
    "截断按实际请求计数。Q2 按单篇新文档统计。token 均值包含有用量回执的重试。旧 14 条沿用手写条件建链。",
    "",
    f"前缀缓存 token 命中率 **{cache['hit_rate']:.2%}**（{cache['hits']:,}/{cache['queries']:,}）。",
    "",
    "| 新 30 条 a 遍（365 步） | v13.1 | v13 |",
    "|---|---:|---:|",
    f"| 平均每步事实数 | {v131_summary['facts_per_step']:.2f}（{v131_summary['facts']} 条） | {v13_summary['facts_per_step']:.2f}（{v13_summary['facts']} 条） |",
    f"| 没理会的事实占比 | {pct(v131_summary['ignored_share'])}（{v131_summary['ignored']}/{v131_summary['facts']}） | {pct(v13_summary['ignored_share'])}（{v13_summary['ignored']}/{v13_summary['facts']}） |",
    f"| 放过线索的步数 | {v131_summary['missed']} | {v13_summary['missed']} |",
    "",
'''+s[b:]
s=s.replace("v13 a 遍证据 | v12.3 a 遍证据","v13.1 a 遍证据 | v13 a 遍证据")
s=s.replace('"results_v13/', '"results_v131/').replace('](results_v13/','](results_v131/')
s=s.replace('"results_v13"/name','"results_v131"/name')
s=s.replace("CONDITIONS_v13_new.json","CONDITIONS_v131_new.json")
s=s.replace('prior_q0=read(prior/"CONDITIONS_v131_new.json")','prior_q0=read(prior/"CONDITIONS_v13_new.json")')
at=s.index('report += ["",\n    "[STATE]')
s=s[:at]+'''report += ["","| 新轨迹 | v13.1 条件数（不含 A） | v13 条件数（不含 A） |",
           "|---|---:|---:|"]
for q in new:
    new_count=len(q0[q]["parsed"]["conditions"])-1 if q0[q]["passed"] else "未判"
    old_count=len(prior_q0[q]["parsed"]["conditions"])-1
    report.append(f"| {q}__rep1 | {new_count} | {old_count} |")
'''+s[at:]
s=s.replace('"trajectories":trajectory}','"trajectories":trajectory,"new_a_v131":v131_summary,"new_a_v13":v13_summary}')
s=s.replace('"cohorts":groups},ensure_ascii=True)', '"cohorts":groups,"new_a_v131":v131_summary,"new_a_v13":v13_summary},ensure_ascii=True)')
assert "v12.3" not in s and 'CONDITIONS_v131_new.json' in s
Path("build_delivery_v131.py").write_bytes(s.encode("utf-8"))
