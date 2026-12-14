# M2 v1 · 2026-12-13

冻结 M2IND 四列独立片段和 R4 调度。包内可以离线复现全部 1,374 条请求及 E0 的 20 条链与账本，不需要模型、GPU、原实验目录或网络。运行新推理仍需独立的集群环境与权重，采样结果不保证逐字相同。

## 这版怎么工作

每列只看原题、冻结需求清单和自己的原始片段，不给账本、其他列或更晚的轨迹。C1 读调用前的思考，C2 读实际调用，C3 读本次实际送达的文档，C4 读返回后的下一段真实生成。旧文档只显示引用时不补正文。没有后续生成时程序直接记录，单遍跳过 5 处。全部调用结束后，程序从第三列提取证据，从第四列提取认知，再拼成账本。

|列|来源|思考|预算|每遍|
|---|---|---|---|---:|
|C1|A5/C1|关|不传|173|
|C2|A5/C2|关|不传|173|
|C3|A2 经 A6|开|4096|173|
|C4|A5/C4 经 A6|开|1024|168|

[提示词](PROMPTS/)按实际消息字节存放。[User 拼装](PROMPTS/USER.md)保留三列与第三列的不同结尾。temperature 0.6，top_p 0.95，不传 seed。max_tokens 为 98304 减带模板的实际输入长度。C1/C2 保留 A5 的请求字段，C3/C4 沿用 A6 的 return_token_ids。

Qwen3.8-27B，vLLM 0.19.1，A6 sep，两个 TP2 副本，无 MTP。思考结束串为 `</think>\n\n`，前缀缓存开启，CUDA Graph 512，显存比例 0.9，max_num_seqs 1024，max_num_batched_tokens 8192，上下文 98304。每副本并发 48，每次运行共用一个独立盐。先发 C3，按输入 Token 降序，再发 C4、C1、C2，交替分发。同序项沿用原排序。详见[冻结参数与源码指纹](CONFIG_M2_V1.json)。

## 为什么选它

- A6 冻结命题上，C3-4K 完整提取 88/88，C4-1K 为 80/80。仅限这些开发命题。
- M2ENG R4 单遍 389.06 秒，M2ENG2 E0 单遍 394.42 秒。两遍按单遍乘二估计约 13 分钟，未计启动。
- 96 并发虽达设定峰值，单遍用了 416.43 秒，尾等从 8.72 秒升到 92.58 秒，故保留 48。

## 已知问题，原样保留

- C3 文号不匹配在同配置下每遍 3 到 44 条。E0 为 44 条，R4 为 21 条。
- A6 思考预算与当时的 MTP 不兼容，故关闭 MTP。2K 预算实验曾观察到结束标记后继续推理，未选 2K。
- R4 与 E0 的前缀缓存命中率只有 2.56% 和 2.54%。
- 扫描四列 system 原文及静态 User 模板。与 20 条 NEW20C 轨迹中的大写起首词及七个指定词对照，专名命中 0，故无位置可列。Montale、Fellini、Sacrofanite、Mancera、Zulfikar、Chalmers、Bernini 均未出现。四列 system 的拉丁词只有通用称谓 Agent。宽筛另在 USER_TEMPLATE.txt 第 3 行第 2 列命中 question、第 11 行第 5 列命中 where、第 13 行第 2 列命中 text，均为占位变量。动态题目、需求和片段本来含实体，不参与静态提示词扫描。该检查不推断语义泄漏。

## 如何独立复现

在此目录用 Python 3.11 或 3.12 标准库运行，勿用 -O。先用 sha256sum -c SHA256SUMS 核对，再运行下列命令。

```sh
python -I -S -B -X utf8 CODE/selfcheck.py
```

