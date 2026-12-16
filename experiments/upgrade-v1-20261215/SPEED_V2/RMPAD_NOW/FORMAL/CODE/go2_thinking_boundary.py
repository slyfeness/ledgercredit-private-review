"""Prepare search actions without changing the sampled text or token tensors."""
THINK_END = "</think>"


def action_after_thinking(text):
    """Return the text following the last completed thinking section."""
    end = text.rfind(THINK_END)
    return text[end + len(THINK_END):] if end >= 0 else ""
