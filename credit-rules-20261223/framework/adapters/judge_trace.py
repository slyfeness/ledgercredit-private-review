def restore_prefill(messages):
    """Qwen3.5 opening tag belongs to the prompt. Reconstruct for CW trace only."""
    trace=[dict(m) for m in messages]
    for msg in trace:
        if msg.get("role")=="assistant":
            body=msg["content"]
            if not body.lstrip().startswith("<think>"):
                msg["content"]="<think>\n"+body
    return trace
