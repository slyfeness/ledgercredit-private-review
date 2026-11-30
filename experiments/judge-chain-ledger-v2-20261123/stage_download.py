from pathlib import Path
out=Path("final_delivery")
files=["RUN_LOG.md"]+[f"{tid}/{g}/{name}" for tid in ("170__rep1","528__rep1") for g in "RMO"
  for name in ("LEDGER_A.jsonl","FINAL_B.json","RAW_JUDGE.jsonl")]
for name in files:
    (out/name).parent.mkdir(parents=True,exist_ok=True)
base="/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/judge-chain-ledger-v2-20261123.nCURB9"
lines=[f'get "{base}/RESULT_HASHES.json" "{Path("RESULT_HASHES.json").resolve().as_posix()}"']
lines.extend(f'get "{base}/delivery/{name}" "{(out/name).resolve().as_posix()}"' for name in files)
Path("get-delivery.sftp").write_text("\n".join(lines)+"\n",encoding="ascii",newline="\n")
