"""Guard the frozen ledger's final gold postprocessing against empty normalized quotes."""
import ledger_v113 as ledger


def finish_ledger(record,returns,gold,belief):
    if not gold:
        return ledger.run(record,returns,gold,belief)
    safe={**record,"steps":[
        {**step,"evidence":[{**ev,"text":""} if ev.get("text") and not ledger.norm(ev["text"]) else ev
                            for ev in step.get("evidence",[])]}
        for step in record["steps"]]}
    return ledger.run(safe,returns,gold,belief)
