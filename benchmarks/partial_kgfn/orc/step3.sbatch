#!/bin/bash
# One seed of the step 3 batch benchmark (issue 343): every q and method of one family,
# each run on its own core, plus the SAASBO node variants at q = 1. Submitted by orc.sh:
#   FAMILY=eifn sbatch --array=0-23 step3.sbatch
# The array index is the seed. Environment: RUN (this session's folder on ORC), CODE (the
# code snapshot: benchmarks/ at one commit, with that commit in CODE/COMMIT), FAMILY,
# EXTRA (extra arguments for every run, e.g. for a smoke test), RUNS (override the run list),
# OUTNAME (output folder under RUN/out, default step3), TAG (suffix for the provenance file
# when RUNS is a different group of runs for the same seed), RUNTAG (suffix for the result
# and log files of control runs, passed as --tag).
#SBATCH --job-name=dal343-step3
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=9
#SBATCH --mem=64G
#SBATCH --time=04:30:00
#SBATCH --output=%x-%A_%a.out

set -uo pipefail
ulimit -c 0  # no core dumps
SEED="${SLURM_ARRAY_TASK_ID:?run as an array task}"
cd "$RUN"  # paths below are relative to the run folder, so no home path reaches a result
source "$RUN/venv/bin/activate"
# THREADS (default 1): torch threads per run; issue 464's pKGFN runs on the LPBF network use 2
export PYTHONPATH="$CODE" OMP_NUM_THREADS="${THREADS:-1}" MKL_NUM_THREADS="${THREADS:-1}" OPENBLAS_NUM_THREADS="${THREADS:-1}" PYTHONHASHSEED=0
OUT_REL="out/${OUTNAME:-step3}"
OUT="$RUN/$OUT_REL"
LOGS="$OUT/logs/$FAMILY"
mkdir -p "$LOGS" "$OUT/provenance"
START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

# q = 1 is the sequential reference (pending and fantasy coincide there); point and map
# are the SAASBO extension's node variants, at q = 1.
DEFAULT_RUNS="pending:1:saas pending:2:saas fantasy:2:saas pending:4:saas fantasy:4:saas pending:8:saas fantasy:8:saas pending:1:point pending:1:map"
RUNS="${RUNS:-$DEFAULT_RUNS}"

pids=()
cmds=()
globs=()
logglobs=()
for r in $RUNS; do
    IFS=: read -r method q nodes <<< "$r"
    tag=""; [ "$nodes" != saas ] && tag="_$nodes"
    rt="${RUNTAG:-}"
    globs+=("q${q}/${method}${tag}${rt}_seed${SEED}.json")
    logglobs+=("${method}_q${q}_${nodes}${rt}_seed${SEED}.log")
    log="$LOGS/${method}_q${q}_${nodes}${rt}_seed${SEED}.log"
    cmd="python -m benchmarks.partial_kgfn.orc.step3 run --out $OUT_REL --family $FAMILY --method $method --q $q --nodes $nodes --seed $SEED ${rt:+--tag $rt} ${EXTRA:-}"
    cmds+=("$cmd")
    /usr/bin/time -v $cmd > "$log" 2>&1 &
    pids+=($!)
done
codes=()
for p in "${pids[@]}"; do
    wait "$p"; codes+=($?)
done
END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
# scrub home paths, the username and the user id from the logs before they are hashed
for g in "${logglobs[@]}"; do
    f="$LOGS/$g"; [ -f "$f" ] || continue
    sed -i -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$(id -u)\b#<uid>#g" "$f"
done

python "$CODE/benchmarks/partial_kgfn/orc/provenance.py" \
    --run "$RUN" --code "$CODE" --out "$OUT/provenance/step3_${FAMILY}${TAG:-}_seed${SEED}.json" \
    --start "$START" --end "$END" --codes "${codes[*]}" \
    --outputs "$OUT/$FAMILY" --glob "${globs[@]}" --logs "$LOGS" --log-glob "${logglobs[@]}" \
    --inputs "$OUT/init/seed${SEED}.json" "$OUT/optimum.json" \
    --commands "${cmds[@]}"
echo "seed $SEED $FAMILY: exit codes ${codes[*]}"
