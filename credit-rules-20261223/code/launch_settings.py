"""Validate the sealed project's launch settings and emit literal shell assignments."""
import json
from pathlib import Path


def assignments(settings):
    rule=settings["credit_rule"]
    if rule not in ("winrate","v4") or settings["gpu_memory_utilization"]!="0.60":
        raise ValueError("Invalid credit rule or frozen GRPO KV fraction")
    yield "CREDIT_RULE",rule
    yield "GRPO_KV_FRACTION",settings["gpu_memory_utilization"]
    if rule=="winrate":
        steps=settings["WR_BUFFER_STEPS"]
        if type(steps) is not int or steps<1:
            raise ValueError("WR_BUFFER_STEPS must be a positive integer")
        yield "WR_BUFFER_STEPS",str(steps)
        return
    labels=settings["V4_LABELS"]
    if not isinstance(labels,str) or "\n" in labels or "\r" in labels or (
        labels!="text" and not Path(labels).is_file()
    ):
        raise ValueError("V4_LABELS must be text or an existing label file")
    yield "V4_LABELS",labels
    for name,allowed in (("V4_WASTE",("repeat","stall","judge")),("V4_SUBMIT",("split","full")),("V4_SCALE",("raw","grpo"))):
        if settings[name] not in allowed:
            raise ValueError(f"Invalid launch setting {name}")
        yield name,settings[name]


if __name__=="__main__":
    data=json.loads(Path(__file__).resolve().with_name("LAUNCH_SETTINGS.json").read_text())
    for key,value in assignments(data):
        print(f"{key}={value}")
