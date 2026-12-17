"""Run on the allocation from the experiment root. Read existing data, never call a model."""
from pathlib import Path
from collections import Counter
from statistics import median
import json, re, os, hashlib, ast
root=Path.cwd()
f=Path('cases/fast/master-v1/bench/01-projection/CW-GRPO-4B/attempt-2')/'judge-events.jsonl'
records=[json.loads(l) for l in f.read_text().splitlines()]
rows=records[:174]
seen=[(i,k,t,a['response'],a['response']['choices'][0]['message']) for i,t in enumerate(rows,1) for k,a in enumerate(t['attempts'],1) if 'response' in a]
empty=[x for x in seen if not x[-1]['content']]
def check(text):
 if not isinstance(text,str):return 'missing'
 match=re.search(r"```json(.*)```",text,re.DOTALL)
 if not match:
  try:d=json.loads(text)
  except Exception:d=None
  return 'unfenced:bare' if d is not None else 'unfenced:other'
 try:obj=json.loads(match.group(1).strip())
 except json.JSONDecodeError as e:return 'invalid:'+e.msg
 try:vals=obj['retrieval_reward'],obj['thinking_reward'],obj['analysis']
 except Exception:return 'keys'
 return 'success'
def reasoning(m):
 return m.get('reasoning') or m.get('reasoning_content') or ''
def blocks(text):
 return re.findall(r'```json(.*?)```',text,re.S)
def stats(s):
 return [min(s),median(s),max(s),round(sum(s)/len(s),2)]
bad=[a for a in seen if check(a[-1]['content']) not in ('success','missing')]
from tokenizers import Tokenizer
tok=Tokenizer.from_file(os.environ['b']+'/models/Qwen3.8-27B/tokenizer.json')
def length(x):
 return len(tok.encode(x,add_special_tokens=False).ids)
def surplus(a):
 i,k,t,r,m=a
 return r['usage']['completion_tokens']-length(reasoning(m))-length(m['content'] or '')
def cnts(a):
 return Counter(surplus(x) for x in a).most_common(6)
import contextlib,io
from types import SimpleNamespace
z=Path(os.environ["b"])/"envs/successful_phase05_20261007/lib/python3.11/site-packages/vllm"
src=z/"reasoning/qwen3_reasoning_parser.py"
cw=root/"work/CW-GRPO/verl/workers/reward_manager/llm_judge.py"
def getfn(path,key):
 fn,=[n for n in ast.walk(ast.parse(path.read_text())) if isinstance(n,ast.FunctionDef) and n.name==key]
 fn.decorator_list=[]
 d={"re":re,"json":json}
 exec(compile("from __future__ import annotations\n"+ast.unparse(fn),str(path),"exec"),d)
 return d[key]
extract=getfn(src,"extract_reasoning")
parse=getfn(cw,"_parse_round_response")
def verdict(s):
 with contextlib.redirect_stdout(io.StringIO()):
  try:return "ok" if parse(s) is not None else "none"
  except TypeError:return "typeerror"
def marker_test():
 ret=[]
 for thinking in (True,False):
  parser=SimpleNamespace(start_token="<think>",end_token="</think>",thinking_enabled=thinking)
  for label in ("plain","<think>","<think>...</think>"):
   obj={"analysis":"synthetic "+label+" text","thinking_reward":1,"retrieval_reward":1}
   body="```json\n"+json.dumps(obj)+"\n```"
   assert verdict(body)=="ok"
   sample=("dummy</think>\n\n" if thinking else "")+body
   rr,cc=extract(parser,sample,request=None)
   ret.append(dict(thinking=thinking,quoted_marker=label,content_present=bool(cc),accepted=verdict(cc)=="ok",suffix_only=bool(rr and rr.endswith("```") and "{" not in rr)))
 return ret
out=root/'staging/master_plan_v1/CW_JUDGE_AUDIT'
out.mkdir(exist_ok=True)
assert len(rows)==174 and len(seen)==196 and len(empty)==17 and len(bad)==9
assert all(len(e['attempts'])==sum(1 for a in e['attempts'] if 'response' in a) for e in rows)
assert all(x[-1]["content"] is None and x[-1].get("reasoning") for x in empty)
assert all(not x[3]['choices'][0].get("token_ids") and not x[3]['choices'][0].get("logprobs") for x in empty)
assert all(x[3]['choices'][0]['finish_reason']=='stop' for x in empty+bad)
tags=Counter(verdict(m["content"]) for *_,m in seen)
assert tags==Counter(ok=170,none=9,typeerror=17)
def detail(x):
 i,k,t,r,m=x
 s=m["content"]
 rr=reasoning(m)
 base=dict(completed_score_line=i,attempt=k,completion_tokens=r["usage"]["completion_tokens"],finish=r["choices"][0]["finish_reason"],score_final_fallback=t["fallback_zero"])
 if s is None:
  suffix=r'"thinking_reward"\s*:\s*[01]\s*,\s*"retrieval_reward"\s*:\s*[01]\s*}\s*```\s*$'
  assert not blocks(rr) and "```json" not in rr and "{" not in rr and rr.count("}")==1
  assert rr.count("```")==1 and re.search(suffix,rr) and '"analysis"' not in rr
  assert verdict(rr)=="none" and "</think>" not in rr
  return dict(**base,status="null_content",reasoning_chars=len(rr),complete_json_blocks=0,
              score_fields_and_closing_fence=True,raw_think_closure="unobservable",
              completion_minus_reencoded_reasoning=surplus(x))
 if blocks(s):
  assert len(blocks(s))==1 and check(s)=="invalid:Extra data"
  b=blocks(s)[0].strip()
  assert b.startswith('"analysis"') and "{" not in b and b.endswith("}")
  why="invalid_json_missing_open_brace"
 elif not s.strip():why="no_fence_whitespace"
 elif re.fullmatch(r'\s*<tool_call>\s*\{[^\n]+\}\s*',s):why="no_fence_tool_fragment"
 else:
  begin=s.index('{"analysis"')
  obj=json.loads(s[begin:])
  assert all(k in obj for k in ("analysis","thinking_reward","retrieval_reward"))
  why="no_fence_mixed_text_json_tail"
 return dict(**base,status=why,content_chars=len(s))
issues=[detail(x) for x in sorted(empty+bad,key=lambda x:x[:2])]
src_log=root/'logs/judge-before-1797479495.raw'
log=src_log.read_text(errors='replace')
assert "'reasoning_parser': 'qwen3'" in log and '0.19.1' in log
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
meta=dict(scored=len(rows),attempts=len(seen),completed_in_source=len(records),source_sha256=sha(f),
          judge_sha256=sha(cw),reasoning_parser_sha256=sha(src),original_parse=tags,
          scoring_tasks_with_null=len(set(x[0] for x in empty)),final_fallback_count=sum(x["fallback_zero"] for x in rows),
          failed_attempt_details=issues,synthetic_nonstream_parser=marker_test(),
          failed_attempt_counts=Counter(t['status'] for t in issues))
print(meta['failed_attempt_counts'])
(out/'STATS.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
