"""Run the exact Wiki18 GPU Flat endpoint and optionally page its index by phase."""
import argparse
import gc
import importlib.util
import json
import os
from pathlib import Path
from threading import Lock
import time

p=argparse.ArgumentParser()
p.add_argument("server")
p.add_argument("assets")
args=p.parse_args()
root=Path(args.assets)
spec=importlib.util.spec_from_file_location("wiki18_service",args.server)
server=importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
cache=json.loads((root/"CORPUS_CACHE_READY.json").read_bytes())
ordered=[x["filename"] for x in cache["cache_files"]]
from datasets import Dataset, concatenate_datasets
server.load_corpus=lambda _: concatenate_datasets([Dataset.from_file(p) for p in ordered])
paged=os.environ.get("GO2_PAGED_RETRIEVAL")=="1"
server.config=server.Config(retrieval_method="e5", index_path=str(root/"e5_Flat.index"), corpus_path=str(root/"wiki-18.jsonl"),
    retrieval_topk=3, faiss_gpu=not paged,retrieval_model_path=str(root/"e5-base-v2"),retrieval_pooling_method="mean",
    retrieval_query_max_length=256,retrieval_use_fp16=True,retrieval_batch_size=512)
backend=server.get_retriever(server.config)
assert backend.index.ntotal==len(backend.corpus)==cache["documents"]
search=backend.batch_search
lock=Lock()
cpu_index=backend.index if paged else None
if paged:
    import faiss
    import torch
    from pydantic import BaseModel

    class ResidencyRequest(BaseModel):
        resident: bool

    @server.app.post("/go2/retrieval-residency")
    def residency(update: ResidencyRequest):
        start=time.perf_counter()
        with lock:
            previous=backend.index is not cpu_index
            def used_memory():
                return [int(total-free) for free,total in (torch.cuda.mem_get_info(i)
                        for i in range(torch.cuda.device_count()))]
            before=used_memory()
            if update.resident and not previous:
                options=faiss.GpuMultipleClonerOptions()
                options.useFloat16=True
                options.shard=True
                backend.index=faiss.index_cpu_to_all_gpus(cpu_index,co=options)
                assert backend.index.ntotal==cpu_index.ntotal
            elif not update.resident and previous:
                backend.index=cpu_index
                gc.collect()
            after=used_memory()
            result={"resident":backend.index is not cpu_index,"changed":previous!=update.resident,
                    "seconds":time.perf_counter()-start,"used_device_bytes_before":before,"used_device_bytes_after":after}
            if result["changed"]:
                print("GPU_FAISS_RESIDENCY",json.dumps(result),flush=True)
            return result

    residency(ResidencyRequest(resident=True))

def serialized(*args,**kwargs):
    arrival=time.perf_counter()
    with lock:
        if paged and backend.index is cpu_index:
            raise RuntimeError("GPU Flat retrieval requested outside its rollout")
        started=time.perf_counter()
        output=search(*args,**kwargs)
        count=len(args[0]) if args and isinstance(args[0],list) else 1
        trace={"queries":count,"seconds":time.perf_counter()-arrival,"search_seconds":time.perf_counter()-started}
        print("GPU_FAISS_REQUEST",json.dumps(trace),flush=True)
        return output
if os.environ.get("GO2_FAST_BATCH_RETRIEVAL")=="1":
    from fast_retrieval_batch import RetrievalBatcher
    backend.batch_search=RetrievalBatcher(serialized)
else:
    backend.batch_search=serialized
server.retriever=backend
server.uvicorn.run(server.app, host="127.0.0.1", port=8000, access_log=False)
