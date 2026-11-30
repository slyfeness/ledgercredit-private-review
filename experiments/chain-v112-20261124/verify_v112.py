"""Verify the complete delivery against the frozen settings before GPU handoff."""
from hashlib import sha256
from pathlib import Path
from collections import Counter
import json
import re
import sys
from v112_runner import WIRE, IDS, PHASES, atomic, dump, read, frozen_inputs

def verify(work, control):
    receipt = read(work / "RUN_RECEIPT.json")
    assert receipt["runs"] == 12 and receipt["stages"] == 170
    cases, _, prompts = frozen_inputs(control, work)
    files = work / "results"
    counts, statuses, requests = Counter(), Counter(), 0
    for case in cases:
        name = case["trajectory_id"]
        for variant in ("a", "b"):
            rows = [json.loads(l) for l in (files/"STATE"/name/f"{variant}.jsonl").read_bytes().splitlines()]
            md = (files/"CHAIN"/name/f"{variant}.md").read_text(encoding="utf-8")
            assert len(rows) == len(case["steps"]) and len(re.findall(r"^## #[0-9]+$",md,re.M)) == len(rows)
            for row, prepared in zip(rows,case["steps"],strict=True):
                assert row["step"] == row["derived"]["step"] == row["record"]["step"] == prepared["step"]
                assert set(row["calls"]) == set(PHASES)
                assert row["未判"] == [phase for phase, info in row["calls"].items() if not info["passed"]]
                a1 = row["calls"]["A1"]
                assert all("guesses" not in target for target in a1["normalized"]["targets"])
                assert all("guesses" not in target for target in row["record"]["targets"])
                b2 = row["calls"]["B2"]
                fresh = {ev["key"] for ev in row["record"]["evidence"]}
                judged = set(row["record"]["verdicts"])
                unjudged = set(b2["unjudged_evidence"])
                assert judged | unjudged == fresh and not judged & unjudged
                assert row["record"]["unjudged_evidence"] == b2["unjudged_evidence"]
                for phase, info in row["calls"].items():
                    assert 1 <= len(info["attempts"]) <= 3
                    counts[phase] += info["passed"]
                    for n, attempt in enumerate(info["attempts"],1):
                        raw = attempt["receipt"]
                        request = raw["request"]
                        assert (request["model"], request["reasoning_effort"], request["temperature"],
                                request["seed"], request["max_tokens"]) == (
                             WIRE["model"],WIRE["reasoning_effort"],WIRE["temperature"],WIRE["seed"],WIRE["max_tokens"])
                        assert request["messages"][0]["content"] == prompts[phase]
                        payload = json.loads(request["messages"][1]["content"])
                        assert not ({"gold", "标准答案", "t_belief"} & payload.keys())
                        assert payload["条件清单"] == case["conditions"]
                        if phase != "B2":
                            assert "另一套抽取记录给出的此刻的主要候选" not in payload
                        else:
                            assert payload["另一套抽取记录给出的此刻的主要候选"] == (prepared["candidate_after"] or "无")
                        if phase == "A1":
                            assert payload["调用前思考"] == prepared["before"]
                            assert payload["本次查询"] == prepared["queries"]
                            assert "本次返回" not in payload and "下一轮思考" not in payload
                            assert "查询里题目原文没有的词" not in payload
                        elif phase == "A2":
                            assert "调用前思考" not in payload and "下一轮思考" not in payload
                        elif row["step"] < len(case["steps"]):
                            assert payload["下一次查询"] == case["steps"][row["step"]]["queries"]
                            assert "正式答案" not in payload
                        else:
                            assert payload["正式答案"] == prepared["final_sentences"]
                        statuses[phase, str(raw.get("finish_reason"))] += 1
                        requests += 1
    assert requests == receipt["model_requests"]
    assert counts == {k:v["passed"] for k,v in receipt["counts"].items()}
    paths = [p for p in sorted(files.rglob("*")) if p.is_file()]
    assert len(paths) == 25
    hashes = {p.relative_to(files).as_posix(): sha256(p.read_bytes()).hexdigest() for p in paths}
    return {"files":hashes,"requests":requests, "finish_reasons":{".".join(k): v for k,v in statuses.items()}}


if __name__=="__main__":
    work, control = map(Path, sys.argv[1:])
    atomic(work/"VERIFIED.json",dump(verify(work,control))+"\n")
