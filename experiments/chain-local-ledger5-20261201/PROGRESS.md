# LEDGER5 execution ledger

Plan: chain-ledger5-plan-20261201/CODEX_INSTRUCTION_LEDGER5.md

Plan35 + run inputs8 + test fixture1 checksums passed. Old directories read-only. Frozen code unchanged.
Pre-flight interfaces: EVID records -> PROPS/STAGE -> CLAIM -> RAWLIKE -> narr43 renderer; all paths copied verbatim from sealed CLI.

Driver tests: 9 passed. Review fixes: shutdown signal sent even when metrics fail; verification moved inside cleanup scope; transport errors retry within original 4-attempt bound; preflight tokenizer failure isolated to individual receipt; on-smoke uses only required nonempty reasoning condition. No sealed algorithms/prompts changed.
Service: 207439.6, dual TP2/MTP2/graph512/98K. Formal execution gated by off/on smoke.

Completed off/pass1 -> off/pass2 -> on/pass1; all frozen assembly/render commands exit0. Protocol audit1226 calls/1237 attempts passed; frozen tests rerun ALL TESTS PASSED and driver tests9/9. Model stopped, four GPUs0MiB, allocation207439 retained. Only reporting and private upload remain.
