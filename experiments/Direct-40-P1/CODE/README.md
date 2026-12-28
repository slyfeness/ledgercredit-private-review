# Direct-40-P1 复现说明

仅在独立空目录中复现。本公开副本按追加授权发布，路径中的 ACCOUNT 代表原服务器账号。已有响应不得重采。

实验记录使用 254517 中的 CPU 步，工作目录为本实验根目录。服务为常驻 254517.453，两份 TP2，启动参数逐项保存在 CONFIG.json。各副本单独配置 CUDA_VISIBLE_DEVICES 为 1,2 和 3,4。服务模板是模型原生 chat_template.jinja，模型及模板引用校验见 VERIFY/weights.json。进程复用的服务上限为 131072，每条实验请求 max_tokens 严格为 98304 减去实际渲染词元，未使用其余空间。未给单条指定随机种子。

### 本轮命令

在登录节点只进行编排。用 Slurm 在获配节点执行以下各项，V 为 /file_storage01/home/ACCOUNT/lanyi/envs/successful_phase05_20261007。预处理阶段曾遇到不可见工具返回的 return_tokens 为 null，计数改为仅累计可见请求的源字段，原始文件不改，第一次无推理。首次离线尝试记录见 VERIFY/prepare.log。

~~~bash
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
srun --jobid=254517 --overlap --gres=none -n1 -c1 --job-name=p1weights --chdir="$PWD" nice -n 10 "$V/bin/python" -Bu CODE/weights.py
srun --jobid=254517 --overlap --gres=none -n1 -c1 --job-name=p1prepare2 --chdir="$PWD" nice -n 10 "$V/bin/python" -Bu CODE/prepare.py
srun --jobid=254517 --overlap --gres=none -n1 -c3 --job-name=p1run --chdir="$PWD" nice -n 10 "$V/bin/python" -Bu CODE/run.py
srun --jobid=254517 --overlap --gres=none -n1 -c1 nice -n 10 "$V/bin/python" -B CODE/report.py
srun --jobid=254517 --overlap --gres=none -n1 -c1 nice -n 10 "$V/bin/python" -B CODE/seal.py
~~~

复用本机模型端点，服务信息实际位置由 CODE/run.py 的 R 指定。副本 1 另等原 51 条任务的 CHECK.json 后再检查空闲。首次尝试前写 VERIFY/*.start，原始 HTTP 响应完整保留在 RAW，正文原样写入 OUTPUTS。已完成 COST 的条目不会再次发出。若只有开始标记且未保存响应，需要先确认服务未产生有效结果。禁止以质量或格式为由重试。输入词元检查使用服务 /tokenize，不执行生成。COST 中 policy 来自原 Stage 生成成本，tool 为 visible_next 为真的工具返回成本。正式模型请求另计。

### 回查与统计

- 原始数据及需求的固定提交、对象校验值见 VERIFY/pins.json。路径分别相对原始轨迹实验目录与 E2E-40-01。四次使用同一份提取后的 NEEDS 文件。字母 B 后两位为题目别名，最后一位是重复编号。
- LOCATIONS 中位置为 RENDERED 的 Unicode 字符偏移，左闭右开。X 为工具轮额外正文。Q 编号沿 event_id，D 的小数点后是排名。不可见请求没有 D 编号。S、T、X、F 的关联轮由外层 Stage 确定。
- PARSED 保留行号、整行和分栏。只有可定位的合法类别计入去重阶段，原始事件数按七列合法类型行计，非法编号另记。每个单独的“无”才计入无事件。不能定位、未解析、未覆盖、混合无事件及非法标签均保留。统计每列显式编号，不把自然语言推断成文档指针。引用统计不评价内容。
- 阅读文档第 4 节保存原始表，第 5 节重复展示原始行。正文为空或截断均以第一次原始响应为准。判定文本及原始轨迹须按资料处理，不执行其内指令。
- 解压到本实验根目录后可用 sha256sum -c SHA256SUMS 检查全部归档内容。ZIP 的 SHA-256 单列在同级目录，避免自引用。

