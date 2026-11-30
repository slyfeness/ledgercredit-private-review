"""Hand-selected verbatim return facts. No labels or gold enter Q."""
from ledger_v17 import new_ledger, quoted, raw_q, checked_q


FIXTURES = {
    ("18", 17): ("Lillian Karabaic", [
        ("64896", "Lillian Karabaic", "Lillian Karabaic, the station's former finance manager, quit in June.", [("c3", "支持")]),
    ]),
    ("183", 3): (None, [
        ("8001", "Sarah", "author: Sarah\ndate: 2025-01-06", []),
        ("8001", "Sarah", "Before I met and married Kerry, I was an unattached, single woman.", []),
    ]),
    ("183", 15): ("Sarah", [
        ("5677", "Sarah O'Brien", "I'm Sarah O'Brien, the Founder & Creative Director of the lifestyle blog, Connecticut in Style.", []),
        ("5677", "Sarah O'Brien", "I met my husband in the lobby at Pitney Bowes and it was love at first sight (true story)", [("c8", "否定")]),
    ]),
    ("202", 2): ("Gloria-Sophie Burkandt", [
        ("92534", "Gloria-Sophie Burkandt", "title: Söyleyecek Sözü Çok: Gloria-Sophie Burkandt\ndate: 2022-09-03", [("c2", "支持")]),
        ("39099", "Gloria-Sophie Burkandt", "German (mother tongue), English (fluent)", [("c4", "支持")]),
    ]),
    ("202", 9): ("Gloria-Sophie Burkandt", []),
    ("270", 5): ("Nataniël 'Tati' Gomes", [
        ("277", "Nataniël 'Tati' Gomes", "Nataniël 'Tati' Gomes, de Rotterdamse kapper die het gerecht de kapsalon bedacht, is op 47-jarige leeftijd overleden.", [("c3", "支持"), ("A", "支持")]),
        ("86578", "Kapsalon", "Kapsalon () is a fast food dish created in 2003 in the Netherlands.", [("c1", "支持")]),
        ("86578", "Kapsalon", 'The term kapsalon is Dutch for "hairdressing salon" or barber shop, alluding to the inventor\'s place of work.', [("c5", "支持")]),
    ]),
}


def material(case, query, step):
    st = case["steps"][step - 1]
    bet, selected = FIXTURES[query, step]
    L = new_ledger()
    L["bet"] = bet
    per_doc = {str(d["doc"]): d["text"] for d in st["docs"] if d["status"] == "新"}
    facts = []
    for i, (doc, obj, quote, conditions) in enumerate(selected, 1):
        assert quoted(quote, per_doc[doc]), (query, step, doc)
        facts.append(dict(id=f"F{step}.{i}", qid_fact_id=f"F{i}", doc=doc, object=obj, quote=quote, strength="强",
                          conditions=[dict(id=cid, effect=effect) for cid, effect in conditions]))
    return st, L, facts


def run_isolated(case, query, step, judge, prompts):
    st, L, facts = material(case, query, step)
    raw = raw_q(case, st, L, facts, judge, prompts)
    return dict(qid=query, step=step, prior_bet=L["bet"], facts=facts, raw=raw,
                checked=checked_q(case, st, L, facts, raw))

