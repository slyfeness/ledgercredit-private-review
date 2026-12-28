from stage_b import *
body,metadata=body_for('B03_1','check',101)
assert len(body['messages'])==2 and body['messages'][1]==dict(role='user',content='check')
assert body['messages'][0]['content']==p5b and body['max_tokens']==98203
assert p5b.startswith('你是搜索智能体的独立推理审查专家。')
assert body['temperature']==.6 and body['top_p']==.95 and 'seed' not in body and body['n']==1
assert body['chat_template_kwargs']==dict(enable_thinking=True)
print('B request fixture OK')
