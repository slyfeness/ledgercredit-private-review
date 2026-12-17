import json,os
from pathlib import Path
p=Path(os.environ['OUT'])
r=json.loads((p/'LENGTHS.json').read_text())
s=json.loads((p/'SUMMARY.json').read_text())
assert s['steps']==['227951.2009','227951.2138'] and s['same_5331']==[] and s['same_initial']==128
assert len(r)==128 and [x['row'] for x in r if x['would_drop']]==[14,128]
assert all(x['base']+x['action']+x['observation']==x['total'] for x in r)
assert all(x['q_fully_lost'] and not x['done'] and not x['valid'] for x in r if x['would_drop'])
assert s['only_path_changes'] and s['same_meta']==0
assert s['unescaped_diagnostic_max']==3776
root='https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8'
env=root+'/agent_system/environments'
tool=env+'/env_package/search/third_party/skyrl_gym'
lines='\n'.join('| {row} | {base} | {action} | {observation} | {docs} | {total} | {would_drop} |'.format(**x) for x in r if x['would_drop'])
text=f"""同配置重放中，128 条第二轮提示有 2 条超过 4,096，最长 9,629。两条左截断都会删掉整道题，均可由官方动作解析和检索返回格式解释。

## 原批次的证据边界

[原停机记录](../EG_GI_4B/REPORT.md)对应作业步 227951.2009。首轮 128 条提示均为 168–181 token。第二轮预处理遇到第一条 5,331 时即停，按 4,096 左截会删去 1,235。原日志只记录了超限长度，缺行号、动作、文档和完整提示，无法核定这条的组成、该批第二轮超限总数和最大值。检索日志只记录查询数量与用时。

## 同配置诊断重放

227951.2138 仅对同一训练配置的 16×8 运行一次首轮采样及环境交互。Qwen3.5-4B，parse=native，stop=fixed，setting=per_method，topk=3，最多 4 步，历史窗口 4，单次上限 10,000。Hydra 合并配置仅输出和临时路径不同。首轮提示长度逐行 128/128 相符，去掉随机 uid 后首轮生成元数据逐行完整相符 0/128。没有重现 5,331。以下均为重放数据，不能追认成原轨迹。

在第二次推理前捕获全部提示并按设计退出，未做更新。原收集器在应用 active 标记前构造整批提示，故同时报告未结束子集。

|提示范围|最短|中位|最长|超过 4,096|
|---|---:|---:|---:|---:|
|第一轮全部|168|172|181|0/128|
|第二轮全部|230|720|9,629|2/128（1.56%）|
|第二轮仍需继续的轨迹|232|742|9,629|2/84（2.38%）|

|批内序号（从 1 起）|模板与题目|首轮动作|首轮返回|Doc 1/2/3|总计|左截移除|
|---|---:|---:|---:|---|---:|---:|
{lines}

完整提示一次分词，按每个 token 的起始字符划分，三项相加等于原长度。单条 user 消息，没有另设 system。模板含题目、固定协议、Step 1 分隔和 generation prompt。动作含标签。文档含 Doc 标记，返回中另有 9 个包装 token。题目是否丢失按与题面有交集的所有 token 检查，跨边界 token 也计入。

- 第 14 行首轮生成 6,541 token。首个 search 开标签至首个闭标签包含 5 个开标签，整个块在第一个思考结束标记前，抽取后查询长 5,325 字符。动作和返回各自加模板都未超限，两者合起来超限。
- 第 128 行首轮生成 1,615 token。首个 search 块内部去空白后为零字符，动作只有 4 token。标签前后都有思考结束标记，不能据此认定真实思考边界。仅返回就超限。
- 两行动作有效标志均为 0。上游仍传递提取到的动作。两行的检索返回分别含 706 和 2,274 处 Unicode 转义。仅离线用相同 JSON 值关闭 ASCII 转义并重算提示，长度分别为 2,547 和 1,930，整批最长 3,776。这是定位膨胀来源的反事实，未在环境中使用。
- 128 条历史都能用原版投影和模板复原。25 个动作完全位于首个字面思考结束标记前，3 个跨越它，5 个动作本身包含思考标签。没有将整段生成直接作为历史动作的样本。原生投影确实可能抽入思考文字，不能据此认定移植漏掉了官方的去思考步骤。

## 代码与偏离清单

[官方启动脚本]({root}/examples/gigpo_trainer/run_search.sh#L23-L26) 为 4,096 / 512 / left。512 只约束生成，不能限制文档长度。没有官方设置下“几乎不超长”的实测依据。[动作解析]({env}/env_package/search/projection.py#L51-L88)独立处理抽取与有效性。[环境]({env}/env_manager.py#L67-L114)和[记忆]({root}/agent_system/memory/memory.py#L165-L181)只存投影和返回。[检索格式]({tool}/tools/search.py#L223-L233)用默认 JSON 转义。[模板]({env}/prompts/search.py#L27-L39)题目在历史前。以上实现与上游字节相同。预处理保留超限停机检查，见 [UPSTREAM.json](UPSTREAM.json)。

### DEVIATION_TABLE

|项|当前|建议|是否已用|
|---|---|---|---|
|GiGPO 提示上限|4,096，left，实际截断前停|55,536，超过时仍停报，保留完整题目和历史并预留 10,000 生成空间|待确认，未应用|
|动作、有效性和返回序列化|官方原值|不变|未改|
|诊断|收集后进入下一轮|首轮结束构造第二轮提示后即停|仅本次隔离采集|

55,536 是容量预算，不保证任何输入都能放下。扩窗会改变原本发生截断的观测，需单独确认。只改序列化会改变原文 token，且不能排除后续仍超长。没有调整奖励、模型或训练配置。

[逐行匿名统计](LENGTHS.json) · [汇总](SUMMARY.json) · [18 项保护哈希](HASHES.json) · [完整性清单](SHA256SUMS)
"""
(p/'REPORT.md').write_text(text)
