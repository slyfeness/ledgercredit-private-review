from read6 import *
for k,d in read(R/'COST.json').items():
    if k.startswith('M0'):continue
    for r in d['requests']:
        if r['tags_in_body']:
            t=raw(k,r['id'])['content']
            print(r['id'],r['markers'],len(t),t.index('</think>'),t[:55],t[-100:])
        if k=='C3-4K':
            for e in r['issues']:
                if e['reason']=='doc_not_in_stage':print(r['id'],e['raw'][:85])
    if k.startswith('C4-'):
        for p in (1,2):
            o=raw(k,key('15.1',4,p))
            print(k,p,[s for s in ['1938','1957','1881','1909'] if s in o['request']['messages'][1]['content']], [s for s in ['1938','1957','1881','1909'] if s in (o['content'] or '')])
    print(k,'loop',sum(bool(re.search(r'(.{80,400}?)\1\1',raw(k,r['id'])['reasoning_content'] or '',re.S)) for r in d['requests'] if r['truncated']))

