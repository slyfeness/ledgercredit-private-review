"""Small bridge to the pinned CW search service. Never starts a service on import."""
import os
def reply(body,backend):
    queries=body.get('queries')
    if queries is None:queries=[body['query']]
    if not isinstance(queries,list) or not all(isinstance(q,str) for q in queries):raise ValueError('queries')
    return {'result':backend(queries,body.get('topk') or 3)}

class Wiki18:
    def __init__(self,url):
        from urllib.parse import urlsplit
        u=urlsplit(url)
        if u.scheme not in ('http','https') or not u.hostname or u.username is not None or u.query or u.fragment:
            raise ValueError('invalid endpoint')
        self.url=url
    def fetch(self,queries,k):
        import requests
        with requests.Session() as s:
            s.trust_env=False
            result=s.post(self.url,json=dict(queries=queries,topk=k,return_scores=True),allow_redirects=False)
            result.raise_for_status()
            return result.json()
    def retrieve(self,queries,topk=3):
        import numpy as np
        queries=list(queries)
        if not queries:return np.empty((0,topk),object),np.empty((0,topk),object)
        result=self.fetch(queries,topk)['result']
        assert len(result)==len(queries) and all(len(g)==topk for g in result)
        docs=[[entry['document'] for entry in g] for g in result]
        return (np.array([[doc.get('id','') for doc in g] for g in docs]),
                np.array([[doc['contents'] for doc in g] for g in docs]))

def server_args(cfg):
    from pathlib import Path
    from urllib.parse import urlsplit
    r=cfg['retrieval']
    endpoint=urlsplit(r['url'])
    port=endpoint.port or (443 if endpoint.scheme=='https' else 80)
    v=Path(r['corpus_dir'])
    return ['--index_path',str(v/'e5_Flat.index'),'--corpus_path',str(v/'wiki-18.jsonl'),'--topk',str(r['top_k']),'--retriever_name','e5','--retriever_model',str(v/'e5-base-v2'),'--faiss_gpu','--port',str(port)]
