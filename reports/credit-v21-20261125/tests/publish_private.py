"""Publish an audited receipt-only subtree with a lease; never alter main."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


REPO='https://github.com/slyfeness/ledgercredit-private-review.git'
BRANCH='impl/credit-v21-20261125'
BASE='f6c24c56e98a6c6e534624285d9c5109ac3c6e87'


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--task',type=Path,required=True)
    p.add_argument('--visibility-receipt',type=Path,required=True)
    args=p.parse_args()
    check=json.loads(args.visibility_receipt.read_text(encoding='utf-8'))
    if check['repository_full_name']!='slyfeness/ledgercredit-private-review' or check['visibility']!='private':
        raise RuntimeError('PRIVATE destination has not been verified')
    remote=subprocess.check_output(['git','ls-remote',REPO,'refs/heads/'+BRANCH],text=True).split()[0]
    if remote!=BASE:
        raise RuntimeError('private branch moved; inspect before publishing')
    bare=args.task/'private_objects.git'
    root=args.task/'delivery'
    prefix='reports/credit-v21-20261125/'
    paths=sorted(p for p in root.rglob('*') if p.is_file())
    if not paths or any(not p.relative_to(root).as_posix().startswith(prefix) for p in paths):
        raise RuntimeError('unexpected delivery path')
    with tempfile.TemporaryDirectory(prefix='credit-private-index-',dir=args.task) as tmp:
        env=dict(os.environ,GIT_INDEX_FILE=str(Path(tmp)/'index'))
        def git(*args_,input=None):
            return subprocess.check_output(['git','--git-dir='+str(bare),*args_],input=input,env=env)
        git('read-tree',BASE)
        entries=[]
        for path in paths:
            sha=git('hash-object','-w','--stdin',input=path.read_bytes()).decode().strip()
            entries.append('100644 '+sha+'\t'+path.relative_to(root).as_posix()+'\n')
        git('update-index','--index-info',input=''.join(entries).encode())
        tree=git('write-tree').decode().strip()
        commit=git('commit-tree',tree,'-p',BASE,input=b'Archive credit v2.1 offline verification and native-token smoke receipts\n').decode().strip()
        changed=git('diff-tree','--no-commit-id','--name-only','-r',commit).decode().splitlines()
        if set(changed)!={p.relative_to(root).as_posix() for p in paths}:
            raise RuntimeError('commit is not exactly the requested receipt subtree')
        subprocess.run(['git','--git-dir='+str(bare),'push',
            '--force-with-lease=refs/heads/'+BRANCH+':'+BASE,REPO,commit+':refs/heads/'+BRANCH],check=True,env=env)
        actual=subprocess.check_output(['git','ls-remote',REPO,'refs/heads/'+BRANCH],text=True).split()[0]
        if actual!=commit:
            raise RuntimeError('remote branch does not equal published commit')
        receipt=dict(repository='slyfeness/ledgercredit-private-review',branch=BRANCH,commit=commit,tree=tree,
                     parent=BASE,files=len(paths),remote_verified=True,visibility='private',
                     report_url=REPO[:-4]+'/blob/'+commit+'/'+prefix+'REPORT.md')
        (args.task/'PRIVATE_DELIVERY.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(receipt))


if __name__=='__main__':
    main()
