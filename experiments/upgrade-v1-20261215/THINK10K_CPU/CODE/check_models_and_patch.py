"""Validate both checkpoints' real text template and replay the uploaded patch on FIX_CPU_V2."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from transformers import AutoConfig, AutoTokenizer

root=Path(os.environ["FIX_ROOT"])
w=Path(os.environ["w"])
models=Path(os.environ["b"])/"models"
checkpoints=[next(models.glob("Qwen3.5-4B--*")),models/"Qwen3.5-9B"]
models_report=[]
for model in checkpoints:
    cfg=AutoConfig.from_pretrained(model,local_files_only=True)
    tok=AutoTokenizer.from_pretrained(model,local_files_only=True)
    text=tok.apply_chat_template([{"role":"user","content":"Synthetic prompt."}],enable_thinking=True,
                                 add_generation_prompt=True,tokenize=False)
    assert cfg.model_type=="qwen3_5" and cfg.text_config.max_position_embeddings>=66560
    assert text.endswith("<think>\n")
    models_report.append({"model":model.name,"model_type":cfg.model_type,
                          "max_position_embeddings":cfg.text_config.max_position_embeddings,
                          "generation_suffix":text[-8:],
                          "template_sha256":hashlib.sha256((model/"chat_template.jinja").read_bytes()).hexdigest()})
(root/"evidence/MODELS.json").write_text(json.dumps(models_report,indent=2)+"\n")
print("BOTH_MODEL_TEMPLATES_OK")

original=w/"fix-cpu-v2/work"
patch=root/"patches/THINK10K_ON_FIX_CPU_V2.patch"
rels=re.findall(r"^\+\+\+ b/(.+)$",patch.read_text(),re.M)
assert len(rels)==3
with tempfile.TemporaryDirectory(dir=root) as directory:
    staging=Path(directory)
    for rel in rels:
        dest=staging/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(original/rel,dest)
    subprocess.run(["git","apply","--check",str(patch)],cwd=staging,check=True)
    subprocess.run(["git","apply",str(patch)],cwd=staging,check=True)
    for rel in rels:
        assert (staging/rel).read_bytes()==(root/"work"/rel).read_bytes(),rel
print("THINK10K_PATCH_REPLAY_OK",len(rels))
