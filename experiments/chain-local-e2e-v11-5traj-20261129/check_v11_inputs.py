"""Verify staged inputs and measure the token effect of the before-only change on CPU."""
import os
from pathlib import Path
import sys

from build_v11_inputs import ALIASES, read, render, write
from run_v11 import load_cases


def main():
    work, raw, base = map(Path,sys.argv[1:])
    assert os.environ['HF_HUB_OFFLINE'] == os.environ['TRANSFORMERS_OFFLINE'] == '1'
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(base/'models/Qwen3.5-27B',local_files_only=True,trust_remote_code=False)
    cases,_ = load_cases(work, evaluation_files=False)
    frozen=read(work/'PROMPT_V11.json')
    def count(messages):
        encoded=tokenizer.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=True)
        return len(encoded['input_ids'] if hasattr(encoded,'keys') else encoded)
    receipt={}
    for alias in ALIASES:
        expected, messages=cases[alias]
        obj=read(raw/f'{alias}.json')
        assert len(obj['steps'])==expected
        outcome='W' if any(x['answer'].strip() for x in obj['steps']) else 'N'
        current,_=render(alias,obj,{},outcome)
        assert current == (work/'INPUTS_V11'/f'{alias}.md').read_text(encoding='utf-8')
        repeated,_=render(alias,obj,{},outcome,deduplicate_before=False)
        alternative=[messages[0],{'role':'user','content':frozen['user'].format(expected_steps=expected,prompt_text=repeated)}]
        actual, reference=count(messages),count(alternative)
        receipt[alias]=dict(prompt_tokens=actual,with_duplicate_before_tokens=reference,before_only_saved_tokens=reference-actual,
                            max_tokens=min(24576,65536-actual-512))
    assert all(x['before_only_saved_tokens']>0 and x['max_tokens']>0 for x in receipt.values())
    write(work/'CPU_PREFLIGHT.json',receipt)
    print('All staged files match and all five cases fit in 65536 tokens.', flush=True)


if __name__=='__main__':
    main()
