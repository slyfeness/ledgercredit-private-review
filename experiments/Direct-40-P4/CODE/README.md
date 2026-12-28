# Direct-40-P4 复现

在隔离目录复现。正式归档已有的响应禁止重采。公开路径中 ACCOUNT 代表原账号。独立实验使用 P3 固定提交 2b2fe3516629271c86c3fe3e9425687bbbf934a7 的展开目录和 ZIP，核对 ZIP 以及 SHA256SUMS。原始轨迹策略为 Qwen3.5-9B。

1. 以实验目录为工作目录，保留 CODE 和 PROMPT_DIRECT_P4.md，建立空的 COST、VERIFY、READ、REQUESTS、PARSED、RAW、OUTPUTS。BEGIN 保存 UTC 建目录时间。原始环境执行 bash CODE/source.sh，P 为 P3 私有目录，P-public/gitdir 为 P3 的本地仓库，V 为 CONFIG 中 Python 环境前缀。公开重建可直接把校验后的 P3 中 TRAJECTORIES、NEEDS、RENDERED、LOCATIONS、USER_TEMPLATE.md、VERIFY/pins.json 复制到相同位置，并以 P3_ROOT 指向该 P3 展开目录。
2. 通过 Slurm 在常驻分配上以 CPU 步执行以下各项。设 HF_HUB_OFFLINE=1、PYTHONDONTWRITEBYTECODE=1，BLAS 和 OpenMP 线程均为 1。运行时 Python、模型、版本、启动参数、端点见 CONFIG。服务 R 为实际运行元数据位置，两个副本分别绑定 1、2 和 3、4 号卡。权重来源 ENGINE.json、WEIGHT_SHA256.json 和原始需求来源用于额外交叉核对。独立复现时可直接从已核验的 P3 权重清单读取预期散列，按本地路径替换环境目录。
3. 执行 python -Bu CODE/weights.py 和 python -Bu CODE/prepare.py。前者扫描 18 个分片，后者回查原始位置并用原生聊天模板离线分词。P4 提示词取用户消息中 markdown 代码围栏之间的完整文本，去除分隔行换行，内部换行用 LF，UTF-8 编码，末尾无额外换行。
4. python -Bu CODE/run.py 对两个服务的参数、模型版本与 P3 核对，用 /tokenize 验证每条实际输入。按长度排序，每对中的长项交给累计输入较少的副本。两边均空闲时一次发出 40 条。每副本服务上限 32，MTP 3。推理客户端只访问本机服务，原始 HTTP 正文写 RAW。开始标志早于发送。出现开始标志但没有 RAW 时程序会停，需先查清服务是否给出有效响应。
5. python -B CODE/finish.py 复用 P3 的 parse_events.py，生成原表、审查文档、成本和独立诊断。未识别行保留于 unparsed。每个 Stage 允许多条不同事件。P3 统计范围和正文行号均不改。LOCATIONS 使用渲染输入的 Unicode 字符偏移，左闭右开。S 为 Stage，T 为思考，X 为额外正文，Q 为查询，D 为可见文档，F 为最终回答。
6. python -B CODE/seal.py 核验原始响应、词元、需求、显示位置和正文，生成内部封存包。CODE/publish.py 从独立的 Direct-40-P4-public 目录执行，使用 gitdir/experiments 下的发布副本，输出公开版本的 INDEX、ALL_EVENTS、PUBLICATION、SHA256SUMS 和 ZIP。发布前执行 CODE/verify_tree.py 核对本地 Git 对象，发布后从匿名回读的 remote 仓库再执行一次。公开文件的环境路径已脱敏。Git 凭据和网络传输配置独立于实验。
