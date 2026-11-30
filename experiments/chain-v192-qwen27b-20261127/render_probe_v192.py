"""Render the directed thinking-probe audit from original receipts and offline judgments."""
from collections import Counter
from pathlib import Path
from statistics import mean, median, quantiles
import sys

from run_v192 import read


def main(root, review_path):
    probe=read(root/"think/THINK_PROBE.json")
    audit=read(review_path)
    assert len(audit)==len(probe["cases"])==12
    gate=probe["gate"]
    token_line=(f'全体平均总输出 {gate["mean_total_output_tokens"]:.2f} token'
                if gate["mean_total_output_tokens"] is not None else "全体平均总输出缺失")
    md=["# v19.2 开思考定向冒烟", "",
        f'固定从上轮 a 遍选取 12 个请求体。开思考、温度 0、presence_penalty 0、输出上限 8192。'
        f'用同一四副本服务并发运行，耗时 {probe["seconds"]:.2f} 秒。',"",
        f'全量门禁 **{"通过" if gate["go"] else "未通过"}**。平均总输出 {token_line} token，'
        f'结束原因为 length 的请求 {gate["truncated"]}/12，合法 JSON 对象 {gate["json_valid"]}/12。'
        f'门禁采用平均 ≤ 1800、截断 0、合法对象 12/12。',"",
        "| 请求 | 槽位 | reasoning token | content token | 总输出 token | 截断 | JSON | 枚举合法 | 核对 |",
        "|---|---|---:|---:|---:|---|---|---:|---|"]
    def nullable(v):
        return "—" if v is None else str(v)
    for i,(r,review) in enumerate(zip(probe["cases"],audit,strict=True),1):
        assert r["path"]==review["path"]
        passed,checked=r["enum_valid"]
        label=f'{r["label"]} s{r["step"]}'
        slot=Path(r["path"]).stem
        tokens=[nullable(r[k]) for k in ("reasoning_tokens","content_tokens","total_output_tokens")]
        line=[str(i)+". "+label,slot,*tokens,"是" if r["truncated"] else "否" if r["attempt"]["finish_reason"] else "未返回",
              "是" if r["json_valid"] else "否",f"{passed}/{checked}" if checked else "—",
              review["assessment"].replace("|","／")]
        md.append("| "+" | ".join(line)+" |")
    md+=["","## Token 分布","",
         "| 口径 | 样本数 | 均值 | 中位数 | P90 | 最大值 |","|---|---:|---:|---:|---:|---:|"]
    for field in ("reasoning_tokens","content_tokens","total_output_tokens"):
        values=[r[field] for r in probe["cases"] if type(r[field]) is int]
        if values:
            p90=quantiles(values,n=10,method="inclusive")[-1] if len(values)>1 else values[0]
            md.append(f"| {field} | {len(values)} | {mean(values):.1f} | {median(values):.1f} | {p90:.1f} | {max(values)} |")
    valid_enum=sum(r["enum_valid"][0] for r in probe["cases"])
    total_enum=sum(r["enum_valid"][1] for r in probe["cases"])
    split=sum(r["token_method"]=="retokenized_split" for r in probe["cases"])
    md+=["",f"枚举项核对 {valid_enum}/{total_enum}。无枚举项的空列表单列为 —。",
         f"总输出以 API usage 为准。思考字段缺少单独的服务端 token 计数时，用同一模型 tokenizer 对返回片段重新分词，共 {split} 条。"
         "content 同样按文本重新分词。两项和总数之间可能相差分隔符、结束符及边界分词。",""]
    failures=Counter(r["attempt"]["error"] or "missing_json" for r in probe["cases"] if not r["json_valid"])
    if failures:
        md += ["", "未拿到合法对象的原因 " + "、".join(f"{k} {v} 条" for k,v in failures.items()) + "。"]
    runtime_path=root/"PROBE_RUNTIME_METRICS.json"
    if runtime_path.is_file():
        metrics=read(runtime_path)["per_replica"]
        smoke=read(root/"microcot/SMOKE.json")["cases"]
        tokens_a=sum(x["attempt"]["output_tokens"] for x in smoke)
        for path in (root/"microcot/receipts").rglob("*.json"):
            tokens_a+=sum(a["output_tokens"] for a in read(path)["attempts"])
        serving_total=int(sum(r["generation_tokens_total"] for r in metrics))
        seen=int(sum(r["num_requests_running"] for r in metrics))
        completed=int(sum(r["request_success_total"] for r in metrics))
        assert seen==12 and completed==read(root/"microcot/SUMMARY.json")["requests"]+len(smoke)
        lower=serving_total-tokens_a
        md += ["", "## 运行中生成量", "",
               f"四个副本采样时各有 3 条 B 请求在运行。生成 token 累计 {serving_total:,}，"
               f"扣除 A 全量及其 5 条冒烟的 {tokens_a:,} token，B 已生成 {lower:,}，"
               f"平均至少 {lower/12:,.2f} token／请求。该下界高于 1,800。"
               "计数器是副本累计量，无法恢复每条请求的思考和正文分项。"]
    (root/"THINK_PROBE_v192.md").write_text("\n".join(md),encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

