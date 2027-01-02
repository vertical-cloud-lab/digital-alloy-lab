#!/bin/bash
# One seed of EIFN with powder reuse on the LPBF network (PR 468, reuse_eifn.py). Submitted by
# reuse_eifn.sh through orc.sh (`orc.sh submit job SHA reuse_eifn.sbatch`), one array task per seed.
# Environment: RUN (this session's folder on ORC), CODE (the code snapshot), ARM (reuse, choice or
# new), TAG (suffix of the result files, for pilots), EXTRA (more arguments, e.g. --max-evals 2),
# THREADS (torch threads, default 1, as the stored EIFN arm). A task that is cut off resumes from
# its steps file when submitted again; its log is appended to.
#SBATCH --job-name=dal343-reuse
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=06:00:00

set -uo pipefail
ulimit -c 0  # no core dumps
SEED="${SLURM_ARRAY_TASK_ID:?run as an array task}"
cd "$RUN"  # paths below are relative to the run folder, so no home path reaches a result
source "$RUN/venv/bin/activate"
export PYTHONPATH="$CODE" OMP_NUM_THREADS="${THREADS:-1}" MKL_NUM_THREADS="${THREADS:-1}" OPENBLAS_NUM_THREADS="${THREADS:-1}" PYTHONHASHSEED=0
OUT_REL="out/reuse"
OUT="$RUN/$OUT_REL"
LOGS="$OUT/logs"
mkdir -p "$LOGS" "$OUT/provenance"
NAME="${ARM:?}${TAG:-}_seed${SEED}"
START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
cmd="python -m benchmarks.partial_kgfn.orc.reuse_eifn --arm $ARM --seed $SEED --out $OUT_REL ${TAG:+--tag $TAG} ${EXTRA:-}"
echo "== $START task ${SLURM_ARRAY_JOB_ID:-}_${SEED}: $cmd" >> "$LOGS/$NAME.log"
/usr/bin/time -v $cmd >> "$LOGS/$NAME.log" 2>&1
code=$?
END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
sed -i -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$(id -u)\b#<uid>#g" "$LOGS/$NAME.log"
python "$CODE/benchmarks/partial_kgfn/orc/provenance.py" \
    --run "$RUN" --code "$CODE" --out "$OUT/provenance/reuse_${NAME}_${SLURM_ARRAY_JOB_ID:-0}.json" \
    --start "$START" --end "$END" --codes "$code" \
    --outputs "$OUT/reuse/q1" --glob "${NAME}.json" "${NAME}.steps.jsonl" --logs "$LOGS" --log-glob "$NAME.log" \
    --inputs "$CODE/benchmarks/partial_kgfn/orc/results_followup/c_lpbf/init/seed${SEED}.json" \
             "$CODE/benchmarks/partial_kgfn/orc/results_followup/c_lpbf/optimum.json" \
    --commands "$cmd"
echo "seed $SEED $ARM${TAG:-}: exit code $code"
