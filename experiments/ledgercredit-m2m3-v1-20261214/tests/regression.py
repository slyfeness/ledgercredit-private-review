from pipeline import *
import shutil
from tempfile import TemporaryDirectory
def run(base,d):
    src=base/'frozen';fix=src/'FIXTURE';baseline=base/'judge';prior=base/'prior'
    cfg=read(d/'config.json')
    logs=adapt(d,fix/'inputs',d/'metadata.json')
    given(d,fix/'NEEDS_REF')
    assert all(digest(x)==digest(fix/'NEEDS_REF'/x.name) for x in files(d/'NEEDS_REF'))
    prev=read(prior/'LOCATIONS.json')
    assert logs==prev,[(k,l.get(n),prev[k].get(n)) for k,l in logs.items() for n in l if l[n]!=prev[k][n]][:1]
    report=dict(locations=len(logs),stages=sum(x['steps'] for x in logs.values()),messages={},replay={})
    target=read(fix/'REQUEST_HASHES.json')
    lengths=read(fix/'LENGTHS.json')
    for ps in ['pass1','pass2']:
        jobs,lookup,tr=specs(d,ps,uuid.uuid4().hex)
        sizes={k:lengths[ps+'/'+k] for k in jobs}
        assert set(jobs)==set(target[ps]) and len(jobs)==687
        assert ['pass1/'+k for k in order(jobs,sizes)]==read(fix/'E0/ORDER.json')
        data={}
        for k,s in jobs.items():
            req=payload(s,sizes[k]);h=m.messages_sha(req['messages'])
            assert h==target[ps][k]['messages_sha256']
            q={n:v for n,v in req.items() if n!='cache_salt'}
            assert sha(json.dumps(q,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())==target[ps][k]['payload_except_salt']
            data[k]=dict(request=req,messages_sha256=h,input_tokens=sizes[k])
        report['messages'][ps]=len(jobs)
        if ps=='pass1':
            with TemporaryDirectory(dir=base) as temp:
                work=Path(temp)
                for p in ['inputs','NEEDS_REF','LOCATIONS.json']:(work/p).symlink_to((d/p).resolve())
                (work/'records').symlink_to((fix/'E0').resolve())
                report['assembly']=assemble(work,cfg,lookup,tr,'records')
                for c in ['CHAINS','LEDGERS']:
                    artifacts=files(work/c);assert len(artifacts)==20
                    for a in artifacts:assert a.read_bytes()==(src/'REPLAY'/c/a.name).read_bytes(),a
                    report[c]=len(artifacts)
                render(work)
                report['test_render']=sum(v['items'] for v in read(work/'COVERAGE.json').values())
                assert rules.structure_all(work,tr,data,'records')==read(fix/'E0/EXPECTED.json')
    for mode in ['mapped','unmapped']:
        for g in cfg[mode]:
            results=files(baseline/'OUTPUTS'/g)
            assert len(results)==20
            for p in results:
                k=p.stem;body=p.read_bytes().decode()
                if mode=='mapped':
                    obj,_=mapped(body,k,logs[k]);sub='MAPPED_OUTPUTS'
                else:
                    obj=parse(body,cfg['width']);sub='PARSED'
                    obj.update(key=k,group=g,output_sha256=digest(p))
                orig=read(baseline/sub/g/(k+'.json'))
                assert obj==orig,(g,k,[n for n in obj if obj[n]!=orig.get(n)])
            report['replay'][g]=len(results)
    report['input_baseline']={k:x['input'] for k,x in read(prior/'COST.json')['arms']['11']['requests'].items()}
    report['event_baseline']={g:{n:val for n,val in read(baseline/'STATS.json')['events'][g].items() if n in ['counts','states','failed','invalid','unmapped','unmapped_state']} for g in cfg['baseline']}
    save(d/'REGRESSION.json',report)
    print('regression ok',report['replay'],report['assembly'])
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
