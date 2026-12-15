"""Run on the control computer with git and the existing SSH alias. No model startup."""
import argparse,hashlib,io,json,os,re,shlex,subprocess,sys,tarfile,tempfile
from pathlib import Path

URL='https://github.com/slyfeness/ledgercredit-private-review'
REMOTE=URL+'.git'
BASE='acc06be762e126bef7c94306086b09398dc2df39'
ROOT='/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/ledgercredit-quick-20261215'
PY='/file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python'
def check(ok,why):
    if not ok: raise RuntimeError(why)
def sha(b):return hashlib.sha256(b).hexdigest()

def unpack(data,name):
    fs={}
    terms=[b'sk'+b'-',b'hf'+b'_',b'ghp'+b'_',b'github'+b'_pat_',b'api'+b'_key',b'Authorization'+b': Bearer',b'PRIVATE '+b'KEY-----']
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as t:
        for f in t:
            n=f.name
            check(f.isfile() and re.fullmatch('[a-zA-Z0-9_./-]+',n) and '..' not in n and not n.startswith('/') and f.size<50000000 and n not in fs,n)
            d=t.extractfile(f).read()
            check(not any(x in d for x in terms),'scan error '+n)
            fs[n]=d
    manifest={k:v for v,k in (l.split('  ',1) for l in fs['SHA256SUMS'].decode().splitlines())}
    check(manifest=={k:sha(d) for k,d in fs.items() if k!='SHA256SUMS'},'manifest mismatch')
    cfg=json.loads(fs['CONFIG.json'])
    check(cfg['args']['name']==name and sha(fs['SYSTEM.md'])==cfg['sha256'],'config')
    stats=json.loads(fs['STATS.json'])
    keys={r['group']+'/'+r['key']+'.json' for r in stats['requests']}
    check(keys and len(keys)==len(stats['requests']),'keys')
    for d in ('REQUESTS/','RAW/','PARSED/'):
        check({n[len(d):] for n in fs if n.startswith(d)}==keys,d)
    for k in keys:
        req=json.loads(fs['REQUESTS/'+k])
        check(req==json.loads(fs['RAW/'+k])['request'] and req['messages'][0]['content'].encode()==fs['SYSTEM.md'],k)
    print(fs['REPORT.md'].decode(),flush=True)
    print('files',len(fs),'scan clean',sha(fs['SHA256SUMS']),flush=True)
    return fs

def repo(tmp):
    env={k:v for k,v in os.environ.items() if not k.lower().endswith('_proxy') and k not in ('GIT_DIR','GIT_INDEX_FILE','GIT_WORK_TREE')}
    env.update(GIT_NO_LAZY_FETCH='1',NO_PROXY='*',no_proxy='*',GIT_TERMINAL_PROMPT='0',GIT_AUTHOR_NAME='Codex',GIT_COMMITTER_NAME='Codex',
               GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
    def git(*args,data=None):
        cmd=['git','-C',tmp,'-c','http.proxy=','-c','https.proxy=','-c','http.https://github.com.proxy=',
             '-c','http.version=HTTP/1.1','-c','http.sslBackend=openssl',*args]
        return subprocess.check_output(cmd,env=env,input=data,timeout=300)
    git('init','--bare','-q')
    git('remote','add','origin',REMOTE)
    return git

def verify(c,ref,prefix,fs):
    with tempfile.TemporaryDirectory() as t:
        g=repo(t)
        g('remote','remove','origin')
        g('fetch','-q','--no-tags','--depth=1','--filter=blob:none',REMOTE,ref)
        check(g('rev-parse','FETCH_HEAD').decode().strip()==c,'remote branch mismatch')
        ids={n:o for o,n in (x.split('\t') for x in g('ls-tree','-r','--format=%(objectname)%x09%(path)',c+':'+prefix[:-1]).decode().splitlines())}
        check(set(ids)==set(fs),'remote file list')
        g('fetch','-q','--no-tags','--stdin',REMOTE,data=('\n'.join(sorted(set(ids.values())))+'\n').encode())
        stream=io.BytesIO(g('cat-file','--batch',data=('\n'.join(ids.values())+'\n').encode()))
        for n,b in ids.items():
            oid,typ,size=stream.readline().decode().split()
            check(oid==b and typ=='blob' and sha(stream.read(int(size)))==sha(fs[n]) and stream.read(1)==b'\n',n)
        print('SHA256 verified',len(fs),URL+'/blob/'+c+'/'+prefix+'REPORT.md',flush=True)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False,usage='%(prog)s --name NEW [--publish-only | --stage needs/m2/m3 --system FILE --groups A B --thinking on/off [--budget N] --inputs DIR]')
    p.add_argument('--name',required=True)
    p.add_argument('--publish-only',action='store_true')
    a,args=p.parse_known_args()
    name=a.name
    check(re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,95}',name),'unsafe name')
    ref='refs/heads/review/'+name
    prefix='experiments/'+name+'/'
    with tempfile.TemporaryDirectory() as t:
        git=repo(t)
        remote=git('ls-remote','--heads','origin',ref).decode().split()
        check(not remote or a.publish_only,'branch exists')
        cmd='cd '+shlex.quote(ROOT)+' && '
        if not a.publish_only:
            cmd+='srun --jobid=214928 --overlap -N1 -n1 -c4 --gres=none env PYTHONPATH=$PWD:$PWD/ledgercredit:$PWD/tests TMPDIR=$PWD PYTHONDONTWRITEBYTECODE=1 '
            cmd+=shlex.join([PY,'-B','ledgercredit/quick.py','--name',name,*args])+' >&2 && '
        cmd+='cat runs/'+name+'.tar'
        data=subprocess.check_output(['ssh','-T','-o','BatchMode=yes','-o','ProxyCommand=none','-o','ProxyJump=none','-o','ServerAliveInterval=60','zhurong-hpc',cmd])
        fs=unpack(data,name)
        if not remote:
            git('fetch','-q','--depth=1','--filter=blob:none','--no-tags','origin',BASE)
            git('read-tree',BASE)
            additions=[]
            for n,d in sorted(fs.items()):
                oid=git('hash-object','-w','--stdin',data=d).decode().strip()
                additions.append('100644 '+oid+'\t'+prefix+n+'\n')
            git('update-index','--index-info',data=''.join(additions).encode())
            tree=git('write-tree','--missing-ok').decode().strip()
            c=git('commit-tree',tree,'-p',BASE,'-m','LedgerCredit resident quick test '+name).decode().strip()
            check(set(git('diff-tree','-r','--no-commit-id','--name-status',BASE,c).decode().splitlines())=={'A\t'+prefix+n for n in fs},'unexpected diff')
            git('push','origin',c+':'+ref)
        else:c=remote[0]
        check(git('ls-remote','--heads','origin',ref).decode().split()[0]==c,'ref mismatch')
        print(URL+'/tree/review/'+name,URL+'/commit/'+c,flush=True)
        verify(c,ref,prefix,fs)

if __name__=='__main__':main()
