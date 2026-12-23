"""CPU checks with the production rollout dispatcher and archived training rows."""
import copy
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pyarrow.parquet as pq
import ray
import torch
from verl import DataProto
from verl.single_controller.base.decorator import make_nd_compute_dataproto_dispatch_fn
from verl.single_controller.base.worker_group import WorkerGroup

from rollout_spread import generate_spread, prompt_keys, check_prefixes


class FourTP1(WorkerGroup):
    def __init__(self):
        super().__init__(None)
        self._workers = [None] * 4
        self._dispatch_info["rollout"] = list(range(4))
        self._collect_info["rollout"] = [True] * 4
        self.dispatch = make_nd_compute_dataproto_dispatch_fn("rollout")

    def generate_sequences(self, data):
        args, kwargs = self.dispatch["dispatch_fn"](self, data)
        assert not kwargs
        parts = ray.get(list(args[0]))
        self.rows = []
        outputs = []
        for part in parts:
            ids = part.batch["row"].tolist()
            self.rows.append(ids)
            messages = [{"messages": copy.deepcopy(list(prompt)) + [{"role":"assistant","content":str(i)}]}
                        for prompt, i in zip(part.non_tensor_batch["raw_prompt"], ids, strict=True)]
            outputs.append(DataProto.from_dict(
                tensors={"responses":part.batch["row"][:,None], "prompts":part.batch["input_ids"]},
                non_tensors={"messages":np.array(messages,dtype=object),
                             "request_id":np.array([str(i) for i in ids])},
                meta_info={"mode":"cpu"}))
        return self.dispatch["collect_fn"](self, outputs)


def equal(a, b):
    assert a.meta_info == b.meta_info
    assert set(a.batch.keys()) == set(b.batch.keys())
    for key in a.batch.keys():
        assert torch.equal(a.batch[key], b.batch[key]), key
    assert a.non_tensor_batch.keys() == b.non_tensor_batch.keys()
    for key in a.non_tensor_batch:
        assert np.array_equal(a.non_tensor_batch[key], b.non_tensor_batch[key]), key


def must_fail(name, fn):
    try:
        fn()
    except ValueError as exc:
        print("Rejected",name,exc,flush=True)
        return
    raise AssertionError(name)


def simulation(logdir):
    workers = FourTP1()
    prompts = [[dict(role="system",content="instruction"),dict(role="user",content=f"question {q}")] for q in range(16)]
    base = DataProto.from_dict(tensors={"input_ids":torch.arange(16)[:,None]},
                               non_tensors={"raw_prompt":np.array(prompts,dtype=object)},
                               meta_info={"global_steps":1})
    data = base.repeat(8,interleave=True)
    data.batch["row"] = torch.arange(128)
    saved = copy.deepcopy(data)
    original = workers.generate_sequences(data)
    assert workers.rows == [list(range(i*32,(i+1)*32)) for i in range(4)]
    restored = generate_spread(workers,data,1)
    assert workers.rows == [list(range(i,128,4)) for i in range(4)]
    equal(saved,data)
    equal(original,restored)
    receipt = json.loads((logdir/"spread.jsonl").read_text())
    assert receipt["verified_rows"] == receipt["rows"] == 128
    assert all(r["questions"]==16 and r["per_question"]==[2]*16 for r in receipt["ranks"])
    print("PASS real dispatch/collect, 128/128, inputs unchanged, exact tensor/non-tensor/meta equality",flush=True)
    expected = prompt_keys(data.non_tensor_batch["raw_prompt"])
    with patch("rollout_spread.torch.argsort",return_value=torch.arange(128)):
        must_fail("wrong inverse",lambda:generate_spread(workers,data,2))
    bad = copy.deepcopy(restored)
    perm = torch.arange(128)
    perm[1],perm[8] = 8,1
    bad.reorder(perm)
    must_fail("two rows swapped",lambda:check_prefixes(expected,bad.non_tensor_batch["messages"]))
    bad = copy.deepcopy(restored)
    bad.non_tensor_batch["messages"][127]["messages"][1]["content"] += " "
    must_fail("one prompt edited",lambda:check_prefixes(expected,bad.non_tensor_batch["messages"]))
    inverse = torch.argsort(torch.arange(128).reshape(-1,4).T.reshape(-1))
    inverse[[0,1]] = inverse[[1,0]]
    with patch("rollout_spread.torch.argsort",return_value=inverse):
        must_fail("same-prompt inverse swap",lambda:generate_spread(workers,data,3))
    assert len((logdir/"spread.jsonl").read_text().splitlines()) == 1


def archived():
    table = pq.read_table("train.parquet",columns=["extra_info","prompt"])
    by_id = {str(row["extra_info"]["index"]):row["prompt"] for row in table.to_pylist()}
    for step,root in [(1,"BASE_RUN"),(73,"GRPO_CONTINUATION")]:
        with (Path(os.environ[root])/f"train{step}.jsonl").open() as f:
            rows = [json.loads(line) for line in f]
        assert len(rows)==128
        keys = prompt_keys([by_id[row["stats"]["qid"]] for row in rows])
        check_prefixes(keys,[{"messages":r["messages"]} for r in rows])
        print(f"PASS archived step {step}: original parquet vs actual messages 128/128",flush=True)


if __name__ == "__main__":
    archived()
    with TemporaryDirectory(dir="/dev/shm",prefix="spr-") as d:
        os.environ["GO2_CASE"] = d
        ray.init(_temp_dir=d,num_cpus=2,num_gpus=0,include_dashboard=False,object_store_memory=128*1024**2)
        try:
            simulation(Path(d))
        finally:
            ray.shutdown()

