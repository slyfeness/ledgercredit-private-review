from pathlib import Path
for fn in ("v114_runner.py","v121_runner.py"):
    p=Path(fn)
    s=p.read_text(encoding="utf-8")
    anchor="from holdout_types import load_types"
    s=s.replace(anchor, anchor+"\nfrom holdout_finalize import finish_ledger")
    s=s.replace('result = ledger.run(records, returns_text, metadata["gold"], metadata["t_belief"])',
                'result = finish_ledger(records, returns_text, metadata["gold"], metadata["t_belief"])')
    if fn.startswith("v114"):
        s=s.replace('    before_cache = prefix_snapshot(service)',
'''    resume = work/"RESUME_BASELINE.json"
    before_cache = read(resume) if resume.is_file() else prefix_snapshot(service)
    if resume.is_file():
        from holdout_resume import replay as judge''')
    assert 'result = finish_ledger' in s
    p.write_text(s,encoding="utf-8",newline="\n")
