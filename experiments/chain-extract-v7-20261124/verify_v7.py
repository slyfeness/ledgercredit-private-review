"""Check completed v7 publication bytes, run coordinates, and reference seal."""
from hashlib import sha256
from pathlib import Path
import json

from publish_v7 import REVIEW_OUTPUT, CHAIN_FILES


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(raw) for raw in path.read_bytes().splitlines() if raw]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    selection=read(Path("SELECTION.json"))
    root=Path("results")
    expected=read(Path("RESULT_HASHES.json"))
    found={p.relative_to(root).as_posix():digest(p) for p in root.rglob("*") if p.is_file()}
    assert found==expected
    assert set(found)==REVIEW_OUTPUT | {
        f"S/{row['trajectory_id']}/{run}/{name}"
        for row in selection["traces"].values() for run in ("R1","R2") for name in CHAIN_FILES}
    seal=read(root/"REF/SEAL.json")
    assert seal==read(Path("review/REF/SEAL.json")) and len(seal["hashes"])==20
    assert all(digest(Path("review")/name)==value for name,value in seal["hashes"].items())
    assert digest(root/"CONDITIONS.jsonl")==seal["conditions_sha256"]
    items=rows(root/"CONDITIONS.jsonl")
    assert len(items)==40
    assert {c["query_id"] for c in items}==set(selection["traces"])
    mech=rows(root/"MECHANISMS.jsonl")
    assert len(mech)==40
    assert {r["trajectory_id"] for r in mech}=={t["trajectory_id"] for t in selection["traces"].values()}
    prompt_hashes=read(Path("PROMPT_HASHES_V7.json"))
    totals={"chains":0,"requests":0,"parse_failures":0,"outputs_truncated":0,"transport_errors":0}
    def verify_receipt(row,phase):
        body=row["request"]
        assert (body["reasoning_effort"],body["temperature"],body["max_tokens"])==("medium",0,16384)
        assert sha256(body["messages"][0]["content"].encode()).hexdigest()==prompt_hashes[phase]
        totals["requests"]+=1
        totals["parse_failures"]+=row["error"]=="json_parse_failed"
        totals["outputs_truncated"]+=row["finish_reason"]=="length"
        totals["transport_errors"]+=row["http_status"]!=200
    cond={c["query_id"]:c for c in items}
    for c in items:
        for attempt in c["attempts"]:
            verify_receipt(attempt["receipt"],"C")
    for row in mech:
        tid=row["trajectory_id"]
        q=tid.removesuffix("__rep1")
        meta=selection["traces"][q]
        assert meta["group"]==row["group"]
        has_ref=q in selection["references"]
        assert set(row["comparisons"])==({"R1/R2","R1/REF","R2/REF"} if has_ref else {"R1/R2"})
        n=meta["steps"]
        kinds=["start",*(["call"]*n),"final"]
        coordinates=list(range(n+2))
        ids={c["id"] for c in cond[q]["conditions"]}
        for run in ("R1","R2"):
            folder=root/"S"/tid/run
            flow=rows(folder/"STATE.jsonl")
            assert [s["stage"] for s in flow]==coordinates and [s["type"] for s in flow]==kinds
            assert [s["stage"] for s in row[run]["steps"]]==coordinates
            assert row[run]["trajectory_events"]["zero_calls"]==(n==0)
            for cite in rows(folder/"CITES.jsonl"):
                assert set(cite.get("conditions",[]))<=ids
                assert not any(isinstance(i,str) and i in ids for i in cite.get("invalid_conditions",[]))
            raw=rows(folder/"RAW.jsonl")
            assert raw[0]["phase"]=="S" and raw[-1]["phase"]=="F"
            for r in raw:
                verify_receipt(r,"B" if r["phase"]=="B_followup" else r["phase"])
            totals["chains"]+=1
        for comparison in row["comparisons"].values():
            assert [s["stage"] for s in comparison]==coordinates
    print(json.dumps({"files_verified":len(found),"references_sealed":len(seal["hashes"])//2,**totals}))
    Path("VERIFY_RECEIPT.json").write_text(json.dumps({"files_verified":len(found),**totals})+"\n",encoding="ascii")


if __name__=="__main__":
    main()
