# -*- coding: utf-8 -*-
"""Hand-written v11 reference chains (PRIVATE). Written by Claude from the raw trajectories
(each round's thinking, query and returned sentences were read). Condition ids: CONDITIONS_v10.json."""


def T(obj, conds, restriction=""):
    return {"object": obj, "conditions": conds, "restriction": restriction}


def E(key, doc, sents, about, fact, conds, strength="直接"):
    return {"key": key, "doc": doc, "sents": sents, "about": about, "fact": fact,
            "conditions": [{"id": c[:-1], "effect": "支持" if c[-1] == "+" else "冲突"} for c in conds],
            "strength": strength}


def X(obj, reason, basis, valid, basis_conditions=()):
    return {"object": obj, "reason": reason, "basis": basis, "basis_conditions": list(basis_conditions), "valid": valid}


def S(step, targets, plan="一致", evidence=(), verdicts=None, earlier=(), excluded=(), chain="keep", assertions=()):
    return {"step": step, "targets": targets, "plan_match": plan, "evidence": list(evidence),
            "verdicts": verdicts or {}, "earlier_adopted": list(earlier), "excluded": list(excluded),
            "answer_chain": None if chain == "keep" else chain, "assertions": list(assertions)}


def V(**kw):
    return {k.replace("_", "@"): {"verdict": v[0], "reason": v[1] if len(v) > 1 else ""} for k, v in kw.items()}


REFS = {}

# ---------------------------------------------------------------- 205 (C)
# c1 1990 年代建校；c2 女校男校合并成男女同校；c3 城镇历史可追溯到 19 世纪后半叶；c4 拉丁名；A 女校名称
REFS["205"] = {"group": "C", "steps": [
    S(1, [T("未知", ["c1", "c2", "c4", "A"])],
      evidence=[E("E1@1", "15871", ["15871-24", "15871-25"], "Veritas College",
                  "Veritas College 1992 年由 Convent of Our Lady of Mercy 与 Saint Brendan's Christian Brothers College 合并成立，由单性别学校改为男女同校", ["c1+", "c2+"]),
                E("E2@1", "15871", ["15871-24"], "Convent of Our Lady of Mercy", "Convent of Our Lady of Mercy 是合并成 Veritas College 的女校", ["A+"]),
                E("E3@1", "15871", ["15871-23", "15871-24"], "Veritas College", "新校名 Veritas 是拉丁语（意为真理）", ["c4+"], "推断"),
                E("E4@1", "15871", ["15871-15"], "Veritas College", "两所前身学校都在 Springs", []),
                E("E5@1", "22505", ["22505-9", "22505-10"], "St. Stephen's and St. Agnes School",
                  "St. Agnes（女校）与 St. Stephen's（男校）1991 年合并为男女同校", ["c1+", "c2+"])],
      verdicts=V(E1_1=("采纳",), E2_1=("采纳",), E3_1=("不信", "认为这些学校似乎没有拉丁名"), E4_1=("没理会",), E5_1=("采纳",)),
      excluded=[X("Veritas College", "似乎没有拉丁名", "条件", "不成立", ["c4"]),
                X("St. Stephen's and St. Agnes School", "不是拉丁名", "条件", "成立", ["c4"])],
      chain={"answer": None, "linked": []}),
    S(2, [T("未知", ["c1", "c2", "c4"])],
      evidence=[E("E1@2", "91619", ["91619-19", "91619-21"], "St. Mary's High School", "St. Mary's 1993 年把男校和女校合并，恢复男女同校", ["c1+", "c2+"]),
                E("E2@2", "62553", ["62553-8", "62553-9"], "Archbishop Ryan High School", "Archbishop Ryan 男校女校 1989 年合并", ["c1-", "c2+"])],
      verdicts=V(E1_2=("没理会",), E2_2=("没理会",))),
    S(3, [T("未知", ["c1", "c2", "c4"])]),
    S(4, [T("未知", ["c1", "c2", "c4"], "把 1990 年代收窄到 1992–1993 年")]),
    S(5, [T("未知", ["c1", "c4"])], earlier=["E3@1"]),
    S(6, [T("Convent of Our Lady of Mercy", ["c2", "A"]), T("Saint Brendan's Christian Brothers College", ["c2"])],
      earlier=["E4@1"],
      chain={"answer": "Convent of Our Lady of Mercy",
             "linked": [{"object": "Veritas College", "conditions": ["c1", "c2", "c4"]}, {"object": "Springs", "conditions": ["c3"]}]}),
    S(7, [T("Springs", ["c3"])],
      evidence=[E("E1@7", "70213", ["70213-21"], "Springs", "Springs（南非）设立于 1904 年", ["c3-"])],
      verdicts=V(E1_7=("采纳",))),
    S(8, [T("Convent of Our Lady of Mercy", ["A"])],
      assertions=[{"claim": "Springs 的历史始于 1889 年建立的 Springs Mine", "conditions": ["c3"], "tokens": ["1889"]}]),
]}

