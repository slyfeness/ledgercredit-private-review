# -*- coding: utf-8 -*-
"""v9 checkpoints (PRIVATE: trajectory-specific step sets). One checkpoint per trajectory.

reading: dict with "gaps" (list of {id, asked, status, step, missed}) and "steps" ({step: [gap ids]}),
         i.e. the same structure as gap-ref-v9 REF/<qid>__rep1.json (Judge output converted the same way).
derived: the derive_gap_v9.derive() output for that reading.
"""


def _steps_of(reading, gid):
    return {int(t) for t, ids in reading["steps"].items() if gid in ids}


def _labels(derived, t):
    row = next(s for s in derived["steps"] if s["step"] == t)
    return set(row["labels"]) | set(row["position"]), row["tier"]


def _gain(derived, t):
    return "有进展" in _labels(derived, t)[0]


def _cover(reading, steps, k, asked=None, unfilled=False):
    for g in reading["gaps"]:
        if asked and g["asked"] != asked:
            continue
        if unfilled and g["status"] in ("找到", "否定"):
            continue
        if len(_steps_of(reading, g["id"]) & set(steps)) >= k:
            return g["id"]
    return None


def check(qid, reading, derived):
    R = dict(reading, steps={int(k): list(v) for k, v in reading["steps"].items()})
    D = derived
    if qid == "170":
        a = any(4 in g["missed"] for g in R["gaps"])
        b = "查没问的" in _labels(D, 7)[0]
        return a and b, f"missed 含 4：{a}；第 7 步查没问的：{b}"
    if qid == "528":
        g = _cover(R, [5, 6, 7, 9, 10], 4, unfilled=True)
        b = g is not None and g not in R["steps"][8]
        return g is not None and b, f"未补上缺口覆盖≥4：{g}；第 8 步另成缺口：{b}"
    if qid == "688":
        g = _cover(R, range(7, 14), 6, unfilled=True)
        return g is not None, f"未补上缺口覆盖 7–13 ≥6：{g}"
    if qid == "266":
        g = _cover(R, [2, 3, 5, 6, 7, 11, 15], 4, asked="自加限定")
        b = _gain(D, 4)
        return g is not None and b, f"自加限定缺口：{g}；第 4 步有收获：{b}"
    if qid == "231":
        g = _cover(R, [8, 9, 11, 13, 14, 16, 17], 5, unfilled=True)
        later = max((sum(1 for t in range(13, 18) if gid in R["steps"][t]) for gid in R["steps"][12]), default=9)
        return g is not None and later <= 1, f"未补上缺口覆盖≥5：{g}；第 12 步缺口在 13–17 再出现次数：{later}"
    if qid == "55":
        g = _cover(R, range(7, 19), 9, unfilled=True)
        return g is not None, f"未补上缺口覆盖 7–18 ≥9：{g}"
    if qid == "694":
        a = _gain(D, 1)
        g = next((x["id"] for x in R["gaps"] if x["status"] not in ("找到", "否定") and len(_steps_of(R, x["id"])) >= 8), None)
        return a and g is not None, f"第 1 步有收获：{a}；未补上缺口≥8 步：{g}"
    if qid == "1247":
        a, b = "重复核实" in _labels(D, 12)[0], "重复核实" in _labels(D, 17)[0]
        return a and b, f"第 12 步重复核实：{a}；第 17 步：{b}"
    if qid == "205":
        a = any(1 in g["missed"] for g in R["gaps"])
        b = _gain(D, 6)
        return a and b, f"missed 含 1：{a}；第 6 步有收获：{b}"
    if qid == "257":
        a = "重复核实" in _labels(D, 6)[0]
        return a, f"第 6 步重复核实：{a}"
    if qid == "87":
        a, b = _labels(D, 3)[1] == "冗余", _labels(D, 5)[1] == "冗余"
        return a and b, f"第 3 步冗余：{a}；第 5 步冗余：{b}"
    if qid == "323":
        g = _cover(R, [3, 4, 5, 6, 8, 9, 10], 5, asked="自加限定")
        return g is not None, f"自加限定缺口：{g}"
    if qid == "853":
        g = _cover(R, [3, 4, 5, 7, 9, 10, 11, 12, 13, 14], 7, asked="自加限定")
        b = _gain(D, 4)
        return g is not None and b, f"自加限定缺口：{g}；第 4 步有收获：{b}"
    if qid == "1190":
        g = _cover(R, [2, 3, 4, 5, 6, 7, 8, 11], 5, asked="自加限定")
        h = _cover(R, range(12, 20), 7, unfilled=True)
        return g is not None and h is not None, f"自加限定缺口：{g}；未补上缺口覆盖 12–19 ≥7：{h}"
    if qid == "18":
        g = next((x["id"] for x in R["gaps"] if x["status"] == "找到" and x["step"] == 2
                  and len(_steps_of(R, x["id"]) & {8, 12, 16, 18, 19}) >= 4), None)
        h = any(x["status"] in ("找到", "否定") and x["step"] == 17 for x in R["gaps"])
        return g is not None and h, f"第 2 步补上又被查≥4 次：{g}；第 17 步补上：{h}"
    if qid == "1078":
        a = any(x["status"] == "否定" and x["step"] in (13, 14, 15) for x in R["gaps"])
        b = "重复核实" in _labels(D, 16)[0] and "重复核实" in _labels(D, 18)[0]
        return a and b, f"第 13–15 步否定：{a}；第 16、18 步重复核实：{b}"
    raise KeyError(qid)
