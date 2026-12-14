# LedgerCredit M2 → M3 v1

[本次实测](REPORT.md) · [运行配置](config.json) · [轨迹 JSON 规范](trajectory.schema.json) · [回归记录](REGRESSION.json) · [每阶段 SHA-256](MANIFESTS/)

从原始日志提取四列，拼装账本，再把四列转成 M3 输入。运行时只需要 Python 3.11 标准库和对应阶段的本地 vLLM 服务。代码在 ledgercredit/，运行数据、组名与集群参数在包外。M2 的四份 system 和 user 模板在 PROMPTS/，P20.1 与自动拆需求提示词在本目录。两份新 system 保留文件末尾的 LF。P20 原版只用于比对改动。

## 数据契约

每个文件只含一条轨迹，名为 ID.json。按真实搜索生成单元排列 stages，同一次生成内的并行查询按原序放入 queries，每个实际收到的文档放入 documents。下面是虚构的最小示例。

```json
{"id":"demo","question":"展览开幕日期是哪天？","stages":[{"before":"先找公告。","queries":["展览 开幕 公告"],"documents":[{"id":"101","title":"公告","text":"本月三日开幕。"}],"after":"还缺月份。"}],"answer":null,"stop":"GENERATION_LENGTH_STOP"}
```

- before、after 是本次调用前、返回后的生成文字。相邻两步共享的一次生成要求逐字相等。没有生成写空字符串。沿用冻结片段边界，工具标签和后面的内容不进入思考片段。
- 文档号用字符串。再次只送达旧引用时填首次步号 first_step 和空正文。旧文档新片段沿用带 @ 偏移量的实际文号。同一文号重复送达正文、缺少片段号时先解决源格式歧义，避免模型读到伪造的历史正文。
- answer 为正式提交的原文，未提交用 null。stop 为原始终止码。最后有提交则第四列归 Final，只有末尾未完成生成则归下一编号，否则记无后续生成。另支持冻结包的 Markdown 日志。该格式没有精确终止码，可通过 --metadata 提供按 ID 索引的 stop。input_sha 是旧输入文件的审计指纹，单独提供，不决定位置。
- 给定需求每条存为同名 JSON，needs 是连续编号的数组，每项含 id、text。冻结需求按原文件传递，模型看到的问题来自日志，需求只读 id 和 text。自动需求只读原题，保留原始正文，另校验 JSON 并补 1/m。解析失败保留错误，不补造条目。

## 单一命令入口

使用新建的远端运行目录，复制 config.json 和两份新提示词到该目录。下例从包根目录运行，D、LOGS、NEEDS 分别指向运行目录、原始日志目录和需求目录。所有计算命令都在已授权的作业步内执行。service.sh 只在配置指定的四卡作业内执行，会检查共享锁及卡占用并在退出时清理本步服务。服务器路径见脚本。

```bash
python -B ledgercredit adapt --root "$D" --source "$LOGS"
python -B ledgercredit needs --root "$D" --source "$NEEDS"
bash ledgercredit/service.sh "$D" base m2
python -B ledgercredit render --root "$D"
bash ledgercredit/service.sh "$D" mtp joint
python -B ledgercredit map --root "$D"
```

独立执行可将 joint 换成 m3 或 needs。使用已就绪的本步服务可运行 `python -B ledgercredit m3 --root "$D" --service "$SERVICE"`，SERVICE 指向含 runtime 的对应服务目录。单独运行自动需求后，只有显式执行 `python -B ledgercredit use-auto --root "$D" --arm "$ARM"` 才会用选定的一遍替代给定清单。本次实验未执行这一步。重新运行相同阶段可在相同配置、相同输入下续跑，已完成的请求逐条校验后跳过。替换输入或配置请使用新目录。中断期间未保存的服务端返回无法恢复。

## 文件与复核

- adapt 写 inputs/ 和 LOCATIONS.json。needs 写 NEEDS_REF/ 或 AUTO/。m2 写 run/、CHAINS/、LEDGERS/、STRUCTURE.json。render 写 RENDERED/ 和 COVERAGE.json。joint 同时写 M3 与独立需求对照的 REQUESTS/、RAW/、OUTPUTS/、COST/。map 写 MAPPED_OUTPUTS/ 和 EVENTS.json。每个阶段把输入与输出指纹写入 MANIFESTS/。
- 渲染保留原始查询、各列正文、跳过记录、结束文字和正式作答。标题转表头，单元格按原顺序串接。正文里的分号、竖线、HTML 符号和换行可逆转义。逐行逐列反解并核对每个条目的顺序和文本，原本相同的两条内容仍算两项。账本另存。
- 当前快照不重复发布 M2 原始日志与中间请求。原日志输入、给定需求和 E0 回归件由 SOURCE.json 中的冻结提交提供。本次 M2 输入和输出均有 SHA 清单。expected.json 是本批运行的额外请求校验表，新数据不复制此表。
- CPU 单测用 `PYTHONPATH="$PWD/ledgercredit" python -B -m unittest discover -s tests`，另执行 `python -B ledgercredit/c3.py` 和 `python -B ledgercredit/post.py`。离线回归时将三个来源目录依次放在同一父目录的 frozen、judge、prior 下，按 SOURCE.json 中的清单准备。把本包复制到新目录后执行 `PYTHONPATH="$PWD/ledgercredit" python -B tests/regression.py "$SOURCES" "$PWD"`。测试不启动模型。

