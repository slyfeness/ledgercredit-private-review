from collections import Counter
from pathlib import Path
import re
from reference_io import original

checks={
    "377":r"Beko|Abosede|Teacher|Manchester",
    "87":r"Kaixana|Aikhenvald|Caquet|Japur|last remaining",
    "257":r"Sasquatch|Chewbacca|fatal act|Freddie",
    "724":r"George R\. Fisher|founding member|Philadelphia",
    "233":r"Kenny Omega|Adam Page|Rager at Sea",
    "856":r"last two shows|final performance|pilot premiered",
    "18":r"Karabaic|Bowie vs|last column",
    "1190":r"Sean Baker|Oppenheimer|Anora|Brady Corbet",
    "231":r"Signed Me Up|Vince Staples|October 19|Lil Durk",
}
for q, expr in checks.items():
    data,c,info,trace=original(q)
    relevant=re.compile(expr,re.I)
    printed=set()
    print("\n",q,info["terminal"])
    for i,step in enumerate(row for row in data["rings"] if row["type"]=="call"):
        for call in step["calls"]:
            for doc in call["returned"]:
                text=doc.get("snippet") or doc.get("text") or ""
                key=(doc["docid"],text)
                if key in printed:
                    continue
                printed.add(key)
                selected=[line[:360] for line in text.splitlines() if relevant.search(line)]
                if selected:
                    print(i+1,doc["docid"]," / ".join(selected[:2]))
    print("distinct returned excerpts",len(printed))
data,c,info,trace=original("1135")
thinking=data["rings"][0]["thinking"]
print("1135",info["terminal"],"characters",len(thinking))
invariant=re.compile(r"(?m)^\s*\*\s*Search Query: \"religious communities signed agreement \d{4}\"\.\s*$")
text=invariant.sub("",thinking)
print(Counter(re.findall(r"(?i)\b(?:islam|buddhism|hinduism|judaism|catholicism|christianity|sikhism)\b",text)))
print(text[-7500:])
