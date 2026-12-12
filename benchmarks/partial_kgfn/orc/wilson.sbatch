#!/bin/bash
# Greedy vs. joint q-batch EI (Wilson et al. 2018) on each seed's initial SAAS fit (issue 343).
#   ARRAY=0-23 orc.sh submit job SHA wilson.sbatch
# The array index is the seed. Environment: RUN, CODE (set by orc.sh), EXTRA, OUTNAME.
#SBATCH --job-name=dal343-wilson
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00

set -uo pipefail
ulimit -c 0
SEED="${SLURM_ARRAY_TASK_ID:?run as an array task}"
cd "$RUN"
source "$RUN/venv/bin/activate"
export PYTHONPATH="$CODE" OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 PYTHONHASHSEED=0
OUT="out/${OUTNAME:-wilson}"
mkdir -p "$OUT/logs" "$OUT/provenance"
START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
cmd="python -m benchmarks.partial_kgfn.orc.wilson --out $OUT --init out/step3 --seed $SEED ${EXTRA:-}"
/usr/bin/time -v $cmd > "$OUT/logs/wilson_seed$SEED.log" 2>&1
code=$?
END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
sed -i -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" "$OUT/logs/wilson_seed$SEED.log"
python "$CODE/benchmarks/partial_kgfn/orc/provenance.py" --run "$RUN" --code "$CODE" \
    --out "$OUT/provenance/wilson_seed$SEED.json" --start "$START" --end "$END" --codes "$code" \
    --inputs "out/step3/init/seed$SEED.json" \
    --outputs "$OUT" --glob "*_seed$SEED.json" --logs "$OUT/logs" --log-glob "wilson_seed$SEED.log" \
    --commands "$cmd"
echo "wilson seed $SEED: exit $code"
