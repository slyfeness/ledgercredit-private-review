from parser_patch import repair
body='### 文档 12345 方形城门\n- 涉及对象：方城\n- 材料实际表达的具体事实：蓝色。\n### 文档编号：wiki25:23456\n- 涉及对象：圆城\n- 材料实际表达的具体事实：粉色。\n'
normal, edits=repair(body,['12345','wiki25:23456'])
assert len(edits)==2
assert '- 文档编号：12345\n' in normal and '- 文档编号：wiki25:23456\n' in normal
assert '- 文档编号：99999' not in repair('### 文档 99999\n- 涉及对象：木门', ['12345'])[0]
assert repair('- 文档编号：12345\n- 涉及对象：方城',['12345'])[1]==[]
print('parser repair tests passed')

