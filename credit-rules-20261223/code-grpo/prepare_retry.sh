source env.sh
export CUDA_VISIBLE_DEVICES=''
for f in configure.py judges.py observe.py verl/trainer/ppo/ray_trainer.py;do
 test ! -L "$f"
 cp "$PRE/$f" "$f"
done
exec bash setup100.sh
