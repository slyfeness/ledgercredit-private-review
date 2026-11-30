"""Summarize exact replay and invoke the supplied scorer without modifying it."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from stability_v201 import core_ledger

ROOT=Path(__file__).resolve().parent
RUN=ROOT/"v211_run"
GROUPS={"BCP10":(10,106),"SAGE7":(7,59),"DSW7":(7,74),"V31":(26,324)}
VOCAB=("有进展","改正","原地打转","重复核实","自加限定","沿限定走","坚持无据候选","知错不改","无效排除","放过线索")


def get(name):
    return json.loads((RUN/name).read_bytes())


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def table(cells,values):
    return "\n".join(["| "+" | ".join(cells)+" |","|"+"---|"*len(cells),
        *["| "+" | ".join(map(str,row))+" |" for row in values]])


summary=get("SUMMARY.json")
sealed=get("REPLAY.json")
end=get("HANDOFF_DONE.json")
assert sealed["inconsistencies"]==0 and sealed["chains"]==100 and sealed["steps"]==1126
assert {k:v for k,v in sealed.items() if k!="inconsistencies"}=={k:v for k,v in summary.items() if k!="seconds"}
assert end["workload_exit"]==0 and end["recovered_replicas"]==4 and end["replay_sealed"]
assert end["original_ports_reused"]
assert get("RESTORE_SMOKE.json")["passed"]==4
assert get("SMOKE.json")["passed"]==5
assert get("SERVICE.json")["context"]==32768
assert summary["fallbacks"]==get("FALLBACKS.json")
assert summary["input_sha256"]=="09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f"
unit_modes={"a","b"}
stability={}
mechanisms={}
breakdown={}
audit=Counter()
for group,(traj_count,steps) in GROUPS.items():
    base=RUN/"results"/group
    tr=[f for f in sorted(base.iterdir()) if f.is_dir()]
    assert len(tr)==traj_count and all({f.stem for f in t.glob("*.jsonl")}==unit_modes for t in tr)
    by_mode={mode:Counter() for mode in ("a","b")}
    audit_group=Counter()
    eq=total=0
    for t in tr:
        a,b=(rows(t/f"{mode}.jsonl") for mode in ("a","b"))
        assert len(a)==len(b)
        for x,y in zip(a,b,strict=True):
            assert x["step"]==y["step"]
            eq+=core_ledger(x["ledger_after"])==core_ledger(y["ledger_after"])
            total+=1
        for mode,arr in (("a",a),("b",b)):
            for r in arr:
                m=r["mechanisms"]
                assert set(m)<=set(VOCAB) and len(m)==len(set(m))
                by_mode[mode].update(m)
                fields={
                    "D 跨角色支持降级":r["audit"].get("cross_role_support_demoted",0),
                    "D 跨角色否定降级":r["audit"].get("cross_role_negation_demoted",0),
                    "D 缺 requires":r["audit"].get("missing_requires",0),
                    "D 冲突引文不匹配":r["audit"].get("invalid_conflict_span",0),
                    "T 删除查询外实体":r["intent"]["audit"].get("outside_query_objects",0),
                    "T 清理无效目标":r["intent"]["audit"].get("filtered_objects",0),
                    "T 合并同名目标":r["intent"]["audit"].get("duplicate_targets",0),
                    "T 超过四项上限":r["intent"]["audit"].get("capped_targets",0),
                }
                q=r["q_verified"]["audit"]
                for label,k in (
                    ("Q 无效定位","bad_locator"),("Q 删除无效证据号","bad_evidence_id"),
                    ("Q 待验证降为只是提到","missing_demoted"),("Q 文档依据降为记忆","basis_demoted"),
                    ("Q 无效冲突","bad_conflict"),("Q 无效前提词","bad_assumption_term"),
                    ("Q 无效讨论项","bad_discussed"),("Q 关联角色押注拦截","linked_bet_blocked"),
                    ("Q 非答案角色押注拦截","nonanswer_bet_blocked"),("V 假排除回滚","v_rolled_back"),
                    ("V 无效判决","v_invalid"),("前提因在题干中被过滤","premise_question_filtered"),
                    ("前提因已有文档支持被过滤","premise_supported_filtered"),("重复前提被过滤","premise_duplicate_filtered")):
                    fields[label]=q[k]
                for label,k in (
                    ("Q 删除内容不匹配的引用","evidence_content_filtered"),
                    ("Q 合并同实体讨论","discussed_merged"),
                    ("Q 冲突因范围或定位文本被过滤","q_conflict_filtered"),
                    ("Q 路人否定只入 dismissed","dismissed_new"),
                    ("V 无新证据的重复拒绝跳过","repeat_rejection_no_new_evidence"),
                    ("前提年份落在题目条件范围","premise_year_in_range_filtered")):
                    fields[label]=q[k]
                fields["空步跳过 Q"]=int(r["audit"]["q_skipped_empty_step"])
                audit_group.update(fields)
    assert total==steps
    stability[group]=[eq,total]
    mechanisms[group]={m:{k:v[k] for k in VOCAB} for m,v in by_mode.items()}
    audit.update(audit_group)
    breakdown[group]=dict(audit_group)

score=subprocess.run([sys.executable,"reference/score_ruler.py","--format","v21","--root","."],
                     cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
(ROOT/"SCORE_RULER.txt").write_bytes(score.stdout)
raw=score.stdout.decode("utf8")
assert "== 理想链" in raw and "== V31" in raw and "  缺" not in raw
g=get("G_SUMMARY.json")
regressions=[]
for name,mode,step in (("T_342_a_s7.internal.json","a",7),("T_342_b_s6.internal.json","b",6)):
    attempts=get(name)["attempts"]
    last=attempts[-1]
    regressions.append((mode,step,len(attempts),last["finish_reason"],last["output_tokens"],
                        last["request"]["max_tokens"],len((last["parsed"] or {}).get("targets",[]))))
rows_report=[
    "# LedgerCredit v21.1","",
    f"完成 50 条轨迹×2 遍，共 1,126 步。实际采集与写入 {summary['seconds']:.2f} 秒。"
    "全量回执离线复放 0 不一致。gpt-oss-120b 在原端口恢复 4/4。25 项单测在切服前全部通过。","",
    table(("kind","逻辑请求","实际请求","未判","截断","截断重试","JSON 重试","复用","兜底"),[
        (k,*(v.get(key,0) for key in ("logical","calls","unjudged","truncated","truncation_retries",
                                      "json_retries","reused","fallbacks")))
        for k,v in summary["counts"].items()]),"",
    "## 逐次兜底回执","",
    table(("kind","范围","位置","原因"),[(f["kind"],f["scope"],f["slot"],f["error"]) for f in summary["fallbacks"]]),
    f"合计 {len(summary['fallbacks'])} 次。D 复用仅限原请求逐字段相同且响应有效。","",
    "## 上轮截断位置复查（BCP10 342）","",
    table(("遍","步","请求次数","终止原因","输出 token","输出预算","模型返回目标数"),regressions),"",
    f"G 目标 {g['facts']} 条证据，经输入去重后 {g['unique_requests']} 次逻辑调用，缺参考答案 {g['missing_reference']} 条，"
    f"有效 JSON 中未过 G 结构校验 {g['invalid']} 条。标签计数 {g['labels']}。","",
    "## 各组核心账本跨遍一致","",
    table(("组","一致步数","比较步数","一致率"),[(k,v[0],v[1],f"{v[0]/v[1]:.1%}") for k,v in stability.items()]),"",
    "## 机制触发次数（每组 a / b）","",
    table(("机制",*GROUPS),[(k,*(f"{mechanisms[g]['a'][k]} / {mechanisms[g]['b'][k]}" for g in GROUPS)) for k in VOCAB]),"",
    "## 程序降级与核验计数（两遍合计）","",
    table(("项","合计",*GROUPS),[(k,v,*(breakdown[g][k] for g in GROUPS)) for k,v in audit.items()]),"",
    (ROOT/"RULE_DECISIONS.md").read_text(encoding="utf8").rstrip(),"",
    "## score_ruler.py 原始输出","","```text",raw.rstrip("\n"),"```","",
]
(ROOT/"REPORT.md").write_text("\n".join(rows_report),encoding="utf8",newline="\n")
(ROOT/"REPORT_METRICS.json").write_text(json.dumps(dict(core_ledger=stability,mechanisms=mechanisms,
    audit=dict(audit),audit_by_group=breakdown,scorer_sha256=sha256(score.stdout).hexdigest()),
    ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
print(raw,end="")
