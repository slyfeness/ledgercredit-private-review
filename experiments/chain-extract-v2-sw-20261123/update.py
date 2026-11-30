from pathlib import Path
import json

base = Path("code")
p = base / "chain_extractor_v2.py"
s = p.read_text(encoding="utf-8")
a = s.index("def audit_quote(")
b = s.index("def verified_facts(", a)
s = s[:a] + '''def audit_quote(quote, source, fuzzy=False):
    wanted=normalize_return(quote) if isinstance(quote,str) else ""
    sources=(source,) if isinstance(source,str) else source
    if not wanted or not sources:
        return {"status":"reject","match_fraction":0.0}
    texts=[normalize_return(text) for text in sources]
    if any(wanted in text for text in texts):
        return {"status":"pass","match_fraction":1.0}
    rate=max(SequenceMatcher(None,wanted,text,autojunk=False).find_longest_match().size
             for text in texts)/len(wanted) if fuzzy else 0.0
    return {"status":"flag" if rate>=0.8 else "reject","match_fraction":rate}

''' + s[b:]
s = s.replace("def judge(folder,key,prompt,payload,cfg,post=None,max_retries=3):", 
              "def judge(folder,key,prompt,payload,cfg,post=None,max_retries=3,extended_max_tokens=None):")
s = s.replace("    for i in range(1,max_retries+2):\n        path=folder/f", 
              "    i=1\n    expanded=False\n    while True:\n        path=folder/f")
s = s.replace('''                    content=message.get("content")
                    parsed=json.loads(content)''', '''                    content=message.get("content")
                    if extended_max_tokens is not None and finish=="length":
                        error="output_length_limit"
                    else:
                        parsed=json.loads(content)''')
s = s.replace('''        if row["error"]!="json_parse_failed" or i==max_retries+1:
            return row["parsed"],row["error"],attempts''',
              '''        if row["error"]=="output_length_limit" and not expanded:
            body=request_body(prompt,payload,{**cfg,"max_tokens":extended_max_tokens})
            expanded=True
        elif row["error"]!="json_parse_failed" or expanded or i==max_retries+1:
            return row["parsed"],row["error"],attempts
        i+=1''')
s = s.replace('''            lines.append("  - 本步请求失败，沿用上一步状态。")''',
              '''            message="本步缺少可对应的输出" if "step_missing" in s["errors"] else "本步请求失败"
            lines.append(f"  - {message}，沿用上一步状态。")''')
s = s.replace("def run_chain(data,conditions,prompts,cfg,out,progress=None):",
              "def run_chain(data,conditions,prompts,cfg,out,progress=None,*,whole=None):")
s = s.replace('''    cache.mkdir(exist_ok=True)
    identity(cache/"identity.sha256",{"data":data,"conditions":conditions,"prompts":prompts,
                                     "config":{k:v for k,v in cfg.items() if k!="url"}})''',
              '''    if whole is None:
        cache.mkdir(exist_ok=True)
        identity(cache/"identity.sha256",{"data":data,"conditions":conditions,"prompts":prompts,
                                         "config":{k:v for k,v in cfg.items() if k!="url"}})''')
s = s.replace('''    def request(phase,stage,payload):
        v,error,a=judge''', '''    def request(phase,stage,payload):
        if whole is not None:
            if phase in ("S","F"):
                return obj(whole["start" if phase=="S" else "final"]),None
            return whole["steps"].get(stage,{}),None if stage in whole["steps"] else "step_missing"
        v,error,a=judge''')
s = s.replace('''{**common,"state":state,"thinking_before_first_call":start_thought}''',
              '''{**common,"thinking_before_first_call":start_thought}''')
s = s.replace('''checked_items(start,"candidates",start_thought,"S")''',
              '''checked_items(start,"candidates",start_thought,"S",True)''')
s = s.replace('''checked_text(start,"plan","plan_quote",start_thought,"S")''',
              '''checked_text(start,"plan","plan_quote",start_thought,"S",True)''')
s = s.replace('''        terminal["formal_answer"] if terminal["formal_answer"]!="未交卷" else terminal["thinking"],"F")''',
              '''        (terminal["thinking"],terminal["formal_answer"]) if terminal["formal_answer"]!="未交卷"
        else terminal["thinking"],"F",True)''')
s = s.replace('''    jsonl(out/"RAW.jsonl",logs)
    jsonl(out/"VERIFY.jsonl",checks)''',
              '''    if whole is None:
        jsonl(out/"RAW.jsonl",logs)
    jsonl(out/"VERIFY.jsonl",checks)''')
p.write_text(s,encoding="utf-8",newline="\n")

attachment = Path("C:/Users/24413/.codex/attachments/76bf9350-507d-470f-bdee-5cfdf6d1e65c/已粘贴的文本.txt")
request = attachment.read_text(encoding="utf-8")
markers=["【C 拆条件】","【S 起点】","【A 动作与返回】","【B 结论与状态】","【F 终点】","【W 整条读取】","## 设置"]
previous=Path("C:/Users/24413/.codex/chain-extract-v2-20261123/code")
for name, start, end in zip("CSABFW", markers,markers[1:]):
    prompt=request.split(start+"\n",1)[1].split("\n\n"+end,1)[0]
    if name!="W":
        prior=(previous/f"prompt_v2_{name}.txt").read_text(encoding="utf-8")
        assert prompt==prior.rstrip("\n"),name
        prompt=prior
    (base/f"prompt_v2_{name}.txt").write_text(prompt,encoding="utf-8",newline="\n")
cfg=json.loads((previous/"config_v2.json").read_bytes())
cfg.update(reasoning_effort="medium",whole_max_tokens=32768)
(base/"config_v2_sw.json").write_text(json.dumps(cfg,indent=2)+"\n",encoding="utf-8")
