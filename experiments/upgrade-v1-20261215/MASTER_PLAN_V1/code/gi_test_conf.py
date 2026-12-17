from pathlib import Path
import inspect,ast,json,os,torch, numpy as np,copy
from omegaconf import OmegaConf,open_dict
from verl import DataProto
from gi_config import modify
from hydra import compose,initialize_config_dir
from verl.utils.config import validate_config
from verl.trainer.ppo.utils import need_critic
from hydra.core.global_hydra import GlobalHydra
root=Path.cwd()
cw=root/"work/CW-GRPO/verl"
src=root/"staging/master_plan_v1/code"
tmp=src.parent
import importlib.util,sys
script=(root/'code/configure.py').read_text()
script=script.replace('f"{name}.argv"','f"GRPO.argv"').replace('opts.update(updates)','opts.update(updates)\nmodify(opts,root,partition,work)')
argv=script[:script.index('OmegaConf.save(')]
os.environ.update(GO2_CASE=str(tmp),GO2_ENGINE='cw',GO2_MODE='GiGPO',GO2_FAST_PROFILE='master-v1/bench/01-projection',GO2_FAST_FINAL='1',GO2_REMOVE_PADDING='1',GO2_RMPAD_NOW='1',GO2_LOGIT_CHUNK_ROWS='4096',GO2_FAST_MEM='0.3',LEDGER_ROLLOUT_AUDIT='1',GO2_PAGED_RETRIEVAL='1')
for key in ['RAY_TMPDIR','TMPDIR','TMP','TEMP','TRITON_CACHE_DIR','TORCHINDUCTOR_CACHE_DIR']:
 os.environ[key]=str(tmp/'test-tmp')
sys.argv=['configure.py','GiGPO','4B','1','3','4']
exec(argv)
print(cfg.env.rollout.n,cfg.actor_rollout_ref.rollout.n,cfg.actor_rollout_ref.actor.ppo_mini_batch_size,cfg.data.train_batch_size,cfg.algorithm.adv_estimator)
assert cfg.data.train_batch_size==16 and cfg.env.rollout.n==8
assert cfg.actor_rollout_ref.actor.ppo_mini_batch_size==512 and cfg.actor_rollout_ref.rollout.n==1
assert cfg.algorithm.adv_estimator=='gigpo' and cfg.env.history_length==4 and cfg.env.max_steps==4
assert cfg.data.truncation=='left' and cfg.data.max_prompt_length==4096 and cfg.data.max_response_length==10000
assert cfg.actor_rollout_ref.rollout.max_model_len==65536
assert not need_critic(cfg)
OmegaConf.save(cfg,tmp/'GI_RESOLVED_CPU.yaml',resolve=True)
srcval=inspect.getsource(validate_config).replace('actor_config.validate(n_gpus, config.data.train_batch_size,','actor_config.validate(n_gpus, 512,')
ns=validate_config.__globals__.copy()
exec(srcval,ns)
ns['validate_config'](config=cfg,use_reference_policy=True,use_critic=False)
from agent_system.environments.env_manager import SearchEnvironmentManager
from agent_system.environments.env_package.search import build_search_envs,search_projection
from agent_system.multi_turn_rollout.rollout_loop import TrajectoryCollector
import pyarrow.parquet as pq
table=pq.ParquetFile(str(root.parent/'speed227951/train-verl-agent.parquet'))
print('dataset fields',table.schema_arrow.names)
assert 'env_kwargs' in table.schema_arrow.names and 'data_source' in table.schema_arrow.names
print("OK")
