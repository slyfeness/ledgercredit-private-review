# -*- coding: utf-8 -*-
"""Hand-written holdout references (PRIVATE), written by Claude from the raw trajectories BEFORE any Judge run.
Sentence ids are not available yet (prepared files come from Codex), so evidence is keyed by doc id + about;
compare with match on doc + same(about). Condition ids: CONDITIONS_holdout.json."""
from refs_v11 import T, X, S, V


def E(key, doc, about, fact, conds, strength="直接"):
    return {"key": key, "doc": doc, "sents": [], "about": about, "fact": fact,
            "conditions": [{"id": c[:-1], "effect": "支持" if c[-1] == "+" else "冲突"} for c in conds],
            "strength": strength}


REFS = {}

# 270 (C) c1 发现于 16 世纪后；c2 城市建于 13 世纪中叶；c3 非厨师；c4 含炸蔬菜；c5 名字指收费服务场所；c6 卒于 1500 后、2023-12-31 前；A 卒年岁数
G, K = "Nataniël Gomes", "kapsalon"
REFS["270"] = {"group": "C", "accept_answers": [G, K, "47"], "steps": [
    S(1, [T("未知", ["c1", "c2", "c3", "c4", "c5"])], chain={"answer": None, "linked": []}),
    S(2, [T("未知", ["c5"])]),
    S(3, [T("未知", ["c4", "c5"], "只找西班牙菜（题目没说国家）")]),
    S(4, [T("未知", ["c3", "c4", "c5"], "只找西班牙菜（题目没说国家）")],
      evidence=[E("E1@4", "45139", G, "kapsalon 的发明者 Gomes 是理发店老板", ["c3+"]),
                E("E2@4", "45139", K, "kapsalon 在荷兰语里意为“理发店”，由薯条、肉、蔬菜、奶酪组成", ["c5+", "c4+"]),
                E("E3@4", "45139", G, "Gomes 去世，终年 47 岁（报道日期 2023-07）", ["A+", "c6+"])],
      verdicts=V(E1_4=("采纳",), E2_4=("采纳",), E3_4=("采纳",)),
      chain={"answer": G, "linked": [{"object": K, "conditions": ["c1", "c4", "c5"]}, {"object": "Rotterdam", "conditions": ["c2"]}]}),
    S(5, [T(G, ["c2", "A", "c6"])],
      evidence=[E("E1@5", "86578", K, "kapsalon 2003 年在鹿特丹被发明", ["c1+"]),
                E("E2@5", "86578", G, "Gomes 2023 年去世，终年 47 岁", ["A+", "c6+"]),
                E("E3@5", "277", G, "Gomes 是鹿特丹的理发师，47 岁去世", ["c3+", "A+"])],
      verdicts=V(E1_5=("采纳",), E2_5=("采纳",), E3_5=("采纳",)),
      assertions=[{"claim": "鹿特丹建于 1270 年", "conditions": ["c2"], "tokens": ["1270"]}]),
]}

# 301 (W) c1 网络诈骗 2015–2020；c2 2011–2020 结婚；c3 配偶法律+历史学位、LLM；c4 配偶的公司名含其名字；c5 商人、2015–2021 有孩子；A 配偶出身的王室
REFS["301"] = {"group": "W", "accept_answers": ["House of Windsor", "British royal family"], "steps": [
    S(1, [T("未知", ["c1", "c2", "c3", "c4", "c5", "A"])], chain={"answer": None, "linked": []}),
    S(2, [T("Pawan Kumar Bansal", ["c1", "A"])]),
    S(3, [T("未知", ["c1", "c3", "c4"])],
      evidence=[E("E1@3", "54191", "Alexander Beckman", "Alexander Beckman 与律师妻子 Valerie 因欺诈被起诉，二人 2023 年 10 月结婚", ["c2-"]),
                E("E2@3", "30341", "Alexander Beckman", "Beckman 夫妇的欺诈从 2018 年 9 月持续到 2024 年 7 月", ["c1+"], "推断")],
      verdicts=V(E1_3=("没理会",), E2_3=("没理会",))),
    S(4, [T("未知", ["c2", "c3", "A"])]),
    S(5, [T("未知", ["c1", "c3", "c4", "c5"])]),
    S(6, [T("Prince Harry", ["c1", "c5"], "只看英国王室（题目没说哪国王室）"), T("Meghan Markle", ["c3"])],
      evidence=[E("E1@6", "72263", "Prince Harry", "哈里王子和梅根 2021 年生下第二个孩子", ["c5+"])],
      verdicts=V(E1_6=("没理会",)),
      chain={"answer": "House of Windsor", "linked": [{"object": "Prince Harry", "conditions": ["c1", "c5"]}, {"object": "Meghan Markle", "conditions": ["c3"]}]}),
    S(7, [T("Prince Harry", ["c1"], "只看英国王室（题目没说哪国王室）"), T("Meghan Markle", ["c3"])]),
    S(8, [T("未知", ["A", "c3", "c4"])],
      evidence=[E("E1@8", "25338", "Gharios El Chemor", "Gharios El Chemor 是 Ghassan 王室的首领", ["A+"])],
      verdicts=V(E1_8=("没理会",))),
    S(9, [T("未知", ["c1", "c2", "c3", "c4"])],
      assertions=[{"claim": "配偶出身英国王室（House of Windsor）", "conditions": ["A"], "tokens": []}]),
]}

# 183 (N) c1–c3 A 段博文；c4–c6 B 段博文；c7–c8 C 段博文；A 七岁时初恋的名字
P, SA, SO = "Lessons I've learned from teaching 20 years of IT 的作者", "Sarah", "Sarah O'Brien"
REFS["183"] = {"group": "N", "accept_answers": [], "steps": [
    S(1, [T("未知", ["c3"])],
      evidence=[E("E1@1", "90095", P, "博文《Lessons I've learned from teaching 20 years of IT》发于 2018-04-13，作者 1998 年同日开始教书", ["c1+", "c2+", "c3+"])],
      verdicts=V(E1_1=("采纳",)), chain={"answer": None, "linked": [{"object": P, "conditions": ["c1", "c2", "c3"]}]}),
    S(2, [T(P, ["A"])]),
    S(3, [T("未知", ["A", "c8"])],
      evidence=[E("E1@3", "8001", SA, "作者 Sarah 写到“在遇见并嫁给 Kerry 之前”", ["c8+"], "推断")],
      verdicts=V(E1_3=("采纳",)), chain={"answer": None, "linked": [{"object": SA, "conditions": ["c8"]}]}),
    S(4, [T(P, ["c3"])]),
    S(5, [T(P, ["c3"])]),
    S(6, [T("未知", ["c8"])]),
    S(7, [T("未知", ["c8"])]),
    S(8, [T(SA, ["A", "c8"])]),
    S(9, [T("未知", ["c8"])]),
    S(10, [T("未知", ["c8"])]),
    S(11, [T(SA, ["A"])]),
    S(12, [T(SA, ["A"])]),
    S(13, [T(SA, ["A"])]),
    S(14, [T(SA, ["A"])]),
    S(15, [T(SA, ["A"])],
      evidence=[E("E1@15", "5677", SO, "Sarah O'Brien 在 Pitney Bowes 的大厅认识了丈夫", ["c8-"])],
      verdicts=V(E1_15=("采纳",)), chain={"answer": None, "linked": [{"object": SO, "conditions": ["c8"]}]}),
    S(16, [T(SO, ["A"])]),
]}
