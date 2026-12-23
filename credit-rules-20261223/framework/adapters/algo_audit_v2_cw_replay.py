from collections import Counter
import json
import os
from pathlib import Path
import re
import yaml
import logging
from go2_thinking_boundary import action_after_thinking
logging.disable(logging.CRITICAL)

import torch
from transformers import AutoTokenizer
from sglang.srt.entrypoints.openai.protocol import Tool
from sglang.srt.function_call.function_call_parser import FunctionCallParser

root = Path(os.environ["z"])
model = next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
tok = AutoTokenizer.from_pretrained(model, local_files_only=True)
known = "search"
tools = [Tool.model_validate(item["tool_schema"]) for item in yaml.safe_load(Path("code/search_tool.yaml").read_text())["tools"]]
parser = FunctionCallParser(tools, "qwen3_coder")
def parse(text):
    if not parser.has_tool_call(text):
        return []
    try:
        return [item.name for item in parser.parse_non_stream(text)[1]]
    except (AttributeError,json.JSONDecodeError):
        return []

def digest_data():
    stats=Counter()
    ranked = []
    for half in ("A01","A23"):
        batch = torch.load(root/"data"/f"{half}.pt",map_location="cpu",weights_only=True)
        audit = json.loads((root/"data"/f"{half}.json").read_text())
        for i,a in enumerate(audit):
            parsed=Counter()
            examples = []
            for k,turn in enumerate(a["rounds"],1):
                stats["rounds"]+=1
                start,size = turn["offset"],turn["sampled"]
                if size==10000:
                    continue
                ids=batch["responses"][i,start:start+size].tolist()
                text=tok.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
                prefix,close,tail=text.rpartition("</think>")
                all_names=parse(text)
                parsed["named"]+=len(all_names)
                parsed["unknown"]+=sum(v!=known for v in all_names)
                after=parse(action_after_thinking(text))
                parsed["suffix_named"]+=len(after)
                parsed["suffix_unknown"]+=sum(v!=known for v in after)
                parsed["suffix_changed"]+=int(after!=all_names)
                if close:
                    inside=parse(prefix)
                    inside_unknown=sum(v!=known for v in inside)
                    parsed["unknown_inside"]+=inside_unknown
                    parsed["known_inside"]+=sum(v==known for v in inside)
                    if inside_unknown:
                        examples.append({"half":half,"row":i,"round":k,"unknown_tool_calls_before_think_end":inside_unknown})
            stats["rows"]+=1
            stats["saved_named"]+=a["named"]
            stats["saved_unknown"]+=a["unknown"]
            if parsed["named"]==a["named"] and parsed["unknown"]==a["unknown"]:
                stats["matched_rows"]+=1
                stats["matched_named"]+=a["named"]
                stats["matched_unknown"]+=a["unknown"]
                stats["matched_unknown_inside"]+=parsed["unknown_inside"]
                stats["matched_known_inside"]+=parsed["known_inside"]
                stats["matched_suffix_named"]+=parsed["suffix_named"]
                stats["matched_suffix_unknown"]+=parsed["suffix_unknown"]
                stats["matched_suffix_changed_rounds"]+=parsed["suffix_changed"]
                ranked.extend(examples)
    return {"statistics":dict(stats),"location_receipts":ranked}

print(json.dumps(digest_data(),ensure_ascii=False,indent=2))
