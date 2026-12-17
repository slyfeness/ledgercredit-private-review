import importlib.util
import json
import logging
import os
from collections import Counter
from pathlib import Path
import re

import torch
import yaml
from sglang.srt.entrypoints.openai.protocol import Tool
from sglang.srt.function_call.function_call_parser import FunctionCallParser
from transformers import AutoTokenizer

logging.disable(logging.CRITICAL)
root = Path(os.environ["j"])
workspace = root.parent
model = next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
tokenizer = AutoTokenizer.from_pretrained(model, local_files_only=True)
tools = [Tool.model_validate(item["tool_schema"])
         for item in yaml.safe_load((root/"code/search_tool.yaml").read_text())["tools"]]
cw_parser = FunctionCallParser(tools, "qwen3_coder")
gi_source = root/"work/verl-agent/agent_system/environments/env_package/search/projection.py"
spec = importlib.util.spec_from_file_location("native_projection", gi_source)
gi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gi)
tag_pattern = re.compile(r"</?(?:think|tool_call|search|answer)>|<\|(?:im_end|endoftext)\|>", re.I)

def cw_names(text):
    if not cw_parser.has_tool_call(text):
        return []
    try:
        return [c.name for c in cw_parser.parse_non_stream(text)[1]]
    except (AttributeError,json.JSONDecodeError):
        return []

def blocks(text, tags):
    return [m.start() for m in re.finditer(r"<("+"|".join(tags)+r")>.*?</\1>",text,re.I|re.S)]

def category(text, before, after):
    if "</think>" not in text:
        return "iii" if before else "iv"
    if after:
        return "i"
    return "ii" if before else "iv"

def masked_structure(text):
    marks = list(tag_pattern.finditer(text))
    shown = marks if len(marks) <= 14 else marks[:7] + marks[-7:]
    return [{"char":mark.start(),"mark":mark.group()} for mark in shown]

def terminal(ids, cap, tool_close):
    cap_reached = len(ids) == cap
    ending = tokenizer.decode(ids[-12:],skip_special_tokens=False,clean_up_tokenization_spaces=False).rstrip()
    final_id = ids[-1] if ids else None
    im_end = tokenizer.convert_tokens_to_ids("<|im_end|>")
    end_text = tokenizer.convert_tokens_to_ids("<|endoftext|>")
    if final_id == im_end:
        kind = "im_end"
    elif final_id == end_text:
        kind = "endoftext"
    elif ending.endswith(tool_close):
        kind = "ends_in_action_close"
    elif cap_reached:
        kind = "at_length_cap_without_observed_eos_or_action_close"
    else:
        kind = "other_final_token"
    return kind,cap_reached

def add(examples, group, text, cap, loc, ending):
    if group in ("ii","iii") and len(examples[group])<2:
        examples[group].append({"source":loc,"cap_reached":cap,"final_form":ending,
                                "tag_order":masked_structure(text)})

def cw_stats():
    counts, native_counts, stops, caps, audit, joint = (Counter() for _ in range(6))
    examples = {"ii":[],"iii":[]}
    for half in ("A01","A23"):
        batch = torch.load(workspace/"gpu-go2-diag/data"/f"{half}.pt",map_location="cpu",weights_only=True)
        records = json.loads((workspace/"gpu-go2-diag/data"/f"{half}.json").read_text())
        for i,item in enumerate(records):
            saved = 0
            for turn,round_data in enumerate(item["rounds"],1):
                start, size = round_data["offset"], round_data["sampled"]
                ids = batch["responses"][i,start:start+size].tolist()
                structure = tokenizer.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
                text = tokenizer.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
                prefix, close, suffix = text.rpartition("</think>")
                before = cw_names(prefix if close else text)
                after = cw_names(suffix) if close else []
                found = cw_names(text)
                ending, at_cap = terminal(ids, 10000, "</tool_call>")
                pre_eos = ids[-2] if len(ids)>=2 else None
                joint["im_end_penultimate_before_endoftext"] += bool(ending=="endoftext" and pre_eos==tokenizer.convert_tokens_to_ids("<|im_end|>"))
                if close:
                    first_prefix,_,first_suffix=text.partition("</think>")
                    joint["first_vs_last_mark_changes_class"] += category(text,cw_names(first_prefix),cw_names(first_suffix)) != category(text,before,after)
                group = category(text, before, after)
                counts[group] += 1
                native_counts[group if not at_cap else "iv"] += 1
                stops[ending] += 1
                caps[str(at_cap)] += 1
                joint["both_sides"] += bool(close and before and after)
                joint["in_cap_round_with_recognizable_call"] += bool(at_cap and found)
                joint["split_detection_disagrees_with_whole"] += bool(found) != bool(before or after)
                if not at_cap:
                    saved += len(found)
                add(examples,group,structure,at_cap,{"half":half,"batch_row":i,"round":turn},ending)
            audit["matched_rows"]+=saved==item["named"]
            audit["saved_named"]+=item["named"]
            audit["replayed_named"]+=saved
    assert sum(counts.values()) == 516
    assert audit["matched_rows"] == 128 and audit["replayed_named"] == audit["saved_named"] == 2754
    return dict(structure=counts, native_call_form=native_counts, stops=stops, cap_reached=caps, extra=joint,
                examples=examples, native_parser_replay=audit)

