import os,json,ast,pathlib,shutil,hashlib,sys
import pandas as pd,pyarrow as pa,pyarrow.parquet as pq
from pathlib import Path
from transformers import AutoTokenizer
m=Path(os.environ['M'])
b=Path(os.environ['b'])
src=Path(os.environ['src'])/'CW-GRPO/examples/data_preprocess/preprocess_search_r1_dataset.py'
tree=ast.parse(src.read_bytes())
fields={'DEFAULT_SYSTEM_CONTENT','DEFAULT_USER_CONTENT_PREFIX'}
nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='process_single_row' or isinstance(x,ast.Assign) and any(getattr(t,'id',None) in fields for t in x.targets)]
scope=dict(pd=pd)
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),scope)
scope.update(system_content=scope['DEFAULT_SYSTEM_CONTENT'],user_content_prefix=scope['DEFAULT_USER_CONTENT_PREFIX'])
import collections
import json
import hashlib
from pathlib import Path

def read(name):
    return json.loads(Path(name).read_bytes())

catalog = read("catalog.json")
split = read("split.json")
flags = read("flags.json")
expected_schema = pq.read_schema(m / "train.parquet")
assert len(split["val"]) == 100
assert not set(split["train"]) & set(split["val"])
assert {q for q, flag in flags.items() if not flag["hit"]} == set(split["train"] + split["val"])
assert not any(flags[q]["ds_cmp_02"] for q in split["val"])
assert sum(flags[q]["ds_cmp_02"] for q in split["train"]) == 102

tokenizer = AutoTokenizer.from_pretrained(
    next((b / 'models').glob('Qwen3.5-4B--*')), local_files_only=True
)
schema = None
details = {}
for partition, question_ids in split.items():
    rows = []
    prompt_lengths = []
    for qid in question_ids:
        raw = catalog[qid]
        flag = flags[qid]
        example = {
            "data_source": "nq",
            "question": raw["question"],
            "ability": "fact-reasoning",
            "reward_model": {"style": "rule", "ground_truth": {"target": raw["reference"]}},
            "metadata": {"id": qid, "ds_cmp_02": flag["ds_cmp_02"]},
        }
        row = scope["process_single_row"](example, partition, qid).to_dict()
        assert row["extra_info"]["index"] == qid
        assert row["prompt"][1]["content"].endswith(raw["question"])
        assert row["reward_model"]["ground_truth"]["target"] == raw["reference"]
        rows.append(row)
        prompt_ids = tokenizer.apply_chat_template(
            row["prompt"], add_generation_prompt=True, enable_thinking=True,
            return_dict=False, tokenize=True,
        )
        prompt_lengths.append(len(prompt_ids))
    table = pa.Table.from_pylist(rows)
    assert table.column_names == expected_schema.names
    for field in expected_schema:
        if field.name != "metadata":
            assert table.schema.field(field.name).type == field.type, field.name
    if schema is None:
        schema = table.schema
    else:
        assert table.schema == schema
    parquet = Path(partition + ".parquet")
    pq.write_table(table, parquet)
    assert pq.read_table(parquet).equals(table)
    ids_file = Path(partition + ".ids")
    ids_file.write_text("\n".join(question_ids) + "\n")
    details[partition] = {
        "rows": len(table),
        "longest_prompt_without_tools": max(prompt_lengths),
        "prompts_over_1024_without_tools": sum(x > 1024 for x in prompt_lengths),
        "parquet_sha256": hashlib.sha256(parquet.read_bytes()).hexdigest(),
        "ids_sha256": hashlib.sha256(ids_file.read_bytes()).hexdigest(),
    }
Path("format.json").write_text(json.dumps(details, indent=2) + "\n")
print(json.dumps(details), flush=True)
