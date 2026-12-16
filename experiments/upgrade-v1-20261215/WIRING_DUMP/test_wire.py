import os, tempfile, types, json
from pathlib import Path
from unittest.mock import patch
import torch
from omegaconf import OmegaConf
from wire_hook import capture,spans
assert spans([0,1,1,0,1,0])==[[1,3],[4,5]]
class Batch:
    batch={"response_mask":torch.tensor([[1,1,0,1,0]]) ,"responses":torch.tensor([[13,14,15,16,0]]),
           "advantages":torch.tensor([[.75,.75,0,-.25,0]]),"token_level_scores":torch.tensor([[0.,0.,0.,1.,0.]]),
           "round_last_token_mask":torch.tensor([[0,1,0,1,0]])}
    non_tensor_batch={"metadata":[{"id":"train-synthetic"}],"uid":["group"],"request_id":["traj"],
                     "messages":[{"messages":[{"role":"user","content":"Example"},{"role":"assistant","content":"First"},{"role":"tool","content":"Tool result"},{"role":"assistant","content":"Last"}]}],
                     "reward_model":[{"ground_truth":"synthetic field excluded"}]}
    def __len__(self):return 1
with tempfile.TemporaryDirectory(dir=os.environ["WIRE_ROOT"]) as temp:
    with patch.dict(os.environ,{"WIRE_ATTEMPT":temp}):
        capture(Batch(),OmegaConf.create({"algorithm":{"adv_estimator":"grpo"}}),"GRPO")
    data=(Path(temp)/"trajectory-001.json").read_text()
    assert "excluded" not in data
    r=json.loads(data)["rows"][0]
    assert r["qid"]=="train-synthetic" and r["assistant_spans"]==[{"message_index":1,"response_slice":[0,2]},{"message_index":3,"response_slice":[3,4]}]
    assert r["tensors"]["advantages"]==[.75,.75,0.,-.25,0.]
print("WIRE_DUMP_SYNTHETIC_OK")
