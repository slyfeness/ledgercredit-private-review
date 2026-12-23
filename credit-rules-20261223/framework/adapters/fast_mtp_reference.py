"""Score the exact MTP-generated IDs with single-GPU HF float32."""
import sys
import os
# Keep the native torch fp32 path used by the frozen D reference.
sys.path[:]=[entry for entry in sys.path if '/fla_overlay_20261211/' not in entry]
os.environ["TRITON_F32_DEFAULT"]="ieee"
os.environ["NVIDIA_TF32_OVERRIDE"]="0"

import json
from pathlib import Path
import torch
from transformers import AutoModelForImageTextToText
from transformers.integrations import sdpa_attention

@torch.inference_mode()
def readouts():
    case=Path(sys.argv[1])
    model_path=next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    torch.set_float32_matmul_precision("highest")
    sdpa_attention.use_gqa_in_sdpa=lambda attention_mask,key:False
    torch.backends.cuda.enable_math_sdp(False)
    model=AutoModelForImageTextToText.from_pretrained(
        model_path,local_files_only=True,dtype=torch.float32,attn_implementation="sdpa").cuda().eval()
    assert all(p.dtype==torch.float32 for p in model.parameters())
    snapshots=sorted(case.glob("mtp-example-*.pt"))
    assert len(snapshots)==8
    errors=[]
    details=[]
    for path in snapshots:
        item=torch.load(path,map_location="cpu",weights_only=True)
        full=item["input_ids"]
        attention=item["attention_mask"].bool()
        rsp=item["response_mask"].bool()
        glued=full[attention].cuda()[None,:]
        fullmask=torch.zeros_like(attention)
        fullmask[-len(rsp):]=rsp
        slots=fullmask[attention].nonzero().flatten().cuda()
        pos=item["position_ids"][...,attention]
        assert torch.equal(pos,torch.arange(glued.shape[-1]).expand_as(pos))
        assert torch.equal(glued[0,slots].cpu(),item["responses"][rsp])
        hidden=model.model(input_ids=glued,position_ids=torch.arange(glued.size(-1),device="cuda")[None,:],
                           attention_mask=None,use_cache=False).last_hidden_state
        vals=[]
        for sub in slots.split(256):
            logits=model.lm_head(hidden[0,sub-1]).float()
            vals.append(logits.log_softmax(-1).gather(1,glued[0,sub,None]).reshape(-1).cpu())
        native=item["sampled_inference_log_probs"][rsp].double()
        reference=torch.cat(vals).double()
        err=(native-reference).abs()
        assert torch.isfinite(err).all()
        errors.append(err)
        details.append({"batch_index":int(path.stem.rsplit("-",1)[1]),"generated":len(err),"mean":err.mean().item()})
    all_err=torch.cat(errors)
    rows=[json.loads(line) for p in case.glob("mtp-*.jsonl") for line in p.read_text().splitlines()]
    accepted=sum(x.get("spec_accept_token_num",0) for x in rows)
    draft=sum(x.get("spec_draft_token_num",0) for x in rows)
    verified=sum(x.get("spec_verify_ct",0) for x in rows)
    generations=sum(x.get("completion_tokens",0) for x in rows)
    report={"generated":len(all_err),"mean":all_err.mean().item(),"p95":all_err.quantile(.95).item(),
            "maximum":all_err.max().item(),"delta_gate_passed":all_err.mean().item()<=0.012,
            "drafted":draft,"accepted":accepted,"verification_steps":verified,
            "accepted_per_verify":accepted/verified if verified else None,
            "output_per_verify":generations/verified if verified else None,
            "acceptance_rate":accepted/draft if draft else None,"per_trajectory":details}
    print(json.dumps(report))
    (case/"MTP_REFERENCE.json").write_text(json.dumps(report,indent=2)+"\n")
readouts()
