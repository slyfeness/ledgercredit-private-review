"""Batch concurrent HTTP query lists while keeping the pinned FAISS CPU index and result format."""
from collections import defaultdict
from concurrent.futures import Future
import argparse
import importlib.util
import json
import os
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
import time

argp=argparse.ArgumentParser()
argp.add_argument("server")
argp.add_argument("assets")
args=argp.parse_args()
assets=Path(args.assets)
spec=importlib.util.spec_from_file_location("wiki18_service",args.server)
server=importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
cache=json.loads((assets/"CORPUS_CACHE_READY.json").read_bytes())
from datasets import Dataset, concatenate_datasets
server.load_corpus=lambda _:concatenate_datasets([Dataset.from_file(item["filename"]) for item in cache["cache_files"]])
server.config=server.Config(retrieval_method="e5",index_path=str(assets/"e5_Flat.index"),
    corpus_path=str(assets/"wiki-18.jsonl"),retrieval_topk=3,faiss_gpu=False,
    retrieval_model_path=str(assets/"e5-base-v2"),retrieval_pooling_method="mean",
    retrieval_query_max_length=256,retrieval_use_fp16=True,retrieval_batch_size=96)
backend=server.get_retriever(server.config)
assert backend.index.ntotal==len(backend.corpus)==cache["documents"]
search=backend.batch_search
pending=Queue()

def dispatch():
    import faiss
    faiss.omp_set_num_threads(int(os.environ.get("OMP_NUM_THREADS","6")))
    while True:
        items=[pending.get()]
        deadline=time.monotonic()+.075
        while len(items)<32:
            delay=deadline-time.monotonic()
            if delay<=0:
                break
            try:
                items.append(pending.get(timeout=delay))
            except Empty:
                break
        groups=defaultdict(list)
        for request in items:
            groups[(request[1],request[2])].append(request)
        for (topk, scores),requests in groups.items():
            queries=[q for qs,_,_,_ in requests for q in qs]
            before=time.monotonic()
            try:
                output=search(queries,num=topk,return_score=scores)
                docs,ranks=output if scores else (output,None)
                assert len(docs)==len(queries)
                start=0
                for qs,_,_,reply in requests:
                    end=start+len(qs)
                    reply.set_result((docs[start:end],ranks[start:end]) if scores else docs[start:end])
                    start=end
                print(f"CPU_FAISS_BATCH queries={len(queries)} requests={len(requests)} seconds={time.monotonic()-before:.3f}",
                      flush=True)
            except Exception as error:
                for _,_,_,reply in requests:
                    if not reply.done():
                        reply.set_exception(error)

def enqueue(query_list, num=None, return_score=False):
    queries=[query_list] if isinstance(query_list,str) else list(query_list)
    reply=Future()
    before=time.perf_counter()
    pending.put((queries,num,return_score,reply))
    output=reply.result()
    print("CPU_FAISS_REQUEST",json.dumps({"queries":len(queries),"seconds":time.perf_counter()-before}),flush=True)
    return output

Thread(target=dispatch,name="wiki18-cpu-batching",daemon=True).start()
backend.batch_search=enqueue
server.retriever=backend
server.uvicorn.run(server.app,host="127.0.0.1",port=8000,access_log=False)
