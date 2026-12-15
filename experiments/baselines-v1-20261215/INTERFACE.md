# 五个对比方法的配置与入口

本包只准备接口。先转换一次 JSONL，再按方法生成入口并检查返回的 JSON。所有生成的训练脚本都保留首行退出保护，命令不会启动训练器、检索或 Judge。

## 以后换模型和数据

复制 [CONFIG.example.json](CONFIG.example.json) 为自己的配置。相对文件名以配置所在目录为基准。选择新的可写工作目录，避免覆盖先前的转换结果。原生模型路径和工作目录需为不含空格及 shell 特殊字符的绝对路径。

| 配置项 | 填什么 | 使用位置 |
| --- | --- | --- |
| model.path | 本地模型目录。示例路径仅占位 | 五个入口共用的策略路径 |
| model.chat_template | null 沿用模型自带模板，或指定 UTF-8 Jinja 文件 | [模型视图](CODE/interface.py)保留原权重链接，在工作目录写独立的 chat_template.jinja 和 tokenizer_config.json，不改原文件 |
| data.input | 每行一题的 JSONL 文件 | [统一转换器](CODE/prepare_train.py) |
| data.reward_route | 上游已有的问答评分分派名，如 nq。不能随意填未注册的名称 | CW 系列添加 searchR1_ 前缀，另两库使用原值。示例中的 nq 只选择分派路径，未加载该数据集 |
| retrieval.url | 不带凭据的 HTTP(S) 服务地址，默认 http://127.0.0.1:8000/retrieve | CW 系列工具 YAML、GiGPO 的 env.search.search_url、DeepRAG 的 retriever.url |
| retrieval.top_k | 正整数，默认 3 | 对应工具的 topk、GiGPO 的 env.search.topk、DeepRAG 的 retriever.topk 与服务参数 |
| retrieval.corpus_dir | 默认 B/data/searchr1_wiki18_e5，B 由环境变量 b 替换。也可用其他绝对目录 | 检索服务参数清单中的 e5_Flat.index、wiki-18.jsonl、e5-base-v2 三个子路径 |
| eg.claims_file | 默认 null，保留给以后批准的清单提供方 | EG 入口记录路径，仅定义单条 `{"id":"…","claims":[…]}` 契约。本轮不打开、生成或推断清单 |

聊天模板作用于模型分词器，各方法的任务提示和原生文本标记仍由各仓库定义。自定义模板先做 Jinja 语法检查，使用独立目录，遇到不一致的旧视图会拒绝覆盖。检索地址负责客户端路由，语料目录只用于预备服务端参数，客户端不会自动在给定地址部署服务。上游默认路由为 /retrieve，其他地址须已有兼容端点。这里只验证参数和离线传输格式。

## 统一输入和产物

```json
{"id":"toy-2","question":"How many moons orbit Sample Planet L?","answers":["two","2"]}
```

id 为不重复的非空字符串，question 为非空字符串，answers 为非空字符串数组。拒绝缺项、额外字段、空答案和重复 ID。全部答案按输入顺序传给 reward_model.ground_truth.target，原 ID 进入 metadata.id。转换后的训练表留在工作目录的 private 下，上传包仅附 [5 条合成题](FIXTURES/questions.jsonl) 与[回读记录](CHECKS/conversion.json)。

| 方法 | 训练表相对路径 | 处理函数 |
| --- | --- | --- |
| GRPO、CW-GRPO、EG-GRPO | private/CW-GRPO/train.parquet | CW 的 process_single_row，保留工具参数 |
| GiGPO | private/verl-agent/train.parquet | verl-agent 的 process_single_row，含 env_kwargs |
| DeepRAG-RL | private/Search-R1-for-DeepRAG/train.parquet | 原 make_prefix，沿用去除题面首尾空白、末尾缺问号时补问号的逻辑 |

## 五个方法的命令

在已获批的 Slurm CPU 批处理脚本中执行，当前目录为本包根目录。下列命令中的绝对路径均需替换。u 下的目录名和源码提交见 [upstream.py](CODE/upstream.py)。本次集群固定源码根为 /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/src。

```bash
set -euo pipefail
umask 077
export b=/file_storage01/home/USER
export u=/absolute/path/to/pinned_sources
export w=/absolute/path/to/new_scratch
export PY=/absolute/path/to/python
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1 TRANSFORMERS_OFFLINE=1
export TMPDIR="$w/tmp" XDG_CACHE_HOME="$w/cache"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
cfg=/absolute/path/to/config.json
"$PY" CODE/prepare_train.py --config "$cfg"
"$PY" CODE/interface.py --config "$cfg" --method GRPO
"$PY" CODE/interface.py --config "$cfg" --method CW-GRPO
"$PY" CODE/interface.py --config "$cfg" --method GiGPO
"$PY" CODE/interface.py --config "$cfg" --method DeepRAG-RL
"$PY" CODE/interface.py --config "$cfg" --method EG-GRPO
```

每条命令按同一套配置生成隔离的 integrated 目录和 patches，打印指定方法的路径及参数。使用同一个工作目录时顺序执行。上游源码不改动。EG 复用 GRPO 入口的第二层差异，另生成 eg_recipe.sh。复制文件、固定提交及各方法生成路径见[接口回执](CHECKS/overlay.json)。[补丁](PATCHES/)展示示例配置，换配置后应重新生成。

仅复核合成样例时使用 [verify.sbatch](CODE/verify.sbatch)，在包的可写副本根目录设置上述 b、u、w、PY，提前创建日志目录后提交 `sbatch --output="$w/verify-%j.log" CODE/verify.sbatch`。该入口固定使用示例配置，不接收真实题库。文件哈希校验应在重新生成带路径和作业号的回执之前执行。
