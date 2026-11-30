"""Render the CPU qualification report from verified returned receipts."""
from argparse import ArgumentParser
from pathlib import Path
import re

from report_v212 import table
from run_v201 import read


def report(root, allocation, job):
    gate=read(root/"STAGE1_GATE.json")
    offline=read(root/"OFFLINE_REPLAY_AUDIT.json")
    cutoff=read(root/"HOLDOUT_MANIFEST.json")
    diagnostic=read(root/"DESIGN271_DIAGNOSTIC.json")
    credit=read(root/"AB_CREDIT_COMPARE.json")["routes"]
    tests=(root/"TEST_RESULTS.txt").read_text(encoding="utf-8-sig")
    passed=re.search(r"Ran (\d+) tests",tests)
    assert passed and tests.strip().endswith("OK")
    assert all(offline[k]==0 for k in ("model_requests","v_calls","inconsistencies","gpu_requests"))
    assert offline["rounds"]==2 and offline["validated_p"]==582
    assert gate["passed"] and cutoff["base_pool"]==150 and cutoff["clean_pool"]==130
    assert cutoff["overlap_with_271"]==cutoff["overlap_with_ideal_or_manual"]==0
    reference=gate["official"]
    p3=diagnostic["p3_regression"]
    tp=p3["reference_true_positives"]
    lines=[
        "# LedgerCredit M2.2.3 纯 CPU 复放与留出验收包",
        "",
        "冻结基线为 M2.2.2 提交 1b9593c4eaf7b3be606b7e7096224461ea32310d。"
        "指令清单 10 项和既有人工审计清单 12 项校验通过。七份提示词与官方评分器字节一致。",
        "",
        f"导出作业 {job} 终态 COMPLETED，所有作业仅分配 6 CPU 和 18 GiB，GPU 0。"
        "初始作业 204357 已完成两轮复放和设计集门禁，随后在缩写轨迹号的诊断断言退出。"
        "续跑 204361 在导出函数的项目路径同名覆盖处退出。修复后复用同一份复放结果，只续做导出。",
        "",
        f"全量单测 {passed[1]} 项通过。常驻 gpt-oss-120b 作业 {allocation} 的前后只读状态均为 RUNNING，"
        "启动时间与节点一致。本次无需切服或发送探测请求。",
        "",
        "## 阶段 1　冻结开发集复放",
        "",
        "保留候选来自 prior、chosen 或 state.candidates 的判断。"
        "G 对候选的命中答案同时检查否定事实本身，沿用原有无效排除口径。路线 A/B 投影和路线 B 主机制口径保持原样。",
        "",
        *table(("批次","轨迹","遍数","步数","复放差异","模型请求"),
               [(g,n,r["chains"],r["steps"],r["inconsistencies"],r["model_requests"])
                for (g,r),n in zip(gate["stage1_replay"].items(),(50,60,50),strict=True)]),
        "",
        f"160 条、246 遍、2,564 步先离线生成输出，再执行两轮逐字段核对，均为 0 差异。"
        f"P 缓存完整校验 582 条（392 + 190），这批回执实际命中 {offline['used_p']} 个不同键。"
        "在线模型请求和 V 调用均为 0。",
        "",
        *table(("门禁","实测","结果"),[
            ("C↔R 判反 ≤3",reference["flips"],"通过"),
            ("路线 B V31 C 差 95% CI 未取整下界 ≥10 pp",f"{gate['unrounded']['C'][0]:.12f} pp","通过"),
            ("复放差异 / 模型请求 / V 调用", "0 / 0 / 0","通过"),
        ]),
        "",
        f"理想链角色 {reference['ideal']}，内部留出 {reference['holdout']}，双遍一致 {reference['stable']}，与 M2.2.2 相同。"
        "完整官方输出见 SCORE_RULER.txt。",
        "",
        "### 271 处旧人工诊断",
        "",
        "这批历史标注仅供参考。指定误判步的规则前后对照如下。",
        "",
        *table(("轨迹/步","M2.2.2 有进展规则","M2.2.3 有进展规则"),
            [(f"{x['trajectory']} / {x['step']}",", ".join(x["m222"]) or "—",", ".join(x["m223"]) or "—")
             for x in p3["targets"]]),
        "",
        f"「有进展」原标对仍保留 {tp['before']}/{tp['total']} → {tp['after']}/{tp['total']}。"
        "各机制的剩余误报和保留数见 DESIGN271_DIAGNOSTIC.json。",
        "",
        "### 路线 A/B 步级信用",
        "",
        *table(("路线","答对均值","答错或未交卷均值","V31 C 差（pp）","V31 R 差（pp）"),
            [(k,f"{r['mean_all']['C']['mean']:+.6f}",f"{r['mean_all']['W_or_N']['mean']:+.6f}",
              f"{r['v31']['C']['gap_pp']:.4f}",f"{r['v31']['R']['gap_pp']:.4f}") for k,r in credit.items()]),
        "",
        "完整分组、区间、敏感性变体和 token 权重口径见 AB_CREDIT_COMPARE.json。",
        "",
        "## 阶段 2　现有轨迹的留出验收包",
        "",
        "150 条基础池只取 a 遍。理想链 10 条不进入基础池，两处已人工复核的 20 条整轨迹从基础池排除，"
        "净池为 prior60 50 条、dev50_new 40 条、old50 非理想 40 条。精度卡片对既有 271 处复核过的触发按五元组排重。"
        "本批来源于既有开发回执，作为人工留出核查，无法用于估计全新轨迹泛化。",
        "",
        *table(("路线","机制","池中合格数","已抽"),
               [(d["route"],m,d["available"],d["sampled"]) for m,d in cutoff["precision"].items()]),
        "",
        f"P 卡片从 {cutoff['p_audit']['unique']} 个唯一键中抽取 {cutoff['p_audit']['sampled']} 条。"
        f"召回包 10 条，与旧 271 处触发有重叠的轨迹数为 "
        f"{sum(r['overlap_271_count']>0 for r in cutoff['recall'])}，"
        f"分组 {dict(cutoff['recall_dataset_counts'])}，结果分布 {dict(cutoff['recall_outcome_counts'])}。",
        "",
        "召回审阅先提供 holdout10_blind_recall/BLIND_RAW_10/。锁定手标后再提供封存输出及两套精度卡片。",
        "",
        "## 人工验收线",
        "",
        "- 路线 B 每类准确率至少 70%，原地打转至少 85%，有进展至少 75%。路线 A 的「该交没交」单列。",
        "- 五组召回各至少 50%，独立列出「知错不改 / 坚持无据候选 / 沿限定走」的召回。",
        "- 人工判定表为空，准确率和召回率待核查。核查完成后不得再依据这批数据调整规则。",
        "",
    ]
    (root/"REPORT.md").write_text("\n".join(lines),encoding="utf8",newline="\n")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("allocation",type=int)
    parser.add_argument("job",type=int)
    args=parser.parse_args()
    report(args.root,args.allocation,args.job)

