"""TP2 replicas, a single timed pass per input and 128 total workers."""
from cw_replay9 import *
def run():
    jobs=prepare('cycle-cw9',2)
    target=raw/'dual-t1.jsonl'
    assert not target.exists()
    def side(port,part):
        def single(task):
            h=HTTPConnection('127.0.0.1',port,timeout=None)
            log={k:task[k] for k in ('trace_sha256','round_index','reward_batch_row')}
            log['port']=port; log['start']=time.time()
            try:
                h.request('POST','/v1/chat/completions',json.dumps(task['body'],ensure_ascii=False).encode(),{'Content-Type':'application/json'})
                resp=h.getresponse()
                log['http']=resp.status
                log['response']=json.loads(resp.read())
            except Exception as e:log['error']=type(e).__name__
            finally:
                log['seconds']=time.time()-log['start']
                h.close()
            return log
        with ThreadPoolExecutor(max_workers=64) as pool:
            for f in as_completed([pool.submit(single,t) for t in part]):
                with lock:
                    target_stream.write(json.dumps(f.result(),ensure_ascii=False)+'\n')
                    target_stream.flush()
                    count[0]+=1
                    if count[0]%32==0:print('dual',count[0],time.monotonic()-start,flush=True)
    count=[0];lock=threading.Lock()
    with target.open('x') as target_stream,ThreadPoolExecutor(max_workers=2) as p:
        start=time.monotonic()
        tasks=[p.submit(side,18613+i,jobs[i::2]) for i in range(2)]
        for t in tasks:t.result()
        print("done",count[0],time.monotonic()-start)
if __name__=="__main__":run()
