# MuSiQue · GRPO 4B 开跑前核对

已保留旧流水线，按题豁免后 1,664 个标准答案及 732 个别名误拦 0，原 16 个并列候选全部拦截。第 0 步验证同时记录原版 EM 和 27B，比较后先暂停，未决定奖励前不采样训练题。

## 训练池与判分

| 项目 | 训练 | 验证 |
|---|---:|---:|
| 题数 | 1,600 | 64 |
| 与 MSQ20 重叠 | 0 | 0 |
| 模板含工具后的最长输入 | 870 | 859 |
| 原规则误拦标准答案 | 6 | 0 |
| 按题豁免后误拦标准答案 | 0 | 0 |
| 额外核对的别名 | 706 | 26 |
| 别名误拦 | 0 | 0 |

官方 answerable train 共 19,938 题。只提取 [MSQ20 选样表](https://github.com/slyfeness/ledgercredit-private-review/blob/44ca3bf63ae2f64b7727ef04c5ae8d1bc691bea9/experiments/m3-musique20-20261214/SELECTION.md) 的 ID，在解析训练题内容前按 ID 排除 20 道，剩 19,918。按字符串排序后用 Python Random(42).sample 取 1,664 题，前 64 为验证，其余训练，交集 0。未打开官方 dev、test 或 100 题 dev 评估集。其余切分隔离依据是官方训练文件来源，没有加载禁用内容做文本比较。

三种模式为 A (or B) 2 题，A or B. 3 题，长描述加逗号和 or 引号别称 1 题。独立 or、中文选择表达、分隔符分别与本题标准答案和别名核对。and 原先就不触发。豁免只取消相同形式的直接拒绝，仍交给 27B。以原 16 题的轮转方式复建 16 个 OR 反例，全部通过前置拦截。额外向 6 题各追加一个 or 候选，6 条都交给判分器，换其他 4 种标记的 24 条均被拦截。这里只验证路由，没有声称判分器对所有候选均正确。

## 和定稿对照

[固定版本](https://github.com/slyfeness/ledgercredit-private-review/commit/a193e977c1f014838f53bf2a2bb6b87211541014) 的 [GRPO 4B 记录](https://github.com/slyfeness/ledgercredit-private-review/blob/a193e977c1f014838f53bf2a2bb6b87211541014/experiments/upgrade-v1-20261215/MASTER_PLAN_V1/BENCH-01-projection-GRPO-4B.json) 与 227951.1011 的两步原始指标共有字段逐值相同。归档汇总另有同步、更新细分、显存、位置四项。旧墙钟 447.82、189.03 秒，未包含当前 27B 结局判分及验证。18 个保护项按本次实际代码目录核对全部一致。

| 项目 | 测速 | 本轮 |
|---|---|---|
| 模型与引擎 | Qwen3.5-4B、SGLang TP1 × 4、0.30 | 相同，静态按题每卡 4×8 |
| 训练 | GRPO，16×8，mini 8，micro 1，lr 1e−6，预热比例 0.285，token-mean，KL 0.001 | 相同。去填充，分块输出 4,096 行，参数和优化器卸载，梯度检查点，无 MTP |
| 采样 | 开思考，T=1，top_p=1，top_k=−1，10 轮 | 唯一轮数变化为 20，记录到达第 10、20 轮的比例。原生解析，双停止符，单次 10,000，总 65,536 |
| 检索 | Wiki‑18，E5-base-v2，GPU Flat 分片，Top‑3 | 工具配置字节一致。查询编码最长 256，无单篇 512 截断。沿用原语料完整段落和索引换入换出。未引入 BCP 多副本、并行 FAISS 或提前返回错误 |
| 判分 | EM | 27B 双 TP2 分时，关思考、温度 0、一次判定，判完休眠。保留答案抽取和原标签惩罚。EM 仅记录 |
| 步数 | 2，关闭验证与保存 | 计划 100，第 0 步先验并暂停，放行后每 10 步验证 64×4，按 32 题分两批。每 20 步保存，保留最新优化器 |
| 数据 | 截取的 32 题 | 相同预处理模板，按上表生成，种子 42，传入 MuSiQue 原 ID。原始题目、判分与轨迹只留在集群 |

监控按步写入 monitor.jsonl，训练和验证单列。交卷数为零时条件正确率留空。每题成本按该题全部采样合计，另给单轨迹均值。10 步移动平均在第 10 步首次给出。每 10 步生成累计图，每次验证保留题号和各步 0–4 命中数。归档 BCP 128 条离线复放，结束原因全部对齐，奖励张量逐位相同。图与跨步表通过模拟数据测试。检查 A 和 B 的实训数值待本次运行。

## 文件与哈希

Wiki‑18 与 Flat 使用 12 月 11 日冻结清单。索引已在本轮重算一致。其余路径为本轮读数，脚本如无独立的历史哈希，仅列当前值，不推断逐字一致。

| 路径 | SHA-256 |
|---|---|
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/cases/fast/master-v1/bench/01-projection/GRPO-4B/attempt-1/RESOLVED_CONFIG.yaml | 6715503a6cc9087d7fffa41845e521a7b808c37b6a31a7ee29bf5cf88a4e4916 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/cases/fast/master-v1/bench/01-projection/GRPO-4B/attempt-1/LAUNCH.json | ef4b64cd43149743ea6eb816fb736472b5503ca407df3005b6aa608347b51144 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/cases/fast/master-v1/bench/01-projection/GRPO-4B/attempt-1/metrics.jsonl | 3431e3e6f0074302853ed3e5623b122fdf8fce49ee0a039e475211734765cdd3 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/speed227951/train-CW-GRPO.parquet | dec21c14c897382d121a40d7b6edb26c7c731b6fe0639a4e15ead5be8c960064 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/speed227951/code/prepare.py | 47beefe8460cf8c2b6d2d565989b8ed91670ddd7c50a838b391c3566d6a04bcc |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/code/run_case.sh | f59d0b0462724229adb8d8583b8c716480439fcb1ed2cee090824a3ac3ef2fc6 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/code/services.sh | b41c2c455bfc063b750b7f90020968163ee9aa10f3cc7ce52b2b7a90046e8e00 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/code/search_master.yaml | c5edaa988886c89c0f0404cf33b5b21713c02b655d73a06baf884e97e1f4d940 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/code/configure.py | c128cc1a27494ea766c4b8b4520224805c52476449a2fb91a30779cbc1fef55a |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/code/retrieve_gpu.py | d9ac75aa0595caacf97c7e31a4a131a4be3e885ad68d0425665993d066681a82 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/code/retrieval_residency.py | fc0db536a70a724296520c8f10180485d4f1eb511cc05ead59c631f4cb37d0f3 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/work/CW-GRPO/examples/sglang_multiturn/search_r1_like/local_dense_retriever/retrieval_server.py | c338f7cf5461344ab73733c2b6e8c63feec34baf6d661d01f6ce3d8e3c23f886 |
| /file_storage01/home/weiyu/lanyi/data/searchr1_wiki18_e5/e5-base-v2/model.safetensors | d0d559c47d5f71b1d280b13b62a2657f3e3bc70c0786f9ab91a36545e6a8f693 |
| /file_storage01/home/weiyu/lanyi/data/searchr1_wiki18_e5/CORPUS_CACHE_READY.json | 15166836f94a15779fa86b41e1bd34f1e55a496affd9d6591276b9140ed0d914 |
| /file_storage01/home/weiyu/lanyi/data/searchr1_wiki18_e5/wiki-18.jsonl | 43d7d3f58d01d711d95b00b70584211eea639fa46802905a4b7e11cf0617752d |
| /file_storage01/home/weiyu/lanyi/data/searchr1_wiki18_e5/e5_Flat.index | 69c98463fdb41fc08737d88513c597725f311c44f7ba6dca4b05d8c7c658d166 |
| /file_storage01/home/weiyu/lanyi/data/musique_ans_v1.0/musique_ans_v1.0_train.jsonl | 83a75b1e11e4e9bb8f8308e72ac40ca617ae4431b3a0d955b61cab259248490a |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/preflight/RESOLVED_CONFIG.yaml | 542e6349e1660521e6960199e9814850b2f7c61b2ffe61635f122aeb1aa00d7e |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/judges.py | ebc4b47ded157825c43e3358d0c04884400717686138b59ba8e28915e82ac4c7 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/control.py | 9e640d859ce66fb206dff94607777b9f32fcce0410e40f4697514f0cef919699 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/configure.py | a0d170272c88f60af3203bb4787009307807bae3625a7f34e740d4b8c603032c |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/actual.sh | ce0b5e37bb8ff2eaba21dc21e3a68dddf1ba32402e20ae5ead446d8473813b05 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/train.sh | dc437b594f57604708fae538b9aedb884f18cbb3dbbc5684efb25797f35d67b3 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/service.sh | 5cf90364ce720acf13b327d603b208f03121a8b390bb5b8647a991081542d547 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/search.yaml | c5edaa988886c89c0f0404cf33b5b21713c02b655d73a06baf884e97e1f4d940 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/observe.py | 66725f40ed775a450cf247b272521fe616d70798e85bdf940a96113d3eea4853 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/bcp_monitor.py | 426ba9e6c0f8a7edd0b927843418b5074d442858c7acac71acd545f10297d391 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/bcp_panel.py | 9c0ff66127a26426bc463aad87424e224127df207677aacf521376f7179e7a27 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/monitor_safety.py | a79f7ae889c61b1781da22d129a579603726f1b48a10c344ac4822a3ac56d252 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/split.json | e52d962e4d4ab54d1545a5db5d7a43649b750a2946da3d00dd79ed702cbc7563 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/train.parquet | 8cb58123b02064e54fcc7eb8d5d5a2f8c39a1527f5cc65426c4cc20c4a9fc124 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/val.parquet | 1c9262ea04708fe139ac251b206641d1529ae986838c87a22d120df0d836bc5b |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/after_val0.py | 0975a73864803dae746d129bba427bfae9daeb6463628db791bbba605f8fe3d0 |
| /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/grpo-musique4b-20261217/verl/trainer/ppo/ray_trainer.py | 1699c2cdb2877ef581fc8f4b5fbadfd9757c26bac90e16e6472ccd70432675c3 |
