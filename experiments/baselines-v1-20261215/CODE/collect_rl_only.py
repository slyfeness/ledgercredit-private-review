"""Collect only the four active interface receipts. No trainer execution."""
import argparse, contextlib, io, json, os, sys, hashlib, shutil
from pathlib import Path
import rl_only as rl

def collect():
    out=Path('RL_ONLY')
    cfg=rl.read_config('CONFIG.example.json')
    file=Path(cfg['data']['input'])
    if file.resolve()!=Path('FIXTURES/questions.jsonl').resolve() or file.is_symlink() or len(rl.read_rows(file))!=5:
        raise ValueError('use the five synthetic fixtures')
    if cfg['model']!={'path':'/placeholder/policy','chat_template':None} or cfg['eg']['claims_file'] is not None:
        raise ValueError('example config only')
    work=Path(os.environ['w'])
    report=rl.build(cfg,work)
    report['job']=os.environ['SLURM_JOB_ID']
    report['formats']=rl.prepare(cfg,work)
    for method in rl.METHODS:
        if report['methods'][method]['model']!=report['initial_model']:
            raise ValueError('policy source differs')
    for name in ('CW-GRPO','verl-agent','EG-GRPO'):
        dest=out/'PATCHES'/(name+'.patch')
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(work/'patches'/dest.name,dest)
    (out/'interfaces.json').write_text(json.dumps(report,indent=2)+'\n')
    print('RL_ONLY',list(report['methods']),list(report['formats']))

if __name__=='__main__':collect()
