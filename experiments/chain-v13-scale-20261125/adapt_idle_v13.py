from pathlib import Path
s=(Path.cwd().parent/"chain-v113-holdout-20261124"/"idle_v113.py").read_text(encoding="utf-8")
s=s.replace("RUN_RECEIPT.json","Q0_RECEIPT.json").replace("VERIFIED.json","STOP_VERIFIED.json").replace('run["model_requests"]','run["requests"]')
Path("idle_v13_stop.py").write_bytes(s.encode("utf-8"))
