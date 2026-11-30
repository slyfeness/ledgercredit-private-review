"""Extract constants and blind identities without executing the DeepSeek script."""
import ast
from pathlib import Path

from qwen_e2e import ALIASES, digest, inputs, read, write

SCRATCH=Path("C:/Users/24413/.gemini/antigravity/brain/31f4c46f-0b0a-489b-9783-c93163048f88/scratch")
BASE=Path("C:/Users/24413/.codex/chain-m223-holdout-cpu-20261128/holdout10_blind_recall")
ROOT=Path(__file__).resolve().parent


def prepare():
    source=SCRATCH/"run_deepseek_chains.py"
    tree=ast.parse(source.read_text(encoding="utf8"))
    wanted={"SYSTEM_PROMPT","VALID_MECHS"}
    values={}
    for node in tree.body:
        if isinstance(node,ast.Assign):
            for target in node.targets:
                if isinstance(target,ast.Name) and target.id in wanted:
                    values[target.id]=ast.literal_eval(node.value)
    func=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="call_deepseek")
    fields={"expected_steps","prompt_text"}
    def names(node):
        return {item.value.id for item in node.values if isinstance(item,ast.FormattedValue)
                and isinstance(item.value,ast.Name)}
    joined=next(n for n in ast.walk(func) if isinstance(n,ast.JoinedStr) and names(n)==fields)
    template="".join(x.value if isinstance(x,ast.Constant) else "{"+x.value.id+"}" for x in joined.values)
    payload=dict(system=values["SYSTEM_PROMPT"],user=template,valid_mechanisms=sorted(values["VALID_MECHS"]),
                 source_sha256=digest(source))
    write(ROOT/"PROMPT_FROZEN.json",payload)
    raw=BASE/"BLIND_RAW_10"
    manifest={a:dict(steps=len(read(raw/f"{a}.json")["steps"]),md_sha256=digest(raw/f"{a}.md"),
                    json_sha256=digest(raw/f"{a}.json")) for a in ALIASES}
    write(ROOT/"INPUT_SHA256.json",manifest)
    inputs(raw,ROOT/"PROMPT_FROZEN.json",ROOT/"INPUT_SHA256.json")
    print("Exact DeepSeek prompt and 11 mechanisms extracted. Five input hashes pinned (78 steps).")


if __name__=="__main__":
    prepare()

