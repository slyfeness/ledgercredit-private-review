"""Evidence timing only. PLACEHOLDER claims do not enter training."""
from concurrent.futures import ThreadPoolExecutor
from eg_outcome import local_client, WORKERS
import json

def score(text,n):
    # Structure check only. No comparison to any reference answer.
    section=text.rsplit('Final JSON-format Summary',1)[-1]
    if '{' not in section:return None
    try:data,_=json.JSONDecoder().raw_decode(section[section.index('{'):])
    except ValueError:return None
    if not isinstance(data,dict) or set(data)!={f'E{i+1}' for i in range(n)}:return None
    if any(not isinstance(v,list) or not all(type(i) is int for i in v) for v in data.values()):return None
    return data

def evidence_client(n):
    return local_client(lambda text: score(text,n))

def replay(jobs):
    def one(job):
        n = job["n_claims"]
        text = evidence_client(n)(job["prompt"])
        return text, score(text,n)
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        return list(pool.map(one,jobs))
