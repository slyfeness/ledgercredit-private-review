"""Run the patched retrieval endpoint with the official Wiki18 E5 index and cached corpus."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
from threading import Lock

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
server.config=server.Config(retrieval_method="e5", index_path=str(root/"e5_Flat.index"), corpus_path=str(root/"wiki-18.jsonl"),
    retrieval_topk=3, faiss_gpu=True,retrieval_model_path=str(root/"e5-base-v2"),retrieval_pooling_method="mean",
    retrieval_query_max_length=256,retrieval_use_fp16=True,retrieval_batch_size=512)
backend=server.get_retriever(server.config)
assert backend.index.ntotal==len(backend.corpus)==cache["documents"]
search=backend.batch_search
lock=Lock()
def serialized(*args,**kwargs):
    with lock:
        return search(*args,**kwargs)
backend.batch_search=serialized
server.retriever=backend
server.uvicorn.run(server.app, host="127.0.0.1", port=8000, access_log=False)
