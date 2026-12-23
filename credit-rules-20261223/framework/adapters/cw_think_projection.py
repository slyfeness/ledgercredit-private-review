"""Give the existing CW function parser only the actual action suffix."""
import difflib
from pathlib import Path
file = Path("work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py")
before = file.read_text()
old = """                else:
                    if self._function_call_parser and self._function_call_parser.has_tool_call(content):
                        finish_reason_type = FinishReasonTypeEnum.TOOL_CALL
                        _req.state = AsyncRolloutRequestStateEnum.TOOL_CALLING
                        try:
                            normed_content, tool_calls = self._function_call_parser.parse_non_stream(content)"""
new = """                else:
                    parser_input = content
                    reasoning_prefix = ""
                    if _req.chat_template_kwargs.get("enable_thinking") is True:
                        from go2_thinking_boundary import action_after_thinking
                        parser_input = action_after_thinking(content)
                        reasoning_prefix = content[:len(content)-len(parser_input)]
                    if self._function_call_parser and self._function_call_parser.has_tool_call(parser_input):
                        finish_reason_type = FinishReasonTypeEnum.TOOL_CALL
                        _req.state = AsyncRolloutRequestStateEnum.TOOL_CALLING
                        try:
                            normed_content, tool_calls = self._function_call_parser.parse_non_stream(parser_input)
                            normed_content = reasoning_prefix + normed_content"""
assert before.count(old)==1
after = before.replace(old,new)
compile(after,str(file),"exec")
file.write_text(after)
Path("proof/CW_THINK_PROJECTION.patch").write_text("".join(difflib.unified_diff(
    before.splitlines(True),after.splitlines(True),"a/"+str(file),"b/"+str(file))))
