"""Single-rank local HF adapter implementing the existing native trainer API.

Use after real native rollouts are ready. This release executes the tiny CPU
policy only; a Qwen optimizer run is not claimed. No model download or remote code.
"""
import os
from pathlib import Path
import torch


class HFCausalAdapter(torch.nn.Module):
    def __init__(self,model):
        super().__init__();self.model=model
    def forward(self,ids,positions,observe_entropy=True):
        if ids.shape[0]!=1 or bool((positions<1).any()) or bool((positions>=ids.shape[1]).any()):
            raise ValueError('batch-one causal action coordinates required')
        logits=self.model(input_ids=ids,use_cache=False).logits[0,positions-1].float()
        lp=logits.log_softmax(-1)
        selected=lp.gather(1,ids[0,positions,None]).squeeze(1)
        return selected,-(lp.exp()*lp).sum(-1)
    def clip_grad_norm_(self,value):return torch.nn.utils.clip_grad_norm_(self.parameters(),value)


def make_training(batch,cfg):
    """CLI plugin: explicit local checkpoint path in LEDGER_ACTOR_CHECKPOINT.

    Sampling must compute policy_state_sha256 on the same HFCausalAdapter state
    before rollout. This deliberately refuses unidentified text-only histories.
    """
    path=os.environ.get('LEDGER_ACTOR_CHECKPOINT')
    if not path or not Path(path).is_dir():raise ValueError('existing LEDGER_ACTOR_CHECKPOINT required')
    from transformers import AutoModelForCausalLM
    device=os.environ.get('LEDGER_ACTOR_DEVICE','cpu')
    model=HFCausalAdapter(AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False)).to(device).eval()
    optimizer=torch.optim.AdamW(model.parameters(),lr=cfg.learning_rate,weight_decay=0.)
    return model,optimizer,batch['policy_id']
