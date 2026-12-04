"""Build PROMPT_NARR_V46.json from PROMPT_V46_SYSTEM.md (system, verbatim from the v4.6 spec) and the
user template below (verbatim from the v4.6 spec; only variable placeholders adapted)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
USER = ("原始轨迹共有 {n_calls} 次搜索。\n\n"
        "本次需要提取第 {first} 至第 {last} 行，共 {m} 行。\n\n"
        "### 原始问题\n\n{question}\n\n"
        "### 冻结的信息需求表\n\n{needs_text}\n\n"
        "### 历史文档定位信息\n\n{history}\n\n"
        "历史文档定位信息仅供辅助识别来源，不代表其完整内容已提供。无法确定历史证据来源时不要猜测。\n\n"
        "### 本次需要处理的轨迹材料\n\n{window_text}\n\n"
        "按照系统提示词提取本次提供的所有搜索行。\n\n"
        "只返回规定格式的 JSON。忠实保留重要信息及实际认知过程，不进行逐句穷举标注。\n")
with open(os.path.join(HERE, 'PROMPT_V46_SYSTEM.md'), encoding='utf-8') as f:
    system = f.read()
obj = {'system': system, 'user': USER,
       'revision': 'narr v4.6 (2026-12-04): system and user prompts verbatim from the v4.6 spec; fixed reading ranges '
                   'and windows as v4.5; no act field, no one-judgment-per-item, no one-proposition-per-evidence; '
                   'evidence groups with quotes[]; understanding as natural process with quotes[] and uses[{info, source_hint}]; '
                   'E/J ids, locations and historical-evidence candidates by the program; needs = NEEDS_REF (C1..)'}
with open(os.path.join(HERE, 'PROMPT_NARR_V46.json'), 'w', encoding='utf-8') as f:
    json.dump(obj, f, ensure_ascii=False, indent=1)
print('system chars', len(system))
