#!/bin/bash
# Hosted check of BoTorch's sample_around_best (issue 343, PR 381): EIFN with MC pending
# points at q = 2, 4 and 8, one seed after another, each run under nice, timeout and a
# memory cap. It reads copies of the committed initial fits and optimum.json (seeds 0-11
# from results/mcmc_batch/init/, 12-47 from orc/results/step3/init/), so its runs pair with
# the first ORC session's pending_local (local starts) and pending (default starts) runs.
#
#   ARM="--sample-around-best --sab-sigma 1e-3" TAG=_sab SEEDS="0 1 2" bash mcmc_sab_hosted.sh
#   ARM="--local-starts" TAG=_local_hosted SEEDS="0 1 2" bash mcmc_sab_hosted.sh   # a hosted control
#   MODE=state SEEDS="0 1 2" bash mcmc_sab_hosted.sh   # the same-state check (mcmc_sab_state.py)
#
# Results: results/mcmc_batch/sample_around_best/eifn/q{q}/pending{TAG}_seed{s}.json (state/ for
# MODE=state), with one log per run in logs/. Existing results are skipped, so a stopped driver
# can be restarted. A tag must not be _local or _logmax, which name ORC's runs in mcmc_sab.py.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here/../../.."
PY="${PY:-python}"
OUT=benchmarks/partial_kgfn/results/mcmc_batch/sample_around_best
: "${SEEDS:?set SEEDS}"
mkdir -p "$OUT/init" "$OUT/logs"
cp -n benchmarks/partial_kgfn/results/mcmc_batch/init/seed*.json "$OUT/init/" 2>/dev/null
cp -n benchmarks/partial_kgfn/orc/results/step3/init/seed*.json "$OUT/init/" 2>/dev/null
cp -n benchmarks/partial_kgfn/orc/results/step3/optimum.json "$OUT/" 2>/dev/null
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONHASHSEED=0
if [ "${MODE:-runs}" = state ]; then
    for s in $SEEDS; do
        for q in ${QS:-2 4 8}; do
            [ -f "$OUT/state/q${q}_seed$s.json" ] && continue
            systemd-run --user --scope -q -p MemoryMax="${MEM:-6G}" nice -n 10 timeout "${TIMEOUT:-3600}" \
                "$PY" -m benchmarks.partial_kgfn.extras.mcmc_sab_state --seed "$s" --q "$q" \
                > "$OUT/logs/state_q${q}_seed$s.log" 2>&1
            echo "$(date -u +%H:%M:%S) state seed $s q $q: exit $?"
        done
    done
    exit 0
fi
: "${ARM:?set ARM, e.g. --sample-around-best --sab-sigma 1e-3}" "${TAG:?set TAG, e.g. _sab}"
case "$TAG" in _local|_logmax|"") echo "TAG $TAG would shadow ORC's runs" >&2; exit 2 ;; esac
for s in $SEEDS; do
    for q in ${QS:-2 4 8}; do
        log="$OUT/logs/pending${TAG}_q${q}_seed${s}.log"
        [ -f "$OUT/eifn/q$q/pending${TAG}_seed$s.json" ] && continue
        # shellcheck disable=SC2086
        systemd-run --user --scope -q -p MemoryMax="${MEM:-6G}" nice -n 10 timeout "${TIMEOUT:-3600}" \
            "$PY" -m benchmarks.partial_kgfn.orc.step3 run --out "$OUT" --family eifn --method pending \
            --q "$q" --seed "$s" --no-wilson --tag "$TAG" $ARM > "$log" 2>&1
        echo "$(date -u +%H:%M:%S) $TAG seed $s q $q: exit $?"
    done
done
