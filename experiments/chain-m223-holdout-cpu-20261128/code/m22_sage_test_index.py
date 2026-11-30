"""Project SAGE split identity metadata without persisting any test text."""
from argparse import ArgumentParser
from pathlib import Path

from m2_cohort import SAGE_TEST, question_hash
from run_v201 import save


def project(output):
    from pyarrow.parquet import ParquetFile
    source=ParquetFile(SAGE_TEST)
    ids=[x for x in ("source_id","id") if x in source.schema_arrow.names]
    hashes=set()
    source_ids=set()
    row_count=0
    for batch in source.iter_batches(columns=["question",*ids],batch_size=128):
        for r in batch.to_pylist():
            hashes.add(question_hash(r["question"]))
            source_ids.update(str(r[k]) for k in ids if r[k] is not None)
            source_ids.add(f"{SAGE_TEST.name}:{row_count}")
            row_count+=1
    assert len(hashes)>0 and row_count==source.metadata.num_rows==1800
    save(output,dict(row_count=row_count,question_hashes=sorted(hashes),
                     source_ids=sorted(source_ids),native_id_fields=ids))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    project(a.output)
