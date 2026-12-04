"""Build PROMPT_NARR_V45.json from PROMPT_V45_SYSTEM.md (system) and the user template below."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
USER = ("下面是题目、冻结的信息需求，以及一条轨迹（共 {n_calls} 次调用）中第 {first}–{last} 行的材料，不含标准答案。"
        "本次只输出这 {m} 行：{row_list}。\n\n"
        "## 题目\n{question}\n\n## 信息需求（照此编号）\n{needs_text}\n\n"
        "## 历史文档（第 {first} 行之前返回过，只用于写 uses）\n{history}\n\n"
        "## 本次材料\n{window_text}\n")
with open(os.path.join(HERE, 'PROMPT_V45_SYSTEM.md'), encoding='utf-8') as f:
    system = f.read()
obj = {'system': system, 'user': USER,
       'revision': 'narr v4.5 (2026-12-04): fixed reading ranges per column (why<-T(k-1), targets<-Q(k), evidence<-O(k), '
                   'understanding<-T(k)); program pre-splits and labels every segment; one call per row or per small window '
                   'of consecutive rows; local evidence keys e1.. mapped to global E ids by the program; uses = explicit '
                   'adoption only (local key or "S<call> <doc>"), unresolved ones left to M3; act 打算 only in the last row; '
                   'no claim_checks, leads, repeat, full-history audit; needs = NEEDS_REF (C1..)'}
with open(os.path.join(HERE, 'PROMPT_NARR_V45.json'), 'w', encoding='utf-8') as f:
    json.dump(obj, f, ensure_ascii=False, indent=1)
print('system chars', len(system))
