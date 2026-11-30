"""Build and verify a self-contained, local review archive after all 100 receipts."""
from pathlib import Path
import json
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from prepare_v12 import digest, read
from prepare_r4 import ROOT, OLD, BLIND, CARD20
from audit_r4 import dump

OUT_FILES = ['REPORT_V13_R4.md','REPORT_V13_R4.json','P1_QUOTE_AUDIT.md','P2_ANSWER_SEEN_AUDIT.md',
             'P3_GOT_UNSUPPORTED.md','P4_FORMAT_AUDIT.md','KEY_TURNS_FOR_CLAUDE.md','FABRICATION_SPOTCHECK_FOR_CLAUDE.md',
             'GOLD_MARKER_RECEIPT.json','GOLD_MARKER_SHA256SUMS','R4_MATRIX.json','R4_INFERENCE_SHA256SUMS','GPU_IDLE_AFTER.json',
             'QWEN_CPU_PREFLIGHT_R4.json','QWEN27B_DONE_R4.json','DEEPSEEK_DONE_R4.json',
             'PROMPT_V12.json','PROMPT_V13.json','prepare_r4.py','preflight_r4.py','serve_r4.sh','run_r4.py','audit_r4.py',
             'prepare_v12.py','run_v12.py','score_v12.py','FRESH10_MANIFEST.json']


def make(destination):
    report=read(ROOT/'REPORT_V13_R4.json')
    assert report['new_receipts']==100 and report['gpu']['four_idle']
    with TemporaryDirectory(prefix='r4-review-',dir=ROOT) as temp:
        work=Path(temp)
        current=work/ROOT.name
        reference=work/OLD.name
        current.mkdir()
        reference.mkdir()
        for name in OUT_FILES:
            shutil.copy2(ROOT/name,current/name)
        for folder in ('CHAINS','RAW','FRESH10_INPUTS','FRESH10_INPUTS_MARKED','ORIG20_INPUTS_MARKED'):
            shutil.copytree(ROOT/folder,current/folder)
        shutil.copytree(OLD/'INPUTS_20',reference/'INPUTS_20')
        shutil.copy2(OLD/'INPUTS_20_META.json',reference/'INPUTS_20_META.json')
        for number in (1,2):
            folder=f'RAW/qwen27b_v12_pass{number}'
            shutil.copytree(OLD/folder,reference/folder)
        sealed=work/BLIND.name
        sealed.mkdir()
        for name in ('SEAL.json','TRUTH_FRESH10.internal.json','TRUTH_FRESH10_NOTES.tsv','KEY_TURNS_FRESH10.md'):
            shutil.copy2(BLIND/name,sealed/name)
        card_path=work/CARD20.parent.name
        card_path.mkdir()
        shutil.copy2(CARD20,card_path/CARD20.name)
        dump(work/'REVIEW_START_HERE.md',[
             '# e2e v1.3 r4 人工复核','',
             f'[总报告]({ROOT.name}/REPORT_V13_R4.md) · [关键转折]({ROOT.name}/KEY_TURNS_FOR_CLAUDE.md) · '
             f'[编造检查]({ROOT.name}/FABRICATION_SPOTCHECK_FOR_CLAUDE.md) · [可读链]({ROOT.name}/CHAINS/)',
             '',f'[FRESH10 原输入]({ROOT.name}/FRESH10_INPUTS/) · [FRESH10 标记输入]({ROOT.name}/FRESH10_INPUTS_MARKED/) · '
             f'[原 20 条无标记输入]({OLD.name}/INPUTS_20/) · [原 20 条标记输入]({ROOT.name}/ORIG20_INPUTS_MARKED/)',
             '', '优先填写关键转折点出、正确路线、至少 30 个逐步编造抽查。原始结果及思考字段在 RAW 目录。'])
        files=sorted(p for p in work.rglob('*') if p.is_file())
        hashes={p.relative_to(work).as_posix():digest(p) for p in files}
        dump(work/'MANIFEST_SHA256.txt',[f'{h}  {n}' for n,h in hashes.items()])
        if destination.exists():
            raise FileExistsError(destination)
        staged=ROOT/(destination.name+'.part')
        with ZipFile(staged,'w',compression=ZIP_DEFLATED,compresslevel=5) as z:
            for path in [*files,work/'MANIFEST_SHA256.txt']:
                z.write(path,path.relative_to(work).as_posix())
        with TemporaryDirectory(prefix='r4-verify-',dir=ROOT) as unpacked:
            with ZipFile(staged) as z:
                assert sorted(z.namelist())==sorted([*hashes,'MANIFEST_SHA256.txt'])
                z.extractall(unpacked)
            verify=Path(unpacked)
            assert all(digest(verify/name)==expected for name,expected in hashes.items())
            md=[verify/'REVIEW_START_HERE.md',verify/current.name/'REPORT_V13_R4.md']
            md.extend((verify/current.name/'CHAINS').glob('*.md'))
            checked=0
            for page in md:
                for link in re.findall(r'\[[^]\n]+\]\(([^)\n]+)\)',page.read_text(encoding='utf-8')):
                    if not link.startswith(('https://','http://')):
                        assert (page.parent/link).exists(), (page,link)
                        checked+=1
        shutil.move(staged,destination)
        receipt=dict(path=str(destination),bytes=destination.stat().st_size,sha256=digest(destination),
                     payload_file_count=len(hashes),links_checked=checked,extracted_hashes_verified=True)
        (ROOT/'REVIEW_ZIP_RECEIPT.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(receipt,ensure_ascii=False))


if __name__=='__main__':
    make(Path(sys.argv[1]))
