"""Restore pre-probe code atomically iff the deployed adapter is the one tested."""
import fcntl,hashlib,json,os,resume
from pathlib import Path
p=Path(os.environ['OUT'])
src=Path(os.environ['j'])/'work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
with resume.LOCK.open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    hashes=json.loads((p/'SAMPLER.json').read_bytes())
    saved=p/'private'/'original-sampler.py'
    assert sha(src)==hashes['after'] and sha(saved)==hashes['before']
    tmp=src.with_suffix('.return')
    with tmp.open('xb') as f:f.write(saved.read_bytes())
    tmp.chmod(src.stat().st_mode)
    tmp.replace(src)
    assert sha(src)==hashes['before']
    (p/'MTP_RESTORE.json').write_text(json.dumps(dict(restored=sha(src)))+'\n')
    print('restored',sha(src))
