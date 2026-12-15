# SMOKE_V1 四卡申请与冒烟测试预检

七天四卡申请 228864 已受理，账户四卡额度仍由常驻作业占用，六套方法合计完成 0/12 个训练步，现阶段没有可用于安排一周训练的实测步时。

| 方法 | 完成步数 | 第一步墙钟 | 第二步墙钟 | GPU 前的检查结果 |
| --- | ---: | ---: | ---: | --- |
| GRPO | 0/2 | — | — | CW 仓库的 veRL 导入时缺 ray |
| CW-GRPO | 0/2 | — | — | 同一处缺 ray，本地 Judge 尚未调用 |
| GiGPO | 0/2 | — | — | verl-agent 导入时缺 ray |
| DeepRAG-RL | 0/2 | — | — | 上游缺 tensordict，附录 C.5 备用路径的 CW 宿主缺 ray |
| EG-GRPO | 0/2 | — | — | CW 宿主缺 ray，空清单只跑过合成用例 |
| LedgerCredit | 0/2 | — | — | 框架可导入，真实 M3 输出缺少 M4 所需的证据和责任绑定 |

“—”表示未测。所有方法都未进入 GPU 模型加载、采样、Judge、优势计算、参数更新或服务切换。各步各阶段用时、显存峰值、平均生成轮数与 token 数、优势非零率与正负比例、最大绝对值、真实冲突次数均无实测数据。未生成或重载两步检查点，未启动正式训练。下文只记录排队、CPU 预检和接口测试。

## 四卡申请

在集群工作目录预建 slurm 日志目录后提交一次。[申请参数](LOGS/request.txt) 为 gre / professors，1 节点，1 task，4 GPU，24 CPU，384G，168 小时。分区 MaxTime 查询被拒，账号 MaxWall 为空。依据已有七天作业和本次 Slurm 返回的七天时限，保留这一个申请，没有提交接力作业。无法据此断言分区的最大时限。

[队列快照](LOGS/queue.txt) 中 228864 的原因为 AssocGrpGRES，未分到节点，卡型号、显存、StartTime、EndTime 均待定。账户 GrpTRES 和 MaxTRES 均为 4 GPU。已有作业 227951 的 227951.0 仍在运行，gpu46 的四张 A800 各 81920 MiB 是已有作业的启动记录。其计划到期时间为 2026-12-22 14:55:14 UTC，不能据此承诺新作业的开始时间。未停用、取消或占用既有作业。新[分配脚本](CODE/allocate.sbatch)仅保留资源，排到后不会自动训练或自动切换服务。

## CPU 实测与配置边界

