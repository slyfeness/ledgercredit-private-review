@lru_cache(None)
def gi_partition():
    src=Path(os.environ["GO2_ROOT"])/"work/verl-agent/verl/utils/seqlen_balancing.py"
    scope={}
    exec(compile(src.read_text(),str(src),"exec"),scope)
    return scope['get_seqlen_balanced_partitions'],scope['log_seqlen_unbalance']

def balance(trainer,batch,metrics,prefix):
    select,stats=gi_partition()
    lengths=batch.batch["attention_mask"].view(len(batch),-1).sum(-1).tolist()
    dp=trainer.actor_rollout_wg.world_size
    groups=select(lengths,k_partitions=dp,equal_size=True)
    idx=torch.tensor([j for group in groups for j in group])
    batch.reorder(idx)
    metrics.update(stats(seqlen_list=lengths,partitions=groups,prefix=prefix))
    from go2_measure import jappend
    jappend("gi-dp-order.jsonl",dict(step=int(trainer.global_steps),groups=groups))

def log_accumulation(mask,mini,batch_idx,scales):
    import torch.distributed as dist
    from go2_measure import jappend
    n=mask.sum(-1).to('cpu').tolist()
    rows=len(n)
    groups=[n[i:i+16] for i in range(0,rows,16)]
    jappend("gi-accumulation-%d.jsonl"%dist.get_rank(),dict(
        rank=dist.get_rank(),mini_index=int(batch_idx),rows=rows,
        group_sizes=[len(g) for g in groups],group_tokens=[int(sum(g)) for g in groups],
        denominator=len(groups),fixed=mini//16,
        actual_scale=sum(scales[k]*v/(v+1e-8) for k,v in enumerate(n)),
        fixed_scale_count=len(groups)/(mini//16)))
