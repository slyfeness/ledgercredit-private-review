from pathlib import Path
import shutil
prior=Path(r"C:/Users/24413/.codex/judge-chain-ledger-170-20261123")
original=(prior/"judge.sbatch").read_text(encoding="utf-8-sig")
prefix=original[:original.index('"$PY" -u "$CONTROL/run_chain.py"')]
prefix=prefix.replace("job-name=judge-chain-ledger-170","job-name=judge-chain-ledger-v2")
prefix=prefix.replace('FULL=', 'test -s "$WORK/sealed/S_COMMIT.json"\nFULL=',1)
Path("judge_v2.sbatch").write_text(prefix+''' "$PY" -u "$CONTROL/run_v2.py" "$WORK/prepared_checked/INPUT.json" "$WORK/sealed" "$WORK/delivery" "$URL"
date -u +'%FT%TZ annotation_complete'
''',encoding="utf-8",newline="\n")
runner=Path("run_v2.py")
runner.write_text(runner.read_text(encoding="utf-8-sig"),encoding="utf-8",newline="\n")
sealed=Path("sealed")
sealed.mkdir(exist_ok=True)
for source in (Path("S_COMMIT.json"),Path("S_HASHES.json"), *Path("stage_s/PROMPTS").glob("*.txt"),
               *Path("stage_s").glob("*/*S_A.jsonl"), *Path("stage_s").glob("*/*S_B.json")):
    target=sealed/(source.relative_to("stage_s") if source.is_relative_to("stage_s") else source)
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,target)
lines=[f'put "{runner.resolve().as_posix()}" "/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/judge-chain-ledger-v2-20261123.Fq5k7W/run_v2.py"',
       f'put "{Path("judge_v2.sbatch").resolve().as_posix()}" "/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/judge-chain-ledger-v2-20261123.Fq5k7W/judge_v2.sbatch"']
for file in sorted(p for p in sealed.rglob("*") if p.is_file()):
    lines.append(f'put "{file.resolve().as_posix()}" "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/judge-chain-ledger-v2-20261123.nCURB9/sealed/{file.relative_to(sealed).as_posix()}"')
Path("put-sealed.sftp").write_text("\n".join(lines)+"\n",encoding="ascii",newline="\n")