def gi_stats():
    counts, search_only, stops, caps, replay, joint = (Counter() for _ in range(6))
    examples = {"ii":[],"iii":[]}
    fixture = workspace/"wiring227951/private/GiGPO-2"
    for path in sorted(fixture.glob("trajectory-*.json")):
        for row in json.loads(path.read_text())["rows"]:
            text = row["messages"][1]["content"]
            tensors=row["tensors"]
            ids=[token for token, keep in zip(tensors["responses"],tensors["response_mask"]) if keep]
            structure=tokenizer.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
            cut = text.rfind("</think>")
            def classify(tags):
                locations=blocks(text,tags)
                after=bool(blocks(text[cut+len("</think>"):],tags)) if cut>=0 else False
                return category(text,any(loc<=cut for loc in locations) if cut>=0 else bool(locations),after)
            group=classify(("search","answer"))
            search_group=classify(("search",))
            counts[group]+=1
            search_only[search_group]+=1
            action, valid = gi.search_projection([text])
            replay["valid"]+=int(valid[0])
            replay["matches_logged"]+=int(valid[0]==int(row["action_valid"]))
            replay["extracted_search"]+=action[0].startswith("<search>")
            replay["extracted_answer"]+=action[0].startswith("<answer>")
            for label in ("search","answer"):
                if action[0].startswith("<"+label+">"):
                    matches=blocks(gi._postprocess_action(text),(label,))
                    joint["native_extracted_at_or_before_end"]+=bool(matches and cut>=0 and matches[0]<=cut)
            ending, at_cap = terminal(ids,512,"</search>")
            joint["im_end_penultimate_before_endoftext"] += bool(
                ending=="endoftext" and len(ids)>=2 and ids[-2]==tokenizer.convert_tokens_to_ids("<|im_end|>"))
            stops[ending]+=1
            caps[str(at_cap)]+=1
            joint["ends_in_answer_close"]+=tokenizer.decode(ids[-12:],skip_special_tokens=False).rstrip().endswith("</answer>")
            add(examples,group,structure,at_cap,{"file":path.name,"round":row["rollout_round"]},ending)
    assert sum(counts.values()) == replay["matches_logged"] == 128
    return dict(structure=counts, search_only=search_only, stops=stops, cap_reached=caps, extra=joint,
                examples=examples, native_parser_replay=replay)

result={"schema": {"i":"has closing think, action after it (may also include one before)",
                   "ii":"has closing think, complete action only before it",
                   "iii":"no closing think, complete action exists",
                   "iv":"no recognizable complete action",
                   "stops":"decoded sampled final token/suffix. Capped means generated token count equals configured per-call cap."},
        "CW_4B":cw_stats(),"GiGPO_4B":gi_stats()}
out=root/"proof/THINK_HOLD_STRUCTURE.json"
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(json.dumps({key:{k:v for k,v in item.items() if k!="examples"}
                  for key,item in result.items() if key!="schema"},ensure_ascii=False,indent=2))
