import sys,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pipeline import *
import live
def main():
    p=argparse.ArgumentParser()
    p.add_argument('step',choices=['adapt','needs','m2','render','m3','map','joint','use-auto'])
    for f in ['root','source','metadata','service']:p.add_argument('--'+f,type=Path)
    p.add_argument('--arm')
    a=p.parse_args()
    root=(a.root or Path.cwd()).resolve()
    cfg=read(root/'config.json')
    if a.step=='adapt':adapt(root,a.source,a.metadata)
    if a.step=='needs' and a.source:given(root,a.source)
    if a.step=='m2':live.m2(root,cfg,a.service)
    if a.step=='render':render(root)
    if a.step=='map':mapping(root,cfg)
    if a.step=='use-auto':
        if a.arm not in cfg['auto']:p.error('select one configured needs pass')
        given(root,root/'AUTO'/a.arm)
    if a.step in ('m3','joint') or a.step=='needs' and not a.source:
        live.joint(root,cfg,a.service,a.step)
if __name__=='__main__':main()
