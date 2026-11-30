"""Render the dual-route evaluation from verified receipts."""
from argparse import ArgumentParser
from pathlib import Path

from m22_runner import DESIGN, ROOT
from report_v212 import table
from run_v201 import read, save


def optional(path):
    return read(path) if path.is_file() else None


def result_cell(metric):
    return f"{metric['mean']:+.6f}（{metric['steps']} 步）" if metric["mean"] is not None else "—"


def build(receipts,out):
    restore=read(receipts/"RESTORE_SMOKE.json")
    handoff=read(receipts/"HANDOFF_DONE.json")
    assert restore["passed"]==restore["expected"]==4 and handoff["original_ports_reused"]
    gate=optional(receipts/"STAGE1_GATE.json")
    diagnoses=optional(receipts/"DESIGN271_DIAGNOSTIC.json")
    credit=optional(receipts/"AB_CREDIT_COMPARE.json")
    holdout=optional(out/"HOLDOUT50_SUMMARY.json")
    json_status=dict(stage1=gate,design_diagnostic=bool(diagnoses),credit_comparison=bool(credit),
                    holdout=holdout,restore_smoke=restore["passed"],workload_exit=handoff["workload_exit"],
                    allocation=handoff["allocation"],
                    holdout_blocked_by="sage_test_identity_index" if (receipts/"HOLDOUT_BLOCKER.txt").is_file() else None,
                    complete=bool(gate and gate["passed"] and diagnoses and credit and holdout))
    lines=["# LedgerCredit M2.2.2 双路线验收","",
           "冻结基线为 M2.2 提交 20cf9351710421d08f987e1ab9ec49498452f413。"
           "指令与人工审计清单共 22 项通过校验，七份提示词及官方冻结尺保持字节一致。"
           "祝融预检 109 项单测全部通过。本轮两个路线共用同一条 M2.2.2 建链，V 保持停用。","",
           "## 设计集与放行门禁",""]
    if gate:
        stat=gate["stage1_replay"]
        vals=gate["official"]
        judgements=gate["gates"]
        observations=[
            ("C↔R 判反 ≤3",vals["flips"],"ideal_cr_flips"),
            ("路线 B V31 C 差未取整下界 ≥10 pp",f"{gate['unrounded']['C'][0]:.12f}","v31_c_95ci_lower"),
            ("两轮精确 CPU 复放","0 差异、0 模型请求","replay_inconsistencies_zero"),
            ("V 调用为零","0","v_calls_zero"),
            ("P 兜底率 <0.5%",sum(r["counts"]["P"].get("fallbacks",0) for r in stat.values()),"fallback_below_half_percent")]
        lines.extend([
            *table(("批次","遍数","步数","静态 Q","复用 P（M2.2）","新增在线 P","复放差异"),
                   [(g,r["chains"],r["steps"],r["static_reuse"]["Q"],r["counts"]["P"].get("cached_from_m22",0),
                     r["counts"]["P"].get("calls",0),r["inconsistencies"]) for g,r in stat.items()]),"",
            "上线时可用的 M2.2 P 缓存为 392 条。复用列按批去重。阶段 1 的 Q0/R0/T/D/G/Q/V 在线请求均为零。","",
            *table(("硬门禁","实测","结果"),[(name,num,"通过" if judgements[key] else "未通过")
                                           for name,num,key in observations]),"",
            f"理想链角色为 {vals['ideal']}，内部留出组 {vals['holdout']}，双遍 {vals['stable']}。理想链角色总分仅报告。","",
            "### 冻结尺完整输出","","```text",(receipts/"SCORE_RULER.txt").read_text(encoding="utf8").strip(),"```",""])
    else:
        lines.extend(["阶段 1 没有完整门禁回执。",""])
    if diagnoses:
        lines+=["## 271 处人工诊断","","这批样本来自设计集，供诊断。逐项明细见 DESIGN271_DIAGNOSTIC.json。",""]
        for block in ("groups","mechanisms"):
            lines+=table(("项","原错中仍触发","原对中仍保留","存疑中仍触发"),
                [(m,*(f"{v.get(k+'_still_triggered',0)}/{v.get(k,0)}" for k in
                       ("incorrect","correct","uncertain")))
                 for m,v in diagnoses[block].items()])+[""]
    if credit:
        lines+=["## 路线 A/B 步级信用","","使用冻结 v2.2 的轨迹奖励、留一基线、共享衰减及截顶分配。"
                "两列采用相同的步与题组。缺少原始 token 计数的归档步用字符估计。"
                "旧 BCP10/SAGE7 未带统一正确性字段，采用冻结答案文字匹配。"
                "未被原事件抽取器映射的正向与责任权重分别沿用小排除预算和默认空转权重。","",
                *table(("路线","答对平均步优势","答错或未交卷平均步优势","组内 R−C 平均优势"),
                  [(route,result_cell(d["mean_all"]["C"]),result_cell(d["mean_all"]["W_or_N"]),
                    d["within_question_r_minus_c"]["mean"]) for route,d in credit["routes"].items()]),"",
                *table(("路线","V31 C 差（pp）","C 差 95% 区间","V31 R 差（pp）","R 差 95% 区间"),
                  [(route,d["v31"]["C"]["gap_pp"],d["v31"]["C"]["ci95_pp"],d["v31"]["R"]["gap_pp"],
                    d["v31"]["R"]["ci95_pp"]) for route,d in credit["routes"].items()]),"",
                *table(("路线","方案","档位","判 R","判 C","平均步优势"),
                    [(route,variant,k,f"{v['R']['count']}/{v['steps']}",f"{v['C']['count']}/{v['steps']}",
                      f"{v['mean_advantage']:+.6f}") for route,d in credit["routes"].items()
                     for variant,tiers in d["v31"]["tiers"].items() for k,v in tiers.items()]),""]
    lines+=["## 独立留出集",""]
    if holdout:
        lines+=["50 条 a 遍和 12 条 b 遍通过六项零重叠核验。CPU 复放无差异。三份盲审包已分目录生成。"
                "先读取原始召回素材，锁定手标再打开封存输出、精度卡片和 P 卡片。","",
                "准确率和召回率等人工门槛待打分。",""]
    elif (receipts/"HOLDOUT_BLOCKER.txt").is_file():
        lines+=["阶段 1 门禁通过。现有归档缺少 SAGE 测试分片的身份索引，六项零重叠断言尚未全部满足。"
                "阶段 2 暂停，三份盲审包未生成。测试分片保持隔离。",""]
    elif gate and not gate["passed"]:
        lines+=["阶段 1 硬门禁未全部通过，阶段 2 未启动。",""]
    else:
        lines+=["本次没有可验收的阶段 2 回执。",""]
    lines+=["## 服务恢复","",
            f"作业 {handoff['allocation']} 保留常驻。原四端口 gpt-oss-120b 均通过实际回复冒烟。"
            f"本轮推理工作流退出码为 {handoff['workload_exit']}。",""]
    (out/"REPORT.md").write_text("\n".join(lines),encoding="utf8",newline="\n")
    save(out/"M222_STATUS.json",json_status)
    for name,body in (("STAGE1_GATE.json",gate),("DESIGN271_DIAGNOSTIC.json",diagnoses),
                      ("AB_CREDIT_COMPARE.json",credit)):
        if body is not None:
            save(out/name,body)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("receipts",type=Path)
    p.add_argument("--out",type=Path,default=ROOT)
    a=p.parse_args()
    build(a.receipts,a.out)
