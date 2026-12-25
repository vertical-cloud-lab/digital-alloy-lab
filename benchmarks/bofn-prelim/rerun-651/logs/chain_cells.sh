#!/bin/sh
# Run the cells listed in $1 ("kind kappa seed" per line) one after another, skipping any cell
# whose result already exists. Used after 10:38 on issue 651 for the kappa = 0 spot check, outside
# run_queue.py because every queue deadline had been closed to finish the kappa = 1 pKGFN cells.
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BOFN_NO_REC=1 BOFN_QUEUE=1
while read -r kind kappa seed; do
  case "$kind" in ''|\#*) continue;; esac
  k=$(python3 -c "print(f'{float($kappa):g}')")
  [ -f "results-opt/k$k/${kind}_s$seed.json" ] && continue
  t0=$(date +%s)
  /tmp/bofn-venv/bin/python run_opt.py --kappas "$kappa" --seeds "$seed" --kinds "$kind" --workers 1 --out results-opt >> "$2" 2>&1
  echo "$(date -u +%H:%M:%S) k$k ${kind}_s$seed $(( $(date +%s) - t0 ))s" >> logs/chain_cells.log
done < "$1"
