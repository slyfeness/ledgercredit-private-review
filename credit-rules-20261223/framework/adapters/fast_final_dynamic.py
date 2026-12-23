"""Preserve microbatch-one arithmetic while sharing model forwards."""
from pathlib import Path
import difflib

diffs=[]
updates={}
for repo in ("CW-GRPO","verl-agent"):
    file=Path(f"work/{repo}/verl/workers/actor/dp_actor.py")
    before=file.read_text()
    text=before
    def replace(old,new):
        global text
        assert text.count(old)==1,(repo,old[:70],text.count(old))
        text=text.replace(old,new)
    anchor = "                    loss_agg_mode = self.config.loss_agg_mode\n"
    replace(anchor, anchor+'''                    if self.config.use_dynamic_bsz and os.environ.get("GO2_FAST_FINAL")=="1":
                        from functools import partial
                        from fast_final_loss import row_means
                        reduce_loss = partial(row_means, agg_loss)
                    else:
                        reduce_loss = agg_loss
''')
    replace("entropy_loss = agg_loss(loss_mat=entropy", "entropy_loss = reduce_loss(loss_mat=entropy")
    replace("kl_loss = agg_loss(loss_mat=kld", "kl_loss = reduce_loss(loss_mat=kld")
    if repo=="CW-GRPO":
        anchor="                    policy_loss_fn = get_policy_loss_fn(loss_mode)\n"
        replace(anchor,anchor+'''                    if self.config.use_dynamic_bsz and os.environ.get("GO2_FAST_FINAL")=="1":
                        policy_loss_fn = partial(row_means, policy_loss_fn)
''')
    else:
        anchor='                    pg_loss, pg_clipfrac, ppo_kl, pg_clipfrac_lower = policy_loss_fn(\n'
        replace(anchor,'''                    if self.config.use_dynamic_bsz and os.environ.get("GO2_FAST_FINAL")=="1":
                        policy_loss_fn = partial(row_means, policy_loss_fn)
'''+anchor)
        anchor='                        loss = policy_loss * (len(data) / self.config.ppo_mini_batch_size)'
        replace(anchor,'''                        pack_size = response_mask.shape[0] if os.environ.get("GO2_FAST_FINAL")=="1" else len(data)
                        loss = policy_loss * (pack_size / self.config.ppo_mini_batch_size)''')
    compile(text,str(file),"exec")
    diffs.extend(difflib.unified_diff(before.splitlines(True),text.splitlines(True),"a/"+str(file),"b/"+str(file)))
    updates[file]=text
for file,text in updates.items():
    file.write_text(text)
Path("proof/FAST_FINAL_DYNAMIC.patch").write_text("".join(diffs))
