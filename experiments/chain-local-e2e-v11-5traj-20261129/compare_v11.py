"""Compare whole-trajectory labels and screen each got field against its own returns."""
import csv
from pathlib import Path
import re
import sys

from build_v11_inputs import ALIASES, AUDIT, BASE, ROOT, digest, normalized, read, write

sys.path.append(str(BASE))
from compare_5traj import direct, markdown, rates, role, score, stats
from prepare_e2e import SCRATCH

LABELS = ('原地打转','重复核实')
MISSED = '该交没交'
NUMBERS = re.compile(r'(?<![A-Za-z0-9])\d+(?:[.,]\d+)*(?![A-Za-z0-9])')
CAPITAL = r"(?:[A-Z][a-zA-Z]+(?:[’'-][A-Za-z]+)*|[A-Z]{2,})"
PROPER = re.compile(rf'\b{CAPITAL}(?:(?:\s+(?:of|the|and|in|de|for|on|a|la))?\s+[A-Za-z]*{CAPITAL})*\b')
HEADERS = {'Wikipedia','Article','Source','Doc','Document','Search','The','No','None','Found','Open'}


def labels(path, keys, original=False):
    values = {key:set() for key in keys}
    for row in csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines(), delimiter='\t'):
        key = row['trajectory'], int(row['step'])
        if key in values:
            if original:
                values[key].add(row['mechanism'].strip())
            else:
                values[key].update(name for name in row['mechanisms'].split('、') if name)
    return values


def alignment(keys, truth, pred):
    result = {}
    for alias,n in keys:
        key = (alias,n)
        if key not in pred or pred[key] == truth[key]:
            continue
        here = pred[key]
        item = []
        for step in (n-1,n+1):
            near = truth.get((alias,step))
            if near is None:
                continue
            exact = here == near
            role_shift = role(here) != role(truth[key]) and role(here) == role(near)
            if exact or role_shift:
                item.append(dict(neighbor=step, mechanism_match=exact, role_match=role_shift))
        if item:
            result[f'{alias}/s{n}'] = item
    return result


def new_doc_errors(keys, truth, pred, meta):
    buckets = {k:[] for k in ('any_new_document','all_new_or_new_open','first_step')}
    for alias,step in keys:
        key = (alias,step)
        extra = sorted(set(LABELS) & (pred.get(key,set()) - truth[key]))
        if not extra:
            continue
        info = meta[alias]['steps'][step-1]
        tests = (info['has_new_doc'],info['all_docs_new'] or info['is_new_open'],step==1)
        for bucket, flag in zip(buckets, tests, strict=True):
            if flag:
                buckets[bucket].append(dict(alias=alias,step=step,labels=extra))
    return buckets


def got_flags(data, meta):
    flags = []
    for alias, entry in data.items():
        for item in (entry.get('parsed') or {}).get('steps', []):
            step = int(item['step'])
            got = item.get('got') or ''
            if step < 1 or step > len(meta[alias]['steps']):
                continue
            docs = meta[alias]['steps'][step-1]['docs']
            haystacks = [normalized(' '.join((d.get('title',''),d.get('text','')))) for d in docs]
            numbers = NUMBERS.findall(got)
            names = [word for word in PROPER.findall(got) if word not in HEADERS]
            for kind, tokens in (('numeric',numbers),('proper_name_candidate',names)):
                for token in dict.fromkeys(tokens):
                    probe = normalized(token)
                    if kind == 'numeric':
                        regex = re.compile(r'(?<!\d)'+re.escape(probe)+r'(?!\d)')
                        present = any(regex.search(text) for text in haystacks)
                    else:
                        present = any(probe in text for text in haystacks)
                    if not present:
                        flags.append(dict(alias=alias,step=step,kind=kind,token=token))
    return flags


def percent(value):
    return 'N/A' if value is None else f'{100*value:.1f}%'


def rate(result):
    return f'{result["ok"]}/{result["steps"]} ({percent(result["ok"]/result["steps"])})'


