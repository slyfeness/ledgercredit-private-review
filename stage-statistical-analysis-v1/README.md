# LedgerCredit 动机检验 · 三组历史实验

**最稳的区别出现在工作是否重做。** 已经正确采用证据的切点，比还缺证据的切点少恢复原工作 28.24 个百分点。仅凭这个差异，不能断定继续搜索会让答案更差。

[分析报告](REPORT.md) · [可复算统计附录](TABLES.md) · [字段与口径](SCHEMA.md) · [独立核对](verify.py)

| 研究问题 | 主要观察 | 不能推出 |
|---|---|---|
| 找到证据后是否立即使用 | 100 项有充分证据和机会的需求中，87 项当即使用，10 项延迟，3 项未见使用。仅 1 项明确重复取证 | 未立即使用的工作全可省 |
| 保留原步骤有何收益 | 401 个搜索切点。正确率差 +0.75 个百分点，95% 区间 −2.73 至 +4.45。平均多生成 215 个词元 | 强制模型提前提交会提高效率 |
| 错误是否跨阶段产生影响 | 240 个独立来源有 28 个明确关联后续行动，17 个跨阶段，10 个跨阶段且引向错误方向。38 次错误方向调用完全重复参数为 0 次 | 已经测到修正一个判断的净节省 |

主模型为 Qwen3.5-9B 系列。两代共 2,717 个深度标注阶段，含原文复核 1,959 个。未启动模型推理或判断级干预。所有图和表的样本量按实际可观测条件分别给出。统计基于结果筛选过的历史实验，不估计自然任务的总体冗余率。

## 图件

| 内容 | 中文 | English |
|---|---|---|
| 证据采用与后续工作 | [PNG](figures/Fig1_zh.png) · [SVG](figures/Fig1_zh.svg) · [PDF](figures/Fig1_zh.pdf) | [PNG](figures/Fig1_en.png) · [SVG](figures/Fig1_en.svg) · [PDF](figures/Fig1_en.pdf) |
| 搜索前态与保留收益 | [PNG](figures/Fig2_zh.png) · [SVG](figures/Fig2_zh.svg) · [PDF](figures/Fig2_zh.pdf) | [PNG](figures/Fig2_en.png) · [SVG](figures/Fig2_en.svg) · [PDF](figures/Fig2_en.pdf) |
| 判断传播与错误方向 | [PNG](figures/Fig3_zh.png) · [SVG](figures/Fig3_zh.svg) · [PDF](figures/Fig3_zh.pdf) | [PNG](figures/Fig3_en.png) · [SVG](figures/Fig3_en.svg) · [PDF](figures/Fig3_en.pdf) |
| 贡献集中度与去掉最大题 | [PNG](figures/FigS1_zh.png) · [SVG](figures/FigS1_zh.svg) · [PDF](figures/FigS1_zh.pdf) | [PNG](figures/FigS1_en.png) · [SVG](figures/FigS1_en.svg) · [PDF](figures/FigS1_en.pdf) |

![搜索前态与保留收益](figures/Fig2_zh.png)

## 复算

取本目录全部文件。三个 ZIP 都从本目录解压，各自包含 data、results、figure_data 子目录。数据包包含全部匿名逐项输入和复核表，未包含模型原文或可逆映射。[数据](data.zip) · [统计](results.zip) · [作图输入](figure_data.zip) · [上传文件校验](SHA256SUMS.txt) · [解压校验](UNPACKED_SHA256SUMS.txt)

在独立目录中使用 Python 3.11 及 [requirements.txt](requirements.txt) 所列依赖。先验证原包，再重算。图中文字默认使用本地 Noto Sans CJK SC，也可设置 PAPER_FONT 为本地 Noto Sans SC 字体文件路径。本次成图使用可变字体字重 460。

```sh
sha256sum -c SHA256SUMS.txt
python -m zipfile -e data.zip .
python -m zipfile -e results.zip .
python -m zipfile -e figure_data.zip .
sha256sum -c UNPACKED_SHA256SUMS.txt
python verify.py
python recompute.py
python extra_results.py
python summary.py
python plot.py
python verify.py
```

[主程序](recompute.py) 从匿名表复算描述量、留出误差与 10,000 次按题聚类区间。[附加分母](extra_results.py) 输出质量缺失边界、分层及逐位置结果。[附录](summary.py) 重建数字表。[绘图](plot.py) 读取 data 和 results 并导出精简作图输入。独立核对不调用主估计程序。不同字体和数值库可能改变渲染或末位舍入。文件哈希用于校验发布版本。

原始内容与逐次核读理由保留在受限环境。外部可以从匿名判读复算全部公开统计，不能用这份公开包复原原文或验证全部语义标签。此前的[两批材料说明](https://github.com/slyfeness/ledgercredit-private-review/tree/967691e554a1e6901df687e0f826cb471fbc786b/stage-annotation-samples)用于理解数据来源。

