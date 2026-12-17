from pathlib import Path
import difflib
base=Path('staging/master_plan_v1/MASK_B')
def patch(name,pattern,new):
 f=Path('code')/name
 old=f.read_text()
 assert old.count(pattern)==1 and new not in old
 patched=old.replace(pattern,new)
 compile(patched,str(f),'exec')
 (base/(name+'.patch')).write_text(''.join(difflib.unified_diff(old.splitlines(True),patched.splitlines(True),'a/'+str(f),'b/'+str(f))))
 f.write_text(patched)
patch('fast_final_hooks.py','    if mode and step == 1:', '''    if mode=="GiB":
        from b_export import record
        record(batch,step)
        return
    if mode and step == 1:''')
patch('go2_measure.py','def wire(batch, config, timing, step, tokenizer):','''    if step==1 and os.environ.get("GO2_FAST_EXPORT")=="GiB":
        from b_export import wait_check
        wait_check()

def wire(batch, config, timing, step, tokenizer):''')
s=(base.parent/'GI_55536/bench55.py').read_text().replace("('GiGPO','4B','gi-55536')","('GiGPO','9B','gi-b9')").replace('method if size=="4B" and trial=="eg-d" else ""','"GiB"')
(base/'bench9.py').write_text(s)
