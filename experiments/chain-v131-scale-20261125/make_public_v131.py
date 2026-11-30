from ast import dump,parse,FunctionDef
from hashlib import sha256
from pathlib import Path

root=Path.cwd()
prior=root.parent/"chain-v13-scale-20261125"
original=(root/"ledger_v131.py").read_bytes().decode("utf-8")
line=next(line for line in original.splitlines()
          if line.strip().startswith("('") and "~" in line and "Golds shorter than 2 words" in line)
s=original.replace(line,"    (full name or adjacent first and last words). Golds shorter than 2 words are not")
def ast_no_function_docstring(text):
    obj=parse(text)
    fn=next(e for e in obj.body if isinstance(e,FunctionDef) and e.name=="gold_hit")
    assert isinstance(fn.body[0].value.value,str)
    fn.body.pop(0)
    return dump(obj)
assert ast_no_function_docstring(s)==ast_no_function_docstring(original)
out=root/"public_safe"
out.mkdir(exist_ok=True)
(out/"ledger_v131.py").write_bytes(s.encode("utf-8"))
print("Sanitized ledger SHA",sha256((out/"ledger_v131.py").read_bytes()).hexdigest())

s=(prior/"scan_release_v13.py").read_text(encoding="utf-8")
s=(s.replace("from v13_input","from v131_input").replace("prompt_v13_","prompt_v131_")
   .replace('public=b"\\n".join(v.encode("utf-8") for v in prompts.values()).decode("utf-8")',
            'public="\\n".join([*prompts.values(),(control/"ledger_v131_public.py").read_bytes().decode("utf-8")])')
   .replace('for i in range(1,6)},','for i in range(1,6)} | {"ledger_v131.py":digest(control/"ledger_v131_public.py")},'))
(root/"scan_public_v131.py").write_bytes(s.encode("utf-8"))
s=(prior/"publish_v13_public_ssh.py").read_text(encoding="utf-8")
s=s.replace('assert set(files) == {f"prompt_v13_Q{i}.txt" for i in range(1,6)}',
            'assert set(files) == {f"prompt_v131_Q{i}.txt" for i in range(1,6)} | {"ledger_v131.py"}')
s=s.replace('runpy.run_path("publish_v13_prompts.py"', 'runpy.run_path("publish_v131_prompts.py"')
(root/"publish_v131_public_ssh.py").write_bytes(s.encode("utf-8"))
s=(prior/"publish_v13_prompts.py").read_text(encoding="utf-8")
s=s.replace("prompt_v13_", "prompt_v131_")
s=s.replace('assert scan["files"]', 'files["ledger_v131.py"]=(Path("public_safe")/"ledger_v131.py").read_bytes()\nassert scan["files"]')
a=s.index("# v13 keeps")
b=s.index("info=upload",a)
s=s[:a]+s[b:]
s=s.replace("Add frozen v13 Q1–Q5 prompts","Add frozen v13.1 Q1–Q5 prompts and revised ledger")
(root/"publish_v131_prompts.py").write_bytes(s.encode("utf-8"))
s=(prior/"publish_v13_private.py").read_text(encoding="utf-8")
s=s.replace("chain-v13-scale-20261125","chain-v131-scale-20261125").replace("results_v13","results_v131")
s=s.replace("CONDITIONS_v13_new.json","CONDITIONS_v131_new.json")
s=s.replace("Archive v13 paired chains","Archive v13.1 paired chains")
(root/"publish_v131_private.py").write_bytes(s.encode("utf-8"))