def main():
    for line in (ROOT/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        sha, name = line.split('  ',1)
        assert digest(ROOT/name) == sha, name
    manifest = read(ROOT/'INPUT_SHA256_V11.json')
    meta = read(ROOT/'INPUTS_V11_META.json')
    mechanisms = read(ROOT/'PROMPT_V11.json')['valid_mechanisms']
    seal = ROOT/'CLAUDE_REJUDGED_5TRAJ.tsv'
    keys = [(alias,s) for alias in ALIASES for s in range(1,manifest[alias]['steps']+1)]
    truth = labels(seal, keys)
    original = labels(AUDIT/'holdout10_blind_recall'/'claude_blind_labels.tsv',keys,original=True)
    borderline = [row for row in csv.DictReader(seal.read_text(encoding='utf-8').splitlines(),delimiter='\t')
                  if row['uncertain'] == 'True']
    folders = {'27B v1':(BASE/'QWEN27B',''), '27B v1.1':(ROOT/'QWEN27B_V11',''),
               'DeepSeek v1':(SCRATCH/'deepseek_chains_deepseek-reasoner','blind_'),
               'DeepSeek v1.1':(ROOT/'DEEPSEEK_V11',''),
               '397B v1':(BASE/'QWEN397B' if (BASE/'QWEN397B').is_dir() else ROOT/'V1_397B_RECEIPTS','')}
    outputs = {'27B v1.1':'QWEN27B_V11_5TRAJ_CHAINS.md','DeepSeek v1.1':'DEEPSEEK_V11_5TRAJ_CHAINS.md'}
    methods, missing, failed = {}, [], {}
    for name,(folder,prefix) in folders.items():
        paths = {alias:folder/f'{prefix}{alias}.json' for alias in ALIASES}
        if not all(p.is_file() for p in paths.values()):
            missing.append(name)
            continue
        predicted, data, parsed = direct(paths)
        if not parsed:
            failed[name] = stats(data,manifest)
            continue
        if name in outputs:
            (ROOT/outputs[name]).write_text(markdown(name,data),encoding='utf-8',newline='\n')
        missed = rates(keys,truth,predicted,[MISSED])
        per = {alias:score([k for k in keys if k[0]==alias],truth,predicted,mechanisms) for alias in ALIASES}
        methods[name] = dict(rejudged=score(keys,truth,predicted,mechanisms),
                             original=score(keys,original,predicted,mechanisms), per_trajectory=per,
                             off_by_one=alignment(keys,truth,predicted), new_doc_errors=new_doc_errors(keys,truth,predicted,meta),
                             missed_submit=missed, missed_submit_predicted=[f'{a}/s{s}' for a,s in keys if MISSED in predicted.get((a,s),set())],
                             got_flags=got_flags(data,meta), performance=stats(data,manifest),
                             per_run={a:{k:v.get(k) for k in ('elapsed','usage','retries','finish_reason','reasoning_chars','returned_model')}
                                      for a,v in data.items()})
    restore = read(ROOT/'RESTORE_SMOKE.json') if (ROOT/'RESTORE_SMOKE.json').is_file() else None
    if restore:
        assert restore['expected']==restore['passed']==4
        assert {item['port'] for item in restore['checks']}=={35223,34003,58405,38875}
    handoff = read(ROOT/'V1_HANDOFF.json') if (ROOT/'V1_HANDOFF.json').is_file() else None
    resident = read(ROOT/'RESIDENT_ATTACH_SMOKE.json') if (ROOT/'RESIDENT_ATTACH_SMOKE.json').is_file() else None
    if resident:
        assert resident['gpus']==4 and resident['active_compute_processes']==0 and resident['shared_lock_test']=='passed'
    header = ['# e2e v1.1 五条轨迹对照','',
              '固定 5 条 78 步。Claude 重判为主基准，带问号的边界步按表中主标签计入，括号内候选标签单列。',
              '串步指本步标签有分歧，同时与相邻步机制集合全等，或本步角色有分歧且预测角色吻合相邻步。该指标用于定位，需逐步确认。',
              '新文档三档均只计 Claude 重判不含该标签的预测。`got` 字符串检查是待复核线索，可能命中译名、同义写法或文档格式差异。','']
    if missing:
        header.extend(['待齐回执的比较组为 '+ '、'.join(missing)+'。',''])
    for name, r in failed.items():
        header.extend([f'{name} 无可解析结果（有效 JSON {r["valid_json"]}/5，缺 {r["missing_steps"]} 步），角色与机制指标留空。',''])
        if name == '397B v1':
            header.extend(['详见 [397B 运行回执](V1_397B_FAILURE.md)。',''])
    if 'DeepSeek v1.1' in methods:
        backends = {x['returned_model'] for x in methods['DeepSeek v1.1']['per_run'].values() if x['returned_model']}
        if backends:
            header.extend(['DeepSeek v1.1 按指令请求 `deepseek-reasoner`，官方响应的模型名为 '
                           + '、'.join(f'`{x}`' for x in sorted(backends))+
                           '。v1 缓存只保留请求名，无法验证两轮后端版本完全相同。',''])
    header.extend(['| 结果 | 重判一致 | C↔R | 原盲标一致 | 串步候选 | 该交没交 P / R | JSON 首次 / 最终 | 截断 / 缺步 |',
                   '|---|---:|---:|---:|---:|---:|---:|---:|'])
    for name,r in methods.items():
        s, old, late, p = (r[k] for k in ('rejudged','original','missed_submit','performance'))
        first = '未知' if p['first_json'] is None else f'{p["first_json"]}/5'
        header.append(f'| {name} | {rate(s)} | {s["flips"]} | {rate(old)} | {len(r["off_by_one"])} | '
                      f'{percent(late["precision"])} / {percent(late["recall"])} | {first} / {p["valid_json"]}/5 | '
                      f'{p["truncations"]} / {p["missing_steps"]} |')
    header.extend(['','## 分轨迹角色一致与 C↔R','',
                   '| 轨迹 | '+' | '.join(methods)+' |','|---|'+'---:|'*len(methods)])
    for alias in ALIASES:
        cells = [f'{rate(r["per_trajectory"][alias])} / {r["per_trajectory"][alias]["flips"]}' for r in methods.values()]
        header.append('| '+alias+' | '+' | '.join(cells)+' |')
    header.extend(['','## 时延与 token','',
                   '| 结果 | 轨迹 | 秒 | 输入 | 输出 | 重试 | 结束 |','|---|---|---:|---:|---:|---:|---|'])
    for name,r in methods.items():
        for alias,v in r['per_run'].items():
            use = v['usage'] or {}
            header.append(f'| {name} | {alias} | {v["elapsed"]} | {use.get("prompt_tokens","—")} | '
                          f'{use.get("completion_tokens","—")} | {v["retries"]} | {v["finish_reason"]} |')
    for name in ('27B','DeepSeek'):
        if all(f'{name} {v}' in methods for v in ('v1','v1.1')):
            a,b = (methods[f'{name} {v}']['performance'] for v in ('v1','v1.1'))
            delta=lambda key: f'（{100*(b[key]/a[key]-1):+.1f}%）' if a[key] else ''
            header.extend(['',f'{name} 输入 token {a["prompt_tokens"]:,} → {b["prompt_tokens"]:,}{delta("prompt_tokens")}，'
                           f'输出 token {a["completion_tokens"]:,} → {b["completion_tokens"]:,}{delta("completion_tokens")}。'])
    baseline_bytes = sum(v['v1_md_bytes'] for v in manifest.values())
    new_bytes = sum(v['v11_md_bytes'] for v in manifest.values())
    budget_info = '、'.join(f'{a}={m["budget"]}（{m["budget_source"]}）' for a,m in meta.items())
    preflight = read(ROOT/'CPU_PREFLIGHT.json') if (ROOT/'CPU_PREFLIGHT.json').is_file() else {}
    header.extend(['',f'重复调用前思考省略 73/73 处，合计输入 Markdown {baseline_bytes:,} → {new_bytes:,} 字节。输入 token 变化也包含文档去重和新增说明。'])
    if preflight:
        removed=sum(x['before_only_saved_tokens'] for x in preflight.values())
        header.append(f'固定其余 v1.1 输入与提示词，用 27B tokenizer 单独复原重复思考，确认仅该项省 {removed:,} 输入 token。')
    header.extend([
                   f'调用预算来源为 {budget_info}。','', '## 逐步核查','',
                   '边界步为 '+'、'.join(f'{r["trajectory"]}/s{r["step"]} {r["source_label"]}' for r in borderline)+'。'])
    for name,r in methods.items():
        header.extend(['',f'### {name}','',
                       '串步候选为 '+('、'.join(f'{key}→s'+'/s'.join(str(x['neighbor']) for x in adj)
                                               for key,adj in r['off_by_one'].items()) or '无')+'。',
                       '该交没交预测覆盖 '+('、'.join(r['missed_submit_predicted']) or '无')+'。'])
        for title,k in zip(('含新文档','全新文档或首次打开新文档','第 1 步'),r['new_doc_errors'],strict=True):
            hits = r['new_doc_errors'][k]
            detail = '、'.join(f'{x["alias"]}/s{x["step"]}（'+','.join(x['labels'])+'）' for x in hits)
            header.append(f'{title}多标打转或复核共 {len(hits)} 步'+(f'，涉及 {detail}。' if hits else '。'))
        flags = r['got_flags']
        header.append(f'`got` 待核 {len(flags)} 项，明细附在 JSON。文档中出现过的字符串可能仍被误归属，例如把学校成立年写成获博士的年份。')
        for alias in ALIASES:
            flagged = [f's{f["step"]} `{f["token"]}`' for f in flags if f['alias'] == alias]
            if flagged:
                header.append(f'- {alias} '+ '、'.join(flagged))
    header.extend(['','## 常驻资源',''])
    if resident:
        header.append(f'按更新后的要求，Slurm 作业 {resident["job_id"]} 保留四张空闲 GPU，模型服务无需常驻。共享锁内的 srun 自检确认 4 张卡均可见。')
    elif restore:
        header.append('原四端口 completion 自检 4/4。')
    else:
        header.append('等待四卡常驻作业和 srun 自检回执。')
    if handoff and handoff.get('previous_terminal')=='FAILED':
        header.append('前序作业在并发初始化 Harmony 词表时失败。已准备经过 SHA-256 校验和离线加载测试的本地词表，供后续启动 gpt-oss 时使用。临时恢复回执写入修补已还原。')
    name = 'COMPARE_V11_5TRAJ' if not (set(missing)|set(failed))&set(outputs) and (restore or resident) else 'COMPARE_V11_5TRAJ_PARTIAL'
    (ROOT/f'{name}.md').write_text('\n'.join(header)+'\n',encoding='utf-8',newline='\n')
    write(ROOT/f'{name}.json',dict(methods=methods,missing=missing,failed=failed,uncertain=borderline,restore=restore,
                                  labels_sha256=digest(seal),input_markdown_bytes=(baseline_bytes,new_bytes),
                                  input_tokenization=preflight,previous_handoff=handoff,resident=resident))
    print(f'{name}: {len(methods)} models available across 78 steps.')


if __name__ == '__main__':
    main()
