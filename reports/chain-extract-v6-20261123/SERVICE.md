# v6 Judge 服务

- Slurm 198387，gpu42，4× A800 80 GB。4 independent replica(s), TP1 / DP1 each。
- gpt-oss-120b，vLLM 0.19.1，原生 MXFP4，前缀缓存开启。eager=False。
- 每副本最大序列 128，上下文 32768，批 token 8192，显存占用上限 0.92。
- 作业内每个副本绑定独立 loopback 端口。不同链轮询分配，同一条链固定副本。
- 旧作业 198264 停前已核对 Slurm 步骤、排队依赖、活跃连接及请求队列，服务日志和启动脚本已归档。
- 进程由常驻 Slurm 作业监管，测速与建链由常驻作业内的流水线按顺序运行。
