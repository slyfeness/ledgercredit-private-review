# -*- coding: utf-8 -*-
"""Builds PROMPT_NARR_V42.json from PROMPT_V42_SYSTEM.md (system) and the v4.1 user template (unchanged)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
system = open(os.path.join(HERE, 'PROMPT_V42_SYSTEM.md'), encoding='utf-8').read().strip()
user = '输入\n题目：\n{question}\n信息需求：\n{needs_text}\n完整轨迹（共 {n_calls} 次调用）：\n{trajectory_text}\n请按照上述要求整理轨迹并输出 JSON。'
json.dump({'system': system, 'user': user,
           'revision': 'narr v4.2 (2026-12-01): GPT candidate as base; segment-role split, quotes out of prose, '
                       'evidence kinds (new content / old evidence reused), claim checks limited to key claims with 5 types, repeat field.'},
          open(os.path.join(HERE, 'PROMPT_NARR_V42.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(system), 'chars')
