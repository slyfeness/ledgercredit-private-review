"""Apply the authorized thinking-boundary adapter outside GiGPO's parser."""
import difflib
from pathlib import Path

file = Path("work/verl-agent/agent_system/multi_turn_rollout/rollout_loop.py")
before = file.read_text()
old = "            next_obs, rewards, dones, infos = envs.step(text_actions)"
new = """            projection_inputs = text_actions
            if self.config.env.env_name == "search" and self.config.data.get(
                "apply_chat_template_kwargs", {}
            ).get("enable_thinking", False):
                from go2_thinking_boundary import action_after_thinking
                projection_inputs = [action_after_thinking(text) for text in text_actions]
            next_obs, rewards, dones, infos = envs.step(projection_inputs)"""
assert before.count(old)==1
after = before.replace(old,new)
compile(after,str(file),"exec")
file.write_text(after)
Path("proof/GI_THINK_PROJECTION.patch").write_text("".join(difflib.unified_diff(
    before.splitlines(True),after.splitlines(True),"a/"+str(file),"b/"+str(file))))
