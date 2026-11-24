# v8.1 Judge 服务

- Slurm 198830，gpu42，4× A800 80 GB。4 independent replica(s), TP1 / DP1 each。
- gpt-oss-120b，vLLM 0.19.1，原生 MXFP4，前缀缓存开启。eager=False。
- 每副本最大序列 128，上下文 32768，批 token 8192，显存占用上限 0.92。
- 作业内每个副本绑定独立 loopback 端口。不同链轮询分配，同一条链固定副本。
- 在 B 类对照释放共享锁后启动。常驻 Slurm 分配保持运行。
- 进程由常驻 Slurm 作业监管，独占启动步骤持有共享锁，读链以独立步骤使用 loopback。
