"""Measure a second Slurm node on distinct ranges of verified official weight shards."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from time import monotonic, time
from hashlib import sha256
import importlib.util
import json
import socket
import sys

control = Path(__file__).with_name("download_xet_resume.py")
ref = importlib.util.spec_from_file_location("download_xet",control)
runner = importlib.util.module_from_spec(ref)
ref.loader.exec_module(runner)
work = Path(sys.argv[1])
manifest = json.loads((work / "HF_LFS_CROSSCHECK.json").read_bytes())
assert manifest["revision"] == runner.HF_REVISION and len(manifest["matches"]) == 94
bounds = 24 * 1024 * 1024
files = [f"model.safetensors-{i:05d}-of-00094.safetensors" for i in (84,87,91,94)]
class Counter:
    def __init__(self):
        self.n=0
    def write(self,block):
        self.n+=len(block)

def measure(name):
    spec=manifest["matches"][name]
    then=monotonic()
    out=Counter()
    route=runner.stream_range(name,0,bounds-1,spec["size"],spec["sha256"],out,sha256(),Event())
    row={"shard":name,"bytes":out.n,"seconds":round(monotonic()-then,2),"route":route}
    print(json.dumps(row),flush=True)
    return row

then=monotonic()
print(json.dumps({"node":socket.gethostname(),"start_unix":time()}),flush=True)
with ThreadPoolExecutor(max_workers=4) as pool:
    results=list(pool.map(measure,files))
elapsed=monotonic()-then
print(json.dumps({"node":socket.gethostname(),"bytes":sum(r["bytes"] for r in results),
                  "seconds":round(elapsed,2),"MBps":round(sum(r["bytes"] for r in results)/elapsed/1e6,2),
                  "end_unix":time()}),flush=True)

