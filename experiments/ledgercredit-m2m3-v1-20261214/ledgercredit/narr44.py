import copy, json, os, re, sys

import stage_chain as sc

def clean(text):
    return re.sub(r'<tool_call>.*', '', text or '', flags=re.S)

def needs_text(needs):
    return '\n'.join(f"{n['id']}：{n['text']}" for n in needs.get('needs') or [])

def doc_status(traj):
    """{(call, doc_id): ('new' | 'old' | 'opened_old', first_call_of_key)}"""
    first, out = {}, {}
    for st in traj['stages']:
        for d in st['docs']:
            key = sc.doc_key(d['id'])
            if key not in first:
                first[key] = st['n']
                out[(st['n'], d['id'])] = ('new', st['n'])
            elif '@' in d['id'] and d['new']:
                out[(st['n'], d['id'])] = ('opened_old', first[key])
            else:
                out[(st['n'], d['id'])] = ('old', first[key])
    return out

def segments(traj):
    seg = {'T0': clean(traj['stages'][0]['pre'])}
    for st in traj['stages']:
        seg[f"T{st['n']}"] = clean(st['after'])
    return seg

def unit_of(traj, k):
    """Generation unit holding segment Tk (k = 0..n). None when nothing was generated."""
    n = len(traj['stages'])
    if k < n:
        return f'S{k + 1}'
    if traj['final']['submitted']:
        return 'F'
    return f'S{n + 1}' if segments(traj)[f'T{n}'].strip() else None

def ending(traj, stop):
    n = len(traj['stages'])
    fin = traj['final']
    u = unit_of(traj, n)
    if fin['submitted']:
        last = '最后一段思考归 Final'
    elif u:
        last = f'{u} 是最后一次返回之后的末尾未完成 Stage（未调用工具，也未提交）'
    else:
        last = f'S{n} 返回之后没有新的生成，不设末尾 Stage'
    return {'submitted': fin['submitted'], 'answer': fin['text'] if fin['submitted'] else '',
            'stop': stop or '未记录', 'last_unit': u, 'note': last}

