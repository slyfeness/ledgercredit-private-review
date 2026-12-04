"""Unified M4–M7 entry point; no model/dataset/service is started implicitly."""
import argparse
from dataclasses import asdict
import importlib
import json
from pathlib import Path

from .core import Config,build_trace,score_batch
from .demo import dump


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['demo','replay','train','live'])
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--config',type=Path)
    parser.add_argument('--native-batch',type=Path)
    parser.add_argument('--semantics',type=Path)
    parser.add_argument('--plugin',help='Explicit importable module with make_training or make_semantics; never auto-download')
    args=parser.parse_args(argv)
    cfg=Config(**json.loads(args.config.read_text())) if args.config else Config.demo() if args.mode=='demo' else Config()
    if args.mode=='demo':
        from .demo import run
        print(json.dumps(run(args.output,cfg),ensure_ascii=False,indent=2));return
    if not args.native_batch:parser.error('--native-batch required')
    raw=json.loads(args.native_batch.read_text());traces=[]
    for t in raw['trajectories']:
        # Rebuild coordinates from native IDs even if a cached layout is present.
        trace=build_trace(t['query_id'],t['id'],t['rounds'],outcome=t['outcome'],policy_id=t['policy_id'],horizon=cfg.horizon,question=t.get('question'))
        trace['on_policy']=t.get('on_policy',False);trace['policy_state_sha256']=t.get('policy_state_sha256');traces.append(trace)
    plugin=importlib.import_module(args.plugin) if args.plugin else None
    if args.mode=='live':
        if plugin is None:parser.error('live requires explicit --plugin make_semantics adapter; real M1–M3 inputs pending')
        semantics=plugin.make_semantics(traces,cfg)
        if any(s.get('source')!='live' for s in semantics):raise ValueError('live mode requires live provenance')
    else:
        if not args.semantics:parser.error('--semantics required')
        semantics=json.loads(args.semantics.read_text())
    result=score_batch(traces,semantics,cfg)
    args.output.mkdir(parents=True,exist_ok=False);dump(args.output/'M4_M7.json',result)
    dump(args.output/'config.json',asdict(cfg))
    dump(args.output/'PROVENANCE.json',dict(run_mode=args.mode,configuration_mode=cfg.mode,
          semantic_sources=sorted({s['source'] for s in semantics}),input_binding=result['input_binding']))
    if args.mode in {'train','live'}:
        if plugin is None:parser.error('actual update requires explicit checkpoint-bound --plugin make_training')
        from .training import update
        model,optimizer,policy_id=plugin.make_training(raw,cfg)
        receipt=update(traces,result,model,optimizer,cfg,output=args.output/'training',policy_id=policy_id)
        dump(args.output/'UPDATE.json',receipt)
    print(json.dumps({'mode':args.mode,'groups':len(result['groups']),'trajectories':len(traces),'updated':args.mode in {'train','live'}},ensure_ascii=False))


if __name__=='__main__':main()
