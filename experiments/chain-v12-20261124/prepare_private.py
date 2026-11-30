from pathlib import Path
old=Path(r"C:/Users/24413/.codex/chain-v112-20261124/publish_v112_private.py").read_text(encoding="utf-8")
old=old.replace("review/chain-v112-20261124","review/chain-v12-vs-v112-20261124")
old=old.replace("reports/chain-v112-20261124","reports/chain-v12-vs-v112-20261124")
old=old.replace("files = file_set(root / \"results\")","files = file_set(root / \"comparison\")")
old=old.replace("Archive v11.2 stepwise chains on six frozen training trajectories","Archive paired v11.2 and v12 chains on six frozen training trajectories")
old=old.replace('f"{folder}/{q}__rep1/{v}.{ext}" for q in ids for v in ("a", "b")',
                'f"{version}/{folder}/{q}__rep1/{v}.{ext}" for version in ("results_v112","results_v12") for q in ids for v in ("a", "b")')
assert "results_v12" in old and 'file_set(root / "comparison")' in old
Path("publish_comparison_private.py").write_text(old,encoding="utf-8",newline="\n")