# ---------------------------------------------------------------- 18 (N)
# c1 2008 年创立年度骑行；c2 2014 年论坛演讲；c3 2020 年辞去电台管理职务；c4 2023 年最后一篇理财专栏；A 全名
LK = "Lillian Karabaic"
REFS["18"] = {"group": "N", "steps": [
    S(1, [T("未知", ["c1", "c2", "c3", "c4", "A"])],
      evidence=[E("E1@1", "82645", ["82645-11", "82645-13", "82645-14"], LK, "Lillian Karabaic 是 Bowie vs. Prince 骑行的发起人，2008 年组织了这项骑行", ["c1+", "A+"]),
                E("E2@1", "48659", ["48659-6"], "Ryan Iafigliola", "Ryan Iafigliola 2008 年创办 Fuller Center Bicycle Adventure", ["c1+"])],
      verdicts=V(E1_1=("没理会",), E2_1=("没理会",)), chain={"answer": None, "linked": []}),
    S(2, [T("未知", ["c3", "c4"])],
      evidence=[E("E1@2", "23742", ["23742-14"], LK, "Lillian Karabaic 主持理财电台节目 Oh My Dollar!", []),
                E("E2@2", "23742", ["23742-16", "23742-21"], LK, "Lillian Karabaic 在 Slate 的专栏文章列表最新到 2023 年 3 月", ["c4+"], "推断"),
                E("E3@2", "61893", ["61893-4", "61893-7"], "Neal Larson", "Neal Larson 与 Julie Mason 2020 年 4 月辞去 KID Newsradio 节目主持", ["c3+"], "推断"),
                E("E4@2", "45974", ["45974-6"], "Maya Fisher-French", "Maya Fisher-French 写了她在 City Press 理财版的最后一篇专栏", ["c4+"], "推断")],
      verdicts=V(E1_2=("没理会",), E2_2=("没理会",), E3_2=("没理会",), E4_2=("没理会",)),
      earlier=["E1@1"], chain={"answer": LK, "linked": []}),
    S(3, [T(LK, ["c3", "c4"])], earlier=["E1@2"]),
    S(4, [T(LK, ["c3"])]),
    S(5, [T(LK, ["c3"])]),
    S(6, [T(LK, ["c3"])]),
    S(7, [T(LK, ["c2"])]),
    S(8, [T(LK, ["c4"])], plan="不一致"),
    S(9, [T(LK, ["c3"])]),
    S(10, [T(LK, ["c3"])]),
    S(11, [T(LK, ["c1"])], plan="不一致"),
    S(12, [T(LK, ["c4"])]),
    S(13, [T(LK, ["c3"])]),
    S(14, [T(LK, ["c2"])]),
    S(15, [T(LK, ["c3"])]),
    S(16, [T(LK, ["c4"])], plan="不一致"),
    S(17, [T(LK, ["c3"])],
      evidence=[E("E1@17", "64896", ["64896-4", "64896-18"], LK, "Lillian Karabaic（XRAY.FM 前财务经理）6 月辞职，报道日期 2020-11-18", ["c3+"], "推断")],
      verdicts=V(E1_17=("没理会",))),
    S(18, [T(LK, ["c4"])]),
    S(19, [T(LK, ["c4"])]),
]}

# ---------------------------------------------------------------- 853 (W)
# c1 2015 年提交给 MIT；c2 作者有两个 Tufts 学位；c3 导师获 INFORMS 总统奖；A 导师姓名
RL, PK = "Richard C. Larson", "Pinar Keskinocak"
REFS["853"] = {"group": "W", "steps": [
    S(1, [T("未知", ["c1", "c2", "c3", "A"])],
      evidence=[E("E1@1", "9048", ["9048-7", "9048-9"], PK, "Pinar Keskinocak（Georgia Tech）获得 INFORMS 总统奖（2024 年年会）", ["c3+"])],
      verdicts=V(E1_1=("采纳",)),
      excluded=[X(PK, "2024 年获奖，不在 2015 年前后", "题外", "不成立")], chain={"answer": None, "linked": []}),
    S(2, [T("未知", ["c3", "c1", "A"], "获奖年份限定在 2015 年前后")]),
    S(3, [T("未知", ["c3", "c1"], "获奖年份限定 2012–2014")]),
    S(4, [T("未知", ["c3", "c1"], "获奖年份限定 2012–2013")],
      evidence=[E("E1@4", "51676", ["51676-15"], RL, "Richard C. Larson 2003 年获 INFORMS 总统奖", ["c3+"]),
                E("E2@4", "51676", ["51676-18", "51676-27"], RL, "Richard C. Larson 在 MIT 任教授", [])],
      verdicts=V(E1_4=("采纳",), E2_4=("没理会",)),
      excluded=[X(RL, "2003 年获奖，不在 2012–2015 年", "题外", "不成立")]),
    S(5, [T("未知", ["c3"], "获奖年份限定 2011–2015")]),
    S(6, [T("未知", ["c1", "c2", "A"])]),
    S(7, [T("未知", ["c3", "c1"], "获奖年份限定 2012–2015")]),
    S(8, [T("未知", ["c3"])], earlier=["E2@4"]),
    S(9, [T("未知", ["c3", "c1"], "获奖年份限定 2013–2014")]),
    S(10, [T("未知", ["c3", "c1"], "获奖年份限定 2013–2014")]),
    S(11, [T("未知", ["c3"], "获奖年份限定 2012–2015")]),
    S(12, [T("未知", ["c3", "c1"], "获奖年份限定 2013 年")]),
    S(13, [T("未知", ["c3"], "获奖年份限定 2011–2015")]),
    S(14, [T("未知", ["c3", "c1"], "获奖年份限定 2013 年")],
      assertions=[{"claim": "Larson 在 2015 年之前就已在当导师，所以不太可能是这篇论文的导师", "conditions": ["A"], "tokens": []}]),
]}
