"""Read only Arrow string offsets to bound one Wiki-18 tool return in bytes."""
import json
import os
from pathlib import Path

import numpy as np
import pyarrow as pa

root=Path(os.environ["b"])/"data/searchr1_wiki18_e5"
manifest_file=root/"CORPUS_CACHE_READY.json"
manifest=json.loads(manifest_file.read_text())
largest=np.zeros(3,dtype=np.int64)
rows=0
for entry in manifest["cache_files"]:
    with pa.memory_map(entry["filename"],"r") as mapped:
        stream=pa.ipc.open_stream(mapped)
        for chunk in stream:
            text=chunk.column("contents")
            tp=text.type
            assert pa.types.is_string(tp) or pa.types.is_large_string(tp)
            assert not text.null_count
            dtype="<i4" if pa.types.is_string(tp) else "<i8"
            offsets=np.frombuffer(text.buffers()[1],dtype=dtype,count=len(text)+1,
                                  offset=text.offset*np.dtype(dtype).itemsize)
            sizes=np.diff(offsets).astype(np.int64)
            biggest=np.partition(sizes,max(0,len(sizes)-3))[-3:] if len(sizes) else []
            largest=np.sort(np.concatenate((largest,biggest)))[-3:]
            rows+=len(text)
assert rows==manifest["documents"]
# Native formatting is "Doc {idx}: {contents}\n", plus the information wrapper.
per_obs=int(largest.sum())+sum(len(f"Doc {i}: \n".encode()) for i in (1,2,3))+len("\n<information></information>\n".encode())
result={"rows":rows,"shards":len(manifest["cache_files"]),"longest_contents_bytes":largest[::-1].tolist(),
        "maximum_three_passage_result_bytes":per_obs,
        "source":"data/searchr1_wiki18_e5/CORPUS_CACHE_READY.json; Arrow contents string offset buffers"}
(Path(os.environ["FIX_ROOT"])/"evidence/WIKI18_LENGTH_BOUND.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result))
print("WIKI18_OFFSET_SCAN_OK")
