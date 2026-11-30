from pathlib import Path
root=Path.cwd()
prior=root.parent/"chain-v123-all14-20261125"
s=(prior/"v123_runner.py").read_text(encoding="utf-8")
s=s.replace("from v113_runner import (atomic, chain_names, checked, digest, dump, endpoints,",
            "from v113_runner import (atomic, chain_names, digest, dump, endpoints,")
s=s.replace("from v122_rules import select_all_new, checked_q3","from v122_rules import select_all_new\nfrom v13_checked import checked, checked_q3")
needle='if (items:=usable_dropped(a["receipt"].get("parsed")))), [])'
assert needle in s
s=s.replace(needle,'if a["receipt"]["finish_reason"]!="length"\n                            and (items:=usable_dropped(a["receipt"].get("parsed")))), [])')
needle='        row["q3_stray_keys"] = q3["q3_stray_keys"]'
assert needle in s
s=s.replace(needle,needle+'\n        row["fallback_medium"] = any(call["fallback_medium"] for _,call in calls_of(row))')
# Version-specific entrypoint, hashes and concurrency are owned by the v13 wrapper.
s=s[:s.index("\ndef main(control, work):")]
prefix=s.index("\nHASHES = {")
suffix=s.index("\ndef calls_of",prefix)
s=s[:prefix]+s[suffix:]
(root/"v13_pair.py").write_bytes(s.encode("utf-8"))
