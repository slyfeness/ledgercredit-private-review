# 祝融存储快照恢复所需信息

请核查存储端是否保留 2026-11-22 12:59 UTC 后、此次误删前的快照或备份，并从其中只读导出以下三处用户数据到独立目录。正式审计在 12:53 UTC，恢复版审计在 12:59 UTC。考虑快照保留周期，若没有覆盖该时段，请告知最接近且实际含目标文件的版本。

- NFS 挂载 `/file_storage01`，存储端标识 `172.29.3.64:/whuai01NFS/whuai01MNT`。
- 根目录 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/`。
- `Natural9B_BCP100_DSW100_Frozen20261122_TOOL20/{BrowseCompPlus,DeepSearchWorld}/trajectories/`。
- `Natural9B_SAGE100_SciCode100_Frozen20261122_TOOL20_V3/{SAGE,SciCode}/trajectories/`。
- `TAO_Delete4_First2Tokens_400_20261121/{BrowseCompPlus,DeepSearchWorld,SAGE,SciCode}/{maps,branches}/`。有的正式分支位于保留的恢复子目录，逐文件冻结索引中的 `path` 为准。

默认不覆盖正在使用的目录。用户侧已验证的备份放在 `TAO4_RECOVERY_20261122/verified-copies/`，请保留。可用清单 `TAO4_RECOVERY_20261122/control/RECOVERY_FROZEN_FILE_INDEX.jsonl` 含400原轨迹、400映射路径及16,824正式续跑，原轨迹和续跑都逐条带封存 SHA-256。现有盘点及缺失证据在 `TAO4_RECOVERY_20261122/inventory/`。

本说明供核对或发给存储管理员，目前未联系管理员。