自检先核验清单，再从 FIXTURE/inputs、NEEDS_REF 和四份 system 构造消息。LENGTHS 来自 A5 的 BUDGETS 和 A6 的 HISTORY 中已测模板长度，独立于 E0。离线检查以冻结长度重算剩余预算，不加载分词器。pass1 对照 E0 原始请求，pass2 逐条对照从 A5/C1、C2 和 A6/C3-4K、C4-1K 固定回执提取的消息及去盐请求指纹。按 UTF-8 紧凑 JSON 计算消息 SHA-256，完整去盐请求另按键排序校验。最后跨遍对照 E0，检查每组盐隔离、发送顺序和副本分配。

每遍 687/687 消息一致，字段核验 1,374/1,374 一致。20 条链、20 份账本在内存中重建并逐字节对照 [REPLAY](REPLAY/)。E0 的 173 步得到 2,939 条证据、1,587 条认知，15 步无相关信息。全部结构计数及每条提示均与原始 E0 一致。131 条提示来自 12 次请求，全在 C3，文号不匹配 44，重行 13，连续重复 0，C2、C4 提示各 0，无效、截断、空正文、重试、结束标记异常各 0。见[自检结果](SELF_CHECK.json)。

## 代码边界

CODE/SOURCE 保存原片段准备、组装和调度脚本供溯源，历史整轮入口不参与独立自检。自检入口绑定包内路径，使用 m2ind、A5/A6 请求类、原解析模块和从 A6 assemble6、M2ENG structure 与 eng 取出的组装循环、提示检查与排序逻辑。离线只把来源根目录指向包内 E0，输出改由内存接收。未改提示词、判据、采样或账本逻辑。

CODE/run_r4.py 仅绑定原驱动的 R4 分支，组名带运行标识以隔离盐。服务侧保留原启动及退出 trap、STOP_M2IND 停止文件、smoke_m2ind.py 与 local_env.sh。只将代码、模型、环境根、缓存及第三方源码位置绑定到 M2_CODE、M2_MODEL_PATH、M2_BASE、M2_CACHE_ROOT、M2_TEVATRON_SRC。batch.sh 仍需在空运行目录、既有授权分配及共享锁下使用。服务脚本只归档，未启动测试。包内没有模型、运行缓存或凭据。

## 固定来源

[原 M2IND 冻结输入清单及需求](https://github.com/slyfeness/ledgercredit-private-review/tree/9309ae3046bd79bfaa4293211eebf1056277d351/experiments/chain-local-m2ind-20261212/)

- [A2 · fa5e7c02ae2b6f2026f8ae29688d1543b74bd5a8](https://github.com/slyfeness/ledgercredit-private-review/tree/fa5e7c02ae2b6f2026f8ae29688d1543b74bd5a8/experiments/chain-local-m2ind-n-a2-20261212/)
- [A4 · fbfe515ccbd4521647b0e599a58a777be48fda5e](https://github.com/slyfeness/ledgercredit-private-review/tree/fbfe515ccbd4521647b0e599a58a777be48fda5e/experiments/chain-local-m2ind-n-a4-20261212/)
- [A5 · 8f058f12ef7026ae3513ac103abc08db6dc8c896](https://github.com/slyfeness/ledgercredit-private-review/tree/8f058f12ef7026ae3513ac103abc08db6dc8c896/experiments/chain-local-m2ind-n-a5-20261212/)
- [A6 · a1cf97defe7f044fe5f1ce6396654f2371bb7f62](https://github.com/slyfeness/ledgercredit-private-review/tree/a1cf97defe7f044fe5f1ce6396654f2371bb7f62/experiments/chain-local-m2ind-n-a6-20261212/)
- [M2ENG · 7c5113a098c1dc1f356348f878b00b4e8f1f167c](https://github.com/slyfeness/ledgercredit-private-review/tree/7c5113a098c1dc1f356348f878b00b4e8f1f167c/experiments/chain-local-m2eng-20261213/)
- [M2ENG2 · 0d7c606e2c612d78a3d3902ddb530b3bc613d328](https://github.com/slyfeness/ledgercredit-private-review/tree/0d7c606e2c612d78a3d3902ddb530b3bc613d328/experiments/chain-local-m2eng2-20261213/)
