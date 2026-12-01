# -*- coding: utf-8 -*-
"""Builds PROMPT_NARR_V43.json from PROMPT_V43_SYSTEM.md (system) and the unchanged v4.1/v4.2 user template."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
system = open(os.path.join(HERE, 'PROMPT_V43_SYSTEM.md'), encoding='utf-8').read().strip()
user = '输入\n题目：\n{question}\n信息需求：\n{needs_text}\n完整轨迹（共 {n_calls} 次调用）：\n{trajectory_text}\n请按照上述要求整理轨迹并输出 JSON。'
json.dump({'system': system, 'user': user,
           'revision': 'narr v4.3 (2026-12-01): fidelity of why/read (plan from thinking, judgments need Tk support), '
                       'one proposition per evidence, old-evidence use_seg, six claim types, leads with seven statuses, repeat removed.'},
          open(os.path.join(HERE, 'PROMPT_NARR_V43.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(system), 'chars')
