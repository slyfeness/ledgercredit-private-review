"""Whole-new-document selection and scoped Q3 validation for v12.2."""
from v12_rules import normalize_q3


def select_all_new(docs):
    return docs,[{"docid":doc["docid"],"mode":"unfiltered",
                  "kept_ids":[r["id"] for r in doc["sentences"]],"discarded_ids":[]} for doc in docs]


def checked_q3(folder,prompt,body,cfg,expected,send):
    merged, claims, attempts, errors = {}, [], [], []
    stray_keys=[]
    for number in range(1,4):
        payload = {**body, "上一次校验错误": errors} if errors else body
        parsed, error, receipts = send(folder, f"Q3.try{number}", prompt, payload, cfg, max_retries=0)
        receipt, = receipts
        stray=[]
        if error:
            errors=[error]
        else:
            value=parsed
            if isinstance(parsed,dict) and isinstance(parsed.get("verdicts"),dict):
                raw=parsed["verdicts"]
                stray=[key for key in raw if key not in expected]
                value={**parsed,"verdicts":{key:verdict for key,verdict in raw.items() if key in expected}}
            verdicts,current_claims,errors=normalize_q3(value,expected)
            merged.update(verdicts)
            if current_claims is not None:
                claims=current_claims
            missing=sorted(expected-merged.keys())
            if missing:
                errors.append("缺少以下证据的裁决："+"、".join(missing))
        stray_keys.extend(stray)
        attempts.append({"attempt":number,"errors":errors,"receipt":receipt,"q3_stray_keys":stray})
        if not errors:
            break
    return {"passed":not errors,"attempts":attempts,"parsed":{"verdicts":merged,"claims":claims},
            "unjudged_evidence":sorted(expected-merged.keys()),"q3_stray_keys":stray_keys}
