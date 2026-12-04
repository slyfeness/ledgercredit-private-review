"""Replaceable M1–M3 seams; no real semantic experiment is part of this release.

Stored requests bind to the entire exact task body and prompt/version. Neither
replay nor mock results are represented as live model verification.
"""
import hashlib
import json
import urllib.request


def request_key(kind,body):
    return hashlib.sha256(json.dumps({'kind':kind,'body':body},sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


class RecordedProvider:
    def __init__(self,records,*,source):
        if source not in {'replay','mock'}:raise ValueError('recorded source must be explicit')
        self.records=records;self.source=source;self.calls=[]
    def call(self,kind,body):
        key=request_key(kind,body)
        if key not in self.records:raise KeyError(f'no exact saved semantic request {kind}:{key}')
        result=self.records[key]
        if not isinstance(result,dict):raise ValueError('saved semantic result must be object')
        self.calls.append({'source':self.source,'kind':kind,'request_key':key})
        return json.loads(json.dumps(result))


class LocalJSONProvider:
    """Direct local OpenAI-compatible endpoint. Prompt and sampling are external.

    No implicit retries, proxy, authentication discovery or field coercion. A
    verified real-input contract must be supplied before enabling this adapter.
    """
    source='live'
    def __init__(self,endpoint,model,prompts,*,timeout=300,sampling=None):
        from urllib.parse import urlparse
        import ipaddress
        p=urlparse(endpoint)
        try:local=ipaddress.ip_address(p.hostname).is_private or ipaddress.ip_address(p.hostname).is_loopback
        except ValueError:local=p.hostname=='localhost'
        if p.scheme!='http' or not local or p.username or p.password:raise ValueError('explicit private/loopback HTTP model endpoint required')
        self.endpoint=endpoint.rstrip('/');self.model=model;self.prompts=prompts;self.timeout=timeout
        self.sampling=sampling or {'temperature':0,'max_tokens':4096,'chat_template_kwargs':{'enable_thinking':False}}
        self.client=urllib.request.build_opener(urllib.request.ProxyHandler({}));self.calls=[]
    def call(self,kind,body):
        prompt=self.prompts[kind]
        if not isinstance(prompt,str) or not prompt.strip():raise ValueError('explicit semantic prompt required')
        payload=dict(self.sampling,model=self.model,messages=[{'role':'system','content':prompt},
                    {'role':'user','content':json.dumps(body,ensure_ascii=False)}])
        req=urllib.request.Request(self.endpoint+'/chat/completions',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
        with self.client.open(req,timeout=self.timeout) as r:raw=json.loads(r.read())
        choice=raw['choices'][0]
        if choice.get('finish_reason')=='length':raise ValueError('truncated semantic output')
        out=json.loads(choice['message']['content'])
        if not isinstance(out,dict):raise ValueError('semantic output must be JSON object')
        self.calls.append(dict(source='live',kind=kind,request_key=request_key(kind,body),request=payload,response=raw))
        return out


def verify_quote(trace,quote,*,visible_through):
    sid=quote['stage_id']
    if type(sid) is not int or not 1<=sid<=visible_through:raise ValueError('future or missing quote stage')
    stage=next((s for s in trace['stages'] if s['id']==sid),None)
    if stage is None:raise ValueError('unknown quote stage')
    if quote['field']=='generation':text=stage['text']
    elif quote['field']=='return':
        call=next((c for c in stage['calls'] if c['id']==quote.get('call_id')),None)
        if not call or not call['delivered']:raise ValueError('unseen tool return')
        text=call['returned']
    else:raise ValueError('quote field must be generation or return')
    if not quote.get('text') or quote['text'] not in text:raise ValueError('quote not verbatim in referenced source')
    return True


def validate_semantics(trace,semantic,question):
    """Boundary validator; mathematical settlement does not re-judge prose."""
    needs=semantic['needs'];ids={n['id'] for n in needs}
    if len(ids)!=len(needs) or not ids:raise ValueError('unique original needs required')
    for need in needs:
        if not need.get('question_quote') or need['question_quote'] not in question:raise ValueError('need not grounded in original question')
    facts={f['id']:f for f in semantic.get('facts',[])}
    if len(facts)!=len(semantic.get('facts',[])):raise ValueError('duplicate evidence ID')
    for f in facts.values():
        if f['need_id'] not in ids or not f.get('candidate_id'):raise ValueError('unbound evidence')
        if f.get('source')=='question':
            if f['arrival_stage']!=0 or f['quote']['field']!='question' or not f['quote'].get('text') or f['quote']['text'] not in question:
                raise ValueError('question fact must be present verbatim before generation')
        else:
            if f.get('source','tool')!='tool':raise ValueError('derivation evidence requires a future proof adapter; not silently accepted')
            verify_quote(trace,f['quote'],visible_through=f['arrival_stage'])
            if f['quote']['field']!='return' or f['quote']['stage_id']!=f['arrival_stage']:raise ValueError('evidence arrival must be real delivery stage')
    for e in semantic.get('events',[]):
        if e.get('status')!='founded':continue
        sid=e['stage_id']
        if e['kind']=='P':
            selected=[facts[f] for f in e['fact_ids']]
            if any(f['candidate_id']!=e['candidate_id'] or f['need_id']!=e['need_id'] for f in selected):raise ValueError('cross-candidate/need evidence attribution')
            latest=max(f['arrival_stage'] for f in selected)
            if e['phase']=='ret' and latest!=sid:raise ValueError('retrieval settlement must be last necessary arrival')
            if e['phase']=='use' and latest>=sid:raise ValueError('adoption cannot precede observation in next generation')
        if 'quote' in e:verify_quote(trace,e['quote'],visible_through=sid)
        if e['kind']!='P' or e.get('phase')=='use':
            if not e.get('quote') or e['quote']['field']!='generation' or e['quote']['stage_id']!=sid:
                raise ValueError('responsibility/adoption requires actual generation quote at its stage')
    return semantic
