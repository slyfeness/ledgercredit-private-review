from common import *
import live,check_vectors,titles,serve
import mmap,concurrent.futures
from types import SimpleNamespace
c=live.Corpus.__new__(live.Corpus)
c.ends=np.cumsum([load(docid(i).with_suffix('.json'))['chunks'] for i in range(256)]).tolist()
assert len(c)==14177212
for j in (0,1,43,129,255):
 z=pq.read_table(docid(j),columns=['title','body'])
 for x in (0,511,512,len(z)-1):
  k=(0 if j==0 else c.ends[j-1])+x
  assert c[k]=={'id':str(k),'contents':text(z['title'][x].as_py(),z['body'][x].as_py())}
class Fake:
 def search(self,q,k):return np.array([[1,.2,-1,0,.5][:k]]*len(q)),np.array([list(range(k))]*len(q))
 def encode(self,q,is_query):return q
e=live.Engine.__new__(live.Engine)
e.encoder=Fake()
e.corpus=c
e.on=True;e.lock=live.threading.Lock()
e.layout={'splits':[0,10,20,30,40]}
e.call=lambda op,args,k:[(np.array([[10.-r-j*4 for j in range(k)]]*len(args[0])),np.array([list(range(k))]*len(args[0]))) for r in range(4)]
upstream.config=SimpleNamespace(retrieval_topk=3)
upstream.retriever=e
assert [x['id'] for x in upstream.retrieve_endpoint(upstream.QueryRequest(query='q'))['result'][0]]==['0','10','20']
assert [x['document']['id'] for x in upstream.retrieve_endpoint(upstream.QueryRequest(queries=['a','b'],topk=5,return_scores=True))['result'][1]]==['0','10','20','30','1']
print('CPU components OK')
def bandwidth(direct):
 sz=8<<20
 def block(j):
  fd=os.open('fast/card0.fp16',os.O_RDONLY|(os.O_DIRECT if direct else 0))
  try:
   with mmap.mmap(-1,sz) as mem:
    assert os.preadv(fd,[mem],j*sz)==sz
  finally:os.close(fd)
 t=time.perf_counter()
 with concurrent.futures.ThreadPoolExecutor(16) as pool:list(pool.map(block,range(128)))
 return time.perf_counter()-t
print('cached_1GiB',bandwidth(False))
try:print('direct_1GiB',bandwidth(True))
except OSError as ex:print('direct unavailable',ex)
