"""Display unresolved grading entries and apply explicit offline review decisions."""
from hashlib import sha256
from pathlib import Path
import sys
import os

from run_v81 import load, put_json


def key(q,text):
    return sha256((q+"\0"+text).encode()).hexdigest()[:12]


if __name__=="__main__":
    root=Path.cwd()
    data=load(root/os.environ.get("V81_GRADING_QUEUE","grading_all.internal.json"))
    previous=load(root/"reviewed_old.internal.json")
    dest=root/"reviewed_all.internal.json"
    preserved=load(dest) if dest.is_file() else {}
    if sys.argv[1]=="show":
        ids=set(sys.argv[2:]) if len(sys.argv)>2 else set(data["answers"])
        for q,answers in data["answers"].items():
            if q not in ids:
                continue
            print(q,"gold",repr(data["gold"][q]))
            for text,uses in answers.items():
                if text not in previous.get(q,{}) and text not in preserved.get(q,{}):
                    print(key(q,text),repr(text),len(uses), sorted({v[0] for v in uses}))
    elif sys.argv[1]=="apply":
        decided=load(Path(sys.argv[2]))
        unresolved={key(q,text):(q,text) for q,values in data["answers"].items() for text in values}
        for ident,v in decided.items():
            assert type(v["correct"]) is bool and v["basis"]
            q,text=unresolved[ident]
            box=preserved.setdefault(q,{})
            assert text not in box or box[text]==v
            box[text]=v
        put_json(dest,preserved)
