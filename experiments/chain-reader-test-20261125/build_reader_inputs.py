# -*- coding: utf-8 -*-
"""Build the mechanism-reader test inputs (private: contains BC-Plus material; never publish).

For the 6 hand-referenced trajectories, render two chains with ledger_v133, with the mechanism lines left out:
  ref   - the hand-written reference record
  judge - the v13.1 Judge-built record (run a)
Then write one Judge request per stage (R_stage) and one per whole chain (R_whole),
plus REF_LABELS.internal.json (labels/tiers from ledger_v133 on both records, for scoring only).
Usage: python build_reader_inputs.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODEX = HERE.parent
sys.path.insert(0, str(HERE))
import ledger_v133 as L

IDS = ["205", "18", "853", "270", "301", "183"]
READER_LABELS = ["有进展", "重复核实", "原地打转", "自加限定", "查没问的", "追已排除", "放过线索", "漏采证据", "改正", "冲突不改"]
REF_DIR = CODEX / "chain-v113-holdout-20261124"
STATE_DIR = CODEX / "chain-v131-scale-20261125" / "results" / "STATE"
COND = {}
for p in (CODEX / "chain-state-v10-20261124" / "CONDITIONS_v10.json", REF_DIR / "CONDITIONS_holdout.json"):
    COND.update({k: v for k, v in json.loads(p.read_text(encoding="utf-8")).items() if k != "note"})


def question_of(rows):
    for r in rows:
        q2 = r["calls"].get("Q2")
        for it in (q2 if isinstance(q2, list) else [q2] if q2 else []):
            try:
                return json.loads(it["attempts"][0]["receipt"]["request"]["messages"][1]["content"])["题目原文"]
            except Exception:
                continue
    return ""


def targets_text(st):
    return "；".join(f"{x['object']}｜{' '.join(x.get('conditions') or ['（没问）'])}"
                    + (f"（限定：{x['restriction']}）" if (x.get("restriction") or "").strip() else "")
                    for x in st.get("targets", []))


def state_text(view):
    out = []
    for c, v in view.items():
        mark = v[0]
        if mark == "✔" and v[1]:
            mark += "直" if v[2] else "推"
        out.append(f"{c} {mark}" + (f"({','.join(v[1])})" if v[1] else ""))
    return " ".join(out)


def chain_text(ch):
    return (ch["answer"] or "—") + ("（相连：" + "、".join(
        f"{l['object']}[{' '.join(l.get('conditions') or [])}]" for l in ch["linked"]) + "）" if ch["linked"] else "")


def excl_text(e):
    return (f"排除 {e['object']}（{e.get('reason', '')}；依据 {e.get('basis')}"
            + (f" {' '.join(e.get('basis_conditions') or [])}" if e.get("basis") == "条件" else "")
            + f"；理由{e.get('valid')}）")


def stage_block(st, rs):
    t = st["step"]
    lines = [f"## #{t}", f"- 想查：{targets_text(st)}", f"- 查询：{st.get('query', '')}"]
    if st.get("strict"):
        lines.append(f"- 与之前的调用完全相同：第 {'、'.join(map(str, st['strict']))} 步")
    lines.append(f"- 返回：新 {st.get('new_docs', '?')} 旧 {st.get('old_docs', '?')}")
    for ev in st.get("evidence", []):
        cs = "、".join(f"{c['id']}{'+' if c.get('effect') == '支持' else '−'}" for c in ev.get("conditions", [])) or "无条件"
        lines.append(f"  - {ev['key']} [{ev['doc']}] {ev.get('fact', '')}（关于 {ev.get('about')}；{cs}；{ev.get('strength')}）")
    hd = []
    for k, v in (st.get("verdicts") or {}).items():
        verdict = v.get("verdict") if isinstance(v, dict) else v
        reason = v.get("reason") if isinstance(v, dict) else ""
        hd.append(f"{k} {verdict}" + (f"（{reason}）" if reason else ""))
    hd += [f"{k} 现在采纳" for k in st.get("earlier_adopted", [])]
    hd += [excl_text(e) for e in st.get("excluded", [])]
    lines.append("- 处理：" + ("；".join(hd) if hd else "无"))
    lines.append("- 答案链：" + chain_text(rs["chain"]))
    lines.append("- 状态：" + state_text(rs["view"]))
    if rs["unsupported"]:
        lines.append("- 无据断言：" + "；".join(a["claim"] for a in rs["unsupported"]))
    return "\n".join(lines)


def history_line(st, rs):
    ev = {e["key"]: e for e in st.get("evidence", [])}
    adopted = [k for k, v in (st.get("verdicts") or {}).items()
               if (v.get("verdict") if isinstance(v, dict) else v) == "采纳" and k in ev]
    adopted_txt = "、".join(
        f"{k} {ev[k].get('about')} "
        + "".join(f"{c['id']}{'+' if c.get('effect') == '支持' else '−'}" for c in ev[k].get("conditions", []))
        + ev[k].get("strength", "") for k in adopted)
    parts = [f"#{st['step']} 想查：{targets_text(st)}", f"查询：{str(st.get('query', ''))[:100]}"]
    if st.get("strict"):
        parts.append("与之前的调用完全相同")
    if adopted_txt:
        parts.append("采纳：" + adopted_txt)
    if st.get("earlier_adopted"):
        parts.append("现在采纳：" + "、".join(st["earlier_adopted"]))
    if st.get("excluded"):
        parts.append("排除：" + "、".join(f"{e['object']}（理由{e.get('valid')}）" for e in st["excluded"]))
    parts.append("答案链：" + chain_text(rs["chain"]))
    parts.append("状态：" + state_text(rs["view"]))
    return "；".join(parts)


def main():
    stage_rows, whole_rows, labels = [], [], {}
    for q in IDS:
        ref = json.loads((REF_DIR / f"REF_{q}.json").read_text(encoding="utf-8"))
        rows = [json.loads(l) for l in (STATE_DIR / f"{q}__rep1" / "a.jsonl").read_text(encoding="utf-8").splitlines() if l]
        question = question_of(rows)
        returns = {int(k): v for k, v in ref["returns_text"].items()}
        conds = COND[q]
        cond_txt = "条件清单：\n" + "\n".join(f"{c['id']} {c['text']}" for c in conds)
        judge_rec = dict(ref["record"], steps=[r["record"] for r in rows])
        for source, rec in (("ref", ref["record"]), ("judge", judge_rec)):
            shown = L.run(rec, returns, gold=None, t_belief=None, question_text=question)["steps"]
            scored = L.run(rec, returns, gold=ref["gold"], t_belief=ref["t_belief"], question_text=question)["steps"]
            steps = sorted(rec["steps"], key=lambda s: s["step"])
            labels[f"{source}_{q}"] = [{"step": s["step"], "labels": [x for x in r["labels"] if x in READER_LABELS],
                                       "tier": r["tier"]} for s, r in zip(steps, scored)]
            history = []
            for st, rs in zip(steps, shown):
                body = cond_txt + "\n\n前文：\n" + ("\n".join(history) if history else "（这是第一步）") \
                       + "\n\n本步：\n" + stage_block(st, rs)
                stage_rows.append({"id": f"{source}_{q}_s{st['step']}", "prompt": "prompt_R_stage.txt", "user": body})
                history.append(history_line(st, rs))
            whole = cond_txt + "\n\n思维链：\n" + "\n\n".join(stage_block(st, rs) for st, rs in zip(steps, shown))
            whole_rows.append({"id": f"{source}_{q}", "prompt": "prompt_R_whole.txt", "user": whole, "steps": len(steps)})
    out = HERE / "inputs"
    out.mkdir(exist_ok=True)
    (out / "R_stage.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in stage_rows), encoding="utf-8")
    (out / "R_whole.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in whole_rows), encoding="utf-8")
    (HERE / "REF_LABELS.internal.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(stage_rows), "stage requests;", len(whole_rows), "whole-chain requests")
    print("longest stage input (chars):", max(len(r["user"]) for r in stage_rows),
          "; longest whole chain (chars):", max(len(r["user"]) for r in whole_rows))


if __name__ == "__main__":
    main()
