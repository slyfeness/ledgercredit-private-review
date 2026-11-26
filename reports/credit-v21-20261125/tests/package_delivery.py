"""Stage only private test code and receipts, never original data or tensors."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--task', type=Path, required=True)
    args=p.parse_args()
    task=args.task.resolve()
    stage=task/'delivery'/'reports'/'credit-v21-20261125'
    stage.mkdir(parents=True, exist_ok=True)
    entries=[]
    def copy(source, relative):
        raw=source.read_bytes()
        if source.suffix.lower() not in {'.py','.sbatch','.json','.txt','.md','.out','.err','.jsonl','.csv','.psv'}:
            raise ValueError('non-text extension rejected: '+source.name)
        if len(raw)>5*1024*1024:
            raise ValueError('receipt unexpectedly exceeds 5 MiB: '+source.name)
        text=raw.decode('utf-8-sig')
        forbidden=[r'\b(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}',
                   r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',
                   r'(?i)Bearer\s+[A-Za-z0-9_\-.]{24,}',
                   r'(?i)(?:api_key|access_token|password)\s*[:=]\s*[\x22\x27][A-Za-z0-9_\-.]{24,}']
        if any(re.search(pattern,text) for pattern in forbidden):
            raise ValueError('possible secret in '+str(source))
        target=stage/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
        entries.append(dict(path=relative.as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    copy(task/'REPORT.md',Path('REPORT.md'))
    for source in sorted((task/'private_tests').iterdir()):
        if source.suffix in {'.py','.sbatch'}:
            copy(source,Path('tests')/source.name)
    for dirname, destination in [('results',Path('verification')),('private_tests/results',Path('tests/results'))]:
        for source in sorted((task/dirname).rglob('*')):
            if source.is_file() and source.suffix in {'.json','.jsonl','.txt','.md','.out','.err','.csv','.psv'}:
                copy(source,destination/source.relative_to(task/dirname))
    manifest=dict(files=entries,count=len(entries),total_bytes=sum(e['bytes'] for e in entries),
                  online_judge_requests=0,original_trajectory_files_included=False,
                  model_weights_checkpoints_tensors_included=False)
    (stage/'MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k!='files'}))


if __name__=='__main__':
    main()
