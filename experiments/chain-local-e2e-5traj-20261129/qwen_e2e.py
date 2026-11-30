"""Local-only, whole-trajectory Qwen comparison using the frozen DeepSeek prompt."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, Request, build_opener

ALIASES=tuple(f"recall_{n:02d}" for n in (3,4,5,9,10))
MAX_CONTEXT=65536
THINKING={"enable_thinking":True}
MODELS={
    "QWEN27B":("Qwen3.5-27B","Qwen3.5-27B"),
    "QWEN397B":("Qwen3.5-397B-A17B-GPTQ-Int4",
                "Qwen3.5-397B-A17B-GPTQ-Int4--modelscope-ff0ea7b12c6367b392e3a963ac8ba7b1071e82fc"),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    part=path.with_suffix(path.suffix+".part")
    part.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    part.replace(path)


def inputs(raw, prompt_file, index_file):
    prompt=read(prompt_file)
    manifest=read(index_file)
    assert tuple(manifest)==ALIASES
    result={}
    for alias in ALIASES:
        md, source=(raw/f"{alias}.{kind}" for kind in ("md","json"))
        assert (digest(md),digest(source))==(manifest[alias]["md_sha256"],manifest[alias]["json_sha256"]),alias
        origin=read(source)
        size=len(origin["steps"])
        assert [x["step"] for x in origin["steps"]]==list(range(1,size+1))
        assert size==manifest[alias]["steps"]
        result[alias]=(size,[{"role":"system","content":prompt["system"]},{"role":"user",
            "content":prompt["user"].format(expected_steps=size,prompt_text=md.read_text(encoding="utf8"))}])
    assert sum(n for n,_ in result.values())==78 and len(prompt["valid_mechanisms"])==11
    return result, frozenset(prompt["valid_mechanisms"])


def cap(tokens):
    budget=min(24576,MAX_CONTEXT-tokens-512)
    if budget<=0:
        raise ValueError("Whole-trajectory input exceeds context after the 512-token margin.")
    return budget


def save_preflight(raw, prompt, manifest, models, output):
    from importlib.metadata import version
    from transformers import AutoTokenizer
    assert version("vllm")=="0.19.1",version("vllm")
    assert os.environ["HF_HUB_OFFLINE"]==os.environ["TRANSFORMERS_OFFLINE"]=="1"
    cases,_=inputs(raw,prompt,manifest)
    result={"vllm":version("vllm"),"context":MAX_CONTEXT,"cases":{}}
    for prefix,(name,folder) in MODELS.items():
        locator=models/folder
        for filename in ("config.json","tokenizer_config.json"):
            assert (locator/filename).is_file()
        tokenizer=AutoTokenizer.from_pretrained(locator,local_files_only=True,trust_remote_code=False)
        counts={}
        for alias,(steps,messages) in cases.items():
            encoded=tokenizer.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,**THINKING)
            ids=encoded["input_ids"] if hasattr(encoded,"keys") else encoded
            count=len(ids)
            counts[alias]={"steps":steps,"prompt_tokens":count,"max_tokens":cap(count)}
        result["cases"][prefix]={"model":name,"config_sha256":digest(locator/"config.json"),"requests":counts}
    write(output,result)


def http(endpoint, path, payload, timeout):
    url=urlsplit(endpoint)
    assert url.scheme=="http" and url.hostname=="127.0.0.1" and url.path=="/v1" and url.port
    request=Request(f"http://127.0.0.1:{url.port}{path}",
                    json.dumps(payload,ensure_ascii=False).encode("utf8"),{"Content-Type":"application/json"})
    with build_opener(ProxyHandler({})).open(request,timeout=timeout) as response:
        return json.load(response)


def tokenize(endpoint, model, messages):
    result=http(endpoint,"/tokenize",dict(model=model,messages=messages,add_generation_prompt=True,
                chat_template_kwargs=THINKING),60)
    return int(result["count"])


def parse(content, valid):
    match=re.search(r"\{[\s\S]*\}",content)
    assert match,"No JSON in content"
    parsed=json.loads(match.group(0))
    assert isinstance(parsed.get("steps"),list),"Missing steps list"
    for step in parsed["steps"]:
        step["mechanisms"]=[label for label in (step.get("mechanisms") or []) if label in valid]
    return parsed


def coverage(parsed, expected):
    steps=[int(st.get("step",i)) for i,st in enumerate((parsed or {}).get("steps",[]),1)]
    needed=set(range(1,expected+1))
    return dict(expected=expected, observed=len(steps),missing=sorted(needed-set(steps)),
                extra=sorted(set(steps)-needed),duplicates=len(steps)-len(set(steps)))


def complete(endpoint, model, alias, expected, messages, valid, output):
    start=monotonic()
    attempts=[]
    parsed=None
    last_usage={}
    last_finish=None
    last_reasoning=0
    prompt_tokens=tokenize(endpoint,model,messages)
    for i in range(4):
        tick=monotonic()
        budget=cap(prompt_tokens)
        att=dict(attempt=i+1,prompt_tokens=prompt_tokens,max_tokens=budget)
        payload=dict(model=model,messages=messages,max_tokens=budget,
                     temperature=.6,top_p=.95,chat_template_kwargs=THINKING)
        retry=False
        try:
            raw=http(endpoint,"/v1/chat/completions",payload,3600)
            choice=raw["choices"][0]
            message=choice["message"]
            last_finish=choice.get("finish_reason")
            last_reasoning=len(message.get("reasoning_content") or message.get("reasoning") or "")
            last_usage=raw.get("usage",{})
            content=message.get("content") or ""
            att.update(finish_reason=last_finish,reasoning_chars=last_reasoning,usage=last_usage,content=content)
            try:
                parsed=parse(content,valid)
            except (AssertionError,ValueError,TypeError,AttributeError) as error:
                att["error"]=type(error).__name__
                retry=True
        except HTTPError as error:
            body=error.read().decode("utf8",errors="replace")
            att.update(http_status=error.code,error=body)
            if error.code==400 and re.search(r"context length|max_model_len|input (?:length|tokens)|too many tokens",body,re.I):
                retry=True
                prompt_tokens=tokenize(endpoint,model,messages)
                exact=re.search(r"(?:your )?(?:request has|has|contains) ([\d,]+) input tokens",body,re.I)
                if exact:
                    prompt_tokens=int(exact.group(1).replace(",",""))
            else:
                retry=False
        except (OSError,ValueError,KeyError) as error:
            att["error"]=type(error).__name__
        att["elapsed"]=round(monotonic()-tick,2)
        attempts.append(att)
        if parsed is not None or not retry or i==3:
            break
        sleep(2*(i+1))
    result=dict(traj_id=f"blind/{alias}",model=model,elapsed=round(monotonic()-start,2),
                usage=last_usage,finish_reason=last_finish,reasoning_chars=last_reasoning,parsed=parsed,
                retries=len(attempts)-1,attempts=attempts,coverage=coverage(parsed,expected),
                sampling=dict(temperature=.6,top_p=.95,enable_thinking=True))
    write(output/f"{alias}.json",result)
    return result


def run(args):
    cases,valid=inputs(args.raw,args.prompt,args.manifest)
    args.output.mkdir(parents=True,exist_ok=True)
    name=MODELS[args.model][0]
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures={pool.submit(complete,args.endpoint[i%len(args.endpoint)],name,alias,n,ms,valid,args.output):alias
                 for i,(alias,(n,ms)) in enumerate(cases.items())}
        for f in as_completed(futures):
            alias=futures[f]
            try:
                r=f.result()
                print(f"{alias}: steps={r['coverage']['observed']}/{r['coverage']['expected']} "
                      f"retries={r['retries']} finish={r['finish_reason']} elapsed={r['elapsed']:.1f}s",flush=True)
            except (RuntimeError,AssertionError,ValueError,OSError,KeyError) as error:
                n=cases[alias][0]
                write(args.output/f"{alias}.json",dict(traj_id=f"blind/{alias}",model=name,elapsed=None,usage={},
                    finish_reason=None,reasoning_chars=None,parsed=None,retries=0,
                    coverage=coverage(None,n),error=type(error).__name__))
                print(f"{alias}: failed ({type(error).__name__})",flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="mode",required=True)
    for mode in ("preflight","run"):
        p=sub.add_parser(mode)
        for arg in ("raw","prompt","manifest","output"):
            p.add_argument(arg,type=Path)
        if mode=="preflight":
            p.add_argument("models",type=Path)
        else:
            p.add_argument("model",choices=tuple(MODELS))
            p.add_argument("endpoint",nargs="+")
    a=parser.parse_args()
    if a.mode=="preflight":
        save_preflight(a.raw,a.prompt,a.manifest,a.models,a.output)
    else:
        run(a)

