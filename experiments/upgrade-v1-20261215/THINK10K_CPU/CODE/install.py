"""Apply context/call-limit plumbing to the verified FIX_CPU_V2 tree."""
import difflib
import os
from pathlib import Path
import shutil

root=Path(os.environ["FIX_ROOT"])
previous=Path(os.environ["w"])/"fix-cpu-v2/work"
work=root/"work"
if not work.exists():
    shutil.copytree(previous,work,symlinks=True,ignore=shutil.ignore_patterns("outputs","__pycache__"))
patches=[]
def change(rel,edits):
    base=(previous/rel).read_text()
    result=base
    for old,new in edits:
        assert result.count(old)==1,(rel,old)
        result=result.replace(old,new)
    path=work/rel
    if path.is_symlink():
        path.unlink()
    if path.suffix==".py":
        compile(result,str(path),"exec")
    path.write_text(result)
    patches.extend(difflib.unified_diff(base.splitlines(True),result.splitlines(True),"a/"+rel,"b/"+rel))

cw="CW-GRPO/verl/"
change(cw+"workers/config/rollout.py",[
    ("    max_assistant_turns: Optional[int] = None\n","    max_assistant_turns: Optional[int] = None\n"
                                                      "    max_assistant_new_tokens: Optional[int] = None\n"),
])
change(cw+"trainer/config/rollout/rollout.yaml",[
    ("  # max length of tool response\n","  # Optional generated-token limit per assistant call.\n"
                                         "  max_assistant_new_tokens: null\n\n  # max length of tool response\n"),
])
change(cw+"workers/rollout/sglang_rollout/sglang_rollout.py",[
    ("        assert (\n            self.config.max_model_len >= self.config.prompt_length + self.config.response_length",
     "        prompt_length = self.config.prompt_length\n"
     "        response_length = self.config.response_length\n"
     "        padded_width = prompt_length + response_length\n"
     "        context_required = padded_width\n"
     "        turn_limit = self.config.multi_turn.max_assistant_new_tokens\n"
     "        if turn_limit is not None:\n"
     "            if not self.config.multi_turn.enable or not 0 < turn_limit < self.config.max_model_len:\n"
     "                raise ValueError('Invalid SGLang multi-turn generation limit')\n"
     "            if self.config.max_model_len != response_length:\n"
     "                raise ValueError('Context-only budget requires response capacity equal to max_model_len')\n"
     "            if not 0 < prompt_length < self.config.max_model_len:\n"
     "                raise ValueError('Input prompt capacity must fit the context')\n"
     "            # Fixed-width DataProto tensors can have left padding beyond the active context.\n"
     "            context_required = self.config.max_model_len\n"
     "        assert (\n            self.config.max_model_len >= context_required"),
    ('            {self.config.max_model_len} >= {self.config.prompt_length} + {self.config.response_length}"""',
     '            {self.config.max_model_len} >= {context_required}"""'),
    ("        if self.config.multi_turn.max_assistant_turns is None:",
     "        if self.config.multi_turn.max_assistant_turns is None:"),
    ('            if is_server_mode:\n                # add server specific args',
     '            if self.config.multi_turn.max_assistant_new_tokens is not None:\n'
     '                args["context_length"] = self.config.max_model_len\n\n'
     '            if is_server_mode:\n                # add server specific args'),
    ("        max_new_tokens = min(self.config.response_length, token_limit - len(generation_prompt_ids) - 1)",
     "        per_call_limit = getattr(self.config.multi_turn, 'max_assistant_new_tokens', None)\n"
     "        if per_call_limit is None:\n"
     "            per_call_limit = self.config.response_length\n"
     "        max_new_tokens = min(per_call_limit, self.config.response_length, token_limit - len(generation_prompt_ids) - 1)"),
])
(root/"patches/THINK10K_ON_FIX_CPU_V2.patch").write_text("".join(patches))
print("THINK10K_PATCH_READY")
