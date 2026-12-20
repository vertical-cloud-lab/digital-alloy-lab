#!/bin/bash
# Issue 464 (ORC, 2026-12-16): pKGFN on the lab's LPBF network against EIFN at equal cost.
# Runs on the ORC login node, from this session's folder, with a code snapshot of this branch
# unpacked by orc.sh (`orc.sh code SHA < code.tar`):
#
#   RUN=~/dal_hpc/runs/<thread>-<run id> bash pkgfn_lpbf.sh stage SHA    # C's initial fits and optimum
#   RUN=... bash pkgfn_lpbf.sh submit-manu SHA                           # Manu: pKGFN seeds 0-2, 10 steps,
#                                                                        # against the first session's runs
#   RUN=... bash pkgfn_lpbf.sh submit-smoke SHA                          # a few steps of every arm
#   RUN=... bash pkgfn_lpbf.sh submit-main SHA                           # the 48-seed arrays
#   RUN=... SEEDS=20,42 bash pkgfn_lpbf.sh resubmit-a SHA                # (a) tasks slowed by a shared core
#   RUN=... bash pkgfn_lpbf.sh submit-long SHA                           # (a) to the full budget, 48 h cap
#   RUN=... bash pkgfn_lpbf.sh submit-d-long SHA                         # (d) to the full budget, 9 h cap
#   RUN=... SEEDS=1,2,... bash pkgfn_lpbf.sh resume-a-long SHA           # (a) seeds that died, resumed from
#                                                                        # their logs (RUN/replay/), from home
#
# On 2026-12-16 every action ran from the snapshot of dca04b5. submit-main ran at 04:19 UTC.
# resubmit-a and submit-long were added to this file afterwards, and the same commands were run
# then with orc.sh directly: tasks 20 and 42 of the (a) array ran about 20 times slower than the
# others (each process got about one core in total from the two cores Slurm pinned it to, which it
# shared), so they were cancelled at 04:35 and resubmitted. And pKGFN (a) spends about 0.05 full
# evaluations a minute (mostly $1 CALPHAD and $100 single-track steps), so the 3 h 10 min cap
# stops it near a quarter of the budget; submit-long reruns the same 48 seeds with a 48 h cap,
# 32 GB and --chunk 2 (the fifth try), and submit-d-long the (d) seeds with a 9 h cap, to finish
# after the session (fetch_pkgfn.sh brings them back). OMP_WAIT_POLICY=PASSIVE (in both) only
# changes how idle threads wait, and the malloc settings of submit-long only where memory is
# placed, not the numbers. The (a) runs of submit-main have no malloc settings, and 10 GB: those
# that reached the 10 GB limit before the cap were killed without a JSON, and the analysis
# reads their steps from their logs.
#
# Every arm starts from C's 16-point design and initial NUTS fits (orc/results_followup/c_lpbf/init,
# third session), seeds 0-47, q = 1, and writes to out/pk_lpbf:
#   pkgfn/q1/pending_seed{S}.json          pKGFN, option (a), the file's costs (atomization 200)
#   pkgfn/q1/pending_point_seed{S}.json    pKGFN, option (d) (extension)
#   pkgfn/q1/pending_atom20_seed{S}.json   pKGFN, option (a), atomization 20 (extension)
#   pkgfn/q1/pending_long_seed{S}.json     pKGFN, option (a), the file's costs, 48 h cap (submit-long)
#   pkgfn/q1/pending_point_long_seed{S}.json  pKGFN, option (d), 9 h cap (submit-d-long)
#   eifn/q1/pending_sab_s025_seed{S}.json  EIFN with sample_around_best (sigma 0.025), recording the
#                                          refined recommendation too
# C's own EIFN runs at q = 1 (BoTorch's default starts, the same cost per evaluation, 1051) are in
# the repo, orc/results_followup/c_lpbf/eifn/q1/pending_seed{S}.json. Job ids go to out/jobs.txt.
set -eo pipefail
ulimit -c 0
: "${RUN:?set RUN to the session folder}"
ACTION="${1:?stage|submit-manu|submit-smoke|submit-main|resubmit-a|submit-long|submit-d-long|resume-a-long}"
SHA="${2:?SHA}"
d="$RUN/code/${SHA:0:12}"
P="$d/benchmarks/partial_kgfn"
ORC="$P/orc/orc.sh"
[ -e "$d/COMMIT" ] || { echo "no snapshot $SHA" >&2; exit 1; }
jobs_txt="$RUN/out/jobs.txt"
mkdir -p "$RUN/out"
log_job() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $1 $2" >> "$jobs_txt"; echo "$1 $2"; }

LPBF="--problem lpbf --n-init 16 --no-wilson"
PK0="$LPBF --grid 128 --inner-local 128 --sab-sigma 0.025 --n-cand 16 --window-draws 16"
PK="$PK0 --max-seconds ${MAXSEC:-11400}"
EI="$LPBF --sample-around-best --sab-sigma 0.025 --refine-rec"

