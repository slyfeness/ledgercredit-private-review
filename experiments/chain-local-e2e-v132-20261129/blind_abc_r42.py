"""Build the shareable blinded review and keep its assignment in a private sibling."""
from hashlib import file_digest
from pathlib import Path
import json
import random
import re
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED,ZipFile

from audit_r42 import dump,block
from freeze_r42 import ROOT
from prepare_v12 import read,write
from score_v12 import steps_from

BLIND=ROOT/'BLIND_ABC_FOR_CLAUDE'
PRIVATE=ROOT/'_BLIND_ASSIGNMENT_PRIVATE'
NEW='new10b_qwen27b_r42_pass1'
TWO='new10b_qwen27b_twopass'
NT='new10b_qwen27b_r42_nothink'
ADMIN=re.compile(r'(?i)(?<![A-Za-z0-9])(?:new10b_qwen27b_[A-Za-z0-9_]+|qwen3(?:\.5)?(?:-27b)?|r4\.[12]|two[-_ ]pass|nothink)(?![A-Za-z0-9])')
JUDGMENT=re.compile(r'〔评判：([\s\S]*?)〕')


def digest(path):
    with path.open('rb') as handle:
        return file_digest(handle,'sha256').hexdigest()


def clean(text):
    return ADMIN.sub('〔版本标识省略〕',text) if isinstance(text,str) else text


def blind_chain(title,data,steps,n,twopass):
    lines=[f'## {title}','']
    if not data:
        return lines+['该链无可用输出。','']
    path=data.get('answer_path')
    answer_path={k:clean(path.get(k)) for k in ('route',) } if isinstance(path,dict) else {}
    if isinstance(path,dict):
        raw_seen=path.get('answer_seen')
        answer_path['answer_seen']=[{k:clean(r.get(k)) for k in ('step','doc')}
             for r in (raw_seen if isinstance(raw_seen,list) else []) if isinstance(r,dict)]
    lines+=['### answer_path','',block(answer_path),'']
    for i in range(1,n+1):
        row=steps.get(i,{})
        lines+=[f'### 第 {i} 步','']
        for k in ('want','got','turn'):
            v=clean(row.get(k))
            if twopass and k=='turn' and isinstance(v,str):
                v=JUDGMENT.sub(r'（评判：\1）',v)
            lines += [f'#### {k}','',block(v),'']
    raw=data.get('key_turns')
    turns=[{k:clean(row.get(k)) for k in ('step','kind','what','why')}
           for row in (raw if isinstance(raw,list) else []) if isinstance(row,dict)]
    return lines+['### key_turns','',block(turns),'','### final_outcome','',block(clean(data.get('final_outcome'))),'']


def build():
    status=read(ROOT/'QWEN27B_CONTROLS_DONE_R42.json')
    manifest=read(ROOT/'NEW10B_MANIFEST.json')
    options=[NEW,TWO]+([NT] if status['nothink_available'] else [])
    labels='ABC'[:len(options)]
    rng=random.Random(4242)
    BLIND.mkdir(exist_ok=True)
    PRIVATE.mkdir(exist_ok=True)
    mapping={}
    unavailable=0
    for case,proof in sorted(manifest['roster'].items()):
        n=proof['steps']
        order=options[:]
        rng.shuffle(order)
        mapping[case]=dict(zip(labels,order))
        md=[f'# {case}','', '请通读原轨迹，分别记录各条链与原文一致和不一致的地方。','']
        for name,group in zip(labels,order):
            raw_path=ROOT/'RAW'/group/f'{case}.json'
            assert raw_path.is_file()
            raw=read(raw_path)
            data=raw['parsed'] or {}
            steps,_=steps_from(raw,n)
            unavailable+=not bool(data)
            md.extend(blind_chain(name,data,steps,n,group==TWO))
        text='\n'.join(md)
        assert not ADMIN.search(text)
        dump(BLIND/f'{case}.md',md)
    write(PRIVATE/'BLIND_ABC_KEY.json',dict(seed=4242,case_to_assignments=mapping))
    write(ROOT/'BLIND_ABC_RECEIPT.json',dict(trajectories=len(mapping),chains_per_trajectory=len(labels),
          unavailable_outputs=unavailable,files={p.name:digest(p) for p in sorted(BLIND.glob('*.md'))},
          method_tags_present=False,assignment_in_package=False))
    print(f'Blinded {len(mapping)} trajectories with {len(labels)} candidate chains each.')


def package(destination):
    summary=read(ROOT/'BLIND_ABC_RECEIPT.json')
    assert summary['trajectories']==10
    destination=Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    with TemporaryDirectory(dir=ROOT,prefix='r42-blind-pack-') as tmp:
        work=Path(tmp)
        shutil.copytree(BLIND,work/BLIND.name)
        for directory in ('NEW10B_INPUTS','NEW10B_FULLDOCS'):
            dest=work/directory
            dest.mkdir()
            for p in sorted((ROOT/directory).glob('*.md')):
                shutil.copy2(p,dest/p.name)
            assert len(list(dest.glob('*.md')))==10
        dump(work/'REVIEW_START_HERE.md',[
            '# NEW10B 盲评','',
            '[候选链](BLIND_ABC_FOR_CLAUDE/) · [轨迹原文](NEW10B_INPUTS/) · [新文档全文](NEW10B_FULLDOCS/)','',
            f'每条轨迹有 {summary["chains_per_trajectory"]} 条候选链。请按同名文件对照原轨迹做独立判断。'])
        files={p.relative_to(work).as_posix():digest(p) for p in sorted(work.rglob('*')) if p.is_file()}
        assert all('KEY' not in p and 'RAW/' not in p and 'REPORT' not in p for p in files)
        marker=work/'MANIFEST_SHA256.txt'
        marker.write_text(''.join(f'{h}  {n}\n' for n,h in files.items()),encoding='ascii',newline='\n')
        staged=ROOT/(destination.name+'.part')
        with ZipFile(staged,'w',ZIP_DEFLATED,compresslevel=5) as z:
            for name in [*files,'MANIFEST_SHA256.txt']:
                z.write(work/name,name)
        with TemporaryDirectory(dir=ROOT,prefix='r42-blind-verify-') as tmp2:
            unpacked=Path(tmp2)
            with ZipFile(staged) as z:
                assert sorted(z.namelist())==sorted([*files,'MANIFEST_SHA256.txt'])
                z.extractall(unpacked)
            assert all(digest(unpacked/name)==h for name,h in files.items())
            assert all((unpacked/p).is_dir() for p in ('BLIND_ABC_FOR_CLAUDE','NEW10B_INPUTS','NEW10B_FULLDOCS'))
            assert not (unpacked/'BLIND_ABC_KEY.json').exists()
        shutil.move(staged,destination)
    write(ROOT/'R42_BLIND_ZIP_RECEIPT.json',dict(path=str(destination),payload_files=len(files),
              sha256=digest(destination),bytes=destination.stat().st_size,hashes_verified=True,key_included=False))


if __name__=='__main__':
    import sys
    build()
    package(sys.argv[1])

