"""Offline tests for ledger_v163 with a scripted fake Judge (fictional data only)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_v163 as L  # noqa: E402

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
                                  "stance": "放弃", "reason": "doesn't seem to have a Latin name", "handling": ""}], "memory_claims": [], "self_conflicts": []},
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


def test_v161_fixes():
    """stance 接受 -> 确认 (not 否定); a document id is not a bet; final answer over an open conflict -> 圆过去;
    a premise quoting an object from earlier returns is filtered."""
    inp = {"question": "Which car? c1 c2", "conditions": [{"id": "c1", "text": "x"}, {"id": "c2", "text": "y"}], "steps": [
        {"step": 1, "query": ["rally winners"], "before": [], "after": [{"id": "N1", "text": "The rally was clearly the Alpen Rally."}],
         "docs": [{"doc": "D1", "title": "t", "status": "新", "text": "The Alpen Rally was held in 1966. Zed won it."}]},
        {"step": 2, "query": ["Alpen Rally Zed"], "before": [], "after": [{"id": "N1", "text": "docid 8001 looks promising; Zed is the one."}], "docs": []},
        {"step": 3, "query": ["Zed car"], "before": [], "after": [{"id": "N1", "text": "Done."}],
         "answer": [{"id": "ANS1", "text": "The answer is Zed's car."}], "docs": []}]}
    T = {1: {"targets": [{"object": "未知", "conditions": ["c1"]}], "same_target_as": [], "new_premises": [], "still_used": []},
         2: {"targets": [{"object": "Zed", "conditions": ["c2"]}], "same_target_as": [],
             "new_premises": [{"id": "S2.1", "step": 2, "quote": "Alpen Rally", "what": "x"}], "still_used": []},
         3: {"targets": [{"object": "Zed", "conditions": ["c2"]}], "same_target_as": [], "new_premises": [], "still_used": []}}
    D = {1: [{"id": "F1.1", "step": 1, "doc": "D1", "object": "Alpen Rally", "quote": "The Alpen Rally was held in 1966.",
              "conditions": [{"id": "c1", "effect": "支持"}]}], 2: [], 3: []}
    script = {1: {"bet": None, "answers": [{"qid": "q1", "said": True, "said_in": "N1", "quote": "The rally was clearly the Alpen Rally.",
                                            "stance": "接受", "reason": ""}], "memory_claims": [], "self_conflicts": []},
              2: {"bet": "docid 8001", "answers": [], "memory_claims": [],
                  "self_conflicts": [{"object": "Zed", "condition": "c2", "said_in": "N1", "quote": "Zed is the one", "handling": "先放着"}]},
              3: {"bet": "Zed", "answers": [], "memory_claims": [], "self_conflicts": []}}
    def judge(kind, system, user):
        for st in inp["steps"]:
            if st["after"] == user.get("读完返回后的思考"):
                return script[st["step"]]
    out = L.run_chain(inp, T, D, judge, P, mode="query")
    c1 = out[0]["detail"]["changes"]
    assert not any(c["type"] == "否定" for c in c1), c1                              # accepted, not dropped
    assert any(c["type"] == "确认" and c["object"] == "Alpen Rally" and c["condition"] == "c1" for c in c1), c1
    assert out[1]["parsed"]["bet"] is None, out[1]["parsed"]                     # docid rejected, previous bet (None) kept
    assert out[1]["parsed"]["self_premise"] == "", out[1]["parsed"]               # 'Alpen Rally' appeared in step-1 returns
    c3 = [c for c in out[2]["detail"]["changes"] if c["type"] == "冲突"]
    assert c3 and c3[0]["handling"] == "圆过去", out[2]["detail"]["changes"]
    assert "换方向" not in sum((o["parsed"]["turn_types"] for o in out), [])


def test_competing_evidence():
    """Searching for the Sett trait (c3); the returns say Galio fills c3; the model mentions it and keeps checking Sett's c3
    -> 冲突 去核实 the first time (behaviour decides, not the Judge's word); the same contradiction again -> 先放着."""
    inp = {"question": "q", "conditions": [{"id": "c3", "text": "summoned unit"}], "steps": [
        {"step": 1, "query": ["Sett trait summon"], "before": [], "after": [{"id": "N1", "text": "Galio is summoned, but I still think it is Sett."}],
         "docs": [{"doc": "D1", "title": "t", "status": "新", "text": "Once your team loses half its health, Galio is summoned."}]},
        {"step": 2, "query": ["Sett ability"], "before": [], "after": [{"id": "N1", "text": "Sett."}], "docs": []}]}
    T = {1: {"targets": [{"object": "Sett", "conditions": ["c3"]}], "same_target_as": [], "new_premises": [], "still_used": []},
         2: {"targets": [{"object": "Sett", "conditions": ["c3"]}], "same_target_as": [], "new_premises": [], "still_used": []}}
    D = {1: [{"id": "F1.1", "step": 1, "doc": "D1", "object": "Galio", "quote": "Once your team loses half its health, Galio is summoned.",
              "conditions": [{"id": "c3", "effect": "支持"}]}], 2: []}
    def judge(kind, system, user):
        qs = user.get("程序的问题") or []
        ans = [{"qid": q["qid"], "said": True, "said_in": "N1", "quote": "Galio is summoned, but I still think it is Sett.",
                "stance": "只是提到", "handling": "先放着"} for q in qs]
        return {"bet": "Sett", "answers": ans, "memory_claims": [], "self_conflicts": []}
    out = L.run_chain(inp, T, D, judge, P, mode="query")
    c = [x for x in out[0]["detail"]["changes"] if x["type"] == "冲突"]
    assert c and c[0]["object"] == "Sett" and c[0]["handling"] == "去核实", out[0]["detail"]["changes"]
    assert not any(x["type"] == "否定" for x in out[0]["detail"]["changes"])


def test_repeat_and_related_conflict():
    """Step 1: the returns deny c3 for the town of the school it bets on, it notices, and the next query checks the school's c3
    -> 冲突 on the bet, 去核实. Step 2: the same contradiction shows up again, still on it -> 先放着.
    Step 3: it submits the school -> 圆过去."""
    inp = {"question": "q", "conditions": [{"id": "c3", "text": "town history"}], "steps": [
        {"step": 1, "query": ["Holm town history"], "before": [], "after": [{"id": "N1", "text": "Springs was founded in 1904, too late. Let me check again."}],
         "docs": [{"doc": "D1", "title": "t", "status": "新", "text": "Springs was established in 1904."}]},
        {"step": 2, "query": ["Holm Springs 19th century"], "before": [], "after": [{"id": "N1", "text": "Springs again says 1904, but I will go with Holm."}],
         "docs": [{"doc": "D2", "title": "t", "status": "新", "text": "Springs, a town established in 1904."}]},
        {"step": 3, "query": ["Holm girls school"], "before": [], "after": [{"id": "N1", "text": "Done."}],
         "answer": [{"id": "ANS1", "text": "Holm Girls' School; Springs has mining history from 1889."}], "docs": []}]}
    T = {1: {"targets": [{"object": "Holm Girls' School", "conditions": ["c3"]}], "same_target_as": [], "new_premises": [], "still_used": []},
         2: {"targets": [{"object": "Holm Girls' School", "conditions": ["c3"]}], "same_target_as": [1], "new_premises": [], "still_used": []},
         3: {"targets": [{"object": "Holm Girls' School", "conditions": ["A"]}], "same_target_as": [], "new_premises": [], "still_used": []}}
    D = {1: [{"id": "F1.1", "step": 1, "doc": "D1", "object": "Springs", "quote": "Springs was established in 1904.", "conditions": [{"id": "c3", "effect": "否定"}]}],
         2: [{"id": "F2.1", "step": 2, "doc": "D2", "object": "Springs", "quote": "Springs, a town established in 1904.", "conditions": [{"id": "c3", "effect": "否定"}]}], 3: []}
    def judge(kind, system, user):
        qs = user.get("程序的问题") or []
        after = user["读完返回后的思考"][0]
        ans = [{"qid": q["qid"], "said": True, "said_in": "N1", "quote": after["text"].split(",")[0], "stance": "只是提到", "handling": "去核实"} for q in qs]
        return {"bet": "Holm Girls' School", "answers": ans, "memory_claims": [], "self_conflicts": []}
    Lg = L.new_ledger(); Lg["bet"] = "Holm Girls' School"; Lg["candidates"] = [{"object": "Holm Girls' School", "step": 0, "basis": "本步返回"}]
    out = [L.run_step(inp, st, T, D, Lg, judge, P, "query", None) for st in inp["steps"]]
    h = [[c["handling"] for c in o["detail"]["changes"] if c["type"] == "冲突"] for o in out]
    assert h == [["去核实"], ["先放着"], ["圆过去"]], h
    assert all(c["object"] == "Holm Girls' School" for o in out for c in o["detail"]["changes"] if c["type"] == "冲突")


def test_merge():
    D = {1: [{"id": "F1.1", "step": 1, "doc": "X", "object": "Springs", "quote": "Springs was established in 1904.", "conditions": []}]}
    DG = {1: [{"id": "F1.1", "step": 1, "doc": "X", "object": "Holm", "quote": "Holm merged in 1992.", "conditions": [], "answer_relation": "就是答案"},
              {"id": "F1.2", "step": 1, "doc": "X", "object": "springs", "quote": "Springs  was established in 1904.", "conditions": [], "answer_relation": "无"}]}
    M = L.merge_facts(D, DG)
    assert [f["id"] for f in M[1]] == ["F1.1", "F1.2"] and M[1][0]["answer_relation"] == "就是答案" and M[1][1]["object"].lower() == "springs" and len(M[1]) == 2


def test_voting():
    calls = []
    def base(kind, system, user, sample=0):
        calls.append((kind, sample))
        if kind == "T":
            obj = "Zed" if sample != 2 else "Ann"
            prem = [{"quote": "1966", "what": "year"}] if sample in (0, 1) else [{"quote": "Italy", "what": "country"}]
            return {"targets": [{"object": obj, "conditions": ["c1"]}], "same_target_as": [1] if sample else [], "premises": prem, "still_used": []}
        if kind == "Q":
            ans = [{"qid": "q1", "said": sample != 1, "said_in": "N1", "quote": "x", "stance": "放弃" if sample == 0 else "接受", "reason": "r"}]
            return {"bet": ["Zed", "zed", "Ann"][sample], "answers": ans,
                    "memory_claims": [{"object": "Zed", "condition": "c1", "said_in": "N1", "quote": "x"}] if sample < 2 else [], "self_conflicts": []}
        return {"facts": []}
    vj = L.make_voting_judge(base, n=3)
    t = vj("T", "", {})
    assert t["targets"][0]["object"] == "Zed" and not t["_low_conf"] and t["same_target_as"] == [1] and [p["quote"] for p in t["premises"]] == ["1966"], t
    q = vj("Q", "", {})
    assert q["bet"].lower() == "zed" and len(q["memory_claims"]) == 1, q
    a = q["answers"][0]
    assert a["said"] and a["stance"] == "只是提到", a          # said 2/3, but stance split 1-1 -> weakest reading
    d = vj("D", "", {})
    assert d == {"facts": []} and calls.count(("D", 0)) == 1 and ("D", 1) not in calls
    # no majority on bet -> key omitted (ledger keeps the previous bet)
    def base2(kind, system, user, sample=0):
        return {"bet": ["A1", "B2", "C3"][sample], "answers": [], "memory_claims": [], "self_conflicts": []}
    q2 = L.make_voting_judge(base2)("Q", "", {})
    assert "bet" not in q2 and q2["_low_conf_bet"]


def test_sage_fixes():
    """premise made of the question's own words is dropped; a targeted bridge object gets its returned confirmation even though
    it is not the bet; an earlier memory-only confirmation does not block it."""
    inp = {"question": "In the year the Scout organisation on whose committee Bonstetten served was founded, who found a tomb?",
           "conditions": [{"id": "c1", "text": "organisation founded year"}, {"id": "A", "text": "Asked: discoverer"}], "steps": [
        {"step": 1, "query": ["Scout organisation founded"], "before": [], "after": [{"id": "N1", "text": "I recall WOSM was founded in 1922. Carter found the tomb."}], "docs": []},
        {"step": 2, "query": ["WOSM founded year"], "before": [], "after": [{"id": "N1", "text": "WOSM was established in 1922, confirmed."}],
         "docs": [{"doc": "D1", "title": "t", "status": "新", "text": "WOSM, having been established in 1922."}]},
        {"step": 3, "query": ["Howard Carter born"], "before": [], "after": [{"id": "N1", "text": "Carter."}], "docs": []}]}
    T = {1: {"targets": [{"object": "未知", "conditions": ["c1"]}], "same_target_as": [],
             "new_premises": [{"id": "S1.1", "step": 1, "quote": "Scout organisation founded", "what": "x"}], "still_used": []},
         2: {"targets": [{"object": "WOSM", "conditions": ["c1"]}], "same_target_as": [], "new_premises": [], "still_used": []},
         3: {"targets": [{"object": "Howard Carter", "conditions": ["A"]}], "same_target_as": [], "new_premises": [], "still_used": []}}
    D = {1: [], 2: [{"id": "F2.1", "step": 2, "doc": "D1", "object": "WOSM", "quote": "WOSM, having been established in 1922.",
                     "conditions": [{"id": "c1", "effect": "支持"}]}], 3: []}
    script = {1: {"bet": "Howard Carter", "answers": [], "memory_claims": [{"object": "WOSM", "condition": "c1", "said_in": "N1", "quote": "I recall WOSM was founded in 1922."}], "self_conflicts": []},
              2: {"bet": "Howard Carter", "answers": [], "memory_claims": [], "self_conflicts": []},
              3: {"bet": "Howard Carter", "answers": [], "memory_claims": [], "self_conflicts": []}}
    def judge(kind, system, user):
        for st in inp["steps"]:
            if st["after"] == user.get("读完返回后的思考"):
                return script[st["step"]]
    out = L.run_chain(inp, T, D, judge, P, mode="query")
    assert out[0]["parsed"]["self_premise"] == "", out[0]["parsed"]
    c2 = [c for c in out[1]["detail"]["changes"] if c["type"] == "确认"]
    assert c2 and c2[0]["object"] == "WOSM" and c2[0]["basis"] == "本步返回", out[1]["detail"]["changes"]


if __name__ == "__main__":
    test_sage_fixes()
    test_voting()
    test_merge()
    test_repeat_and_related_conflict()
    test_competing_evidence()
    test_open()
    test_query()
    test_conflict_from_evidence()
    test_v161_fixes()
    print("all v16.3 tests passed")
