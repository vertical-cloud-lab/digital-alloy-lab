#!/bin/bash
# The runs behind this folder's table, on a GitHub runner (4 cores), with ORC's package versions
# in a Python 3.12 venv. OLD and NEW are checkouts of 8278b836 and 7cdb8e8e; OUT/{old,new} each
# hold init/seed{0,21}.json and optimum.json, copied from ../results_followup/c_lpbf/.
# Usage: commands.sh ROOT OUT   (run once with the old checkout, once with the new one)
ROOT=$1; OUT=$2
HERE=$(cd "$(dirname "$0")" && pwd)
STORED=$HERE/../results_pkgfn/pk_lpbf/pkgfn/q1

early() {  # early NODES SEED STEPS THREADS [extra]: the stored runs' command line, a few steps
  local nodes=$1 seed=$2 steps=$3 threads=$4; shift 4
  local chunk=2; [ "$nodes" = point ] && chunk=8
  (cd "$ROOT" && OMP_NUM_THREADS=$threads python -W ignore -m benchmarks.partial_kgfn.orc.step3 run --out "$OUT" \
    --problem lpbf --n-init 16 --no-wilson --grid 128 --inner-local 128 --sab-sigma 0.025 --n-cand 16 \
    --window-draws 16 --family pkgfn --method pending --q 1 --seed "$seed" --chunk $chunk --nodes "$nodes" \
    --max-batches "$steps" "$@")
}

early saas 21 4 2
early saas 0 6 2
early point 21 4 1
early point 0 6 1
(cd "$ROOT" && OMP_NUM_THREADS=2 python -W ignore "$HERE/late_state.py" --stored "$STORED/pending_long_seed0.json.gz" \
  --b 267 --out "$OUT/late_a_seed0_b267.json")
(cd "$ROOT" && OMP_NUM_THREADS=1 python -W ignore "$HERE/late_state.py" --stored "$STORED/pending_point_long_seed21.json.gz" \
  --b 267 --out "$OUT/late_d_seed21_b267.json")
# the replay: the old code's log of `early saas 21 4 2`, cut after 3 steps and part of the 4th line
OUT=${OUT}_r early saas 21 5 2 --replay-log "$HERE/out/replay_seed21.log"
