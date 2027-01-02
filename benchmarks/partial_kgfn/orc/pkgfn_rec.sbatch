#!/bin/bash
# Post-hoc recommendations for one seed's finished pKGFN runs (issue 343; see pkgfn_rec.py).
#   ARRAY=0-23 ROOTS="out/step3 out/step3_hd8" orc.sh submit job SHA pkgfn_rec.sbatch
# The array index is the seed. Environment: RUN, CODE (set by orc.sh), ROOTS (the out
# folders whose pkgfn/ runs to score, default out/step3), TAG (suffix for the provenance
# file when a seed is scored again after more of its runs finished). Runs already scored
# are skipped, so a later submission only adds the runs that finished since.
#SBATCH --job-name=dal343-pkgfn-rec
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=03:00:00

set -uo pipefail
ulimit -c 0
SEED="${SLURM_ARRAY_TASK_ID:?run as an array task}"
cd "$RUN"
source "$RUN/venv/bin/activate"
export PYTHONPATH="$CODE" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
for ROOT in ${ROOTS:-out/step3}; do
    mkdir -p "$ROOT/pkgfn_rec/logs" "$ROOT/provenance"
    START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    inputs=( "$ROOT"/pkgfn/q*/*_seed"$SEED".json )
    log="$ROOT/pkgfn_rec/logs/pkgfn_rec_seed$SEED${TAG:-}.log"
    cmd="python -m benchmarks.partial_kgfn.orc.pkgfn_rec --root $ROOT --seed $SEED --workers $SLURM_CPUS_PER_TASK"
    /usr/bin/time -v $cmd > "$log" 2>&1
    code=$?
    END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    sed -i -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$(id -u)\b#<uid>#g" "$log"
    globs=()
    for f in "${inputs[@]}"; do
        [ -f "$f" ] && globs+=("${f#"$ROOT"/pkgfn/}")
    done
    python "$CODE/benchmarks/partial_kgfn/orc/provenance.py" --run "$RUN" --code "$CODE" \
        --out "$ROOT/provenance/pkgfn_rec_seed$SEED${TAG:-}.json" --start "$START" --end "$END" --codes "$code" \
        --inputs "${inputs[@]}" "$ROOT/init/seed$SEED.json" "$ROOT/optimum.json" \
        --outputs "$ROOT/pkgfn_rec" --glob "${globs[@]:-none}" \
        --logs "$ROOT/pkgfn_rec/logs" --log-glob "pkgfn_rec_seed$SEED${TAG:-}.log" \
        --commands "$cmd"
    echo "pkgfn_rec $ROOT seed $SEED: exit $code, $(grep -c '^wrote' "$log") written, $(grep -c '^FAILED' "$log") failed"
done
