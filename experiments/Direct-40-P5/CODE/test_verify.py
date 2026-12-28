from verify import *
n='B03_1'
assert check_bridge(n)['behaviors']>0
t=text(f'B/RENDERED/{n}.md')
assert isolation(n,t)
assert not isolation(n,t+'\n### 来自A的额外文字')
print('identity and exclusion OK')
