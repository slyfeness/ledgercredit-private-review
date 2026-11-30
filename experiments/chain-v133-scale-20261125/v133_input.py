"""Revalidate v13.3 hashes and reuse only the exact v13.1 inputs."""
from v13_input import inputs as frozen_inputs, read, digest

HASHES = {
    "prompt_v133_Q0.txt": "5880b684d6b5425ceac7419185bba842c3f82161d3d11ddaf263bae231b9f18e",
    "prompt_v133_Q1.txt": "cf50d42d1e9c1492356c8bed0ef94486f813fa7130240be0551dd9d719df5be0",
    "prompt_v133_Q2.txt": "7cc4acfe08a2518e57334aee9666cef519f48516d1501e5a17949c836913b3e2",
    "prompt_v133_Q3.txt": "f1125bc8955e99e9b38aba9b5153e314e4afce1d0dbd3f47cbfe4f1b99b82abd",
    "prompt_v133_Q4.txt": "030e904b5a5023100be2291cb25d5ff3bc13c898303eb5733d020b7566852011",
    "prompt_v133_Q5.txt": "e3a36224cc15c4d783cf11da514b290a149511ef9ab6512d74bd75da5ceacc2c",
    "ledger_v133.py": "4d7bddad9e5da4c8cb01bb37132f4a72805655eab035ba25d6900eee5c7339cb",
    "ANSWER_TYPES_14.json": "a677a5a0dcd287b59d9e687aaea79c419a14cbb0864fa933dc346bd45507e809",
}
FROZEN_HASHES = {
    "CONDITIONS_v131_new.json": "0a7070b98d4da2116ff14d4509283cb42ab274a9bdbb232e8ad7db9ed4eb3ab8",
    "SELECTION_v13.json": "5223d4a7ba80c8ff43b3513abe4bc28c5631a95f36e1f81bebe915571a57343b",
    "old/CONDITIONS_v10.json": "9d3273f4c2e09f34b087395fdc0bdda3541c9183aecd609146782a8286fd096d",
    "old/CONDITIONS_holdout.json": "9bf6ac67b43daf71a6456db1ca88aea536eb2648882aeef2aec4aea748f98c1a",
}


def load(control, frozen):
    hashes = {}
    for base, expected in ((control, HASHES), (frozen, FROZEN_HASHES)):
        for name, expected_hash in expected.items():
            hashes[name] = digest(base / name)
            assert hashes[name] == expected_hash, name
    prompts = {f"Q{i}": (control / f"prompt_v133_Q{i}.txt").read_bytes().decode("utf-8") for i in range(1, 6)}
    old, fresh, meta = frozen_inputs(control, frozen)
    gold = read(frozen / "GOLD_NEW.json")
    assert gold["source_sha256"] == "c2611b48ab852152b289c4437db0fa988a04be280a4e5a9486d6b5380fdeeb33"
    q0 = read(frozen / "CONDITIONS_v131_new.json")
    assert set(q0) == set(gold["gold"]) == {case["query_id"] for case in fresh}
    for case in fresh:
        q = case["query_id"]
        assert q0[q]["passed"], q
        parsed = q0[q]["parsed"]
        case["conditions"] = parsed["conditions"]
        meta[q].update(answer_type=parsed["answer_type"], gold=gold["gold"][q])
    return prompts, old, fresh, meta, hashes
