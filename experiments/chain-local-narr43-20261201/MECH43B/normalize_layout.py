from pathlib import Path
import hashlib,json,os
ROOT=Path(__file__).resolve().parent

def main():
    assert (ROOT/'RUN_DONE.json').is_file()
    assert json.loads((ROOT/'GPU_IDLE_AFTER_MECH43B.json').read_bytes())['model_stopped']
    base=ROOT.resolve();counts={}
    for stage in ('S1','S2'):
        src=ROOT/'RAW'/stage;dst=ROOT/stage
        assert dst.is_junction() and dst.resolve()==src.resolve()
        assert src.resolve().is_relative_to(base) and dst.parent.resolve()==base
        before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in src.glob('*.json')}
        assert len(before)==json.loads((ROOT/f'DONE_{stage}.json').read_bytes())['calls']
        os.rmdir(dst)  # Remove the temporary junction only; target data remains.
        assert not dst.exists() and src.is_dir() and src.resolve().is_relative_to(base)
        assert dst.absolute().parent==base
        os.rename(src,dst)
        after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in dst.glob('*.json')}
        assert before==after and not dst.is_junction()
        counts[stage]=len(after)
    raw=ROOT/'RAW';assert raw.resolve().is_relative_to(base) and not any(raw.iterdir());os.rmdir(raw)
    (ROOT/'LAYOUT_NORMALIZED.json').write_text(json.dumps({'receipt_hashes_unchanged':True,'canonical_paths_are_real_directories':True,'counts':counts,'model_requests_added':0},indent=2)+'\n',encoding='utf-8')
    print('Canonical receipt directories restored; all hashes unchanged.',counts)

if __name__=='__main__':main()
