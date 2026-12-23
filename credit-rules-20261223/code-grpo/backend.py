import os,time,json,sys,threading
from pathlib import Path
sys.path.insert(0,os.environ['E'])
from concurrent.futures import ThreadPoolExecutor
from storage import read_half
with ThreadPoolExecutor(1) as pool:
 future=pool.submit(read_half,json.load(open('fast/layout.json')))
 from live import configure,upstream
 app=configure(future)
base=upstream.retriever.batch_search
fp=open(os.environ['DS_TIMES'],'a',buffering=1)
def timed(query_list,num,return_score):
 t=time.time()
 ret=base(query_list,num,return_score)
 print(json.dumps([t,time.time(),len(query_list),num]),file=fp)
 return ret
upstream.retriever.batch_search=timed
upstream.uvicorn.run(app,host='127.0.0.1',port=8000,access_log=False)
