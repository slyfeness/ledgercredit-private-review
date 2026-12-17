from pathlib import Path
import difflib
out=Path('staging/master_plan_v1/MASK_B')
def patch(name,old,new):
 f=Path('code')/name
 a=f.read_text(); assert a.count(old)==1
 b=a.replace(old,new)
 compile(b,str(f),'exec')
 (out/(name+'.retry.patch')).write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/'+str(f),'b/'+str(f))))
 f.write_text(b)
patch('b_export.py','''    (path/'rows.json').write_text(json.dumps(meta,ensure_ascii=False))
    (path/'top20.json').write_text(json.dumps(top20(batch,step),indent=1))''','''    # ndarray(dtype=object).tolist() retains nested numpy scalars.
    import pickle
    with (path/'metadata.pkl').open('wb') as f: pickle.dump(meta,f)
    def scalar(obj):
        if isinstance(obj,np.generic):return obj.item()
        return wire_hook.jsonable(obj)
    (path/'rows.json').write_text(json.dumps(meta,ensure_ascii=False,default=scalar))
    (path/'top20.json').write_text(json.dumps(top20(batch,step),indent=1,default=scalar))''')
patch('resume.py','        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":','''        elif (mode=="GiGPO" and engine=="cw" and size=="9B" and previous_status["status"]=="unclassified"
              and "b_export.py" in raw and "TypeError: Object of type bool is not JSON serializable" in raw
              and not (last/"metrics.jsonl").exists() and not (last/"gi-accumulation-0.jsonl").exists()):
            stamp("GIB_EXPORT_NUMPY_BOOL_RETRY "+name)
            stage=3
        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":''')
