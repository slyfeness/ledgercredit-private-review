from pathlib import Path
p=Path("speed.py")
s=p.read_text(encoding="utf-8")
s=s.replace('("low",32,32)','("high",32,32)')
s=s.replace('{**original,"reasoning_effort":"low"}','{**original,"reasoning_effort":effort}')
s=s.replace('''        if response.status!=200:
            row["error"]=f"http_{response.status}"
        else:
            parsed=json.loads(response.read())''',
'''        raw=response.read().decode("utf-8",errors="replace")
        if effort=="high":
            row["raw_response"]=raw
        if response.status!=200:
            row["error"]=f"http_{response.status}"
        else:
            parsed=json.loads(raw)''')
s=s.replace('replay(url,*entry,effort,start+240)','replay(url,*entry,effort,start+(720 if effort=="high" else 240))')
s=s.replace('''"request_seconds":med([r["elapsed"] for r in usable]),"request_tokens":med([r["output_tokens"] for r in usable]),''',
''' "request_seconds":med([r["elapsed"] for r in usable]),"request_tokens":med([r["output_tokens"] for r in usable]),
            "length_finishes":sum(r["finish_reason"]=="length" for r in usable),''')
s=s.replace('low 只改推理强度。','high 只改推理强度。')
s=s.replace('''"|配置|推理强度|并发|成功/请求|单请求 token/s 中位数|总 token/s|耗时中位数（秒）|输出 token 中位数|总输出 token|墙钟（秒）|",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"''',
''' "|配置|推理强度|并发|成功/请求|单请求 token/s 中位数|总 token/s|耗时中位数（秒）|输出 token 中位数|长度截断|总输出 token|墙钟（秒）|",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"''')
s=s.replace('fmt(row["request_tokens"]),row["output_tokens"]','fmt(row["request_tokens"]),row["length_finishes"],row["output_tokens"]')
s=s.replace('在 TP4 上测 low。','在 TP4 上以并发 32 测 high。')
s=s.replace('''        if failed:
            out.append''','''        if row["effort"]=="high":
            out.append("- high 的原始服务端响应保存于 HIGH_RAW.jsonl。")
        if failed:
            out.append''')
s=s.replace('''        (work/"SPEED_RECEIPT.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")''',
'''        if effort=="high":
            (work/"HIGH_RAW.jsonl").write_text(
                "\\n".join(json.dumps(r,ensure_ascii=False) for r in row["rows"])+"\\n",encoding="utf-8")
        audit=[{**r,"rows":[{k:v for k,v in x.items() if k!="raw_response"} for x in r["rows"]]} for r in results]
        (work/"SPEED_RECEIPT.json").write_text(json.dumps(audit,indent=2)+"\\n",encoding="utf-8")''')
# This cleanup normalizes the pre-existing receipt block if the literal contains an escaped newline.
if 'HIGH_RAW.jsonl").write_text' not in s:
    start=s.index('        (work/"SPEED_RECEIPT.json").write_text')
    stop=s.index('        print(',start)
    s=s[:start]+'''        if effort=="high":
            (work/"HIGH_RAW.jsonl").write_text(
                "\\n".join(json.dumps(r,ensure_ascii=False) for r in row["rows"])+"\\n",encoding="utf-8")
        audit=[{**r,"rows":[{k:v for k,v in x.items() if k!="raw_response"} for x in r["rows"]]} for r in results]
        (work/"SPEED_RECEIPT.json").write_text(json.dumps(audit,indent=2)+"\\n",encoding="utf-8")
'''+s[stop:]
p.write_text(s,encoding="utf-8",newline="\n")
