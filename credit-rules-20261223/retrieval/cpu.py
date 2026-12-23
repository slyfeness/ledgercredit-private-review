from common import *
from transformers import AutoTokenizer
import shutil
p=load(F/'CHECKED.json')
assert p['chunks']==14177212 and p['verified_shards']==256
assert shutil.disk_usage('.').free>2*14177212*768*4
tok=AutoTokenizer.from_pretrained(Q/'e5-base-v2',local_files_only=True)
ss=texts(0)[:256]+['X '*1100,'','a b','Ω Café Wikipedia ㊗']
ids,lens=tokenize(tok,ss)
ref=tok(['passage: '+s for s in ss],padding=False,truncation=True,max_length=512)['input_ids']
assert ids==ref and max(lens)>512
save('CPU.json',dict(entries=p['chunks'],source_manifest=digest(F/'PASSAGES_SHA256SUMS'),weights=digest(Q/'e5-base-v2/model.safetensors'),tokenizer=digest(Q/'e5-base-v2/tokenizer.json'),retriever=digest(upstream.__file__),checked=len(ss),space=shutil.disk_usage('.').free,final_index_bytes=14177212*768*4+45))
from serve import Corpus
c=Corpus.__new__(Corpus);c.ends=np.cumsum([load(docid(i).with_suffix(".json"))["chunks"] for i in range(256)]).tolist()
assert len(c)==14177212 and c[0]["contents"]==ss[0] and c[c.ends[0]]["contents"]==texts(1)[0] and c[len(c)-1]["contents"]==texts(255)[-1]
print('CPU verified',len(ss))
