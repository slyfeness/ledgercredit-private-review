import json
from pathlib import Path

settings=json.loads(Path(__file__).with_name("LAUNCH_SETTINGS.json").read_bytes())
if settings != dict(credit_rule="winrate2",gpu_memory_utilization="0.60",WR_BUFFER_STEPS=13):
    raise ValueError("Expected frozen WR2 launch settings")
for var,key in (("CREDIT_RULE","credit_rule"),("GRPO_KV_FRACTION","gpu_memory_utilization"),("WR_BUFFER_STEPS","WR_BUFFER_STEPS")):
    print(f"{var}={settings[key]}")
