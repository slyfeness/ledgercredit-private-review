"""Route an unsupported sampled tool name through the existing malformed-call path."""
import difflib
import os
from pathlib import Path

work=Path(os.environ["w"])/"gpu-go2"
rel="CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py"
source=work/"work"/rel
original=(Path(os.environ["w"])/"think10k-cpu/work"/rel).read_text()
anchor="                            if has_decode_error:\n                                continue\n"
assert original.count(anchor)==1
replacement=("                            if has_decode_error:\n"
             "                                continue\n"
             "                            if function.name not in self._tool_map:\n"
             "                                logger.warning('Generated tool name is unavailable in the configured tool map')\n"
             "                                continue\n")
patched=original.replace(anchor,replacement)
compile(patched,str(source),"exec")
temp=source.with_suffix(".py.go2")
temp.write_text(patched)
temp.replace(source)
delta=difflib.unified_diff(original.splitlines(True),patched.splitlines(True),"a/"+rel,"b/"+rel)
(work/"staging/GO2_INVALID_TOOL.patch").write_text("".join(delta))
print("UNKNOWN_TOOL_PATH_CHECKED")
