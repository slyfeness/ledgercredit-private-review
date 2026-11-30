"""Verify all frozen v13.1 materials, then reuse the original v13 inputs."""
from v13_input import inputs as frozen_inputs, read, digest

HASHES={
    "prompt_v131_Q0.txt":"5880b684d6b5425ceac7419185bba842c3f82161d3d11ddaf263bae231b9f18e",
    "prompt_v131_Q1.txt":"cf50d42d1e9c1492356c8bed0ef94486f813fa7130240be0551dd9d719df5be0",
    "prompt_v131_Q2.txt":"08922141358f8dd6eea2e76cf6abdadd425716bc75262ed67007744191178f82",
    "prompt_v131_Q3.txt":"f1125bc8955e99e9b38aba9b5153e314e4afce1d0dbd3f47cbfe4f1b99b82abd",
    "prompt_v131_Q4.txt":"030e904b5a5023100be2291cb25d5ff3bc13c898303eb5733d020b7566852011",
    "prompt_v131_Q5.txt":"e3a36224cc15c4d783cf11da514b290a149511ef9ab6512d74bd75da5ceacc2c",
    "ledger_v131.py":"de48753f96957d2fb1d88f0b4f9a576128b2c865a351defad4407b6564ad53b6",
    "ANSWER_TYPES_14.json":"a677a5a0dcd287b59d9e687aaea79c419a14cbb0864fa933dc346bd45507e809",
}
SELECTION_SHA="5223d4a7ba80c8ff43b3513abe4bc28c5631a95f36e1f81bebe915571a57343b"


def prompts_from(control):
    for name,expected in HASHES.items():
        assert digest(control/name)==expected,name
    return {f"Q{n}":(control/f"prompt_v131_Q{n}.txt").read_bytes().decode("utf-8") for n in range(6)}


def inputs(control,work):
    assert digest(work/"SELECTION_v13.json")==SELECTION_SHA
    return frozen_inputs(control,work)
