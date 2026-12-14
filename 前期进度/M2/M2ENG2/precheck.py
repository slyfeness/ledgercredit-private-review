from baseline import *
import re
src=(R/'eng2.py').read_text()
compile(src,'eng2.py','exec')
pre=src[src.index('prev='):src.index('def check(pair)')]
exec(pre.replace("    assert 'max_num_batched_tokens=8192' in (folder/'server.log').read_text(errors='ignore')","    assert 'max_num_batched_tokens=8192' in (oldfolder/'server.log').read_text(errors='ignore')"))
assert ['pass1/'+x['job_id'] for x in sorted(old.values(),key=schedule)]==prev_order
assert digest(R/'serve_sep.sh')==digest(A6/'serve_sep.sh')
print('PASS',len(prev_order))
(R/'GO').touch()

