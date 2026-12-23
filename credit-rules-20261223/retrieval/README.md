# WIKI23-E5-01 使用说明

默认只使用已有 246580 四卡分配，入口会先尝试取得 WORKLOAD_246580.lock。请在登录节点进入本目录，保持前台运行或按现有流程托管。

    cd /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/WIKI23-E5-01
    ./start.sh test
    ./start.sh

第一条命令启动后运行 5 问、批量接口和显存释放恢复自检，然后退出。第二条启动后也做 5 问自检，持续提供服务。不能同时运行两个入口。仅监听计算节点本机，端口默认 8000，默认返回完整 Top-3 段落。环境变量 PORT、TOPK、READERS 可改。DIRECT_IO=1 绕过客户端文件页缓存，实测为验收选项。自动加载时不扫描整份索引哈希。

### 与模型并行

在同一作业步内使用下面的方式启动自带预热的模型脚本。两者立即并行初始化，模型脚本在第一次调用检索前执行 "$WIKI23_WAIT" 等待就绪。地址从环境变量 WIKI23_URL 取。客户端应自行切到自己的运行目录，勿重复申请 Slurm 作业步或加锁。客户端退出后服务也结束。这里仅提供并行接口，不自动启动任何答题任务。

    PORT=8000 TOPK=3 ./start.sh paired /绝对路径/模型启动脚本

已有持锁控制器也可直接在同一步里用 bash /绝对路径/service.sh 启动服务。全程保持 CUDA_VISIBLE_DEVICES 顺序不变。若稍后换用其他常驻分配，需同步更新入口和 service.sh 的作业号检查。

### HTTP

    curl --noproxy '*' -sS http://127.0.0.1:8000/health
    curl --noproxy '*' -sS -H 'Content-Type: application/json' -d '{"query":"Mount Everest"}' http://127.0.0.1:8000/retrieve
    curl --noproxy '*' -sS -H 'Content-Type: application/json' -d '{"queries":["Mount Everest","Tokyo"],"topk":5,"return_scores":true}' http://127.0.0.1:8000/retrieve
    curl --noproxy '*' -sS -H 'Content-Type: application/json' -d '{"resident":false}' http://127.0.0.1:8000/go2/retrieval-residency
    curl --noproxy '*' -sS -H 'Content-Type: application/json' -d '{"resident":true}' http://127.0.0.1:8000/go2/retrieval-residency

回答结构沿用原 retrieval_server.py 的 result 二维数组。文档含 id 与 contents，id 是按原始分片顺序从 0 开始的全局段号。带分数时各项为 document 和 score。释放只卸载检索索引与 FAISS 资源，保留 E5 查询模型及 CPU 内存副本，释放期间检索返回 503。恢复无需读共享盘。每个实例需为四个卡分片及 FAISS 临时展开预留足够的主存。

### 复核

CPU.json、SPEED.json、alignment.json、reencode.json、RESULT.json、hits.json、INFOSEEK.json、eligible.json、STARTUP.json 和 REPORT.md 分别记录输入指纹、速度、映射、复核、检索与筛选、启动和总结果。SHA256SUMS 覆盖 256 个 FP32 分片、4 个服务分片及其布局。parts/NNN.json 保存分片输入和模型代码指纹、裁切量、生成时间和摘要。make.sh 在相同环境下续跑会跳过核实过的分片，pack.sh 和 prep.sh 消费已经落盘的分片。三者均只能在指定 Slurm 资源内运行。服务接口始终使用只读的 TFDS 原切段目录。