case "$ACTION" in
stage)
    for o in pk_lpbf pk_smoke; do
        mkdir -p "$RUN/out/$o/init"
        cp -n "$P/orc/results_followup/c_lpbf/init/"seed*.json "$RUN/out/$o/init/"
        cp -n "$P/orc/results_followup/c_lpbf/optimum.json" "$RUN/out/$o/"
        echo "$o: $(ls "$RUN/out/$o/init/"seed*.json | wc -l) initial fits"
    done
    mkdir -p "$RUN/out/manu_repro/init"
    cp -n "$P/results/mcmc_batch/init/"seed{0,1,2}.json "$RUN/out/manu_repro/init/"
    cp -n "$P/results/mcmc_batch/optimum.json" "$RUN/out/manu_repro/"
    ;;
submit-manu)
    # the first session's pKGFN at q = 1 (orc/results/step3/pkgfn/q1), 10 steps of seeds 0-2: the
    # group-aware knowledge gradient must choose the same node, input and value at every step
    j=$(OUTNAME=manu_repro RUNS="pending:1:saas" RUNTAG="_${SHA:0:7}" TAG="_${SHA:0:7}" EXTRA="--max-batches 10" \
        TIME=00:40:00 CPUS=1 MEM=8G bash "$ORC" submit step3 "$SHA" pkgfn 0-2 < /dev/null)
    log_job "$j" "Manu pKGFN q1 seeds 0-2, 10 steps, at ${SHA:0:7} (reproduction of the first session)"
    ;;
submit-smoke)
    j=$(OUTNAME=pk_smoke RUNS="pending:1:saas pending:1:point" EXTRA="$PK --max-batches 5" TAG=_smoke \
        TIME=01:00:00 CPUS=2 MEM=16G bash "$ORC" submit step3 "$SHA" pkgfn 0-1 < /dev/null)
    log_job "$j" "smoke: pKGFN (a) and (d), 5 steps, seeds 0-1"
    j=$(OUTNAME=pk_smoke RUNS="pending:1:saas" RUNTAG=_atom20 TAG=_smoke_atom20 \
        EXTRA="$PK --max-batches 5 --atomization-cost 20" TIME=01:00:00 CPUS=1 MEM=8G \
        bash "$ORC" submit step3 "$SHA" pkgfn 0 < /dev/null)
    log_job "$j" "smoke: pKGFN (a), atomization 20, 5 steps, seed 0"
    j=$(OUTNAME=pk_smoke RUNS="pending:1:saas" RUNTAG=_sab_s025 TAG=_smoke_sab EXTRA="$EI --evals 2" \
        TIME=01:00:00 CPUS=1 MEM=8G bash "$ORC" submit step3 "$SHA" eifn 0 < /dev/null)
    log_job "$j" "smoke: EIFN, sample_around_best, 2 evaluations, seed 0"
    ;;
submit-main)
    # option (a) runs get 2 torch threads (THREADS, step3.sbatch): its acquisition is 1.6 times faster
    j=$(OUTNAME=pk_lpbf RUNS="pending:1:saas" EXTRA="$PK" TAG=_a THREADS=2 \
        TIME=${PKTIME:-03:40:00} CPUS=2 MEM=10G bash "$ORC" submit step3 "$SHA" pkgfn 0-47 < /dev/null)
    log_job "$j" "pKGFN (a), LPBF network, the file's costs, seeds 0-47, 2 threads"
    j=$(OUTNAME=pk_lpbf RUNS="pending:1:point" EXTRA="$PK" TAG=_d THREADS=1 \
        TIME=${PKTIME:-03:40:00} CPUS=1 MEM=6G bash "$ORC" submit step3 "$SHA" pkgfn 0-47 < /dev/null)
    log_job "$j" "pKGFN (d), LPBF network, the file's costs, seeds 0-47"
    j=$(OUTNAME=pk_lpbf RUNS="pending:1:saas" RUNTAG=_atom20 TAG=_atom20 EXTRA="$PK --atomization-cost 20" THREADS=2 \
        TIME=${PKTIME:-03:40:00} CPUS=2 MEM=10G bash "$ORC" submit step3 "$SHA" pkgfn 0-47 < /dev/null)
    log_job "$j" "pKGFN (a), LPBF network, atomization 20, seeds 0-47, 2 threads"
    j=$(OUTNAME=pk_lpbf RUNS="pending:1:saas" RUNTAG=_sab_s025 TAG=_sab EXTRA="$EI" THREADS=1 \
        TIME=02:30:00 CPUS=1 MEM=6G bash "$ORC" submit step3 "$SHA" eifn 0-47 < /dev/null)
    log_job "$j" "EIFN q1, sample_around_best sigma 0.025, refined recommendation, LPBF network, seeds 0-47"
    ;;
resubmit-a)
    # first cancel the slow tasks of the (a) array (scancel <job>_<seed>); same settings
    j=$(OMP_WAIT_POLICY=PASSIVE OUTNAME=pk_lpbf RUNS="pending:1:saas" EXTRA="$PK" TAG=_a THREADS=2 \
        TIME=${PKTIME:-03:40:00} CPUS=2 MEM=10G bash "$ORC" submit step3 "$SHA" pkgfn "${SEEDS:?SEEDS=20,42}" < /dev/null)
    log_job "$j" "pKGFN (a), the file's costs, seeds $SEEDS resubmitted"
    ;;
