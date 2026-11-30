"""Read the two input freezes without writing to either predecessor."""
from hashlib import sha256
from pathlib import Path
import json

OLD=("170","205","853","18","55","1190")
HOLD=("270","299","319","301","405","183","233","342")
IDS=OLD+HOLD
HASHES={
    "split.json":"f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67",
    "CONDITIONS_v10.json":"9d3273f4c2e09f34b087395fdc0bdda3541c9183aecd609146782a8286fd096d",
    "CONDITIONS_holdout.json":"9bf6ac67b43daf71a6456db1ca88aea536eb2648882aeef2aec4aea748f98c1a",
    "ANSWER_TYPES_all14.json":"3dde83bd0c399c2b688b467442619c9c2abf6caf036ad4bd8ece395cf77cf1ac",
}


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_split(path):
    assert digest(path)==HASHES["split.json"]
    split=read(path)
    train,test=(set(map(str,split[k])) for k in ("train","test"))
    assert (len(train),len(test))==(664,166) and not train & test and set(IDS)<=train
    return train


def load_cases(work):
    check_split(work/"split.json")
    for name,h in HASHES.items():
        assert digest(work/name)==h,name
    types=read(work/"ANSWER_TYPES_all14.json")
    assert set(types)-{"note"}==set(IDS) and all(isinstance(types[q],str) and types[q].strip() for q in IDS)
    metadata=read(work/"METADATA.json")
    cases=[]
    for names,shape,manifest_name in (
        (OLD,"CONDITIONS_v10.json","MANIFEST_v10.json"),(HOLD,"CONDITIONS_holdout.json","MANIFEST_holdout.json")):
        manifest=read(work/manifest_name)
        conditions=read(work/shape)
        assert manifest["conditions_sha256"]==HASHES[shape] and manifest["frozen_split_sha256"]==HASHES["split.json"]
        assert set(conditions)-{"note"}==set(names)
        assert set(manifest["source"])=={q+"__rep1" for q in names}
        for q in names:
            tid=q+"__rep1"
            row=manifest["source"][tid]
            prepared=work/"prepared"/(tid+".json")
            assert digest(prepared)==row["prepared_sha256"],tid
            case=read(prepared)
            assert case["conditions"]==conditions[q] and case["conditions_sha256"]==HASHES[shape]
            assert case["query_id"]==q and case["trajectory_id"]==tid and case["group"]==row["group"]
            assert len(case["steps"])==row["steps"]
            assert sha256(metadata[q]["question"].encode()).hexdigest()==metadata[q]["question_sha256"]
            metadata[q]["answer_type"]=types[q]
            cases.append(case)
    assert sum(len(c["steps"]) for c in cases if c["query_id"] in OLD)==85
    assert sum(len(c["steps"]) for c in cases if c["query_id"] in HOLD)==69
    return cases,metadata
