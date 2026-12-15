# 本轮入口参数索引

每格列出生成脚本行号与实际赋值，空白表示脚本没有显式赋值。下表不展开 shell 变量。

- GRPO / run_qwen3-8b_search_multiturn_grpo.sh
- CW-GRPO / run_qwen3-8b_search_multiturn_cw-grpo.sh
- GiGPO / run_search.sh
- EG-GRPO / eg_recipe.sh

|参数|GRPO|CW-GRPO|GiGPO|EG-GRPO|
|---|---|---|---|---|
|+actor_rollout_ref.rollout.presence_penalty||||81 · 1.1|
|+reward_model.reward_kwargs.max_llm_judge_workers||37 · 128|||
|CONFIG_PATH|12 · $PROJECT_DIR/verl/trainer/config|12 · $PROJECT_DIR/verl/trainer/config||13 · $PROJECT_DIR/verl/trainer/config|
|CUDA_LAUNCH_BLOCKING|21 · 1 HYDRA_FULL_ERROR=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True WANDB_MODE=offline WANDB_DIR=$PROJECT_DIR python3 -m verl.trainer.main_ppo|21 · 1 HYDRA_FULL_ERROR=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True WANDB_MODE=offline WANDB_DIR=$PROJECT_DIR python3 -m verl.trainer.main_ppo||22 · 1 HYDRA_FULL_ERROR=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True WANDB_MODE=offline WANDB_DIR=$PROJECT_DIR python3 -m verl.trainer.main_ppo|
|ENGINE|||4 · ${1:-vllm}||
|PROJECT_DIR|6 · /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-rl-only-20261215/integrated/CW-GRPO|6 · /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-rl-only-20261215/integrated/CW-GRPO||7 · /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-rl-only-20261215/integrated/CW-GRPO|
|TOOL_CONFIG|13 · $PROJECT_DIR/examples/sglang_multiturn/config/tool_config/search_tool_config.yaml|13 · $PROJECT_DIR/examples/sglang_multiturn/config/tool_config/search_tool_config.yaml||14 · $PROJECT_DIR/examples/sglang_multiturn/config/tool_config/search_tool_config.yaml|
|TRAIN_DATA|10 · /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-rl-only-20261215/private/CW-GRPO/train.parquet|10 · /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-rl-only-20261215/private/CW-GRPO/train.parquet|15 · "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-rl-only-20261215/private/verl-agent/train.parquet"|11 · /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-rl-only-20261215/private/CW-GRPO/train.parquet|
|VAL_DATA|11 · ${AUTHORIZED_VALIDATION_FILE:?no validation data authorized}|11 · ${AUTHORIZED_VALIDATION_FILE:?no validation data authorized}|16 · "${AUTHORIZED_VALIDATION_FILE:?no validation data authorized}"|12 · ${AUTHORIZED_VALIDATION_FILE:?no validation data authorized}|
|actor_rollout_ref.actor.entropy_coeff|45 · 0|47 · 0|39 · 0|48 · 0|
|actor_rollout_ref.actor.fsdp_config.optimizer_offload|48 · True|50 · True|42 · False|51 · True|
|actor_rollout_ref.actor.fsdp_config.param_offload|47 · True|49 · True|41 · False|50 · True|
|actor_rollout_ref.actor.invalid_action_penalty_coef|||53 · 0.01||
|actor_rollout_ref.actor.kl_loss_coef|43 · 0.001|45 · 0.001|37 · 0.001|46 · 0.001|
|actor_rollout_ref.actor.kl_loss_type|44 · low_var_kl|46 · low_var_kl|38 · low_var_kl|47 · low_var_kl|
|actor_rollout_ref.actor.loss_agg_mode||||45 · seq-mean-token-mean|
|actor_rollout_ref.actor.optim.lr|37 · 1e-6|39 · 1e-6|31 · 1e-6|38 · 1e-6|
|actor_rollout_ref.actor.optim.lr_warmup_steps_ratio|38 · 0.285|40 · 0.285|32 · 0.1|39 · 0.285|
|actor_rollout_ref.actor.policy_loss.loss_mode||||44 · eg-grpo|
|actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu|41 · 1|43 · 1|35 · 16|42 · 1|
|actor_rollout_ref.actor.ppo_mini_batch_size|40 · 8|42 · 8|34 · 512|41 · 8|
|actor_rollout_ref.actor.use_invalid_action_penalty|||52 · True||
|actor_rollout_ref.actor.use_kl_loss|42 · True|44 · True|36 · True|43 · False|
|actor_rollout_ref.model.enable_gradient_checkpointing|46 · True|48 · True|40 · True|49 · True|
|actor_rollout_ref.model.path|36 · $base_model_path|38 · $base_model_path|30 · /placeholder/policy|37 · $base_model_path|
|actor_rollout_ref.model.use_remove_padding|39 · True|41 · True|33 · True|40 · True|
|actor_rollout_ref.nccl_timeout|63 · 7200|65 · 7200||66 · 7200|
|actor_rollout_ref.ref.fsdp_config.param_offload|62 · True|64 · True|51 · True|65 · True|
|actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu|61 · 1|63 · 1|50 · 32|64 · 1|
|actor_rollout_ref.rollout.enable_chunked_prefill|||47 · False||
|actor_rollout_ref.rollout.enforce_eager|||48 · False||
|actor_rollout_ref.rollout.free_cache_engine|||49 · False||
|actor_rollout_ref.rollout.gpu_memory_utilization|53 · 0.3|55 · 0.3|46 · 0.6|56 · 0.3|
|actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu|50 · 1|52 · 1|43 · 32|53 · 1|
|actor_rollout_ref.rollout.max_model_len|49 · 10240|51 · 10240||52 · 65536|
|actor_rollout_ref.rollout.multi_turn.enable|58 · True|60 · True||61 · True|
|actor_rollout_ref.rollout.multi_turn.max_assistant_turns|59 · 10|61 · 10||62 · 10|
|actor_rollout_ref.rollout.multi_turn.tool_config_path|60 · $TOOL_CONFIG|62 · $TOOL_CONFIG||63 · $TOOL_CONFIG|
|actor_rollout_ref.rollout.n|54 · 4|56 · 4||57 · 8|
|actor_rollout_ref.rollout.name|52 · sglang|54 · sglang|45 · $ENGINE|55 · sglang|
|actor_rollout_ref.rollout.temperature||||78 · 1.0|
|actor_rollout_ref.rollout.tensor_model_parallel_size|51 · 1|53 · 1|44 · 1|54 · 1|
|actor_rollout_ref.rollout.top_k||||80 · 20|
|actor_rollout_ref.rollout.top_p||||79 · 0.95|
|actor_rollout_ref.rollout.val_kwargs.do_sample|57 · True|59 · True||60 · True|
|actor_rollout_ref.rollout.val_kwargs.n|55 · 4|57 · 4||58 · 4|
|actor_rollout_ref.rollout.val_kwargs.temperature|56 · 1.0|58 · 1.0||59 · 1.0|
|algorithm.adv_estimator|24 · grpo|24 · cw-grpo|20 · gigpo|25 · eg-grpo|
|algorithm.gamma||25 · 100|55 · 0.95||
|algorithm.gigpo.enable_similarity|||58 · $enable_similarity||
|algorithm.gigpo.mode|||57 · $mode||
|algorithm.gigpo.similarity_thresh|||59 · $similarity_thresh||
|algorithm.gigpo.step_advantage_w|||56 · 1.0||
|algorithm.kl_ctrl.kl_coef|26 · 0.0|27 · 0.0||27 · 0.0|
|algorithm.use_kl_in_reward|25 · False|26 · False|54 · False|26 · False|
|base_model_path|17 · /placeholder/policy|17 · /placeholder/policy||18 · /placeholder/policy|
|data.filter_overlong_prompts|33 · True|34 · True|27 · True|34 · True|
|data.max_prompt_length|31 · 1024|32 · 1024|25 · 4096|32 · 1024|
|data.max_response_length|32 · 8192|33 · 8192|26 · 512|33 · 8192|
|data.return_raw_chat|29 · True|30 · True|29 · True|30 · True|
|data.train_batch_size|30 · 32|31 · 32|23 · $train_data_size|31 · 32|
|data.train_files|27 · $TRAIN_DATA|28 · $TRAIN_DATA|21 · $TRAIN_DATA|28 · $TRAIN_DATA|
|data.truncation|34 · 'error'|35 · 'error'|28 · 'left'|35 · 'error'|
|data.val_batch_size|||24 · $val_data_size||
|data.val_files|28 · $VAL_DATA|29 · $VAL_DATA|22 · $VAL_DATA|29 · $VAL_DATA|
|enable_similarity|||12 · True||
|env.env_name|||60 · search||
|env.history_length|||64 · 4||
|env.max_steps|||62 · 4||
|env.rollout.n|||63 · $group_size||
|env.search.search_url|||65 · 'http://127.0.0.1:8000/retrieve'||
|env.search.topk|||66 · 3||
|env.seed|||61 · 0||
|group_size|||8 · 5||
|mode|||11 · "mean_std_norm"||
|model_save_path|18 · $PROJECT_DIR/checkpoints/$wandb_experiment_name-$(date +%m%d%H%M)|18 · $PROJECT_DIR/checkpoints/$wandb_experiment_name-$(date +%m%d%H%M)||19 · $PROJECT_DIR/checkpoints/$wandb_experiment_name-$(date +%m%d%H%M)|
|reward_model.reward_manager|35 · naive|36 · cw-grpo||36 · naive|
|similarity_thresh|||13 · 0.9||
|train_data_size|||6 · 256||
|trainer.critic_warmup|64 · 0|66 · 0|67 · 0|67 · 0|
|trainer.default_local_dir|74 · $model_save_path|76 · $model_save_path||82 · $model_save_path|
|trainer.experiment_name|68 · $wandb_experiment_name|70 · $wandb_experiment_name|70 · 'gigpo_sim0.9_qwen2.5_7b_instruct'|71 · $wandb_experiment_name|
|trainer.logger|66 · '["console","wandb"]'|68 · '["console","wandb"]'|68 · ['console','wandb']|69 · '["console","wandb"]'|
|trainer.n_gpus_per_node|69 · 4|71 · 4|71 · 8|72 · ${EG_GPUS_PER_NODE:?}|
|trainer.nnodes|70 · 1|72 · 1|72 · 1|73 · ${EG_NNODES:?}|
|trainer.project_name|67 · $wandb_project_name|69 · $wandb_project_name|69 · 'verl_agent_search'|70 · $wandb_project_name|
|trainer.resume_mode|23 · disable|23 · disable|19 · disable|24 · disable|
|trainer.rollout_data_dir|75 · $model_save_path/rollout_data|77 · $model_save_path/rollout_data||83 · $model_save_path/rollout_data|
|trainer.save_freq|71 · 50|73 · 50|73 · 50|74 · 50|
|trainer.test_freq|72 · 50|74 · 50|74 · 50|75 · 50|
|trainer.total_epochs|||75 · 1|76 · 2|
|trainer.total_training_steps|73 · 200|75 · 200||77 · null|
|trainer.val_before_train|65 · False|67 · False|76 · False $@|68 · False|
|trainer.validation_data_dir|76 · $model_save_path/validation_data|78 · $model_save_path/validation_data||84 · $model_save_path/validation_data|
|val_data_size|||7 · 512||
|wandb_experiment_name|16 · searchqa-dense-search-r1-grpo-qwen3-8b|16 · searchqa-dense-cw-grpo-gammainf-qwen3-8b||17 · eg-grpo|
|wandb_project_name|15 · searchqa|15 · searchqa||16 · searchqa|
