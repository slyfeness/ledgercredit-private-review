"""Compare tiling against the installed framework operators on the same fixture."""
import os
import torch
from verl.utils.torch_functional import logprobs_from_logits, entropy_from_logits
from logit_tiles import token_scores

torch.manual_seed(42)
targets=torch.randint(0,321,(2,123))
for dtype in (torch.bfloat16,torch.float32):
    original=torch.randn(2,123,321).to(dtype)
    def run(block):
        os.environ["GO2_LOGIT_CHUNK_ROWS"]=str(block)
        x=original.clone().requires_grad_()
        with torch.no_grad():
            entropy,_=token_scores(x,targets,calculate_entropy=True,logprob=logprobs_from_logits,
                                    entropy=entropy_from_logits)
        _,logprob=token_scores(x,targets,calculate_entropy=False,logprob=logprobs_from_logits,
                               entropy=entropy_from_logits)
        loss=logprob.float().square().mean()
        loss.backward()
        return entropy,logprob,loss,x.grad
    before=run(0)
    after=run(31)
    diffs=[(x.float()-y.float()).abs().max().item() for x,y in zip(before,after,strict=True)]
    print(dtype,"max_abs (entropy, logprob, loss, gradient)",diffs,flush=True)
    assert max(diffs)<=(1e-6 if dtype==torch.float32 else 2e-5)
print("LOGIT_TILES_CPU_OK")
