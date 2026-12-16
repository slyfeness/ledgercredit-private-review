import runpy, sys, hashlib, json, inspect, os
from pathlib import Path
import torch, transformers
engine, phase=sys.argv[1:]
assert torch.__version__.startswith({'cw':'2.9.1','gi':'2.10.0'}[engine])
ns=runpy.run_path(str(Path(__file__).with_name('padding_diagnostic.py')))
mod=ns['impl']
source=Path(mod.__file__).resolve()
digest=lambda b:hashlib.sha256(b).hexdigest()
r=ns['row']
ids=ns['tokens']
with torch.no_grad():
    z=ns['model'](torch.nn.functional.pad(ids,(0,0),value=0),attention_mask=torch.ones_like(ids),
       position_ids=ns['shortpos'],use_cache=False).logits
assert torch.equal(z,ns['unpadded'])
r.update(source=str(source),sha256=digest(source.read_bytes()),torch=torch.__version__,transformers=transformers.__version__,zero_pad_logits_sha256=digest(z.contiguous().numpy().tobytes()))
out=Path(os.environ["GO2_ROOT"])
def write():
    (out/'check.json').write_text(json.dumps(r,indent=2)+'\n')
write()
print(r)
if phase=='before':
    assert r['batch_one_valid_logits_max_abs_delta']>1e-6 and r['batch_one_masked_embed_remains_nonzero']
else:
    pre=json.loads((out.parent/(engine+'-before')/'check.json').read_text())
    r['bit_equal_zero_pad']=r['zero_pad_logits_sha256']==pre['zero_pad_logits_sha256']
    write()
    assert r['bit_equal_zero_pad'] and not r['batch_one_masked_embed_remains_nonzero']
    assert r['batch_one_valid_logits_max_abs_delta']<=1e-6
    print('PASS',engine)
