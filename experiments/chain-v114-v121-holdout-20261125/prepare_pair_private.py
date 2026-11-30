from pathlib import Path
old=Path(r"C:/Users/24413/.codex/chain-v113-holdout-20261124/publish_v113_private.py").read_text(encoding="utf-8")
old=old.replace("review/chain-v113-holdout-20261124","review/chain-v114-v121-holdout-20261125")
old=old.replace("reports/chain-v113-holdout-20261124","reports/chain-v114-v121-holdout-20261125")
old=old.replace("Archive paired v11.3 chains on eight frozen training holdout trajectories",
                "Archive paired v11.4 and v12.1 on eight frozen training holdout trajectories")
old=old.replace('names = {"REPORT.md", "CONDITIONS_holdout.json"} | {f"results/prepared/{q}__rep1.json" for q in ids} | {',
                'names = {"REPORT.md", "CONDITIONS_holdout.json","ANSWER_TYPES_holdout.json"} | {')
old=old.replace('f"results/{folder}/{q}__rep1/{v}.{ext}" for q in ids for v in ("a", "b")',
                'f"results_{ver}/{folder}/{q}__rep1/{v}.{ext}" for ver in ("v114","v121") for q in ids for v in ("a", "b")')
assert "results_{ver}" in old and '"ANSWER_TYPES_holdout.json"' in old and 'results/prepared' not in old
Path("publish_pair_private.py").write_text(old,encoding="utf-8",newline="\n")
