"""Recheck selected identities and checksums without opening any benchmark examples."""
from collections import Counter
from pathlib import Path
import re

from build_exclusions import ROOT, HOME, identity, read, sha


def main():
    work=ROOT/'FRESH10_INPUTS'
    manifest=read(ROOT/'FRESH10_MANIFEST.json')
    assert manifest['stage']==1 and manifest['models_called']==0
    assert manifest['stage2_started'] is manifest['test_payloads_opened'] is False
    sidecar=work/'SHA256SUMS'
    assert sha(sidecar)==manifest['input_manifest_sha256']
    digests={line.split('  ',1)[1]:line.split('  ',1)[0] for line in sidecar.read_text(encoding='ascii').splitlines()}
    aliases={f'fresh_{i:02d}' for i in range(1,11)}
    assert set(digests)=={'FRESH10_INPUTS_META.json'}|{f'{a}.{suffix}' for a in aliases for suffix in ('md','json')}
    assert all(sha(work/name)==fingerprint for name,fingerprint in digests.items())
    metadata=read(work/'FRESH10_INPUTS_META.json')
    assert sha(work/'FRESH10_INPUTS_META.json')==manifest['input_metadata_sha256']
    assert aliases==set(manifest['roster'])==set(metadata)
    index=read(ROOT/'EXCLUSION_INDEX.json')
    assert sha(ROOT/'EXCLUSION_INDEX.json')==manifest['exclusion_index_sha256']
    assert all(sha(HOME/path)==fingerprint for path,fingerprint in index['source_sha256'].items())
    split={name:set(map(str,items)) for name,items in read(ROOT/'PROVENANCE'/'BCP_SPLIT_INDEX.json').items()}
    trained={Path(p['path']).name:p for p in read(ROOT/'PROVENANCE'/'NATURAL_COHORT_LOCK.json')['datasets']['SAGE']['provenance']['sources']}
    keys=set()
    length,outcomes,datasets=Counter(),Counter(),Counter()
    for a,r in manifest['roster'].items():
        assert sha(work/f'{a}.json')==r['raw_sha256'] and sha(work/f'{a}.md')==r['markdown_sha256']
        assert all(r[k]==metadata[a][k] for k in ('dataset','qid','trajectory_id'))
        assert r['outcome']==metadata[a]['outcome'] and r['steps']==len(metadata[a]['steps'])
        assert r['steps']==len(re.findall(r'(?m)^## 步 \d+\s*$', (work/f'{a}.md').read_text(encoding='utf-8')))
        g,q=r['dataset'],r['qid']
        source={q}
        if g=='BCP':
            assert q in split['train'] and q not in split['test']
        elif g=='SAGE':
            loc=r['split_proof']['original_locator']; name,row=loc['file'],loc['row_index']
            assert name in trained and 0<=row<trained[name]['num_rows']
            assert trained[name]['sha256']==r['split_proof']['source_sha256']
            source|={f'{name}:{row}',f'sage_row_{row}'}
        else:
            raise ValueError(f'Unexpected dataset: {g}')
        keys|=identity(g,r['trajectory_id'],q,r['question_sha256'],source)
        length[r['steps']>=15]+=1
        outcomes[r['outcome']]+=1
        datasets[g]+=1
    assert len({r['question_sha256'] for r in manifest['roster'].values()})==10
    assert dict(outcomes)==manifest['outcome_counts'] and set(outcomes)=={'C','W','N'}
    assert dict(datasets)==manifest['dataset_counts'] and len(datasets)>=2
    assert length[True]==manifest['long_count'] and length[True]>=4
    assert sum(r['steps'] for r in manifest['roster'].values())==manifest['total_steps']
    comparisons={name:len(keys&set(info['identities'])) for name,info in index['sets'].items()}
    assert not any(comparisons.values()) and all(manifest['overlap'][n]==v for n,v in comparisons.items())
    assert set(manifest['overlap'])==set(comparisons)|{'BCP_test166','SAGE_test_eval_source_partition','DSW_heldout377'}
    assert not any(manifest['overlap'].values())
    print('Verified 21 input hashes, 10 native archives, all 18 exclusion checks and 0 model calls.')
    print('Input folder SHA-256 manifest:',sha(sidecar))
    print('Selection manifest:',sha(ROOT/'FRESH10_MANIFEST.json'))


if __name__=='__main__':
    main()
