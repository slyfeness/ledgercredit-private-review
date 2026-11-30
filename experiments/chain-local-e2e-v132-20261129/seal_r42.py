"""Verify and checksum the private local R42 deliverables without exporting the key."""
from pathlib import Path
from collections import Counter

from blind_abc_r42 import digest,BLIND,PRIVATE
from freeze_r42 import ROOT
from prepare_v12 import read,write

def main():
    report=read(ROOT/'REPORT_V13_R42.json')
    controls=read(ROOT/'QWEN27B_CONTROLS_DONE_R42.json')
    ready=read(ROOT/'R42_SPEED_STATE.json')
    gpu=read(ROOT/'GPU_IDLE_AFTER_R42.json')
    assert ready['stage']=='completed_all' and ready['gpu_idle']
    assert gpu['allocation']=='205054' and gpu['four_idle']
    assert all(int(r[-1])==0 for r in gpu['hardware']) and len(gpu['hardware'])==4
    assert len(list((ROOT/'CHAINS_FOR_CLAUDE').rglob('*.md')))==70+controls['receipts']
    assert len(report['spotcheck'])==30
    assert len(list(BLIND.glob('*.md')))==10
    local=ROOT/'R42_ARTIFACT_SHA256SUMS'
    lines=[]
    for p in sorted(ROOT.rglob('*')):
        rel=p.relative_to(ROOT)
        if not p.is_file() or rel.parts[0].startswith('_') or p==local or '__pycache__' in rel.parts:
            continue
        assert p.stat().st_size>0,rel.as_posix()
        lines.append((rel.as_posix(),digest(p)))
    local.write_text(''.join(f'{h}  {n}\n' for n,h in lines),encoding='utf-8',newline='\n')
    assert all(digest(ROOT/n)==h for n,h in lines)
    key=PRIVATE/'BLIND_ABC_KEY.json'
    assert key.is_file()
    (PRIVATE/'SHA256SUMS').write_text(f'{digest(key)}  {key.name}\n',encoding='ascii',newline='\n')
    print(f'Verified {len(lines)} local artifact hashes. Private assignment was not exported.')

if __name__=='__main__':
    main()

