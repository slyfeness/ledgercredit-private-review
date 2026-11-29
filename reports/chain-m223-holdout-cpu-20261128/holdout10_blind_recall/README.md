# 10 条原始轨迹盲标

第一阶段只向标注者提供 BLIND_RAW_10/。先保存并锁定 TSV（trajectory、step、mechanism，trajectory 用 recall_01 等）；再提供同级封存输出，运行 python score_recall.py <labels.tsv>。五组目标均为召回 ≥50%，知错不改、坚持无据候选、沿限定走分别报告。

封存输出 SHA-256 为 8c44cdcdc70a308a9a608b5fcc4377c99900e53a12d49051f4f6d19892b27d93。
