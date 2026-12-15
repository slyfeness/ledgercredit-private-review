# 源脚本逐行参数索引

前四列是修改前的入口，EG 是生成的独立入口。数字为行号。空格表示脚本未显式赋值，默认值另见 SETTINGS_DIFF。路径只作源码索引，不代表读取过相应数据。

- CW-GRPO / examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_grpo.sh
- CW-GRPO / examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_cw-grpo.sh
- verl-agent / examples/gigpo_trainer/run_search.sh
- Search-R1-for-DeepRAG / scripts/nq_hotpotqa/v0.2/train_deeprag_grpo.sh
- integrated/CW-GRPO / eg_recipe.sh

|参数|GRPO|CW-GRPO|GiGPO|DeepRAG-RL|EG-GRPO|
|---|---|---|---|---|---|
|+actor_rollout_ref.rollout.presence_penalty|||||80 · 1.1|
|+reward_model.reward_kwargs.max_llm_judge_workers||35 · 128||||
|+trainer.val_before_train||||78 · false||
|+trainer.val_only||||77 · false||
|BASE_MODEL||||21 · 'xinyanguan/deeprag_checkpoint/llama-sft/hotpot-wikihop-full'||
|CONFIG_PATH|11 · $PROJECT_DIR/verl/trainer/config|11 · $PROJECT_DIR/verl/trainer/config|||13 · $PROJECT_DIR/verl/trainer/config|
|CUDA_LAUNCH_BLOCKING|20 · 1 HYDRA_FULL_ERROR=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True WANDB_MODE=offline WANDB_DIR=$PROJECT_DIR python3 -m verl.trainer.main_ppo|20 · 1 HYDRA_FULL_ERROR=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True WANDB_MODE=offline WANDB_DIR=$PROJECT_DIR python3 -m verl.trainer.main_ppo|||22 · 1 HYDRA_FULL_ERROR=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True WANDB_MODE=offline WANDB_DIR=$PROJECT_DIR python3 -m verl.trainer.main_ppo|
|CUDA_VISIBLE_DEVICES||||10 · 0,1,2,3,4,5,6,7||
|DATA_DIR||||11 · data/${data_name}||
|ENGINE|||3 · ${1:-vllm}|||
|ES_HOST||||36 · 30.246.242.73||
|EXPERIMENT_NAME||||22 · deeprag-grpo-train||
|PROJECT_DIR|5 · /path/to/project|5 · /path/to/project|||7 · /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/CW-GRPO|
|PYTHONUNBUFFERED||||40 · 1 python3 -m verl.trainer.main_ppo||
|RAY_DEBUG||||32 · legacy||
|TOOL_CONFIG|12 · $PROJECT_DIR/examples/sglang_multiturn/config/tool_config/search_tool_config.yaml|12 · $PROJECT_DIR/examples/sglang_multiturn/config/tool_config/search_tool_config.yaml|||14 · $PROJECT_DIR/examples/sglang_multiturn/config/tool_config/search_tool_config.yaml|
|TRAIN_DATA|9 · $PROJECT_DIR/data/search-r1/train.parquet|9 · $PROJECT_DIR/data/search-r1/train.parquet|14 · "$HOME/data/searchR1_processed_direct/train.parquet"||11 · /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/private/CW-GRPO/train.parquet|
|VAL_DATA|10 · $PROJECT_DIR/data/search-r1/filtered_test.parquet|10 · $PROJECT_DIR/data/search-r1/filtered_test.parquet|15 · "$HOME/data/searchR1_processed_direct/test.parquet"||12 · ${AUTHORIZED_VALIDATION_FILE:?no validation data authorized}|
|VLLM_ATTENTION_BACKEND||||31 · XFORMERS||
|WAND_PROJECT||||13 · "Search-R1"||
|actor_rollout_ref.actor.entropy_coeff|43 · 0|45 · 0|37 · 0||47 · 0|
|actor_rollout_ref.actor.fsdp_config.grad_offload||||62 · false||
|actor_rollout_ref.actor.fsdp_config.optimizer_offload|46 · True|48 · True|40 · False|63 · false|50 · True|
|actor_rollout_ref.actor.fsdp_config.param_offload|45 · True|47 · True|39 · False|61 · false|49 · True|
|actor_rollout_ref.actor.invalid_action_penalty_coef|||51 · 0.01|||
|actor_rollout_ref.actor.kl_loss_coef|41 · 0.001|43 · 0.001|35 · 0.001|70 · 0.001|45 · 0.001|
|actor_rollout_ref.actor.kl_loss_type|42 · low_var_kl|44 · low_var_kl|36 · low_var_kl|71 · low_var_kl|46 · low_var_kl|
|actor_rollout_ref.actor.loss_agg_mode|||||44 · seq-mean-token-mean|
|actor_rollout_ref.actor.optim.lr|35 · 1e-6|37 · 1e-6|29 · 1e-6|56 · 1e-6|37 · 1e-6|
|actor_rollout_ref.actor.optim.lr_warmup_steps_ratio|36 · 0.285|38 · 0.285|30 · 0.1|57 · 0.285|38 · 0.285|
|actor_rollout_ref.actor.policy_loss.loss_mode|||||43 · eg-grpo|
|actor_rollout_ref.actor.ppo_micro_batch_size||||60 · 8||
|actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu|39 · 1|41 · 1|33 · 16||41 · 1|
|actor_rollout_ref.actor.ppo_mini_batch_size|38 · 8|40 · 8|32 · 512|59 · 32|40 · 8|
|actor_rollout_ref.actor.state_masking||||75 · true||
|actor_rollout_ref.actor.use_invalid_action_penalty|||50 · True|||
|actor_rollout_ref.actor.use_kl_loss|40 · True|42 · True|34 · True|58 · true|42 · False|
|actor_rollout_ref.model.enable_gradient_checkpointing|44 · True|46 · True|38 · True|54 · true|48 · True|
|actor_rollout_ref.model.path|34 · $base_model_path|36 · $base_model_path|28 · Qwen/Qwen2.5-7B-Instruct|53 · $BASE_MODEL|36 · $base_model_path|
|actor_rollout_ref.model.use_remove_padding|37 · True|39 · True|31 · True|55 · True|39 · True|
|actor_rollout_ref.nccl_timeout|61 · 7200|63 · 7200|||65 · 7200|
|actor_rollout_ref.ref.fsdp_config.param_offload|60 · True|62 · True|49 · True|69 · True|64 · True|
|actor_rollout_ref.ref.log_prob_micro_batch_size||||68 · 8||
|actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu|59 · 1|61 · 1|48 · 32||63 · 1|
|actor_rollout_ref.rollout.enable_chunked_prefill|||45 · False|||
|actor_rollout_ref.rollout.enforce_eager|||46 · False|||
|actor_rollout_ref.rollout.free_cache_engine|||47 · False|||
|actor_rollout_ref.rollout.gpu_memory_utilization|51 · 0.3|53 · 0.3|44 · 0.6|67 · 0.6|55 · 0.3|
|actor_rollout_ref.rollout.log_prob_micro_batch_size||||64 · 8||
|actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu|48 · 1|50 · 1|41 · 32||52 · 1|
|actor_rollout_ref.rollout.max_model_len|47 · 10240|49 · 10240|||51 · 65536|
|actor_rollout_ref.rollout.multi_turn.enable|56 · True|58 · True|||60 · True|
|actor_rollout_ref.rollout.multi_turn.max_assistant_turns|57 · 10|59 · 10|||61 · 10|
|actor_rollout_ref.rollout.multi_turn.tool_config_path|58 · $TOOL_CONFIG|60 · $TOOL_CONFIG|||62 · $TOOL_CONFIG|
|actor_rollout_ref.rollout.n|52 · 4|54 · 4|||56 · 8|
|actor_rollout_ref.rollout.n_agent||||73 · 8||
|actor_rollout_ref.rollout.name|50 · sglang|52 · sglang|43 · $ENGINE|66 · vllm|54 · sglang|
|actor_rollout_ref.rollout.temperature||||74 · 1|77 · 1.0|
|actor_rollout_ref.rollout.tensor_model_parallel_size|49 · 1|51 · 1|42 · 1|65 · 4|53 · 1|
|actor_rollout_ref.rollout.top_k|||||79 · 20|
|actor_rollout_ref.rollout.top_p|||||78 · 0.95|
|actor_rollout_ref.rollout.val_kwargs.do_sample|55 · True|57 · True|||59 · True|
|actor_rollout_ref.rollout.val_kwargs.n|53 · 4|55 · 4|||57 · 4|
|actor_rollout_ref.rollout.val_kwargs.temperature|54 · 1.0|56 · 1.0|||58 · 1.0|
|algorithm.adv_estimator|22 · grpo|22 · cw-grpo|18 · gigpo|52 · grpo|24 · eg-grpo|
|algorithm.gamma||23 · 100|53 · 0.95|||
|algorithm.gigpo.enable_similarity|||56 · $enable_similarity|||
|algorithm.gigpo.mode|||55 · $mode|||
|algorithm.gigpo.similarity_thresh|||57 · $similarity_thresh|||
|algorithm.gigpo.step_advantage_w|||54 · 1.0|||
|algorithm.kl_ctrl.kl_coef|24 · 0.0|25 · 0.0|||26 · 0.0|
|algorithm.no_think_rl||||72 · false||
|algorithm.use_kl_in_reward|23 · False|24 · False|52 · False||25 · False|
|base_model_path|16 · /path/to/qwen3-8b|16 · /path/to/qwen3-8b|||18 · /file_storage01/home/weiyu/lanyi/models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a|
|data.filter_overlong_prompts|31 · True|32 · True|25 · True||33 · True|
|data.max_obs_length||||50 · 4096||
|data.max_prompt_length|29 · 1024|30 · 1024|23 · 4096|47 · 4096|31 · 1024|
|data.max_response_length|30 · 8192|31 · 8192|24 · 512|48 · 4096|32 · 8192|
|data.max_start_length||||49 · 2048||
|data.return_raw_chat|27 · True|28 · True|27 · True||29 · True|
|data.shuffle_train_dataloader||||51 · True||
|data.train_batch_size|28 · 32|29 · 32|21 · $train_data_size|45 · 32|30 · 32|
|data.train_data_num||||43 · null||
|data.train_files|25 · $TRAIN_DATA|26 · $TRAIN_DATA|19 · $TRAIN_DATA|41 · xinyanguan/Search-R1/data/deeprag/train.parquet|27 · $TRAIN_DATA|
|data.truncation|32 · 'error'|33 · 'error'|26 · 'left'||34 · 'error'|
|data.val_batch_size|||22 · $val_data_size|46 · 256||
|data.val_data_num||||44 · null||
|data.val_files|26 · $VAL_DATA|27 · $VAL_DATA|20 · $VAL_DATA|42 · xinyanguan/Search-R1/data/hotpot-dev-1k/train.parquet|28 · $VAL_DATA|
|data_name||||8 · nq_hotpotqa_train||
|enable_similarity|||11 · True|||
|env.env_name|||58 · search|||
|env.history_length|||62 · 4|||
|env.max_steps|||60 · 4|||
|env.rollout.n|||61 · $group_size|||
|env.search.search_url|||63 · 'http://127.0.0.1:8000/retrieve'|||
|env.seed|||59 · 0|||
|group_size|||7 · 5|||
|max_turns||||90 · 8||
|mode|||10 · "mean_std_norm"|||
|model_save_path|17 · $PROJECT_DIR/checkpoints/$wandb_experiment_name-$(date +%m%d%H%M)|17 · $PROJECT_DIR/checkpoints/$wandb_experiment_name-$(date +%m%d%H%M)|||19 · $PROJECT_DIR/checkpoints/$wandb_experiment_name-$(date +%m%d%H%M)|
|retriever.topk||||92 · 3||
|retriever.url||||91 · "http://127.0.0.1:8000/retrieve"||
|reward_model.reward_manager|33 · naive|34 · cw-grpo|||35 · naive|
|similarity_thresh|||12 · 0.9|||
|train_data_size|||5 · 256|||
|trainer.critic_warmup|62 · 0|64 · 0|64 · 0||66 · 0|
|trainer.default_hdfs_dir||||79 · null<br>88 · null||
|trainer.default_local_dir|72 · $model_save_path|74 · $model_save_path||89 · xinyanguan/Search-R1/verl_checkpoints/$EXPERIMENT_NAME|81 · $model_save_path|
|trainer.experiment_name|66 · $wandb_experiment_name|68 · $wandb_experiment_name|67 · 'gigpo_sim0.9_qwen2.5_7b_instruct'|85 · $EXPERIMENT_NAME|70 · $wandb_experiment_name|
|trainer.logger|64 · '["console","wandb"]'|66 · '["console","wandb"]'|65 · ['console','wandb']|76 · ['wandb','console']|68 · '["console","wandb"]'|
|trainer.n_gpus_per_node|67 · 4|69 · 4|68 · 8|80 · 8|71 · ${EG_GPUS_PER_NODE:?}|
|trainer.nnodes|68 · 1|70 · 1|69 · 1|81 · 1|72 · ${EG_NNODES:?}|
|trainer.project_name|65 · $wandb_project_name|67 · $wandb_project_name|66 · 'verl_agent_search'|84 · $WAND_PROJECT|69 · $wandb_project_name|
|trainer.rollout_data_dir|73 · $model_save_path/rollout_data|75 · $model_save_path/rollout_data|||82 · $model_save_path/rollout_data|
|trainer.save_freq|69 · 50|71 · 50|70 · 50|82 · 10|73 · 50|
|trainer.test_freq|70 · 50|72 · 50|71 · 50|83 · -1|74 · 50|
|trainer.total_epochs|||72 · 1|86 · 15|75 · 2|
|trainer.total_training_steps|71 · 200|73 · 200||87 · 1005|76 · null|
|trainer.val_before_train|63 · False|65 · False|73 · False $@||67 · False|
|trainer.validation_data_dir|74 · $model_save_path/validation_data|76 · $model_save_path/validation_data|||83 · $model_save_path/validation_data|
|val_data_size|||6 · 512|||
|wandb_experiment_name|15 · searchqa-dense-search-r1-grpo-qwen3-8b|15 · searchqa-dense-cw-grpo-gammainf-qwen3-8b|||17 · eg-grpo|
|wandb_project_name|14 · searchqa|14 · searchqa|||16 · searchqa|