submit-long)
    # The (a) runs grew until the 10 GB limit killed them near step 120. glibc's malloc
    # fragmentation was part of it: a fixed mmap threshold returns large freed blocks to the system
    # (resident memory stayed flat at 0.5 GB a step on a runner, against 0.77-0.92 GB and rising).
    # With it, ORC's resident memory between steps stays at 1.5-2.2 GB, but each step's peak still
    # grows by about 100 MB: the knowledge-gradient step's batched working set (memprobe_pkgfn.py).
    # --chunk 2 (2 candidates at a time instead of 8) cut that step's peak 3.5 times on a runner,
    # with the same choices and regrets at every step and 7% more acquisition time. Tries:
    # 16440246 (10 GB, cancelled at 07:12 UTC), 16442796 (16 GB, cancelled at 07:55 near step 40),
    # 16443545 (64 GB, cancelled at 08:16), 16443986 (chunk 2, 32 GB, 24 h cap: its peaks grew about
    # 25 MB a step, 1.28 GB at step 34, but if each step keeps slowing as in the 3 h 10 min runs
    # about half its seeds would reach the cap short of the budget, so it was cancelled at 08:55),
    # then this one: chunk 2, 32 GB and a 48 h cap (m12 allows 3 days)
    j=$(MALLOC_MMAP_THRESHOLD_=65536 MALLOC_TRIM_THRESHOLD_=0 OMP_WAIT_POLICY=PASSIVE OUTNAME=pk_lpbf \
        RUNS="pending:1:saas" RUNTAG=_long EXTRA="$PK0 --chunk 2 --max-seconds 172800" \
        TAG=_a_long THREADS=2 TIME=49:00:00 CPUS=2 MEM=32G bash "$ORC" submit step3 "$SHA" pkgfn 0-47 < /dev/null)
    log_job "$j" "pKGFN (a), the file's costs, seeds 0-47, chunk 2, 48 h cap, 32 GB"
    ;;
submit-d-long)
    # (d) spent a median of 20 of the 24 full evaluations in 3 h 10 min (at least 15), and 7 of its
    # runs hit their 6 GB; the same runs with the allocator settings, 16 GB and a 9 h cap finish it
    # (16443546)
    j=$(MALLOC_MMAP_THRESHOLD_=65536 MALLOC_TRIM_THRESHOLD_=0 OMP_WAIT_POLICY=PASSIVE OUTNAME=pk_lpbf \
        RUNS="pending:1:point" RUNTAG=_long EXTRA="$PK0 --max-seconds 32400" \
        TAG=_d_long THREADS=1 TIME=10:00:00 CPUS=1 MEM=16G bash "$ORC" submit step3 "$SHA" pkgfn 0-47 < /dev/null)
    log_job "$j" "pKGFN (d), the file's costs, seeds 0-47, 9 h cap, 16 GB"
    ;;
resume-a-long)
    # The 23 seeds of 16444610 that died at home's file quota (2026-12-17), resumed from their logs:
    # each run repeats its log's steps, checking every one, then carries on (pkgfn_lpbf.py's
    # replay_log). RUN/replay/ holds copies of the died logs (results_pkgfn/pk_lpbf/logs/pkgfn/,
    # the same sha256). The first try, 16494800 (tag _long3), and the run from the start, 16494002,
    # died together at 00:43 UTC on Dec 18, when /nobackup reached its own 2,000,000-file quota, so
    # this one runs from home, with --quota-safe (step3.py): a full quota then holds back the log
    # lines and the result file instead of killing the run. Same settings as 16444610 otherwise
    # (2 threads on zen3, chunk 2, the allocator settings), so its steps match the died logs.
    j=$(MALLOC_MMAP_THRESHOLD_=65536 MALLOC_TRIM_THRESHOLD_=0 OMP_WAIT_POLICY=PASSIVE OUTNAME=pk_lpbf \
        RUNS="pending:1:saas" RUNTAG="${RESUMETAG:-_long4}" TAG="_a${RESUMETAG:-_long4}" \
        EXTRA="$PK0 --chunk 2 --max-seconds 172800 --replay-log replay/pending_q1_saas_long_seed{seed}.log --quota-safe" \
        THREADS=2 TIME=49:00:00 CPUS=2 MEM="${MEM:-96G}" bash "$ORC" submit step3 "$SHA" pkgfn "${SEEDS:?SEEDS=1,2,4,...}" < /dev/null)
    log_job "$j" "pKGFN (a) long, the 23 seeds of 16444610 that died at the home file quota, resumed from their logs at ${SHA:0:8} (tag ${RESUMETAG:-_long4}, --quota-safe; 16494800 and 16494002 died at the /nobackup file quota), ${MEM:-96G}, 48 h cap"
    ;;
*)
    echo "unknown action $ACTION" >&2; exit 1 ;;
esac
