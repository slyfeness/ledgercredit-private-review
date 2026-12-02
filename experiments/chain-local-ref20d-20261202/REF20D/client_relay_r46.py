"""Authenticated stdio transport through the existing Slurm allocation."""
from concurrent.futures import Future
from pathlib import Path
from threading import Lock, Thread
from urllib.error import HTTPError
import json
import subprocess

STORE='/file_storage01/home/weiyu/lanyi'
NAME='chain-local-ref20d-20261202-revised'
REMOTE=STORE+'/projects/ledger-grpo-pilot/'+NAME
CONTROL='/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/'+NAME
SSH=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=10','-o','ProxyCommand=none','-o','ProxyJump=none','-T','zhurong-hpc']


class Relay:
    def __init__(self,runtime='runtime'):
        self.runtime=runtime

    def __enter__(self):
        assert self.runtime in ('speed-mtp/runtime','speed-controls/runtime')
        cmd=f'srun --jobid=207439 --overlap --exact --gres=none -N1 -n1 -c2 {STORE}/envs/successful_phase05_20261007/bin/python -B {CONTROL}/relay_r46.py /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-local-ref20d-20261202-revised/runtime'
        self.lock=Lock()
        self.pending={}
        self.sequence=0
        self.ready=Future()
        self.proc=subprocess.Popen([*SSH,cmd],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        Thread(target=self.receive,daemon=True).start()
        try:
            self.ready.result(timeout=60)
        except Exception:
            self.proc.terminate()
            raise
        return self

    def receive(self):
        try:
            for line in self.proc.stdout:
                if line.strip()==b'R46_RELAY_READY':
                    self.ready.set_result(True)
                    continue
                result=json.loads(line)
                with self.lock:
                    waiting=self.pending.pop(result['id'])
                waiting.set_result(result)
        finally:
            error=ConnectionError('Slurm relay ended')
            if not self.ready.done():
                self.ready.set_exception(error)
            with self.lock:
                for task in self.pending.values():
                    task.set_exception(error)
                self.pending.clear()

    def request(self,url,payload=None,key=None,timeout=60):
        from urllib.parse import urlsplit
        address=urlsplit(url)
        if address.hostname!='127.0.0.1' or address.port not in (1,2):
            raise ValueError('Unexpected relay destination.')
        job=Future()
        with self.lock:
            self.sequence+=1
            frame=dict(id=self.sequence,replica=address.port-1,path=address.path,payload=payload,timeout=timeout)
            self.pending[self.sequence]=job
            self.proc.stdin.write((json.dumps(frame,ensure_ascii=True)+'\n').encode('ascii'))
            self.proc.stdin.flush()
        result=job.result(timeout=timeout+45)
        if 'http_status' in result:
            raise HTTPError(url,result['http_status'],'Remote status',None,None)
        if 'error' in result:
            raise OSError(result['error'])
        return result['response']

    def __exit__(self,*ignored):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=12)
        except subprocess.TimeoutExpired:
            self.proc.terminate()
            self.proc.wait(timeout=10)

