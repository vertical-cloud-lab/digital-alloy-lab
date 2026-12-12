#!/bin/bash
# Scaling curves for options (a)-(e) (issue 343): one array task per number of MCMC draws M,
# each running K = 2..6 chain nodes x five options, one cell per process (scaling.py).
#   ARRAY=0-5 orc.sh submit job SHA scaling.sbatch
# Environment: RUN, CODE (set by orc.sh), DRAWS (the M list the array indexes).
#SBATCH --job-name=dal343-scaling
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=128G
#SBATCH --time=04:00:00

set -uo pipefail
ulimit -c 0
cd "$RUN"
source "$RUN/venv/bin/activate"
export PYTHONPATH="$CODE" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
read -r -a DR <<< "${DRAWS:-8 16 32 64 128 256}"
M="${DR[$SLURM_ARRAY_TASK_ID]}"
OUT=out/scaling
mkdir -p "$OUT/logs" "$OUT/provenance"
START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
cmd="python -m benchmarks.partial_kgfn.orc.scaling --out $OUT --draws $M --nodes 2 3 4 5 6 --cell-mem-gb 112 ${EXTRA:-}"
$cmd > "$OUT/logs/scaling_M$M.log" 2>&1
code=$?
END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
sed -i -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" "$OUT/logs/scaling_M$M.log"
python "$CODE/benchmarks/partial_kgfn/orc/provenance.py" --run "$RUN" --code "$CODE" \
    --out "$OUT/provenance/scaling_M$M.json" --start "$START" --end "$END" --codes "$code" \
    --outputs "$OUT" --glob "scaling_M$M.jsonl" --logs "$OUT/logs" --log-glob "scaling_M$M.log" \
    --commands "$cmd"
echo "scaling M=$M: exit $code"
