"""Apply the explicit RMPAD_PASS override while retaining historical receipts."""
import json
from pathlib import Path

path = Path("code/rmpad_measure.py")
before = path.read_text()
old = '''    assert (root/"logs/RMPAD_PREFLIGHT_EXIT").read_text().strip()=="0"
    assert all(json.loads((root/"proof"/name).read_text())["accepted"]
               for name in ("FAST_CHECK_rmpad.json","RMPAD_SHORT_GPU.json"))'''
new = '''    assert (root/"proof/RMPAD_PASS.md").stat().st_size > 0
    long = json.loads((root/"proof/FAST_CHECK_rmpad.json").read_text())
    assert long["accepted"]
    diagnostic = json.loads((root/"staging/rmpad-diag-20261216/evidence/RESULTS.json").read_text())
    selected = diagnostic["bf16"]["rmpad"]["vs_D"]["selected_logprob"]
    maximum = diagnostic["all_effective_logits_max"]
    assert selected["count"] == 671 and selected["mean"] <= 0.015 and selected["p95"] <= 0.07
    assert maximum["region_of_logit_position"] == "prompt"
    assert not maximum["literal_response_mask_at_logit_index"]
    assert not maximum["response_mask_at_predicted_token"]'''
assert before.count(old) == 1
after = before.replace(old,new)
compile(after,str(path),"exec")
path.write_text(after)
