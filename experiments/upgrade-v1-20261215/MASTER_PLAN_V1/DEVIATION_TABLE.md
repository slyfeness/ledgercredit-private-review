# DEVIATION_TABLE

|方法|项目|上游固定版本|本轮|原因|证据|
|---|---|---|---|---|---|
|GiGPO|adjust_batch|逻辑微批 16 / 32 / 32，四卡将补到 128 的倍数|物理微批全为 1，仅补到 4 的倍数。原版 copy，复制行参与归一化和梯度|官方脚本按大批次设计，我们 16×8 下逐字照搬会改变有效梯度尺度和重复样本占比；用户 12-17 定照官方设置下的实际效果|[上游](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/agent_system/multi_turn_rollout/utils.py#L86) · [接入](code/gi_adapter.py)|
|GiGPO|梯度累积分母|每卡 128 行 mini 上限，16 行一组，固定除以 8|按原顺序每 16 行一个虚拟组，除以 ceil(本卡当前 mini 行数/16)，尾组参与|官方脚本按大批次设计，我们 16×8 下逐字照搬会改变有效梯度尺度和重复样本占比；用户 12-17 定照官方设置下的实际效果|[上游](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/verl/workers/actor/dp_actor.py#L374) · [两种分母验证](GIGPO_EFFECT_CPU.json)|
