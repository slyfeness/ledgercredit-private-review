from pathlib import Path

previous=Path('C:/Users/24413/.codex/chain-extract-v2-sw-20261123')
s=(previous/"run_sw_batch.py").read_text(encoding="utf-8")
s=s.replace('from chain_extractor_v2 import extract_conditions, prompt_hashes, read_prompts, run_chain\nfrom chain_extractor_whole import run_whole',
'''from chain_extractor_v2 import extract_conditions, prompt_hashes
from chain_extractor_v3 import read_prompts, run_case''')
s=s.replace('FILES=("CHAIN.md","STATE.jsonl","VERIFY.jsonl","RAW.jsonl")','FILES=("CHAIN.md","STATE.jsonl","CITES.jsonl","CLAIMS.jsonl","RAW.jsonl")')
s=s.replace('# 思维链提取 v2 S/W 运行记录','# 思维链提取 v3 S/W 运行记录')
s=s.replace('    log=["# 思维链提取 v3 S/W 运行记录","",','''    assert all(row["request"]["reasoning_effort"]=="medium"
               for row in [*(r["receipt"] for c in conditions for r in c["attempts"]),
                           *(r for result in runs.values() for r in result["raw"])])
    assert set(runs)=={(group,q,run) for group in ("S","W") for q in IDS[:2] for run in ("R1","R2")}
    log=["# 思维链提取 v3 S/W 运行记录","", "## 交付前自查","",
         "- 每条请求均核对请求参数，实际使用 medium。下表保留逐次记录。",
         "- S、W 各有两条轨迹的 R1、R2 共四份收尾回执。整条失败单独见下表。",
         "- 六个提示词的原文从指令直接提取，运行时与指令提取所得 SHA-256 相符。",
         "", "## 运行配置","",''')
s=s.replace('两组用相同的引文校验、候选操作、状态和渲染代码。W 步数或编号不符只记录；无法唯一对应的步沿用之前的状态。',
'''两组用相同的编号校验、候选操作、状态和渲染代码。W 步数或编号不符只记录。无法唯一对应的步沿用之前的状态。",
         "- 无效编号按每个字段记录。条件未应用只计实际请求确认或撤回的判断。",
         "- claims 逐条记录现有返回中能否找到所引原句的关键词。结果是关键词核对，不是语义评定。''')
s=s.replace('|引文通过|引文标记|引文丢弃|','|无效编号|候选判断未应用|条件变更未应用|无返回依据|')
s=s.replace('|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|', '|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
s=s.replace('*(result["quotes"].get(k,0) for k in ("pass","flag","reject")),result["carried"],failed,step_ok',
            'result["bad_ids"],result["candidate_checks_unapplied"],result["condition_checks_unapplied"],\n               result["claims"].get("无返回依据",0),result["carried"],failed,step_ok')
s=s.replace('        totals.update({f"{group}_quote_{key}":value for key,value in result["quotes"].items()})',
'''        totals.update({f"{group}_bad_ids":result["bad_ids"],
                       f"{group}_candidate_unapplied":result["candidate_checks_unapplied"],
                       f"{group}_condition_unapplied":result["condition_checks_unapplied"],
                       f"{group}_claims_missing":result["claims"].get("无返回依据",0)})''')
s=s.replace('|输出上限|结束原因|错误|','|输出上限|推理强度|结束原因|错误|')
s=s.replace('|---|---|---|---|---:|---:|---:|---:|---:|---|---|','|---|---|---|---|---:|---:|---:|---:|---:|---|---|---|')
s=s.replace('row["request"]["max_tokens"],row["finish_reason"],row["error"]','row["request"]["max_tokens"],row["request"]["reasoning_effort"],row["finish_reason"],row["error"]')
s=s.replace('cfg=load(code/"config_v2_sw.json")','''cfg=load(code/"config_v3.json")
    if (cfg["reasoning_effort"],cfg["model"],cfg["temperature"],cfg["max_tokens"],cfg["whole_max_tokens"]) != (
        "medium","gpt-oss-120b",0,16384,32768
    ):
        raise ValueError("v3 live-run settings differ from the requested configuration")''')
s=s.replace('prompts={**read_prompts(code),"W":(code/"prompt_v2_W.txt").read_text(encoding="utf-8")}', 
'''prompts=read_prompts(code)
    if prompt_hashes(prompts)!=load(code/"PROMPT_HASHES.json"):
        raise ValueError("v3 prompt text does not match the task attachment")''')
i=s.index('        if group=="S":\n',s.index('    def chain(job):'))
j=s.index('        names=',i)
s=s[:i]+'''        def progress(phase,stage,attempts,error):
            print(encode({"group":group,"query":q,"run":run,"phase":phase,
                          "stage":stage,"attempts":attempts,"error":error}),flush=True)
        result=run_case(data[q],cond[q],prompts,cfg,path,group,progress)
'''+s[j:]
Path("run_v3_batch.py").write_text(s,encoding="utf-8",newline="\n")
job=(previous/"extract_sw.sbatch").read_text(encoding="utf-8")
job=job.replace("--job-name=chain-extract-sw","--job-name=chain-extract-v3").replace("run_sw_batch.py","run_v3_batch.py")
Path("extract_v3.sbatch").write_text(job,encoding="utf-8",newline="\n")
