#!/bin/sh
# Keep about TARGET CPU-bound jobs running: whenever fewer are alive, start another
# run_queue.py runner (they share queue.txt through ckpt/claims). Stops spawning at 11:40 UTC.
TARGET=${TARGET:-7}
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BOFN_NO_REC=1
i=10
while [ "$(date -u +%H%M)" -lt 1140 ]; do
  q=$(ps -eo args | awk '$1 ~ /bofn-venv/ && $2 == "run_queue.py"' | wc -l)
  o=$(ps -eo args | awk '$1 ~ /bofn-venv/ && ($2 == "check/replay_old.py" || $2 == "check/check_search.py")' | wc -l)
  b=$(ps -eo pid,args | awk '$2 ~ /bofn-venv/ && $3 == "run_opt.py" && /--kinds eifn_reuse/' | wc -l)
  a=0; for p in 11723 11724 11725; do kill -0 $p 2>/dev/null && a=$((a+1)); done
  n=$((q + o + b + a))
  if [ "$n" -lt "$TARGET" ]; then
    i=$((i+1))
    echo "$(date -u +%H:%M:%S) busy=$n (queue $q, checks $o, poolB $b, poolA $a): starting runner w$i"
    nohup /tmp/bofn-venv/bin/python run_queue.py --queue queue.txt --log logs/queue_cells.log >> logs/queue_w$i.log 2>&1 &
    sleep 20
  fi
  sleep 40
done
echo "$(date -u +%H:%M:%S) past 11:40, supervisor exits"
