#!/bin/sh
# Pool B queue after the kappa = 1 cheap planners: no-floor variants, then kappa = 0 and 0.5 cheap planners.
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BOFN_NO_REC=1
while kill -0 11300 2>/dev/null; do sleep 20; done
PY=/tmp/bofn-venv/bin/python
$PY run_opt.py --kappas 1.0 --seeds 0-19 --kinds tiered_nofloor ei_nofloor tiered_naive_nofloor --workers 1 --kind-major >> logs/k1_nofloor.log 2>&1
$PY run_opt.py --kappas 0.0 --seeds 0-19 --kinds tiered eifn random ei eifn_reuse tiered_naive --workers 1 --kind-major >> logs/k0_cheap.log 2>&1
$PY run_opt.py --kappas 0.5 --seeds 0-19 --kinds tiered eifn random ei eifn_reuse tiered_naive --workers 1 --kind-major >> logs/k05_cheap.log 2>&1
