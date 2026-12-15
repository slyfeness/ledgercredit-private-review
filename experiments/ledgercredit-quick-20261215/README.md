# LedgerCredit 常驻快测

控制端需要 Python 3.9+、已有的 GitHub Git 凭据和 zhurong-hpc SSH 别名。在本目录执行下面的命令。每次换一个未使用的 --name。参数路径都相对祝融已部署目录 `/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/ledgercredit-quick-20261215`，也可指定集群文件系统的绝对路径。更新程序或提示词时先同步到该部署目录。入口不会自动上传本地输入。

```sh
python ledgercredit/quick_publish.py --name needs-next --stage needs --system PROMPT_NEEDS_V4.md --inputs inputs --groups RUN-1 RUN-2 --thinking off
python ledgercredit/quick_publish.py --name m2-next --stage m2 --column 3 --system c3.md --inputs c3_requests --groups A B --thinking on --budget 4096
python ledgercredit/quick_publish.py --name m3-next --stage m3 --width 9 --system judge.md --inputs m3_inputs --groups G1 G2 --thinking on
```

本次执行参数为 `--name ledgercredit-quick-20261215 --stage needs --system PROMPT_NEEDS_V4.md --inputs inputs --groups SMOKE-1 --thinking off --compare ../needs-v4-20261215/REQUESTS/V4-1`。部署目录保留 V4 原文件，交付快照中同一份提示词名为 SYSTEM.md。--compare 在发送前按文件名核对旧请求，除盐外必须完全一致。

- 只在作业 214928 的作业步内运行。按 resident/runtime 的就绪记录检查模型、上下文、启动参数、两副本健康和空闲状态。未就绪或忙时退出，不启停服务。所有组同时发出，组内共用独立缓存盐，输入按文件名排序交替分发。请求不设 seed 和读取超时，不自动重发。温度 0.6、top_p 0.95，最大生成量由服务的实际模板分词数从 98304 中扣除。
- --system 使用 UTF-8 文件全文。--inputs 指定单文件或平铺目录，支持 .md/.txt 用户消息原文或 .json。needs 的 JSON 只发送 question，按 V4 的 needs、id、quote、text 格式核验。m2/m3 接受 user 或已有请求的 messages 中唯一的 user 内容，预先准备好各自输入，不再拼接其他字段。
- m2 每次试一列，按 column 选择解析。C1 保存逐行正文，C2 可带 queries 作挂接，C3 需带 doc_ids 核对文号，C4 可带 stage 和 position。m3 默认九列，可选六列，九列附 location_log 时执行位置映射。只检查结构。程序不会改写原始回答。
- 思考由 chat_template_kwargs.enable_thinking 控制。--budget 仅限 on，同时写入模板参数和 vLLM 0.19.1 实际使用的请求顶层 thinking_token_budget。当前 MTP 2 路径不能保证硬上限，按实际 token_ids 到结束标记 248069 的长度核验，超限标记 over_budget 并排除出通过数。省略 --budget 即不设额外预算。
- 完成后会公开推送到原仓库 review/<name> 的 experiments/<name>/，仅使用获准发布的输入。关闭代理，SSH 流式取回内存，临时裸 Git 仓库按 V4 提交创建新分支，独立回读逐个校验 SHA-256。不修改 main。若传输中断，可用相同名称加 --publish-only 仅发布已生成的包或再次验证，不推理。
- 在已分配的计算作业步内执行测试 `PYTHONPATH=$PWD:$PWD/ledgercredit:$PWD/tests python -B -m unittest discover -s tests`。服务不会随快测退出，常驻上限受 Slurm 分配时限约束。

### SMOKE-1 回执

20 份原始输出均可按 V4 的 JSON 解析方式读取。new20c_12 的第 2 项缺少 id，19 份通过完整格式检查，详情见 [该题解析](PARSED/SMOKE-1/new20c_12.json)。未重试。入口试跑仅使用 needs，m2 和 m3 仅做离线单测。发布时已将 Git 远端逐文件取回验证与本地组装提交分开，重试发布不重跑推理。
