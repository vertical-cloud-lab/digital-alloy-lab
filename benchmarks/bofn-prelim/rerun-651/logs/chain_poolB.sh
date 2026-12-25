#!/bin/sh
# After pool B (kappa = 1 cheap planners, PID 11300) ends, its CPU joins the shared queue (queue.txt).
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BOFN_NO_REC=1
while kill -0 11300 2>/dev/null; do sleep 20; done
/tmp/bofn-venv/bin/python run_queue.py --queue queue.txt --log logs/queue_cells.log >> logs/queue_w3.log 2>&1
