# 四种方法的共用接口

只生成强化学习配置、补丁和合成输入。入口位于 [CODE/rl_only.py](CODE/rl_only.py)。生成脚本开头保留 CPU_INTEGRATION_ONLY 保护，执行会以 64 退出。本次未启动训练器。

## 配置

复制 [CONFIG.example.json](CONFIG.example.json) 后统一设置以下字段。四种方法使用同一份配置。更换配置时换用空的工作目录。

|字段|约定|
|---|---|
|model.path|唯一的初始策略绝对路径。示例 /placeholder/policy 仅占位。拒绝单方法模型覆盖、独立 SFT 配置及恢复选项。|
|model.chat_template|null 沿用模型模板。指定 UTF-8 Jinja 文件时创建隔离视图，四者使用同一视图，不修改原模型。|
|data.input|JSONL 文件。每行仅有唯一非空字符串 id、非空字符串 question 和非空字符串数组 answers。相对路径按配置所在目录解析。|
|data.reward_route|上游奖励分发名称。示例 nq 只用于路由。支持的名称见 [load](CODE/interface.py)。|
|retrieval.url、retrieval.top_k|无认证信息的检索地址和正整数。示例为 http://127.0.0.1:8000/retrieve 和 3。|
|retrieval.corpus_dir|默认 B/data/searchr1_wiki18_e5。B/ 取环境变量 b 对应的存储根。仅准备参数，不读语料、不请求服务。|
|eg.claims_file|可选证据清单路径，每行格式为 `{"id":"…","claims":[…]}`。只保留接口，本轮为 null。|

固定代码来源为 [CW-GRPO](https://github.com/zsxmwjz/CW-GRPO/tree/7c149aefbec844f5a374f6d0b3a0e09ac6b92994) 和 [verl-agent](https://github.com/langfengQ/verl-agent/tree/20bd331bdbc9026a5668e11362178e10ab7400c8)。前者承载 GRPO、CW-GRPO、EG-GRPO，后者承载 GiGPO。所有脚本都设置 `trainer.resume_mode=disable`，避免初始策略被旧的自动续训覆盖。脚本名保留上游写法，实际模型来自配置。CPU 校验覆盖路径和模板传递，未比对实际权重。

## CPU 入口

在交付目录的独立副本中设置以下环境。u 下须已有上述固定版本的 CW-GRPO 和 verl-agent 两个目录。PY 指向带 PyTorch CPU、PyArrow、NumPy 及 PyYAML 等依赖的 Python 3.11 环境。

```bash
export b=/file_storage01/home/ACCOUNT/PROJECT
export w="$b/work/empty-run"
export u="$b/pinned"
export PY="$b/env/bin/python"
export cfg="$PWD/CONFIG.example.json"
# 仅复验示例配置，使用五条合成题及固定数值样例
sbatch CODE/verify.sbatch
```

如只需获取接口，在独立 CPU 批处理脚本中选用以下命令。转换命令生成两个宿主格式的 train.parquet。省略 --method 时一次输出全部入口，指定时仅打印所选方法的配置。复验与手工生成各自使用不同的空目录。

```bash
set -eu
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
mkdir -p "$w"
"$PY" CODE/rl_only.py --config "$cfg" --convert
"$PY" CODE/rl_only.py --config "$cfg" --method GRPO
"$PY" CODE/rl_only.py --config "$cfg" --method CW-GRPO
"$PY" CODE/rl_only.py --config "$cfg" --method EG-GRPO
"$PY" CODE/rl_only.py --config "$cfg" --method GiGPO
```

[脚本和路径回执](RL_ONLY/interfaces.json)记录本次示例配置。新模型的引擎适配、工具协议和外部评分依赖需在模型与训练数据确定后另行验证，详见[兼容性说明](RL_ONLY/COMPAT.md)。
