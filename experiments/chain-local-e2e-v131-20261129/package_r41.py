"""Create the private desktop review package and verify the extracted bytes."""
from hashlib import file_digest
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from freeze_r41 import ROOT,OLD,ORIG
from prepare_v12 import read,write

REPORTS=['REPORT_V13_R41.md','REPORT_V13_R41.json','ROUTES_KEYTURNS_FOR_CLAUDE.md','SPOTCHECK_FOR_CLAUDE.md',
         'P1_QUOTE_AUDIT_R41.md','P2_ANSWER_SEEN_AUDIT_R41.md','P3_GOT_UNSUPPORTED_R41.md','P4_FORMAT_AUDIT_R41.md']
SUPPORT=['R41_MATRIX.json','NEW10_MANIFEST.json','STAGE1_DONE.json','GOLD_MARKER_RECEIPT.json',
         'NEW10_SOURCE_SELECTION.json','RESIDENT_READY_R41.json','GPU_IDLE_AFTER_R41.json','QWEN27B_DONE_R41.json',
         'PROMPT_R41.json','PROMPT_R4.json','freeze_r41.py','run_r41.py','client_relay_r41.py','relay_r41.py','serve_r41.sh',
         'smoke_r41.py','p1_r41.py','audit_r41.py','prepare_r4.py','prepare_v12.py','run_v12.py','run_r4.py','audit_r4.py',
         'score_v12.py','select_new10.py','render_new10.py','renderer_v11_reference.py','native_m2_reference.py',
         'sample_stage1.py','build_exclusions.py','STAGE1_CPU_JOB_ID.txt','stage1-cpu-205463.log']
SUPPORT += ['fast_r41.py','drive_speed_r41.py','serve_speed_r41.sh','MTP_SMOKE_GATE.json','R41_SPEED_RECEIPT.json',
            'R41_SLURM_TIMING.json','package_r41.py']
FOLDERS=['RAW','NEW10_INPUTS','NEW10_INPUTS_MARKED','NEW10_FULLDOCS','SOURCE_TERMINALS','MTP_SMOKE']


def sha(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def hashes(base,paths):
    return {p.relative_to(base).as_posix():sha(p) for p in sorted(paths) if p.is_file()}


def save_manifest(path,data):
    path.write_text(''.join(f'{h}  {n}\n' for n,h in data.items()),encoding='utf-8',newline='\n')


def make(destination):
    report=read(ROOT/'REPORT_V13_R41.json')
    assert report['gpu']['four_idle'] and report['inference']['receipts']==60
    seal=ROOT/'R41_ARTIFACT_SHA256SUMS'
    inputs=[*(ROOT/x for x in REPORTS+SUPPORT),*(p for folder in FOLDERS for p in (ROOT/folder).rglob('*') if p.is_file())]
    assert all(p.is_file() and p.stat().st_size for p in inputs)
    original=hashes(ROOT,inputs)
    save_manifest(seal,original)
    with TemporaryDirectory(prefix='r41-pack-',dir=ROOT) as temp:
        work=Path(temp)
        for p in [*inputs,seal]:
            dst=work/p.relative_to(ROOT)
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(p,dst)
        for current,subdirs,files in [
                (OLD,['FRESH10_INPUTS','FRESH10_INPUTS_MARKED','ORIG20_INPUTS_MARKED',
                      'RAW/fresh10_qwen27b_r4_marked_pass1','RAW/orig20_qwen27b_r4_marked_pass1'],
                       ['GOLD_MARKER_RECEIPT.json','R4_MATRIX.json']),
                (ORIG,['INPUTS_20'],['INPUTS_20_META.json'])]:
            ref=work/'REFERENCES'/current.name
            ref.mkdir(parents=True)
            for sub in subdirs:
                shutil.copytree(current/sub,ref/sub)
            for name in files:
                shutil.copy2(current/name,ref/name)
        entry=work/'REVIEW_START_HERE.md'
        entry.write_text('\n'.join(['# e2e r4.1 人工复核','',
            '[报告](REPORT_V13_R41.md) · [关键转折和答案路线](ROUTES_KEYTURNS_FOR_CLAUDE.md) · '
            '[30 步编造抽查](SPOTCHECK_FOR_CLAUDE.md) · [新文档全文](NEW10_FULLDOCS/) · [原始回执](RAW/)','',
            '对照真值请由 Claude 使用自己的封存目录。此包包含模型原始输出、实验输入和代码。','']),
            encoding='utf-8',newline='\n')
        all_hashes=hashes(work,work.rglob('*'))
        manifest=work/'MANIFEST_SHA256.txt'
        save_manifest(manifest,all_hashes)
        if destination.exists():
            raise FileExistsError(destination)
        staged=ROOT/(destination.name+'.part')
        with ZipFile(staged,'w',compression=ZIP_DEFLATED,compresslevel=5) as z:
            for path in [*all_hashes,'MANIFEST_SHA256.txt']:
                z.write(work/path,path)
        with TemporaryDirectory(prefix='r41-verify-',dir=ROOT) as unpacked:
            unpacked=Path(unpacked)
            with ZipFile(staged) as z:
                assert sorted(z.namelist())==sorted([*all_hashes,'MANIFEST_SHA256.txt'])
                z.extractall(unpacked)
            assert all(sha(unpacked/k)==v for k,v in all_hashes.items())
            checked_links=0
            for p in [unpacked/'REVIEW_START_HERE.md',unpacked/'REPORT_V13_R41.md']:
                for link in re.findall(r'\[[^]\n]+\]\(([^)\n]+)\)',p.read_text(encoding='utf-8')):
                    assert (p.parent/link).exists(),(p,link)
                    checked_links+=1
        shutil.move(staged,destination)
        receipt=dict(path=str(destination),bytes=destination.stat().st_size,sha256=sha(destination),
                     payload_files=len(all_hashes),links_checked=checked_links,verified=True)
        write(ROOT/'R41_ZIP_RECEIPT.json',receipt)
        print(f'Validated ZIP: {receipt["payload_files"]} files, {receipt["bytes"]} bytes.')


if __name__=='__main__':
    make(Path(sys.argv[1]))

