from pathlib import Path

p=Path("verify_v5.py")
s=(Path("C:/Users/24413/.codex/chain-extract-v4-20261123")/"verify_v4.py").read_text(encoding="utf-8")
s=s.replace('from chain_extractor_v4 import check_claim, missing_checks, prepare_numbered, v4_prompts, whole_payload',
'''from chain_extractor_v4 import missing_checks, prepare_numbered
from chain_extractor_v5 import V5Protocol, check_conditions, read_prompts''')
s=s.replace('from publish_v4 import RESULT_FILES','from publish_v5 import RESULT_FILES')
s=s.replace('Path("code/config_v4.json")','Path("code/config_v5.json")')
s=s.replace('prompts=v4_prompts(Path("code"))','prompts=read_prompts(Path("code"))')
a=s.index('    cond_file=')
b=s.index('    assert [c',a)
s=s[:a]+'''    rows=jsonl(ROOT/"CONDITIONS.jsonl")
'''+s[b:]
a=s.index('        conditions=r["conditions"]')
b=s.index('            first,steps,last,answer,terminal=',a)
s=s[:a]+'''        current={"question":question}
        previous_type=None
        assert len(r["attempts"]) in (1,2)
        for attempt in r["attempts"]:
            reply=attempt["receipt"]
            receipt(reply,"C",current)
            totals["condition_requests"]+=1
            kind=obj(attempt["output"]).get("answer_type")
            if isinstance(kind,str) and kind.strip():
                previous_type=kind.strip()
            current={"question":question,"previous_validation_errors":attempt["validation"]["reasons"]}
            if previous_type:
                current["所问对象类型"]=previous_type
        assert r["validation"]==check_conditions(question,r)
        totals["condition_retries"]+=r["retried"]
        totals["condition_fallbacks"]+=r["sentence_fallback"]
        conditions=r["conditions"]
        ids=[x["id"] for x in conditions]
        assert r["answer_type"].strip()
        common={"question":question,"conditions":conditions,"所问对象类型":r["answer_type"]}
        for group in ("S",):
'''+s[b:]
a=s.index('                if group=="W":')
b=s.index('                assert [row["stage"]',a)
s=s[:a]+s[b:]
s=s.replace('                allowed={("S",0):scope(first),("F",final_number):final_scope}',
'''                allowed={("S",0):scope(first),("F",final_number):final_scope}
                proto=V5Protocol(r["answer_type"])
                seen_docids={}
                checker_history=set()
                for st in states:
                    value=st.get("checking_object")
                    if value:
                        checker_history.add(" ".join(value.casefold().split()))
                    conflict=st.get("checking_object_candidate_conflict")
                    if conflict:
                        assert " ".join(conflict.casefold().split()) in checker_history
                        totals["checking_object_conflicts"]+=1
                stats["final_candidates"]=len(states[-1]["state"]["candidates"])''')
s=s.replace('                    corpus.extend(s["snippets"])','''                    corpus.extend(s["snippets"])
                    proto.observe(s)
                    seen_docids[("B",i)]=proto.docids.copy()''')
s=s.replace('                corpora[("F",final_number)]=corpus','''                corpora[("F",final_number)]=corpus
                seen_docids[("F",final_number)]=proto.docids.copy()''')
s=s.replace('                    assert not cite["applied"] or cite["valid_ids"]',
'''                    assert not cite["applied"] or cite["valid_ids"]
                    if cite.get("blocked_by_checking_object"):
                        assert not cite["applied"] and cite["field"]=="main_candidate"''')
s=s.replace('                    assert claim=={"phase":key[0],"step":key[1],**check_claim(claim["claim"],refs,question,corpora[key])}',
'''                    proto.docids=seen_docids[key]
                    assert claim=={"phase":key[0],"step":key[1],
                                  **proto.check_claim(claim["claim"],refs,question,corpora[key])}''')
s=s.replace('                if group=="W":\n                    continue\n','')
s=s.replace('assert len(results)==32','assert len(results)==16')
p.write_text(s,encoding="utf-8",newline="\n")

from publish_v5 import RESULT_FILES
target=Path("C:/Users/24413/.codex/chain-extract-v5-20261123")
lines=[]
for f in sorted(RESULT_FILES):
    (target/"results"/f).parent.mkdir(parents=True,exist_ok=True)
    lines.append(f'get "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-extract-v5.mwKWEw/delivery/{f}" "{target.as_posix()}/results/{f}"')
lines.append(f'get "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-extract-v5.mwKWEw/RESULT_HASHES.json" "{target.as_posix()}/RESULT_HASHES.json"')
Path("get-v5.sftp").write_text("\n".join(lines)+"\n",encoding="utf-8",newline="\n")
