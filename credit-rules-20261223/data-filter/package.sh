source env.sh
export CUDA_VISIBLE_DEVICES=''
"$py" -u format.py
"$py" -u screen_report.py
sha256sum train.parquet val.parquet train.ids val.ids screen.json split.json flags.json SCREEN.md > SCREEN.sha256
sha256sum -c SCREEN.sha256
touch SCREEN.ok
