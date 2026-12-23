/    store(run\/f"MILESTONE-/i\
    if step >= 3:\
        steady=[v for v in records(run/"metrics.jsonl") if v["step"] in (2,3)]\
        if len(steady)==2:\
            init=read(run/"INIT.json")\
            phase_names=("gen","reward","old_log_prob","ref","update_actor","retrieval_index_load","retrieval_index_release","step")\
            phase_avg={key:statistics.mean(v["timings"].get(key,0) for v in steady) for key in phase_names}\
            info.update(phase_average_steps_2_3=phase_avg,estimated_100_steps_s=100*phase_avg["step"],estimated_validation_s=6*init["validation_seconds"],estimated_full_run_s=100*phase_avg["step"]+6*init["validation_seconds"])
