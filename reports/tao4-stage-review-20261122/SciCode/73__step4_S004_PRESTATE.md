# SciCode 73 / S004 原路径

切点 R4@0，当前 73.2、目标 73.4。P 已在 73.1 实写并提交通用 B 矩阵，只有立方单元自测。73.2 题面明确零角时入射沿 +x，探测器两像素轴沿 −y、−z，旋转为 RxRyRz。切点还没有 `q_cal_p` 草稿落盘。U `/rounds/3/reasoning_content` 计划旋转像素方向再减入射波矢，实际 `/rounds/3/parsed_calls/0`（`chatcmpl-tool-a993a39cb5721819`）把 `r_det = np.array([dx, dy, -det_d])` 直接乘 D，当作实验室坐标；零角中心像素因此沿 −z，与入射 +x 不同。真实写入 ACCEPTED（`/tool_events/3/exact_result`），不等于几何约定通过。R5 不测试便提交同一代码；R8 后面可能用重述的动量计算测试局部正交性，R11 提交 73.4，但官方 W。G `The code` 不给符号或旋转顺序。
