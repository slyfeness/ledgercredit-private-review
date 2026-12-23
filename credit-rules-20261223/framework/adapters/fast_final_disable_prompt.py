"""Disable subsequent prompt probes without touching any existing Slurm step."""
from pathlib import Path
for repo in ("CW-GRPO", "verl-agent"):
    file = Path(f"work/{repo}/verl/trainer/ppo/ray_trainer.py")
    before = file.read_text()
    lines = before.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if 'batch.meta_info["go2_prompt_probe_step"]' in line]
    assert len(matches) == 1
    previous = matches[0] - 1
    assert 'environ.get("GO2_RMPAD_NOW")' in lines[previous]
    lines[previous] = lines[previous].replace('environ.get("GO2_RMPAD_NOW")','environ.get("GO2_PROMPT_PROBE")')
    revised = "".join(lines)
    compile(revised, str(file), "exec")
    file.write_text(revised)
