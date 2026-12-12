#!/bin/bash
# Same-state comparison of MC-pending and fantasy batches (issue 343; see batch_check.py).
#   ARRAY=0-47 orc.sh submit job SHA batch_check.sbatch
# The array index is the seed; q = 2, 4 and 8 run side by side, one core each.
# Environment: RUN, CODE (set by orc.sh), QS (default "2 4 8").
#SBATCH --job-name=dal343-batch-check
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=3
#SBATCH --mem=24G
#SBATCH --time=02:00:00

set -uo pipefail
ulimit -c 0
SEED="${SLURM_ARRAY_TASK_ID:?run as an array task}"
cd "$RUN"
source "$RUN/venv/bin/activate"
export PYTHONPATH="$CODE" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
OUT="out/batch_check"
mkdir -p "$OUT/logs" "$OUT/provenance"
START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
pids=(); cmds=(); globs=(); logs=(); inputs=()
for q in ${QS:-2 4 8}; do
    cmd="python -m benchmarks.partial_kgfn.orc.batch_check --root out/step3 --out $OUT --seed $SEED --q $q"
    cmds+=("$cmd"); globs+=("q${q}_seed${SEED}.json"); logs+=("q${q}_seed${SEED}.log")
    inputs+=("out/step3/eifn/q${q}/pending_seed${SEED}.json")
    /usr/bin/time -v $cmd > "$OUT/logs/q${q}_seed${SEED}.log" 2>&1 &
    pids+=($!)
done
codes=()
for p in "${pids[@]}"; do
    wait "$p"; codes+=($?)
done
END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
for l in "${logs[@]}"; do
    sed -i -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$(id -u)\b#<uid>#g" "$OUT/logs/$l"
done
python "$CODE/benchmarks/partial_kgfn/orc/provenance.py" --run "$RUN" --code "$CODE" \
    --out "$OUT/provenance/batch_check_seed$SEED.json" --start "$START" --end "$END" --codes "${codes[*]}" \
    --inputs "${inputs[@]}" "out/step3/init/seed$SEED.json" "out/step3/optimum.json" \
    --outputs "$OUT" --glob "${globs[@]}" --logs "$OUT/logs" --log-glob "${logs[@]}" \
    --commands "${cmds[@]}"
echo "batch_check seed $SEED: exit codes ${codes[*]}"
