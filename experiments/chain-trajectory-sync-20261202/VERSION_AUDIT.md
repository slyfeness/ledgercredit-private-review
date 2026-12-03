# LedgerCredit 思维链与轨迹同步核对

范围为本机工作目录与祝融 Ledger-GRPO 建链目录的现存产物，以及已核验来源的历史训练轨迹。对照开始时的 GitHub 分支树、原始文件哈希和既有归档清单。逐版本表里的数字是文件数，同一文件在本机与集群都存在时，两列可各计一次。新增列按实际写入文件计。未重跑模型。

## 汇总

- 核对 87 个现有 GitHub 分支；本机有产物的版本 93 个，集群建链目录有产物的版本 69 个。合并去重后 107 个版本或运行目录。
- 本次为 15 个建链版本补充 1154 个文件。
- 已上传的旧归档若保留了同一轨迹的整理版，计为已有覆盖。相同文件仅复用一次。未同步运行服务、请求封套和凭据信息。

## 自然轨迹

| 批次 | 已公开或新增 | 仍缺或范围说明 |
| --- | ---: | --- |
| [BrowseComp-Plus 100×4](https://github.com/slyfeness/ledgercredit-private-review/tree/review/browsecomp-plus-100x4-20261202/experiments/browsecomp-plus-100x4-20261202) | 400 已公开 | 同批审计副本，原生 API 封套和未投喂返回原文缺失 |
| [BrowseComp-Plus 2026-11-22 100 题单次作答](./natural-browsecompplus-100-20261122/) | 82 新增 | 18 条不在冻结训练清单 |
| [BrowseComp-Plus 200×8 冻结训练组](./natural-200x8-training/browsecomp-plus/) | 1600 新增 | 训练组 1,600 条终态记录齐全 |
| [SAGE 冻结训练组](./natural-200x8-training/sage/) | 569 新增 | 工作流暂停时留存 569 条已封存轨迹 |
| [DeepSearch-World 训练试验](./deepsearch-world-training-pilot/) | 256 新增 | Qwen3.5-4B 和 9B 各 128 条 |
| 四集合 Natural9B 的 DeepSearch-World 目录及 SciCode 官方测试子步 | 0 | 前一批的指定排除目录和测试来源不纳入本次归档 |

## 按实验版本

| 版本或运行目录 | 本机候选 | 集群候选 | 之前已有 | 新增 | 本轮复用 | 待核验 | 状态 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [chain-claude-ideal-20261202](./supplement/chain-claude-ideal-20261202/) | 14 | 0 | 2 | 12 | 0 | 0 | 已补齐现存产物 |
| [chain-extract-sw.G9L5tQ](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 16 | 16 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v1-20261123](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-extract-v1-20261123) | 41 | 0 | 41 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v2-20261123](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-extract-v2-20261123) | 13 | 0 | 13 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v2-20261123.xWCQ0E](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 8 | 8 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v2-sw-20261123](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-extract-v2-sw-20261123) | 25 | 0 | 25 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v3-20261123](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-extract-v3-20261123) | 33 | 0 | 33 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v3.42yhBz](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 16 | 16 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v4-20261123](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-extract-v4-20261123) | 126 | 0 | 126 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v4.tSobjd](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 64 | 64 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v5-20261123](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-extract-v5-20261123) | 64 | 0 | 64 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v5.mwKWEw](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 32 | 32 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v6-20261123](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-extract-v6-20261123) | 63 | 0 | 63 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v6.NzbXvE](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 32 | 32 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v7-20261124](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-extract-v7-20261124) | 311 | 0 | 311 | 0 | 0 | 0 | 已有覆盖 |
| [chain-extract-v7.4o6BnK](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 160 | 160 | 0 | 0 | 0 | 已有覆盖 |
| [chain-frozen-v13-20261125](./supplement/chain-frozen-v13-20261125/) | 220 | 352 | 552 | 20 | 0 | 0 | 已补齐现存产物 |
| [chain-generality-v16-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-generality-v16-20261126) | 196 | 98 | 294 | 0 | 0 | 0 | 已有覆盖 |
| [chain-ideal-v10-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-ideal-v10-20261126) | 2 | 0 | 2 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-5traj-20261129](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-5traj-20261129) | 6 | 10 | 16 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v11-5traj-20261129](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v11-5traj-20261129) | 12 | 5 | 17 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v12-20traj-20261129](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v12-20traj-20261129) | 168 | 80 | 248 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v13-20261129](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v13-20261129) | 99 | 70 | 169 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v131-20261129](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v131-20261129) | 20 | 0 | 20 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v132-20261129](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v132-20261129) | 120 | 0 | 120 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v133-gen20-20261129](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v133-gen20-20261129) | 280 | 0 | 280 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v134-r45-20261129](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v134-r45-20261129) | 240 | 0 | 240 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v135-r451-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v135-r451-20261130) | 160 | 0 | 160 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-e2e-v136-r46-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-local-e2e-v136-r46-20261130) | 180 | 0 | 180 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-ledger5-20261201](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-ledger5-20261201) | 64 | 0 | 64 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr-v1-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/narr-v1-r4-sync-20261130) | 30 | 0 | 30 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr-v1-r4-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/narr-v1-r4-sync-20261130) | 30 | 0 | 30 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr2-mech1-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/narr2-mech1-20261130) | 69 | 0 | 69 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr2-mech1-tp1-mtp4-bench-20261130](./supplement/chain-local-narr2-mech1-tp1-mtp4-bench-20261130/) | 65 | 0 | 10 | 55 | 0 | 0 | 已补齐现存产物 |
| [chain-local-narr3-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-narr3-20261130) | 66 | 0 | 66 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr3lite-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-narr3lite-20261130) | 24 | 0 | 24 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr4-20261201](./supplement/chain-local-narr4-20261201/) | 44 | 0 | 36 | 8 | 0 | 0 | 已补齐现存产物；旧需求版按原运行状态保留 |
| [chain-local-narr41-20261201](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-narr41-20261201) | 120 | 0 | 120 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr42-20261201](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-narr42-20261201) | 120 | 0 | 120 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr43-20261201](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-narr43-20261201) | 185 | 0 | 185 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-narr4s20-20261201](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-narr4s20-20261201) | 200 | 0 | 200 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-ref20-20261202](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-ref20-20261202) | 100 | 0 | 100 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-ref20b-20261202](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-ref20b-20261202) | 140 | 0 | 140 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-ref20c-20261202](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-ref20c-20261202) | 43 | 0 | 43 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-ref20d-20261202](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-local-ref20d-20261202) | 43 | 0 | 43 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-ref20d-20261202-original-plan](./supplement/chain-local-ref20d-20261202-original-plan/) | 133 | 0 | 20 | 113 | 0 | 0 | 已补齐现存产物；原运行 5 条解析失败 |
| [chain-local-stage-v1-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 298 | 0 | 298 | 0 | 0 | 0 | 已有覆盖 |
| [chain-local-stage-v1-qwen38-20261130](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 149 | 0 | 149 | 0 | 0 | 0 | 已有覆盖 |
| [chain-m21-reverify-20261127](./supplement/chain-m21-reverify-20261127/) | 253 | 72 | 324 | 1 | 0 | 0 | 已补齐现存产物 |
| [chain-m211-cpupatch-20261128](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-m211-cpupatch-20261128) | 249 | 0 | 249 | 0 | 0 | 0 | 已有覆盖 |
| [chain-m22-groundtruth-20261128](./supplement/chain-m22-groundtruth-20261128/) | 1 | 493 | 2 | 489 | 3 | 0 | 已补齐现存产物 |
| [chain-m222-dualroute-20261128](./supplement/chain-m222-dualroute-20261128/) | 0 | 246 | 0 | 245 | 1 | 0 | 已补齐现存产物 |
| [chain-m223-holdout-cpu-20261128](./supplement/chain-m223-holdout-cpu-20261128/) | 0 | 246 | 0 | 15 | 231 | 0 | 已补齐现存产物 |
| [chain-m2freeze-blind-20261127](./supplement/chain-m2freeze-blind-20261127/) | 284 | 291 | 573 | 2 | 0 | 0 | 已补齐现存产物 |
| [chain-model-compare-20261125](./supplement/chain-model-compare-20261125/) | 130 | 175 | 264 | 41 | 0 | 0 | 已补齐现存产物 |
| [chain-reader-test-20261125](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-reader-test-20261125) | 4 | 4 | 8 | 0 | 0 | 0 | 已有覆盖 |
| [chain-reader-v8-20261124](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-reader-v8-20261124) | 16 | 16 | 32 | 0 | 0 | 0 | 已有覆盖 |
| [chain-reader-v81-20261124](./supplement/chain-reader-v81-20261124/) | 40 | 32 | 64 | 8 | 0 | 0 | 已补齐现存产物 |
| [chain-state-v10-20261124](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-state-v10-20261124) | 36 | 12 | 48 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v11-20261124](./supplement/chain-v11-20261124/) | 24 | 24 | 24 | 24 | 0 | 0 | 已补齐现存产物 |
| [chain-v11-20261124-89561ca1](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 24 | 24 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v111-20261124](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v111-20261124) | 24 | 24 | 48 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v112-20261124](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v112-20261124) | 24 | 24 | 48 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v113-holdout-20261124](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v113-holdout-20261124) | 72 | 32 | 104 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v114-v121-holdout-20261125](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v114-v121-holdout-20261125) | 128 | 64 | 192 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v12-20261124](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v12-20261124) | 72 | 24 | 96 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v122-all14-20261125](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v122-all14-20261125) | 112 | 56 | 168 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v123-all14-20261125](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v123-all14-20261125) | 112 | 56 | 168 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v13-scale-20261125](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v13-scale-20261125) | 440 | 220 | 660 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v131-scale-20261125](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v131-scale-20261125) | 440 | 220 | 660 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v133-scale-20261125](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v133-scale-20261125) | 440 | 220 | 660 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v134-scale-20261125](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v134-scale-20261125) | 440 | 220 | 660 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v135-credit-v22-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v135-credit-v22-20261126) | 17 | 0 | 17 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v136-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v136-20261126) | 361 | 176 | 537 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v137-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v137-20261126) | 352 | 176 | 528 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v14-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v14-20261126) | 176 | 88 | 264 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v142-arms-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v142-arms-20261126) | 280 | 140 | 420 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v15-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v15-20261126) | 120 | 61 | 181 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v151-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v151-20261126) | 120 | 60 | 180 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v16-20261126](./supplement/chain-v16-20261126/) | 520 | 62 | 560 | 22 | 0 | 0 | 已补齐现存产物 |
| [chain-v16-20261126-four-arm](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 260 | 260 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v161-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v161-20261126) | 160 | 80 | 240 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v162-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v162-20261126) | 160 | 80 | 240 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v163-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v163-20261126) | 774 | 387 | 1161 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v17-clean-20261126](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v17-clean-20261126) | 45 | 33 | 78 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v171-clean-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v171-clean-20261127) | 37 | 25 | 62 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v18-universal-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v18-universal-20261127) | 17 | 17 | 34 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v181-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v181-20261127) | 18 | 16 | 34 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v182-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v182-20261127) | 35 | 32 | 67 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v19-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v19-20261127) | 18 | 16 | 34 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v191-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v191-20261127) | 54 | 49 | 103 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v192-qwen27b-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v192-qwen27b-20261127) | 20 | 17 | 37 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v193-qwen27b-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v193-qwen27b-20261127) | 9 | 8 | 17 | 0 | 0 | 0 | 已有覆盖；门禁后未生成留出集 |
| [chain-v194-qwen27b-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v194-qwen27b-20261127) | 17 | 16 | 33 | 0 | 0 | 0 | 已有覆盖；门禁后未生成留出集 |
| [chain-v1941-qwen27b-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v1941-qwen27b-20261127) | 33 | 16 | 49 | 0 | 0 | 0 | 已有覆盖；门禁后未生成留出集 |
| [chain-v1941-qwen27b-20261127-three-gates](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 16 | 16 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v195-qwen27b-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v195-qwen27b-20261127) | 17 | 16 | 33 | 0 | 0 | 0 | 已有覆盖；门禁后未生成留出集 |
| [chain-v20-qwen27b-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v20-qwen27b-20261127) | 17 | 16 | 33 | 0 | 0 | 0 | 已有覆盖；门禁后未生成留出集 |
| [chain-v201-qwen27b-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v201-qwen27b-20261127) | 68 | 66 | 134 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v201-v31fix-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v201-v31fix-20261127) | 68 | 66 | 134 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v21-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v21-20261127) | 153 | 53 | 206 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v211-20261127](./supplement/chain-v211-20261127/) | 0 | 200 | 100 | 99 | 1 | 0 | 已补齐现存产物 |
| [chain-v212-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v212-20261127) | 400 | 0 | 400 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v213-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v213-20261127) | 500 | 200 | 700 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v214-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/chain-v214-20261127) | 200 | 200 | 400 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v214-20261127-structural](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130) | 0 | 200 | 200 | 0 | 0 | 0 | 已有覆盖 |
| [chain-v31rerun-20261127](https://github.com/slyfeness/ledgercredit-private-review/tree/review/project-sync-20261130/experiments/chain-v31rerun-20261127) | 239 | 239 | 478 | 0 | 0 | 0 | 已有覆盖 |

## 仍缺的内容

- v18.2 的 Qwen3.5-397B 关思考试验按取消回执记录，未发现可交付的完整生成批次。
- v19.3、v19.4、v19.4.1、v19.5、v20 的相关留出阶段被门禁跳过；v20.1 和 v31fix 的留出阶段已生成并归档。
- Narr v4 依赖旧需求的首轮有取消项；自拆需求版和后续版本按各自完成回执核对。
- 早期 TAO4 的 2026-11-22 恢复回执仍列有原件缺失。历史记录中 400 条原始轨迹有 343 条需要额外备份恢复，此数字是该次恢复的口径。当前已证实原录制根只存在空目录的批次以已公开审计副本为准。
- BrowseComp-Plus 100×4 已有全部四次逐轮记录的审计副本；原始 API 封套、逐 token 日志和 242 个未投喂事件的返回原文仍缺。

[机器可读核对表](./VERSION_AUDIT.json) · [新增建链文件校验](./SYNC_SHA256SUMS)
