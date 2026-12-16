# 算法保护核验

全部 18 项逐字节相等。12 个固定样例也逐字段一致，共 1485 个 JSON 数字，不含布尔值。

上游对照为 CW-GRPO 7c149aef 和 verl-agent 20bd331b 的 Git 对象。EG 和固定样例来自 [31a3512e](https://github.com/slyfeness/ledgercredit-private-review/commit/31a3512e7b167d3524d884ce0c869a92bd15f495)，已重新读取该提交的 13 个文件并核验 [SHA-256](ENV/31a3512e.sha256)。

用 Python AST 定位函数定义至末行，保留签名、原始缩进、注释和换行。分支取 elif 行至该分支最后一条语句，不包含后继分支。常量取完整赋值语句。整文件直接按字节计算。目录先核对完整文件集合，再按路径字典序将每项摘要、两个空格、仓库相对路径和 LF 拼接，见[逐文件清单](ENV/search.sha256)。

|对象|升级前 SHA-256|升级后 SHA-256|
|---|---|---|
|CW-GRPO / core_algos.py / compute_grpo_outcome_advantage|343fabd42b57239dab8be3459627af7c39134ffb2b22ef38917eb55e6e048a1c|343fabd42b57239dab8be3459627af7c39134ffb2b22ef38917eb55e6e048a1c|
|CW-GRPO / core_algos.py / compute_cw_grpo_advantage|e24be03cd0fc31033c174b74a95af94ecf4d619cf60cd144e0a285bdd796e2a9|e24be03cd0fc31033c174b74a95af94ecf4d619cf60cd144e0a285bdd796e2a9|
|CW-GRPO / core_algos.py / compute_policy_loss_vanilla|2b56b4b424f0543224324a00a9402a4a14da1e0385d27d544e9b53e7cc2c7a24|2b56b4b424f0543224324a00a9402a4a14da1e0385d27d544e9b53e7cc2c7a24|
|CW-GRPO / core_algos.py / agg_loss|4993129cdf27cf3c113cf71245e94d5c58a4990ed5de1d81521a091cab55ba3d|4993129cdf27cf3c113cf71245e94d5c58a4990ed5de1d81521a091cab55ba3d|
|CW-GRPO / ray_trainer.py / extract_judge_reward_tensor|80a05bb7a3a79e765adc713d9c37c0d3b7bb44e2e53875fde96a1a3a786c841b|80a05bb7a3a79e765adc713d9c37c0d3b7bb44e2e53875fde96a1a3a786c841b|
|CW-GRPO / ray_trainer.py / compute_advantage/GRPO|1fb70d13bfc0b5688ad5ba46cafb41fbf8b02a4f3f44b2763999145d24b5db67|1fb70d13bfc0b5688ad5ba46cafb41fbf8b02a4f3f44b2763999145d24b5db67|
|CW-GRPO / ray_trainer.py / compute_advantage/CW_GRPO|d426bfb84d3e8667518700192dd8f9b75412d9a9506e8763649732beda0d5b21|d426bfb84d3e8667518700192dd8f9b75412d9a9506e8763649732beda0d5b21|
|CW-GRPO / verl/workers/reward_manager/cw_grpo.py|5d59ad9764b89e7a234be559203833ad83a4761268bdd5ab11c5b961f0539e8d|5d59ad9764b89e7a234be559203833ad83a4761268bdd5ab11c5b961f0539e8d|
|CW-GRPO / verl/utils/reward_score/search_r1_like_qa_em.py|8070e4d07719f23e626968b983c597918c73d15c6ab5b09c5346e7311d0cac83|8070e4d07719f23e626968b983c597918c73d15c6ab5b09c5346e7311d0cac83|
|CW-GRPO / llm_judge.py / JUDGE_PROMPT|e156a1f87cebbb31796d9c8bacf98ce4ddfd4b3ecc527f97cb0366177a7c00f3|e156a1f87cebbb31796d9c8bacf98ce4ddfd4b3ecc527f97cb0366177a7c00f3|
|CW-GRPO / llm_judge.py / _parse_round_response|66e29d9a34f4d67c73e7bbe573c98783f8ca75242255398191f0c281104d19cd|66e29d9a34f4d67c73e7bbe573c98783f8ca75242255398191f0c281104d19cd|
|CW-GRPO / llm_judge.py / _trace_to_text|6b7b709fa594571a71deed06dde27868fb22d447fdfa775acb2a2c2a9c45d5ea|6b7b709fa594571a71deed06dde27868fb22d447fdfa775acb2a2c2a9c45d5ea|
|CW-GRPO / llm_judge.py / llm_judge|0e956ba9b8be848cb5b64af723f5ce9b121f11200fadc19e9474fec25b302f47|0e956ba9b8be848cb5b64af723f5ce9b121f11200fadc19e9474fec25b302f47|
|EG / eg_recipe.py|835fd52b7e8ffd730191889a8b7ab689ef17050fde3bc1d2025d11f6299ed181|835fd52b7e8ffd730191889a8b7ab689ef17050fde3bc1d2025d11f6299ed181|
|verl-agent / gigpo/core_gigpo.py|fa709b91baf2331c4857fee32a249c4ca8d8d69e864d1e71f08730cc8c5cc456|fa709b91baf2331c4857fee32a249c4ca8d8d69e864d1e71f08730cc8c5cc456|
|verl-agent / agent_system/reward_manager/episode.py|f9a71d8ccba625f2dc218594a3f9edaa2894306a1accc62cd19832ef4c521428|f9a71d8ccba625f2dc218594a3f9edaa2894306a1accc62cd19832ef4c521428|
|verl-agent / ray_trainer.py / apply_invalid_action_penalty|5958a22fbac9b0b5ef493bb2815914e81a169ad4ac5e3a8c8ab96fb59eb2e326|5958a22fbac9b0b5ef493bb2815914e81a169ad4ac5e3a8c8ab96fb59eb2e326|
|GiGPO / search/ (17)|50374f1a65aac5bbc26cf38e51e8e4f5519aeafe0ce8e5162381359f5079c10a|50374f1a65aac5bbc26cf38e51e8e4f5519aeafe0ce8e5162381359f5079c10a|

|固定样例|数值个数|
|---|---:|
|UNIT_IO/CW-GRPO/failure.json|109|
|UNIT_IO/CW-GRPO/mixed.json|109|
|UNIT_IO/CW-GRPO/success.json|109|
|UNIT_IO/EG-GRPO/failure.json|199|
|UNIT_IO/EG-GRPO/mixed.json|199|
|UNIT_IO/EG-GRPO/success.json|199|
|UNIT_IO/GRPO/failure.json|63|
|UNIT_IO/GRPO/mixed.json|63|
|UNIT_IO/GRPO/success.json|63|
|UNIT_IO/GiGPO/failure.json|124|
|UNIT_IO/GiGPO/mixed.json|124|
|UNIT_IO/GiGPO/success.json|124|

## QWEN35-PADMASK

[逐行补丁](PATCHES/QWEN35-PADMASK.patch) · [采集及验收逻辑差异](PATCHES/INSTRUMENTATION.patch)

环境 cw, gi 共用 `/file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/lib/python3.11/site-packages/transformers/models/qwen3_5/modeling_qwen3_5.py`。

|修改前 SHA-256|修改后 SHA-256|
|---|---|
|aee59d55ee4e8ce0e50bf0e279796b85c2c66a28dfae55c3fcbb62fa9bcba048|1eaff4b20322b7b191a2e540a04213d8aab1adf2475ea302d032c51fef20793a|

仅去掉第 198 行的批大小限制。qwen3_5 目录中 modular 文件第 35–43 行从 Qwen3-Next 引入同名函数，无本地定义。未改 Qwen3-Next 或 LedgerCredit 自有脚本。该环境中其他使用这份 Qwen3.5 实现的进程重新导入后也会使用补丁。
