# BASELINES V1 · CPU 验证包

五个入口共验证 15 个合成批次、120 条轨迹、357 轮。上游依赖和策略模型尚不能直接组合训练，详见[兼容性及作业记录](COMPAT.md)。

- [训练设置](SETTINGS_DIFF.md)及[逐行参数](SCRIPT_DEFAULTS.md)
- [论文逐式核查](ALGO_CHECK.md)及[固定样例](UNIT_IO)
- [适配代码](CODE)、[补丁](PATCHES)、[核验记录](CHECKS)、[完整性清单](SHA256SUMS)

## 固定来源

|代码|固定版本|
|---|---|
|CW-GRPO 与原版 GRPO|[7c149aefbec844f5a374f6d0b3a0e09ac6b92994](https://github.com/zsxmwjz/CW-GRPO/commit/7c149aefbec844f5a374f6d0b3a0e09ac6b92994)|
|verl-agent|[20bd331bdbc9026a5668e11362178e10ab7400c8](https://github.com/langfengQ/verl-agent/commit/20bd331bdbc9026a5668e11362178e10ab7400c8)|
|Search-R1-for-DeepRAG|[bbf47bbd8ce60b8cc683195b135fa0bcc79847b5](https://github.com/gxy-gxy/Search-R1-for-DeepRAG/commit/bbf47bbd8ce60b8cc683195b135fa0bcc79847b5)|
|DeepRAG 主库，查证来源|[1665780b7b6317375d56e71c3ddc52d6f706c380](https://github.com/gxy-gxy/DeepRAG/commit/1665780b7b6317375d56e71c3ddc52d6f706c380)|
|EG-GRPO|[论文 v1](https://arxiv.org/abs/2610.25269v1)，本包实现|

## 独立 CPU 复核

先在集群的独立可写副本核验 sha256sum -c SHA256SUMS。设 b 为共享存储根，u 为本轮已固定的 W/src，PY 为 W/env/bin/python，w 为新的空工作目录，均导出为绝对路径。W 定义见 COMPAT。只在 CPU Slurm 分配内运行 [verify.sbatch](CODE/verify.sbatch)。入口会重新产生适配补丁、路径和作业号记录，在原样例上逐项核对结果。要独立重建数值文件，可在核对后同一 CPU 环境运行 CODE/unit_io.py。纯合成回放无需访问模型或训练数据。

生成程序 CODE/integrate.py 用三个固定仓库的独立工作副本，检查上游文件一致性、Python 语法、bash -n 和 git apply --check --unidiff-zero。新增文件依 CHECKS/overlay.json 的 copy 表落位。EG 补丁仅用于从已适配的 GRPO 脚本派生独立 eg_recipe.sh，不覆盖 GRPO。不要在原仓库依次叠加四份补丁。所有启动脚本均设训练禁用保护。

CODE/compat.py 和 CODE/prepare_train.py 是本轮已单独执行的配置核验和私有转换，不属于纯合成回放。没有真实样本、上游整库、训练权重或缓存随包发布。
