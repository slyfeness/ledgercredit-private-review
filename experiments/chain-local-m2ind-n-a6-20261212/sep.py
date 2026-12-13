from prepare import *
src=(R/'serve_m2ind.sh').read_text()
assert '"reasoning_end_str":"</think>"' in src
(R/'serve_sep.sh').write_text(src.replace('"reasoning_end_str":"</think>"','"reasoning_end_str":"</think>\\n\\n"'))
(R/'batch_sep.sh').write_text((R/'batch.sh').read_text().replace('serve_m2ind.sh "$PWD" "$1"', 'serve_sep.sh "$PWD" base').replace('drive6.py','driver_sep.py'))
assert not read(R/'M0/base/M0.json')['ok']
write(R/'CONFIG_pre.json',read(R/'CONFIG.json'))
write(R/'FREEZE_pre.json',read(R/'FREEZE.json'))

