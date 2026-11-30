from pathlib import Path
from hashlib import sha256
import json

base=Path("code")
p=base/"chain_extractor_v3.py"
s=Path("C:/Users/24413/.codex/chain-extract-v4-20261123/code/chain_extractor_v3.py").read_text(encoding="utf-8")
s=s.replace('def apply_state(answer, initial, ids, cite, allowed, phase):',
            'def apply_state(answer, initial, ids, cite, allowed, phase, *, block_main=False):')
s=s.replace('''            if eligible and (op != "新增" or match_text(name) not in names):''',
'''            if field=="main_candidate" and block_main:
                audit["blocked_by_checking_object"]=True
                continue
            if eligible and (op != "新增" or match_text(name) not in names):''')
a=s.index('    identity(cache / "identity.sha256"')
b=s.index('    prepare_case=',a)
s=s[:a]+'''    answer_type=getattr(protocol,"answer_type",None)
    fingerprint={"input":data,"conditions":conditions,"group":group,"prompts":prompts,
                 "config":{k:v for k,v in cfg.items() if k!="url"}}
    if answer_type is not None:
        fingerprint["answer_type"]=answer_type
    identity(cache / "identity.sha256", fingerprint)
'''+s[b:]
s=s.replace('    common = {"question": data["question"], "conditions": conditions}',
'''    common = {"question": data["question"], "conditions": conditions}
    if answer_type is not None:
        common["所问对象类型"]=answer_type''')
s=s.replace('''            corpus.extend(step["snippets"])''',
'''            corpus.extend(step["snippets"])
            if answer_type is not None:
                protocol.observe(step)''')
s=s.replace('''            claims.extend(rows)
            if not (a_error or b_error):
                state=apply_state(b,state,ids,cite_b,following,"B")''',
'''            claims.extend(rows)
            checking=(protocol.checking_object(b,cite_b,following) if answer_type is not None else {})
            conflict=bool(checking.get("checking_object_candidate_conflict"))
            if not (a_error or b_error):
                state=apply_state(b,state,ids,cite_b,following,"B",block_main=conflict)''')
s=s.replace('''            save_state("call",i,a_error or b_error)
            if followup''',
'''            save_state("call",i,a_error or b_error)
            states[-1].update(checking)
            if followup''')
s=s.replace('''            text.extend([f'- 结论：{citations_line(b.get("conclusion"),resultrefs)}',*unsupported_lines(rows),
                         "- 状态："+(state_line(state) if state!=before else "无变化")])''',
'''            shown_state=(protocol.state_line(state,checking.get("checking_object")) if answer_type is not None
                         else state_line(state) if state!=before else "无变化")
            text.extend([f'- 结论：{citations_line(b.get("conclusion"),resultrefs)}',*unsupported_lines(rows),
                         "- 状态："+shown_state])''')
s=s.replace('''    return result


def main():''',
'''    if answer_type is not None:
        result.update(candidate_conflicts=sum(bool(row.get("checking_object_candidate_conflict")) for row in states),
                      final_candidates=len(state["candidates"]))
    return result


def main():''')
p.write_text(s,encoding="utf-8",newline="\n")
task=Path("C:/Users/24413/.codex/attachments/1ff22b2b-c7d4-44be-901d-c6b913b19deb/已粘贴的文本.txt").read_text(encoding="utf-8")
markers=["【C 拆条件】","【S 起点】","【A1 动作】（与 v4 相同）","【A2 返回】（与 v4 相同）",
         "【B 结论与状态】","【F 终点】","## 设置"]
hashes={}
for key,start,end in zip(("C","S","A1","A2","B","F"),markers,markers[1:]):
    raw=task.split(start+"\n",1)[1].split("\n\n"+end,1)[0].encode("utf-8")
    if key in ("A1","A2"):
        assert (base/f"prompt_v4_{key}.txt").read_bytes()==raw,key
    (base/f"prompt_v5_{key}.txt").write_bytes(raw)
    hashes[key]=sha256(raw).hexdigest()
Path("PROMPT_HASHES.json").write_text(json.dumps(hashes,indent=2)+"\n",encoding="ascii")
cfg=json.loads((base/"config_v4.json").read_bytes())
(base/"config_v5.json").write_text(json.dumps(cfg,indent=2)+"\n",encoding="utf-8")
