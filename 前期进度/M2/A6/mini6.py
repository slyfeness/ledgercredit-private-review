from prepare import *
from collections import Counter
for arm,x in read(R/'COST.json').items():
    if arm.startswith('M0'):continue
    print(arm,x['wall'],x['boundary'],x['reasoning']['total'],x['content']['total'],x['completion']['total'],x['valid_id'],x['records'],x['repeat80'],x['duplicate_lines'],x['tags_in_body'],x['after95'])
    print('tags',[(r['id'],r['end_index'],r['num_end']) for r in x['requests'] if r['num_end']!=1 or r['tags_in_body']])
    print('top',[(r['id'],r['input'],r['reasoning'],r['content']) for r in x['tail'][:2]])
    print('issues',Counter(str(item.get('reason') if type(item)==dict else item[0]) for r in x['requests'] for item in r['issues']))

