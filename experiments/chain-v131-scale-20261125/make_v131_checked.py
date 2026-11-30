from pathlib import Path
old=Path.cwd().parent/"chain-v13-scale-20261125"
s=(old/"v13_checked.py").read_text(encoding="utf-8")
s=s.replace("Run an identical medium request for each high request that reaches the output cap.",
            "Retry a capped request once with the same payload and configuration.")
s=s.replace("request_with_fallback","request_with_truncation_retry").replace("fallback_medium","truncation_retry")
s=s.replace('key+".medium",prompt,payload,{**cfg,"reasoning_effort":"medium"}',
            'key+".length-retry",prompt,payload,cfg')
s=s.replace('"medium_output_truncated"','"retry_output_truncated"')
Path("v131_checked.py").write_bytes(s.encode("utf-8"))
