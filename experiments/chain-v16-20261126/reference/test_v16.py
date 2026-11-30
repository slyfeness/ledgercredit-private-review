"""Offline tests for ledger_v16 with a scripted fake Judge (fictional data only)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_v16 as L  # noqa: E402

DOC1 = ("title: Merged schools\nVeritus Academy was founded in 1992 through the amalgamation of Holm Girls' School and St. Ade's. "
        "The name Veritus is Latin for truth.")
INP = {
    "question": "A school founded in the 1990s by merging a girls' and a boys' school got a Latin name. Name the girls' school.",
    "conditions": [{"id": "c1", "text": "founded 1990s"}, {"id": "c2", "text": "girls+boys merger"},
                   {"id": "c3", "text": "Latin name"}, {"id": "A", "text": "girls' school name"}],
    "steps": [
        {"step": 1, "query": ["school merger 1990s girls boys Latin name"],
         "before": [{"id": "P1", "text": "Let me search broadly."}],
         "after": [{"id": "N1", "text": "Veritus Academy doesn't seem to have a Latin name, so it's not it."},
                   {"id": "N2", "text": "Let me try other keywords."}],
         "docs": [{"doc": "D1", "title": "Merged schools", "status": "新", "text": DOC1}]},
        {"step": 2, "query": ["Latin name school merger 1990s"],
         "before": [{"id": "P1", "text": "Let me try other keywords."}],
         "after": [{"id": "N1", "text": "Nothing new. Maybe the girls' school from the first search."}],
         "docs": [{"doc": "D1", "title": "Merged schools", "status": "第 1 步见过"}]},
        {"step": 3, "query": ["Holm Girls' School Veritus"],
         "before": [{"id": "P1", "text": "Maybe the girls' school from the first search."}],
         "after": [{"id": "N1", "text": "Going back to step 1: Holm Girls' School merged into Veritus Academy in 1992, and Veritus is Latin."},
                   {"id": "N2", "text": "So the answer is Holm Girls' School."}],
         "answer": [{"id": "ANS1", "text": "The girls' school is Holm Girls' School."}],
         "docs": []},
    ],
}

T_SCRIPT = {
    "school merger 1990s girls boys Latin name": {"targets": [{"object": "未知", "conditions": ["c1", "c2", "c3", "A"]}], "same_target_as": [], "premises": [], "still_used": []},
    "Latin name school merger 1990s": {"targets": [{"object": "未知", "conditions": ["c1", "c2", "c3", "A"]}], "same_target_as": [1],
                                       "premises": [{"quote": "not in the query", "what": "bogus"}], "still_used": []},
    "Holm Girls' School Veritus": {"targets": [{"object": "Holm Girls' School", "conditions": ["c2", "c3"]}], "same_target_as": [], "premises": [], "still_used": []},
}
D_SCRIPT = {"D1": {"facts": [
    {"object": "Holm Girls' School", "quote": "Veritus Academy was founded in 1992 through the amalgamation of Holm Girls' School and St. Ade's.",
     "conditions": [{"id": "c1", "effect": "支持"}, {"id": "c2", "effect": "支持"}], "answer_relation": "就是答案"},
    {"object": "Veritus Academy", "quote": "The name Veritus is Latin for truth.", "conditions": [{"id": "c3", "effect": "支持"}]},
    {"object": "Made Up", "quote": "this sentence is not in the document", "conditions": []}]}}
C_SCRIPT = {
    1: {"changes": [{"type": "否定", "object": "Veritus Academy", "condition": "c3", "said_in": "N1",
                     "quote": "Veritus Academy doesn't seem to have a Latin name, so it's not it.", "basis": "本步返回", "facts": ["F1.1"],
                     "reason": "doesn't seem to have a Latin name"},
                    {"type": "换方向", "object": "", "condition": None, "said_in": "N2", "quote": "Let me try other keywords.",
                     "basis": "无", "facts": [], "reason": "try other keywords"}], "bet": None},
    2: {"changes": [{"type": "新候选", "object": "Nobody", "condition": None, "said_in": "N1", "quote": "a sentence that was never said",
                     "basis": "凭记忆或猜测", "facts": []}], "bet": None},
    3: {"changes": [{"type": "回头", "object": "Holm Girls' School", "condition": None, "said_in": "N1",
                     "quote": "Going back to step 1", "basis": "以前步骤的返回", "facts": ["F1.1"]},
                    {"type": "新候选", "object": "Holm Girls' School", "condition": None, "said_in": "N2",
                     "quote": "So the answer is Holm Girls' School.", "basis": "以前步骤的返回", "facts": []},
                    {"type": "确认", "object": "Holm Girls' School", "condition": "c2", "said_in": "N1",
                     "quote": "Holm Girls' School merged into Veritus Academy in 1992", "basis": "以前步骤的返回", "facts": []}],
        "bet": "Holm Girls' School"},
}
Q_SCRIPT = {
    1: {"bet": None, "answers": [{"qid": "q1", "said": True, "said_in": "N1", "quote": "Veritus Academy doesn't seem to have a Latin name, so it's not it.",
                                  "reason": "doesn't seem to have a Latin name", "handling": ""}], "memory_claims": [], "self_conflicts": []},
    2: {"bet": None, "answers": [], "memory_claims": [], "self_conflicts": []},
    3: {"bet": "Holm Girls' School", "answers": [], "memory_claims": [], "self_conflicts": []},
}
V_SCRIPT = {"Veritus Academy": {"in_question": True, "contradicted_by": ["F1.2"], "verdict": "不成立", "why": "F1.2 says it is Latin"}}


def step_of(user):
    after = user.get("读完返回后的思考") or []
    for st in INP["steps"]:
        if st["after"] == after:
            return st["step"]


class Fake:
    def __init__(self):
        self.log = []

    def __call__(self, kind, system, user):
        self.log.append((kind, user))
        if kind == "T":
            return T_SCRIPT[user["本次查询"][0]]
        if kind in ("D", "DG"):
            return D_SCRIPT.get(user["文档"]["doc"])
        if kind == "C":
            return C_SCRIPT.get(step_of(user))
        if kind == "Q":
            return Q_SCRIPT.get(step_of(user))
        if kind == "V":
            return V_SCRIPT.get(user["放弃的对象"])


P = {k: k for k in ("T", "D", "DG", "C", "Q", "V")}
GOLD = "Holm Girls' School"


def test_targets_and_docs():
    fake = Fake()
    T = L.run_targets(INP, fake, P)
    assert T[2]["new_premises"] == [] and T[2]["same_target_as"] == [1]
    D, calls = L.run_docs(INP, T, fake, P)
    assert [f["id"] for f in D[1]] == ["F1.1", "F1.2"] and calls[1][0]["returned"] == 3 and calls[1][0]["kept"] == 2
    assert "answer_relation" not in D[1][0]
    assert not any("正确答案" in str(u) for _, u in fake.log)
    DG, _ = L.run_docs(INP, T, fake, P, use_gold=True, gold=GOLD)
    assert DG[1][0]["answer_relation"] == "就是答案"
    assert all(("正确答案" in str(u)) == (k == "DG") for k, u in fake.log)
    return T, D, DG


def test_open():
    T, D, _ = test_targets_and_docs()
    fake = Fake()
    out = L.run_chain(INP, T, D, fake, P, mode="open", gold=GOLD)
    s1, s2, s3 = (o["parsed"] for o in out)
    assert s1["turn_types"] == ["否定"], s1
    assert "理由不成立" in s1["turn"] and "F1.2" in s1["turn"]
    assert any(d["dropped"] == "下一步查找目标没变" for d in out[0]["detail"]["dropped"])
    assert s2["turn_types"] == [] and s2["turn"] == "无"
    assert "第 1 步见过" in s2["got"] and "同第 1 步" in s2["intent"]
    assert s3["turn_types"] == ["回头", "新候选", "确认"], s3
    assert s3["old_facts_used"] == ["F1.1"] and s3["bet"] == GOLD
    assert not any("正确答案" in str(u) for _, u in fake.log)


def test_query():
    T, _, DG = test_targets_and_docs()
    fake = Fake()
    out = L.run_chain(INP, T, DG, fake, P, mode="query", gold=GOLD)
    s1, s2, s3 = (o["parsed"] for o in out)
    # step 1: Veritus mentioned but not searched next -> asked -> 否定 with reason, checked by V; Holm unheeded (gold-related)
    q1 = out[0]["calls"]["Q"]["questions"]
    assert [q["object"] for q in q1] == ["Veritus Academy"], q1
    assert s1["turn_types"] == ["否定"] and "理由不成立" in s1["turn"], s1
    assert s1["missed"] == ["F1.1"] and "和正确答案有关" in s1["turn"]
    # step 2: next query turns to Holm, known only from step 1 -> 新候选 + 回头; no 换方向 since a new name explains it
    assert s2["turn_types"] == ["新候选", "回头"], s2
    assert s2["old_facts_used"] == ["F1.1"]
    # step 3: bet becomes Holm -> its conditions confirmed from the step-1 fact
    assert "确认" in s3["turn_types"] and s3["bet"] == GOLD, s3
    conds = sorted(ch["condition"] for ch in out[2]["detail"]["changes"] if ch["type"] == "确认")
    assert conds == ["c1", "c2"], conds
    assert not any("正确答案" in str(u) for _, u in fake.log)


def test_conflict_from_evidence():
    """Evidence negates the bet; the model does not mention it and keeps searching the bet -> 冲突, 先放着."""
    inp = {"question": "q", "conditions": [{"id": "c1", "text": "x"}, {"id": "c2", "text": "y"}], "steps": [
        {"step": 1, "query": ["Zed c1"], "before": [], "after": [{"id": "N1", "text": "Zed is surely it."}],
         "docs": [{"doc": "D9", "title": "t", "status": "新", "text": "Zed was born in 1950, long before the period."}]},
        {"step": 2, "query": ["Zed c2"], "before": [], "after": [{"id": "N1", "text": "Still Zed."}], "docs": []},
        {"step": 3, "query": ["Zed more"], "before": [], "after": [{"id": "N1", "text": "Zed."}], "docs": []}]}
    T = {1: {"targets": [{"object": "Zed", "conditions": ["c1"]}], "same_target_as": [], "new_premises": [], "still_used": []},
         2: {"targets": [{"object": "Zed", "conditions": ["c2"]}], "same_target_as": [], "new_premises": [], "still_used": []},
         3: {"targets": [{"object": "Zed", "conditions": ["c2"]}], "same_target_as": [2], "new_premises": [], "still_used": []}}
    D = {1: [{"id": "F1.1", "step": 1, "doc": "D9", "object": "Zed", "quote": "Zed was born in 1950, long before the period.",
              "conditions": [{"id": "c1", "effect": "否定"}]}], 2: [], 3: []}
    Lg = L.new_ledger(); Lg["bet"] = "Zed"; Lg["candidates"] = [{"object": "Zed", "step": 0, "basis": "凭记忆或猜测"}]

    def judge(kind, system, user):
        return {"bet": "Zed", "answers": [], "memory_claims": [], "self_conflicts": []}
    r = L.run_step(inp, inp["steps"][0], T, D, Lg, judge, P, "query", None)
    ch = [c for c in r["detail"]["changes"] if c["type"] == "冲突"]
    assert ch and ch[0]["handling"] == "先放着" and ch[0]["reason"] == "思考里没提", r["detail"]["changes"]
    assert "思考里没提" in r["parsed"]["turn"]


if __name__ == "__main__":
    test_open()
    test_query()
    test_conflict_from_evidence()
    print("all v16 tests passed")
