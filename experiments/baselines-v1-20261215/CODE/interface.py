"""CPU-only preparation. No model, trainer or network client is started."""
import argparse,json,os,re
from pathlib import Path
from urllib.parse import urlsplit

METHODS=('GRPO','CW-GRPO','GiGPO','DeepRAG-RL','EG-GRPO')
def string(x):
    return isinstance(x,str) and bool(x.strip())

def safe_path(x):
    if not re.fullmatch(r'/[\w./-]+',str(x)) or '..' in Path(x).parts:
        raise ValueError('absolute, shell-safe path required')
    return Path(x)

def validate_retrieval(r):
    if set(r)!={'url','top_k','corpus_dir'}:
        raise ValueError('retrieval schema')
    if type(r['top_k']) is not int or r['top_k']<1:
        raise ValueError('top_k')
    url=r['url']
    u=urlsplit(url)
    if not re.fullmatch(r'https?://[a-zA-Z0-9.-]+(?::[0-9]+)?/[\w./-]+',url) or not u.hostname or u.port==0:
        raise ValueError('use a service URL without credentials or query parameters')
    safe_path(r['corpus_dir'])
    return r

def load(path):
    path=Path(path).resolve()
    c=json.loads(path.read_bytes())
    if set(c)!={'model','data','retrieval','eg'} or set(c['model'])!={'path','chat_template'} or set(c['data'])!={'input','reward_route'} or set(c['eg'])!={'claims_file'}:
        raise ValueError('configuration schema')
    safe_path(c['model']['path'])
    for part,key in [('model','chat_template'),('data','input'),('eg','claims_file')]:
        x=c[part][key]
        if x is None and part!='data':continue
        if not string(x):raise ValueError(key)
        c[part][key]=str((path.parent/x).absolute())
    if c['data']['reward_route'] not in {'nq','triviaqa','popqa','hotpotqa','2wikimultihopqa','musique','bamboogle'}:
        raise ValueError('unsupported upstream reward route')
    r=c['retrieval']
    if r['corpus_dir'].startswith('B/'):
        r['corpus_dir']=str(Path(os.environ['b'])/r['corpus_dir'][2:])
    validate_retrieval(r)
    return c

def read_rows(path):
    rows=[]
    seen=set()
    with Path(path).open(encoding='utf-8') as f:
        for n,line in enumerate(f,1):
            x=json.loads(line)
            if not isinstance(x,dict) or set(x)!={'id','question','answers'}:
                raise ValueError(f'schema at row {n}')
            if not string(x['id']) or x['id'] in seen or not string(x['question']):
                raise ValueError(f'id/question at row {n}')
            a=x['answers']
            if not isinstance(a,list) or not a or not all(map(string,a)):
                raise ValueError(f'answers at row {n}')
            rows.append(x)
            seen.add(x['id'])
    if not rows:raise ValueError('empty input')
    return rows

def claims(record):
    """Interface only. No claim generation, file reading or attribution."""
    if not isinstance(record,dict) or set(record)!={'id','claims'} or not string(record['id']) or not isinstance(record['claims'],list):
        raise ValueError('claims schema')
    return record

def model_path(cfg,work):
    """Native tokenizer or an isolated view with a replacement Jinja template."""
    src=safe_path(cfg['model']['path'])
    template=cfg['model']['chat_template']
    if template is None:return src
    body=Path(template).read_bytes()
    text=body.decode('utf-8')
    if not text.strip():raise ValueError('empty chat template')
    from jinja2 import Environment
    Environment(extensions=['jinja2.ext.loopcontrols']).parse(text)
    config=json.loads((src/'tokenizer_config.json').read_bytes())
    config['chat_template']=text
    import hashlib
    key=hashlib.sha256(str(src.resolve()).encode()+b'\0'+body).hexdigest()
    view=work/'policy_views'/key
    if src.resolve() in view.resolve().parents:raise ValueError('model must be outside scratch')
    if view.exists():
        if not (view/'chat_template.jinja').is_file() or (view/'chat_template.jinja').read_bytes()!=body or json.loads((view/'tokenizer_config.json').read_bytes())!=config:
            raise ValueError('stale policy view')
        return view
    view.mkdir(parents=True)
    for p in src.iterdir():
        if p.name not in {'chat_template.jinja','chat_templates','tokenizer_config.json','.git'}:
            (view/p.name).symlink_to(p.absolute())
    (view/'chat_template.jinja').write_bytes(body)
    (view/'tokenizer_config.json').write_text(json.dumps(config,ensure_ascii=False))
    return view

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--method',required=True,choices=METHODS)
    arg.add_argument('--config',required=True)
    opts=arg.parse_args()
    cfg=load(opts.config)
    from integrate import build,w
    m=build(cfg,w)
    print(json.dumps(m['methods'][opts.method],ensure_ascii=False))
if __name__=='__main__':main()
