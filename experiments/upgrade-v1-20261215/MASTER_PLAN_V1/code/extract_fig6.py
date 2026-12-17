"""Extract Appendix F, Figure 6; do not typeset, translate or correct its text."""
from hashlib import sha256
from pathlib import Path
from html import unescape
import re, sys

def extract(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != '8a96e795149ae5bb43d41f90fb57093c876a30d4ec39868550d3193bea7f79f5':
        raise ValueError('expected the archived arXiv:2610.25269v1 HTML')
    markup = raw.decode().split('Prompt for Outcome Rewards</span>',1)[1].split('</foreignObject>',2)[1]
    paragraphs = [unescape(re.sub(r'<[^>]*>', '', p)).strip()
                  for p in re.split(r'<br class="ltx_break">', markup)]
    assert len(paragraphs)==8 and paragraphs[0].startswith('Judge whether')
    prompt = '\n\n'.join(paragraphs)
    assert re.findall(r'{(\w+)}', prompt)==['question','response','correct_answer']
    return prompt

if __name__ == '__main__':
    text = extract(sys.argv[1]).encode()
    Path(sys.argv[2]).write_bytes(text)
    print(len(text),sha256(text).hexdigest())
