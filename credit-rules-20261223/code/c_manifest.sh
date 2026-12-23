source env.sh
export CUDA_VISIBLE_DEVICES=''
bash b_check.sh
bash test_queue.sh "$W/wr_queue.sh"
bash protect.sh
test ! -e APPROVED.sha256
