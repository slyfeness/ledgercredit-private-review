"""Load only frozen v13 inputs and preserve the hand-written conditions for old cases."""
from hashlib import sha256

from v122_inputs import load_cases, check_split, read, digest, OLD, HOLD, IDS as OLD_IDS

HASHES={
    "prompt_v13_Q0.txt":"e77ba0cf851714649b82f638f501f72152f33c3c00a8865d1827509045c9f363",
    "prompt_v13_Q1.txt":"cf50d42d1e9c1492356c8bed0ef94486f813fa7130240be0551dd9d719df5be0",
    "prompt_v13_Q2.txt":"cff390548e163d88d7d14abea189151e0f66a6574342bebba1a02fbf865bc6b2",
    "prompt_v13_Q3.txt":"f1125bc8955e99e9b38aba9b5153e314e4afce1d0dbd3f47cbfe4f1b99b82abd",
    "prompt_v13_Q4.txt":"030e904b5a5023100be2291cb25d5ff3bc13c898303eb5733d020b7566852011",
    "prompt_v13_Q5.txt":"e3a36224cc15c4d783cf11da514b290a149511ef9ab6512d74bd75da5ceacc2c",
    "ledger_v123.py":"3284d6a7c15a9764ce0c556927c59245e6fc709a631779e2321c902ecb29eec2",
    "ANSWER_TYPES_14.json":"a677a5a0dcd287b59d9e687aaea79c419a14cbb0864fa933dc346bd45507e809",
}


def prompts_from(control):
    for name,value in HASHES.items():
        assert digest(control/name)==value,name
    return {f"Q{i}":(control/f"prompt_v13_Q{i}.txt").read_bytes().decode("utf-8") for i in range(6)}


def inputs(control, work):
    old,meta=load_cases(work/"old")
    types=read(control/"ANSWER_TYPES_14.json")
    assert set(types)-{"note"}==set(OLD_IDS)
    assert {q for q in OLD_IDS if types[q]!=meta[q]["answer_type"]}=={"270","319"}
    for q in OLD_IDS:
        meta[q]["answer_type"]=types[q]
    train=check_split(work/"old"/"split.json")
    new_ids=read(work/"SELECTION_v13.json")["selected"]
    manifest=read(work/"PREPARED_NEW.json")
    question=read(work/"QUESTIONS_NEW.json")
    fresh=[]
    assert len(new_ids)==len(manifest)==len(question)==30
    for item in new_ids:
        q=item["query_id"]
        assert q in train and q not in OLD_IDS
        path=work/"prepared_new"/(item["trajectory_id"]+".json")
        assert digest(path)==manifest[q]["prepared_sha256"]
        case=read(path)
        assert case["query_id"]==q and case["group"]==item["group"] and len(case["steps"])==item["steps"]
        assert case["trajectory_id"]==item["trajectory_id"]
        row=question[q]
        assert set(row)=={"question","question_sha256","t_belief"} and row["t_belief"] is None
        assert sha256(row["question"].encode()).hexdigest()==row["question_sha256"]
        meta[q]=row
        fresh.append(case)
    assert len({c["query_id"] for c in old+fresh})==44
    return old,fresh,meta
