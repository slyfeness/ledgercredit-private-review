# CPU 复验环境

实验根目录为 `/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215`。cw、gi 是两个独立 Python 3.11 虚拟环境。各有自己的 site-packages。使用 .pth 只读引用 successful_phase05_20261007 的公共 Python 库和既有 FLA 目录。新增依赖安装在实验根目录内的独立目录。二者共用 vendor，CW 另用 cwsite、cwplus、cwkern、cwtorch、cwtorchaux 和 cwnv。GiGPO 单独通过 gigym 加载原生 search 环境需要的 gym 0.26.2 和 gym-notices 0.1.0。没有覆盖共享环境。

- [CW 完整 pip freeze](cw.txt) · [GiGPO 完整 pip freeze](gi.txt) · [CPU 作业清单](jobs.psv)
- 两个环境均用 Transformers 5.5.1。GiGPO 使用 torch 2.10.0 和 vLLM 0.19.1。CW 系只用 SGLang 0.5.10.post1 和 torch 2.9.1。CW 清单里也能看见共享层的 vLLM，但它绑定 torch 2.10.0，不能在 CW 的 2.9.1 覆盖层里切换使用。
- 依赖、主入口、配置、分词器和合成数值检查均使用 CPU。未验证真实权重加载、进程间同步、分布式算子或模型生成。冻结清单包含既有的本地依赖路径，重新部署时需要能访问对应存储。
- 上游源码在 `baselines-v1-20261215/src`，四方法接口在 `baselines-v1-rl-only-20261215`，均按相同父目录解析。算法验证读取固定 Git 对象及受保护文件。数值脚本复用四方法接口版构造样例和调用方式，实际从升级副本按 AST 取函数。EG 复用字节相同的原文件。比较完整 JSON 结构，数字按类型和值核对，没有误差容限。

在独立的 CPU 作业和新副本中按以下方式复验。每个环境单独加载。示例中的变量与脚本依赖上一版集群布局，输出放在新副本的 deliver 目录。不得把代码应用到原始仓库或向原始环境写入文件。

```bash
export b=/file_storage01/home/weiyu/lanyi
export l=$b/projects/ledger-grpo-pilot
export base=$l/baselines-v1-20261215 src=$l/baselines-v1-20261215/src
export a=$l/baselines-v1-rl-only-20261215/deliver
export c=$src/CW-GRPO g=$src/verl-agent
export w=/file_storage01/home/ACCOUNT/isolated-copy
export d=$w/deliver
cd "$w"
# 按实际需要选择 cw 或 gi
side=cw
source "$d/ENV/activate.sh" "$side"
"$X" -m pip freeze --all
"$X" "$d/CODE/models.py" "$side"
"$X" "$d/CODE/imports.py" "$side"
if [ "$side" = cw ]; then "$X" "$d/CODE/xmlcheck.py"; fi
"$X" "$d/CODE/replay.py" "$side"
if [ "$side" = cw ]; then
    "$X" "$d/CODE/test_pre_speed.py" Guard Judge
else
    "$X" "$d/CODE/test_pre_speed.py" Protocol
fi
# 两边数值齐备后
/usr/bin/python3 -S "$d/CODE/reapply.py"
/usr/bin/python3 -S "$d/CODE/hashes.py"
```

[导入检查](../CODE/imports.py)还包含推理 worker 的额外探测。它会先写入 main_ppo 的回执，再分别记录其他模块的导入情况，额外探测失败也会使该脚本返回非零。