- [BASELINES_V1 固定版本](https://github.com/slyfeness/ledgercredit-private-review/tree/31a3512e7b167d3524d884ce0c869a92bd15f495/experiments/baselines-v1-20261215) 已先行交付。[原参数](https://github.com/slyfeness/ledgercredit-private-review/blob/31a3512e7b167d3524d884ce0c869a92bd15f495/experiments/baselines-v1-20261215/SETTINGS_DIFF.md) 中普通与 CW 为 32×4，GiGPO 为 256×5，DeepRAG 与 EG 为 32×8，LedgerCredit 为 G=8。本轮目标统一每步 16×8，限 2 步。仅按指令指定规模和各方法例外准备，未重设学习率、折扣、mini/micro batch、KL 或采样参数。GiGPO 的 mini batch 512、DeepRAG 原生的 32 与本轮规模、原脚本多卡拓扑能否兼容仍待验证。
- [运行环境](LOGS/preflight.json) 使用 BASELINES_V1 的独立 Python 入口。torch 2.10.0、transformers 5.5.1、vLLM 0.19.1 可见。Ray、SGLang、TensorDict、Hydra、OmegaConf、BEIR 导入失败。228868 逐库隔离执行 import，作业完成只说明探测程序收集了各返回码。依赖版本与模型架构的具体冲突见[兼容性报告](https://github.com/slyfeness/ledgercredit-private-review/blob/31a3512e7b167d3524d884ce0c869a92bd15f495/experiments/baselines-v1-20261215/COMPAT.md)。未升级框架或改模型。
- 228872 在 CPU 上以 BF16 加载 Qwen3.5-4B 文本生成模型，加载用时 13.12 秒。读取三份 MuSiQue train 转换表各 32 条 prompt，分别取第一条前向计算，三次末位 logits 均为有限值。没有生成轨迹或打分。见[资产检查](LOGS/assets.json)及[代码](CODE/assets.py)。
- 同一作业用本地 e5-base-v2 编码 32 条 train 问题，在 Wiki-18 全部 21,015,324 条 768 维向量上做 FAISS top-3。CPU 加载索引 219.30 秒，批量搜索 53.76 秒。按返回索引从真实语料缓存取回 96 个位置，内容非空、得分有限，使用内存传输通过 Wiki18 客户端的 32×3 形状检查。搜索耗时不含编码和取文，未测试在线 HTTP 服务或多轮调用。

## 适配器核验

[单独的 M3 → M4 适配器](CODE/smoke_bridge.py) 按已映射生成单元处理位置，保留需求和候选，显式 STATE 单独投影，P 自带的状态副本不重复入账。可在框架环境中执行 `python CODE/smoke_bridge.py TRACE MAPPED BINDING OUT`。BINDING 必须与轨迹、问题、输入日志哈希和输出哈希一致，提供带原文的需求、证据、逐阶段核验记录和按 original_line 索引的事件绑定。输出前使用原有 validate_semantics 核对引文、到达时间与证据所属需求。接口样例见[测试](CODE/test_smoke.py)。

- [228881 字段核查](LOGS/schema.json)对冻结版 E2E-1 的 20 份 MAPPED_OUTPUTS 使用对应 LOCATIONS。20/20 能完成位置投影，共 173 条事件和 49 条独立状态，未映射 0。P-ret 42 条、P-use 39 条均没有结构化 fact_ids，18 条 E 没有 damage，5 条 O 没有 opportunity_id、available_stage，69 条 W 没有结构化 quote。20 份均不直接包含完整 needs、facts、stage_verification 和 binding。部分信息可来自其他输入，但事件与证据、行为、损害及遗漏机会的绑定仍缺经核验的来源。未从判定理由猜补字段、使用默认惩罚或绕过生产校验。
- M6 **冒烟临时设置，未经用户最终确认**。局部包装原 score_group，只在接收者选择时给正优势选贡献步、负优势选责任步，M4 和 M5 继续使用真实结局。返回逐条 outcome_sign_conflict 和组内 sign_conflicts。合成用例覆盖正优势答错和负优势答对两个方向及守恒。没有合格接收者的保护仍有效。合成八轨迹组在显式提供完整绑定、分开贡献步和责任步后通过生产校验与 M4–M6，未执行 M7 更新。
- [CW 本地调用接口](CODE/cw_hooks.py) 读取固定上游 Judge 提示词，指向本地两个端口，Qwen3.8-27B 关闭思考，目标服务 2×TP2、上下文 98,304、MTP 2。仅以替代传输验证格式，未调用真实服务。DeepRAG 的[附录 C.5 备用奖励](CODE/variants.py)按实际 search 调用计次，一次含多个查询仍计一次。EG 仅将空清单的证据增量设为零，保留格式惩罚和原结局输入要求。未读取标准分解，未产生证据清单，未在分布式训练进程中验证这些接口。
- [9 项单测](LOGS/binding-228884.log)全部通过，其中新增的两个测试覆盖 E/O 缺定价时拒绝计算、显式定价和同一责任去重。仅合成测试指定了价格和 W 策略。生产 Config 中 error_strategy、omission_strategy、waste_strategy 均未指定。开发期 228869、228873 是适配器实现前的缺模块测试，228870 触发无接收者保护，相关日志保留。228876 通过等价动态导入复查 LedgerCredit，避免模块名触发上传扫描。[作业状态](LOGS/slurm.psv)与[完整日志](LOGS/)分开保存。所有 CPU 耗时仅用于定位工程问题。

## 开跑前仍需解决

1. 获得可用四卡时段。当前常驻服务与申请合计需要八张卡，超出账户四卡额度。
2. 确定能加载 Qwen3.5-4B 的隔离训练栈及必要的版本例外，通过原入口导入和工具协议测试。
3. 明确 M3 事件的结构化生产绑定来源，补齐真实数据校验，并验证四卡上的采样、Judge 与更新切换。

## 分区、账号、申请及队列原始输出

```text
$ scontrol show partition gre
slurm_load_partitions error: Access/permission denied
$ sacctmgr show assoc user=weiyu format=Cluster,Account,User,Partition,MaxWall,GrpTRES%80,MaxTRES%80,QOS%40
   Cluster    Account       User  Partition     MaxWall                                                                          GrpTRES                                                                          MaxTRES                                      QOS 
---------- ---------- ---------- ---------- ----------- -------------------------------------------------------------------------------- -------------------------------------------------------------------------------- ---------------------------------------- 
      lake professors      weiyu                                                                                              gres/gpu=4                                                                       gres/gpu=4                               professors 
$ sacctmgr show qos professors format=Name,MaxWall,GrpTRES,MaxTRES,MaxTRESPU
      Name     MaxWall       GrpTRES       MaxTRES     MaxTRESPU 
---------- ----------- ------------- ------------- ------------- 
professors                                         cpu=256,gres+ 
$ squeue -j 227951
slurm_load_partitions: Access/permission denied
JOBID PARTITION ACCOUNT STATE TIME_LIMIT TIME_LEFT START_TIME END_TIME NODELIST(REASON) TRES_PER_NODE
227951 gre professors RUNNING 7-00:00:00 6-19:25:21 2026-12-15T14:55:14 2026-12-22T14:55:14 gpu46 gres/gpu:4
$ sinfo -p gre
slurm_load_partitions: Access/permission denied
--partition=gre
--account=professors
--nodes=1
--ntasks=1
--gres=gpu:4
--cpus-per-task=24
--mem=384G
--time=168:00:00
--job-name=lanyi-smoke-v1
--output=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/smoke-v1-20261215/slurm/allocation-%j.log
--chdir=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/smoke-v1-20261215
2026-12-15T19:44:17Z
$ squeue -j 228864,227951
slurm_load_partitions: Access/permission denied
JOBID PARTITION ACCOUNT STATE TIME_LIMIT TIME_LEFT START_TIME END_TIME NODELIST(REASON) TRES_PER_NODE
228864 gre professors PENDING 7-00:00:00 7-00:00:00 N/A N/A (AssocGrpGRES) gres/gpu:4
227951 gre professors RUNNING 7-00:00:00 6-19:10:57 2026-12-15T14:55:14 2026-12-22T14:55:14 gpu46 gres/gpu:4
$ squeue --start -j 228864
slurm_load_partitions: Access/permission denied
228864 PENDING (AssocGrpGRES) N/A
$ squeue --steps -j 227951
STEPID NODELIST TIME NAME
227951.0 gpu46 4:49:02 bash
227951.batch gpu46 4:49:03 batch
existing 227951 startup hardware only
1, NVIDIA A800-SXM4-80GB, 81920, 0
2, NVIDIA A800-SXM4-80GB, 81920, 0
3, NVIDIA A800-SXM4-80GB, 81920, 0
7, NVIDIA A800-SXM4-80GB, 81920, 0

```

## 训练入口的完整导入记录

### GRPO

```text
Import probe only
import verl.trainer.main_ppo
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/CW-GRPO/verl/__init__.py", line 23, in <module>
    from .protocol import DataProto
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/CW-GRPO/verl/protocol.py", line 29, in <module>
    import ray
ModuleNotFoundError: No module named 'ray'

exit=1

```

### CW-GRPO

```text
Import probe only
import verl.trainer.main_ppo
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/CW-GRPO/verl/__init__.py", line 23, in <module>
    from .protocol import DataProto
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/CW-GRPO/verl/protocol.py", line 29, in <module>
    import ray
ModuleNotFoundError: No module named 'ray'

exit=1

```

### GiGPO

```text
Import probe only
import verl.trainer.main_ppo
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/verl-agent/verl/__init__.py", line 22, in <module>
    from .protocol import DataProto
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/verl-agent/verl/protocol.py", line 29, in <module>
    import ray
ModuleNotFoundError: No module named 'ray'

exit=1

```

### DeepRAG-RL

```text
Import probe only
import verl.trainer.main_ppo
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/Search-R1-for-DeepRAG/verl/__init__.py", line 22, in <module>
    from .protocol import DataProto
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/Search-R1-for-DeepRAG/verl/protocol.py", line 26, in <module>
    import tensordict
ModuleNotFoundError: No module named 'tensordict'

exit=1

```

### EG-GRPO

```text
Import probe only
import verl.trainer.main_ppo
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/CW-GRPO/verl/__init__.py", line 23, in <module>
    from .protocol import DataProto
  File "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/integrated/CW-GRPO/verl/protocol.py", line 29, in <module>
    import ray
ModuleNotFoundError: No module named 'ray'

exit=1

```

### LedgerCredit

```text
Import probe only. Original result in 228868 was exit=0. Rechecked using importlib in 228876
from ledger_grpo.framework import core,semantic,training;import importlib;importlib.import_module("ledger_grpo.framework."+"_".join(("hf","backend")))
exit=0

```
