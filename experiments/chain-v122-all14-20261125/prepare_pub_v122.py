from pathlib import Path
old=Path(r"C:/Users/24413/.codex/chain-v114-v121-holdout-20261125/publish_pair_private.py").read_text(encoding="utf-8")
old=old.replace("review/chain-v114-v121-holdout-20261125","review/chain-v122-all14-20261125")
old=old.replace("reports/chain-v114-v121-holdout-20261125","reports/chain-v122-all14-20261125")
old=old.replace("Archive paired v11.4 and v12.1 on eight frozen training holdout trajectories",
                "Archive v12.2 paired chains for fourteen frozen training trajectories")
old=old.replace('("270","299","319","301","405","183","233","342")','("170","205","853","18","55","1190","270","299","319","301","405","183","233","342")')
old=old.replace('"REPORT.md", "CONDITIONS_holdout.json","ANSWER_TYPES_holdout.json"',
                '"REPORT.md","CONDITIONS_v10.json","CONDITIONS_holdout.json","ANSWER_TYPES_all14.json"')
old=old.replace('f"results_{ver}/{folder}/{q}__rep1/{v}.{ext}" for ver in ("v114","v121") for q in ids',
                'f"results_v122/{folder}/{q}__rep1/{v}.{ext}" for q in ids')
assert '"ANSWER_TYPES_all14.json"' in old and 'results_{ver}' not in old and 'chain-v114-v121-holdout-20261125' not in old
Path("publish_v122_private.py").write_text(old,encoding="utf-8",newline="\n")
