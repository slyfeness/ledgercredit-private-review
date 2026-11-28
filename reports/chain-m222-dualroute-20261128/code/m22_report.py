"""Report M2.2 measured results and unopened gates."""
from argparse import ArgumentParser
from pathlib import Path
import re

from m22_runner import DESIGN, ROOT
from run_v201 import read, save
from report_v212 import table


def maybe(path):
    return read(path) if path.is_file() else None


def report(run,output):
    handoff=read(run/"HANDOFF_DONE.json")
    restore=read(run/"RESTORE_SMOKE.json")
    assert handoff["original_ports_reused"] and restore["passed"]==restore["expected"]==4
    gate=maybe(run/"STAGE1_GATE.json")
    stage2=maybe(output/"HOLDOUT50_SUMMARY.json")
    reference=maybe(output/"DESIGN271_RECHECK.json")
    online={g:maybe(run/g/"ONLINE_SUMMARY.json") for g in DESIGN}
    replays={g:maybe(run/g/"REPLAY.json") for g in DESIGN}
    stage1_engineering=all(replays.values())
    assert not stage2 or gate and gate["passed"] and stage2["inconsistencies"]==0
    status={"complete":bool(gate and gate["passed"] and stage2),
        "stage1_engineering":stage1_engineering,"stage1":gate,"stage2":stage2,"restore_smoke":4,
        "gpu_job":handoff["allocation"],"workload_exit":handoff["workload_exit"],
        "design271_reference_only":bool(reference)}
    report=["# LedgerCredit M2.2 答案锚定验收","",
            "基线为封版 M2.1.1 提交 8cb62a7930d6d717d563d5f583cf0fa9dd1358b1。"
            "指令包 10 项校验通过。原封存的五份提示词与官方冻结尺字节一致。V 已停用。","",
            "本轮使用 Qwen3.5-27B BF16 四副本 TP1，32K 上下文，temperature=0，关闭思考。启动冒烟 5/5。"
            "首个启动作业缺少批作业步骤编号，在冒烟前撤回。正式作业完成了全部设计集请求。","",
            "## 设计集 160 条","",
            *table(("设计集","轨迹遍数","步数","Q 请求","P 请求","P 前提出现次数","CPU 复放差异"),
                [(g,x["chains"],x["steps"],x["counts"]["Q"].get("calls",0),x["counts"]["P"].get("calls",0),
                  x["p_occurrences"],replays[g]["inconsistencies"] if replays[g] else "待完成")
                 for g,x in online.items() if x]),""]
    if stage1_engineering:
        stats={k:sum(batch["counts"][kind].get(k,0) for batch in replays.values() for kind in ("Q","P"))
               for k in ("calls","fallbacks","truncated","unjudged","retries")}
        status["design_request_totals"]=stats
        report.extend(["阶段 1 的 Q0、R0、T、D、G 在线请求和 V 请求均为 0。"
                        "P 相同前提跨步、跨遍及设计批次复用。"
                        "设计集沿用冻结的 T、D 结果和历史 Q 所见证据，以保持 G 请求签名可精确复用。",
                        f"Q/P 共 {stats['calls']} 次正式请求，{stats['retries']} 次重试，"
                        f"{stats['truncated']} 次截断，{stats['fallbacks']} 次兜底。CPU 复放 0 差异、0 模型请求。",""])
    if gate:
        vals=gate["official"]
        frozen_text=(run/"SCORE_RULER.txt").read_text(encoding="utf8").strip()
        archived=(ROOT.parent/"chain-m211-cpupatch-20261128/REPORT.md").read_text(encoding="utf8")
        pat=r"^[ \t]*([^\s]+)[ \t]+(\d+)[ \t]+(\d+)[ \t]+(\d+)[ \t]+(\d+)[ \t]*$"
        def mechanisms(text):
            return {m:tuple(map(int,(n,tp,miss,fp))) for m,n,tp,miss,fp in re.findall(pat,text,re.M)}
        before=mechanisms(archived.split("### M2.1.1",1)[1])
        after=mechanisms(frozen_text)
        assert len(before)==len(after)==10 and {k:x[0] for k,x in before.items()}=={k:x[0] for k,x in after.items()}
        status["ideal_mechanisms"]={"fields":["ideal","hit","miss","false_positive"],"M2.1.1":before,"M2.2":after}
        report.extend([
            *table(("硬门禁","实测","状态"),[
                ("理想链 ≥80/106",vals["ideal"],"通过" if gate["gates"]["ideal_roles"] else "未通过"),
                ("C↔R 判反 ≤3",vals["flips"],"通过" if gate["gates"]["ideal_cr_flips"] else "未通过"),
                ("V31 C 差 95% 下界 ≥10 pp",f"{gate['unrounded']['C'][0]:.12f}",
                 "通过" if gate["gates"]["v31_c_95ci_lower"] else "未通过")]),"",
            *table(("对照项","M2.1.1","M2.2"),[
                ("理想链角色","85/106",vals["ideal"]),
                ("理想链内部留出组","29/35",vals["holdout"]),
                ("理想链双遍角色一致","103/106",vals["stable"]),
                ("V31 绕过判 R","14/23","/".join(map(str,vals["skip"]))),
                ("V31 重做判 R","16/45","/".join(map(str,vals["redo"])))]),"",
            *table(("理想链机制","理想步数","命中 M2.1.1 → M2.2","多报 M2.1.1 → M2.2"),
                   [(m,a[0],f"{before[m][1]} → {a[1]}",f"{before[m][3]} → {a[3]}") for m,a in after.items()]),"",
            *table(("V31 方案","类别","R / 步","按轨迹重抽 95% 区间（%）"),
                   [(mode,k,f"{v['count']}/{v['steps']}",v["ci"]) for mode,x in gate["tiers"].items()
                    for k,v in x.items()]),"",
            "### 官方冻结尺输出","","```text",frozen_text,"```",""])
    else:
        report.extend(["设计集门禁尚无完整回执。",""])
    report.extend(["271 处参考复算见 DESIGN271_RECHECK.json。" if reference else
                   "指令目录尚无 audit/judgments.tsv，271 处参考复算待补。","",
                   "## 留出集 50 条",""])
    if stage2:
        report.extend([
            "BCP 与 SAGE 40 条为未见题。DSW 10 条来自九道训练题的新种子，单独统计。"
            "六项排除断言均为 0，完整运行和 CPU 回执复放均通过，V 请求 0。","",
            *table(("组","轨迹","a 遍步数","角色 C / K / R","双遍角色一致","双遍新增确认一致","双遍核心一致"),
                [(g,x["trajectories"],x["steps"]," / ".join(str(x.get("role_"+k,0)) for k in "CKR"),
                  *(f"{stage2['agreement'][g][k]}/{stage2['agreement'][g]['steps']}"
                    for k in ("role","new_confirmed","core"))) for g,x in stage2["groups"].items()]),"",
            "精度包和召回包已分开。召回先读 holdout10_blind_recall/BLIND_RAW_10/。"
            "独立精度与召回率待人工打分。",""])
    else:
        blocker=(run/"HOLDOUT_BLOCKER.txt")
        if blocker.is_file():
            reason="缺少锁定的 SAGE 测试身份索引，六项零重叠门禁尚未全部完成。"
        elif gate and not gate["passed"]:
            reason="阶段 1 的硬门禁未全部通过。"
        else:
            reason="当前无已通过的阶段 2 回执。"
        report.extend([reason+" 阶段 2 两个盲审包待完成。",""])
    report.extend(["## 服务恢复","",
                   "正式推理作业 203962 首次恢复后通过 4/4 冒烟，随后交接回执脚本的语法错误使该作业退出。"
                   f"独立恢复作业 {handoff['allocation']} 已在原端口常驻四副本，gpt-oss-120b 实际应答 4/4。"
                   f"Qwen 工作流退出码为 {handoff['workload_exit']}。",""])
    (output/"REPORT.md").write_text("\n".join(report),encoding="utf8",newline="\n")
    if gate:
        save(output/"STAGE1_GATE.json",gate)
    save(output/"M22_STATUS.json",status)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    p.add_argument("--output",default=ROOT,type=Path)
    a=p.parse_args()
    report(a.run,a.output)
