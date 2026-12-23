from pathlib import Path

def replace(path,old,new):
    p=Path(path)
    assert not p.is_symlink()
    s=p.read_text()
    assert s.count(old)==1,(str(p),s.count(old),old)
    s=s.replace(old,new)
    compile(s,str(p),"exec")
    p.write_text(s)

replace("configure.py", 'if os.environ.get("GO2_GATE_ONLY") == "1":',
'''credit_rule=os.getenv("CREDIT_RULE","grpo")
if credit_rule not in ("grpo","winrate","v4"):
    raise ValueError("Unknown CREDIT_RULE "+credit_rule)
for key in ("CREDIT_RULE","WR_BUFFER_STEPS","V4_LABELS","V4_WASTE","V4_SUBMIT","V4_SCALE","V4_BRANCH",
            "GRPO_COMPARE_RUN","RESUME_CHECKPOINT"):
    if key in os.environ:
        updates["+"+ray_prefix+".runtime_env.env_vars."+key]=json.dumps(os.environ[key])
if os.environ.get("GO2_GATE_ONLY") == "1":''')
replace("verl/trainer/ppo/ray_trainer.py",'''                            observe.audit(batch, self.global_steps)''',
'''                            credit_rule = os.environ.get("CREDIT_RULE", "grpo")
                            if credit_rule == "grpo":
                                observe.audit(batch, self.global_steps)
                            else:
                                from credit_runtime import apply as apply_credit
                                apply_credit(batch, self.global_steps, self.tokenizer, timing_raw)
                                observe.audit(batch, self.global_steps, credit_rule=credit_rule)''')
replace("observe.py", "def audit(batch,step):", 'def audit(batch,step,credit_rule="grpo"):')
replace("observe.py", " x.update(check_advantage(d,u))", ''' if credit_rule=="grpo":
  x.update(check_advantage(d,u))
 else:
  x["credit_rule"]=credit_rule''')
