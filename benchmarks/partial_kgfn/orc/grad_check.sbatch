#!/bin/bash
# Gradients of MC-pending vs. fantasy acquisitions late in a run (issue 343; see grad_check.py).
#   ARRAY=0-47 orc.sh submit job SHA grad_check.sbatch
# The array index is the seed; q = 2, 4 and 8 run side by side, one core each.
# Environment: RUN, CODE (set by orc.sh), QS (default "2 4 8"), TAG (suffix for the provenance
# file when only some q of a seed are rerun, e.g. after the first array ran out of memory).
#SBATCH --job-name=dal343-grad-check
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=3
#SBATCH --mem=16G
#SBATCH --time=01:00:00

set -uo pipefail
ulimit -c 0
SEED="${SLURM_ARRAY_TASK_ID:?run as an array task}"
cd "$RUN"
source "$RUN/venv/bin/activate"
export PYTHONPATH="$CODE" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
OUT="out/grad_check2"
mkdir -p "$OUT/logs" "$OUT/provenance"
START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
pids=(); cmds=(); globs=(); logs=(); inputs=()
for q in ${QS:-2 4 8}; do
    cmd="python -m benchmarks.partial_kgfn.orc.grad_check --root out/step3 --out $OUT --seed $SEED --q $q"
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
    --out "$OUT/provenance/grad_check_seed$SEED${TAG:-}.json" --start "$START" --end "$END" --codes "${codes[*]}" \
    --inputs "${inputs[@]}" "out/step3/init/seed$SEED.json" "out/step3/optimum.json" \
    --outputs "$OUT" --glob "${globs[@]}" --logs "$OUT/logs" --log-glob "${logs[@]}" \
    --commands "${cmds[@]}"
echo "grad_check seed $SEED: exit codes ${codes[*]}"
