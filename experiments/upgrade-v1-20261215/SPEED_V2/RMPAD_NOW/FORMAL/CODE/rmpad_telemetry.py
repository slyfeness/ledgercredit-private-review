"""Install benchmark-only telemetry in the two original call sites."""
import difflib
from pathlib import Path

diffs = []

def edit(file, old, new):
    path = Path(file)
    before = path.read_text()
    assert before.count(old) == 1, file
    after = before.replace(old, new)
    compile(after, file, "exec")
    path.write_text(after)
    diffs.extend(difflib.unified_diff(before.splitlines(True), after.splitlines(True), "a/"+file, "b/"+file))

for repo in ("CW-GRPO", "verl-agent"):
    base = f"work/{repo}/verl"
    file = base + "/workers/actor/dp_actor.py"
    edit(file, "        self.actor_module.eval()\n", """        self.actor_module.eval()
        prompt_step = data.meta_info.get("go2_prompt_probe_step")
        if prompt_step is not None:
            from rmpad_prompt_logits import record
            record(self, data, int(prompt_step))
""")
    file = base + "/trainer/ppo/ray_trainer.py"
    indent = " " * (28 if repo == "CW-GRPO" else 24)
    old = indent + "old_log_prob = self.actor_rollout_wg.compute_log_prob(batch)\n"
    edit(file, old, f"""{indent}if __import__("os").environ.get("GO2_RMPAD_NOW")=="1":
{indent}    batch.meta_info["go2_prompt_probe_step"] = self.global_steps
{old}{indent}batch.meta_info.pop("go2_prompt_probe_step", None)
""")
    old = "                collect(batch, timing_raw, self.global_steps)"
    edit(file, old, old[:-1]+", metrics)")
edit("code/go2_measure.py", "def collect(batch, timings, step):",
     "def collect(batch, timings, step, metrics=None):")
edit("code/go2_measure.py", "        valid_action_count=valid,nonzero_rewards=nonzero,matched_ids=same,total_ids=total,logprob=stats))",
     """        valid_action_count=valid,nonzero_rewards=nonzero,matched_ids=same,total_ids=total,logprob=stats,
        grad_norm=float(metrics["actor/grad_norm"]) if metrics and "actor/grad_norm" in metrics else None))""")
Path("proof/RMPAD_TELEMETRY.patch").write_text("".join(diffs))
