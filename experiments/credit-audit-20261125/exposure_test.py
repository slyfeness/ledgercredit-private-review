import sys, os, collections
sys.path.insert(0,'.')
from audit_transfer import *
from variants import summarize, IDS, DATA
base = {'net_roles': True, 'strict_gold': True, 'hindsight_waste': True, 'xi': 0.5, 'xi_pos': 0.0, 'drop_excess': True, 'completion_small': True}
for name, o in [('定稿', base), ('定稿+有用暴露', {**base, 'exposure': True})]:
    res = {q: audit_traj(q, *DATA[q][:6], False, opts=o) for q in IDS}
    s, tb, tc = summarize(res); print('==', name); print('  ', s); print('  ', tb); print('  ', tc)
