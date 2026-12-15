#!/bin/bash
# Issue 343, third ORC session (2026-12-15): the follow-ups to the open questions in
# MCMC_DIMENSION.md. Runs on the ORC login node, from the session folder, with the code
# snapshot of PR 381's head already unpacked by orc.sh (`orc.sh code SHA < code.tar`):
#
#   RUN=~/dal_hpc/runs/<thread>-<run id> bash followup.sh stage SHA      # inputs for A, B, D, E
#   RUN=... bash followup.sh submit-abde SHA                             # A, B, D and E
#   RUN=... bash followup.sh submit-e1 SHA                               # E at q = 1 (extension)
#   RUN=... bash followup.sh submit-e2 SHA                               # E at q = 12, 24 (extension)
#   RUN=... bash followup.sh submit-b2 SHA                               # B with 256 MC samples (control)
#   RUN=... bash followup.sh submit-d64b SHA                             # D at M = 64, seeds 24-47 (extension)
#   RUN=... bash followup.sh init-provenance SHA                         # records for the init jobs
#   RUN=... bash followup.sh submit-c SHA2                               # C (from a later snapshot,
#                                                                        # which adds the LPBF problem)
#
# Each item writes to its own folder under out/, so no two items share a result path:
#   A  out/a_q8      EIFN, q = 8, local starts, MC pending vs. exact fantasy, seeds 48-95,
#                    fresh initial NUTS fits (M = 8). The test is fixed in the issue comment.
#   B  out/b_qlarge  the same two arms at q = 12 and 24, seeds 0-47 (the earlier initial fits)
#   D  out/d_m32, out/d_m32_hd8, out/d_m64, out/d_m64_hd8
#                    (a) vs. (d) at q = 1 (BoTorch's default starts, as the M = 8 runs), with
#                    longer chains: warmup 256 and 256 (M = 32) or 512 (M = 64) samples,
#                    thinning 8; Manu and the 20-input Manu (--dummies 8)
#   E  out/e_sab     MC pending points with sample_around_best (sigma 0.025) at q = 2, 4, 8,
#                    seeds 0-47, paired with the first session's local-start runs; seeds 0-7
#                    of the local-start arm rerun at this commit as a control
#   C  out/c_lpbf    the lab's LPBF network (lpbf_problem.py): (a), (d) and MAP at q = 1; MC
#                    pending vs. fantasy (fitted noise) at q = 2, 4, 8 with local starts;
#                    seeds 0-47. out/c_lpbf_nowin: plain yield strength, (a) at q = 1, seeds 0-11
# Job ids go to out/jobs.txt, one line per submission.
set -eo pipefail
ulimit -c 0
: "${RUN:?set RUN to the session folder}"
ACTION="${1:?stage|submit-abde|submit-c|submit-e1|submit-e2|submit-b2|submit-d64b|init-provenance}"
SHA="${2:?SHA}"
d="$RUN/code/${SHA:0:12}"
P="$d/benchmarks/partial_kgfn"
ORC="$P/orc/orc.sh"
[ -e "$d/COMMIT" ] || { echo "no snapshot $SHA" >&2; exit 1; }
jobs_txt="$RUN/out/jobs.txt"
mkdir -p "$RUN/out"
log_job() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $1 $2" >> "$jobs_txt"; echo "$1 $2"; }

seeds_init() {  # the initial fits made earlier for seeds 0-47 (hosted 0-11, ORC 12-47)
    local o="$RUN/out/$1/init"
    mkdir -p "$o"
    cp -n "$P/results/mcmc_batch/init/"seed*.json "$o/"
    cp -n "$P/orc/results/step3/init/"seed*.json "$o/"
    ls "$o"/seed*.json | wc -l
}

init_jobs() {  # OUT EXTRA FIRST LAST: init jobs of 12 seeds each; prints afterok:ids
    local out="$1" extra="$2" first="$3" last="$4" ids="" s e j
    for ((s = first; s <= last; s += 12)); do
        e=$((s + 11 < last ? s + 11 : last))
        j=$(OUTNAME="$out" EXTRA="$extra" CPUS=12 MEM=48G TIME=01:00:00 \
            bash "$ORC" submit init "$SHA" $(seq "$s" "$e") < /dev/null)
        log_job "$j" "init $out seeds $s-$e $extra" > /dev/null
        ids="$ids:$j"
    done
    echo "afterok$ids"
}

case "$ACTION" in
stage)
    for o in a_q8 b_qlarge e_sab d_m32 d_m32_hd8 d_m64 d_m64_hd8; do
        mkdir -p "$RUN/out/$o/init"
        cp -n "$P/results/mcmc_batch/optimum.json" "$RUN/out/$o/"
    done
    echo "B: $(seeds_init b_qlarge) initial fits; E: $(seeds_init e_sab)"
    ;;
submit-abde)
    # A: fresh initial fits for seeds 48-95, then both arms at q = 8
    dep=$(init_jobs a_q8 "" 48 95)
    j=$(OUTNAME=a_q8 RUNS="pending:8:saas fantasy:8:saas" RUNTAG=_local TAG=_a \
        EXTRA="--local-starts --no-wilson" TIME=02:00:00 CPUS=2 MEM=24G \
        bash "$ORC" submit step3 "$SHA" eifn 48-95 "$dep" < /dev/null)
    log_job "$j" "A eifn q8 pending+exact fantasy, local starts, seeds 48-95 ($dep)"
    # B: q = 12 and 24
    j=$(OUTNAME=b_qlarge RUNS="pending:12:saas fantasy:12:saas pending:24:saas fantasy:24:saas" \
        RUNTAG=_local TAG=_b EXTRA="--local-starts --no-wilson" TIME=03:00:00 CPUS=4 MEM=48G \
        bash "$ORC" submit step3 "$SHA" eifn 0-47 < /dev/null)
    log_job "$j" "B eifn q12+q24 pending+exact fantasy, local starts, seeds 0-47"
    # E: sample_around_best, and the local-start control
    j=$(OUTNAME=e_sab RUNS="pending:2:saas pending:4:saas pending:8:saas" RUNTAG=_sab_s025 TAG=_sab \
        EXTRA="--sample-around-best --sab-sigma 0.025 --no-wilson" TIME=02:00:00 CPUS=3 MEM=16G \
        bash "$ORC" submit step3 "$SHA" eifn 0-47 < /dev/null)
    log_job "$j" "E eifn q2+q4+q8 pending, sample_around_best sigma 0.025, seeds 0-47"
    j=$(OUTNAME=e_sab RUNS="pending:2:saas pending:4:saas pending:8:saas" RUNTAG=_local_repro TAG=_repro \
        EXTRA="--local-starts --no-wilson" TIME=02:00:00 CPUS=3 MEM=16G \
        bash "$ORC" submit step3 "$SHA" eifn 0-7 < /dev/null)
    log_job "$j" "E control: eifn q2+q4+q8 pending, local starts, seeds 0-7 (rerun at this commit)"
    # D: (a) vs. (d) at q = 1 with more draws
    for spec in "d_m32::256:0-47:06:00:00:16G" "d_m32_hd8:--dummies 8:256:0-47:06:00:00:16G" \
                "d_m64::512:0-23:08:00:00:24G" "d_m64_hd8:--dummies 8:512:0-23:08:00:00:24G"; do
        IFS=: read -r out dum samp arr th tm ts mem <<< "$spec"
        x="$dum --warmup 256 --samples $samp --thinning 8"
        last=${arr#*-}
        dep=$(init_jobs "$out" "$x" 0 "$last")
        j=$(OUTNAME="$out" RUNS="pending:1:saas pending:1:point" TAG=_d \
            EXTRA="$x --no-wilson" TIME="$th:$tm:$ts" CPUS=2 MEM="$mem" \
            bash "$ORC" submit step3 "$SHA" eifn "$arr" "$dep" < /dev/null)
        log_job "$j" "D $out eifn q1 (a)+(d) $x seeds $arr ($dep)"
    done
    ;;
submit-c)
    # C: the lab's LPBF network (lpbf_problem.py, orc/lpbf.py), 16 initial points, 24 more,
    # noisy nodes, yield strength inside the process window; and plain yield strength
    # (--no-window) at q = 1 as a control, to show that it is solved by the first EI step
    for o in c_lpbf c_lpbf_nowin; do
        mkdir -p "$RUN/out/$o/init"
        cp -n "$P/orc/results_followup/$o/optimum.json" "$RUN/out/$o/"
    done
    X="--problem lpbf --n-init 16"
    dep=$(init_jobs c_lpbf "$X" 0 47)
    j=$(OUTNAME=c_lpbf RUNS="pending:1:saas pending:1:point pending:1:map" TAG=_q1 \
        EXTRA="$X --no-wilson" TIME=04:00:00 CPUS=3 MEM=12G \
        bash "$ORC" submit step3 "$SHA" eifn 0-47 "$dep" < /dev/null)
    log_job "$j" "C eifn q1 (a)+(d)+MAP, LPBF network, seeds 0-47 ($dep)"
    j=$(OUTNAME=c_lpbf RUNS="pending:2:saas fantasy:2:saas pending:4:saas fantasy:4:saas pending:8:saas fantasy:8:saas" \
        RUNTAG=_local TAG=_batch EXTRA="$X --local-starts --no-wilson --fantasy-noise fitted" \
        TIME=04:00:00 CPUS=6 MEM=40G bash "$ORC" submit step3 "$SHA" eifn 0-47 "$dep" < /dev/null)
    log_job "$j" "C eifn q2+q4+q8 pending+fantasy (fitted noise), local starts, LPBF network, seeds 0-47 ($dep)"
    dep=$(init_jobs c_lpbf_nowin "$X --no-window" 0 11)
    j=$(OUTNAME=c_lpbf_nowin RUNS="pending:1:saas" TAG=_q1 EXTRA="$X --no-window --no-wilson" \
        TIME=03:00:00 CPUS=1 MEM=6G bash "$ORC" submit step3 "$SHA" eifn 0-11 "$dep" < /dev/null)
    log_job "$j" "C control: eifn q1 (a), LPBF network without the window, seeds 0-11 ($dep)"
    ;;
submit-e1)
    # E at q = 1 (an extension): sample_around_best for the only point of each batch, against
    # the first session's q = 1 runs with BoTorch's default starts (the hosted check had 10 seeds)
    j=$(OUTNAME=e_sab RUNS="pending:1:saas" RUNTAG=_sab_s025 TAG=_sab_q1 \
        EXTRA="--sample-around-best --sab-sigma 0.025 --no-wilson" TIME=02:00:00 CPUS=1 MEM=6G \
        bash "$ORC" submit step3 "$SHA" eifn 0-47 < /dev/null)
    log_job "$j" "E extension: eifn q1 pending, sample_around_best sigma 0.025, seeds 0-47"
    ;;
submit-e2)
    # E past q = 8 (an extension): MC pending points with sample_around_best at q = 12 and 24,
    # to set beside B's two arms on the same seeds and initial fits
    j=$(OUTNAME=b_qlarge RUNS="pending:12:saas pending:24:saas" RUNTAG=_sab_s025 TAG=_sab \
        EXTRA="--sample-around-best --sab-sigma 0.025 --no-wilson" TIME=03:00:00 CPUS=2 MEM=24G \
        bash "$ORC" submit step3 "$SHA" eifn 0-47 < /dev/null)
    log_job "$j" "E extension: eifn q12+q24 pending, sample_around_best sigma 0.025, seeds 0-47 (in b_qlarge)"
    ;;
submit-b2)
    # B control (an extension): MC pending points at q = 12 and 24 with 4 times the MC samples
    # (256 per configuration), to see whether their deficit there is noise in the joint qLogEI
    j=$(OUTNAME=b_qlarge RUNS="pending:12:saas pending:24:saas" RUNTAG=_local_mc256 TAG=_mc256 \
        EXTRA="--local-starts --no-wilson --n-mc 256" TIME=04:00:00 CPUS=2 MEM=48G \
        bash "$ORC" submit step3 "$SHA" eifn 0-47 < /dev/null)
    log_job "$j" "B control: eifn q12+q24 pending, local starts, 256 MC samples, seeds 0-47"
    ;;
submit-d64b)
    # D at M = 64, seeds 24-47 (an extension, since time allowed): new initial fits and both arms,
    # so that M = 64 has 48 seeds on both problems, as M = 32 does
    for spec in "d_m64::512:24-47:08:00:00:24G" "d_m64_hd8:--dummies 8:512:24-47:08:00:00:24G"; do
        IFS=: read -r out dum samp arr th tm ts mem <<< "$spec"
        x="$dum --warmup 256 --samples $samp --thinning 8"
        dep=$(init_jobs "$out" "$x" "${arr%-*}" "${arr#*-}")
        j=$(OUTNAME="$out" RUNS="pending:1:saas pending:1:point" TAG=_d \
            EXTRA="$x --no-wilson" TIME="$th:$tm:$ts" CPUS=2 MEM="$mem" \
            bash "$ORC" submit step3 "$SHA" eifn "$arr" "$dep" < /dev/null)
        log_job "$j" "D $out eifn q1 (a)+(d) $x seeds $arr ($dep)"
    done
    ;;
init-provenance)
    # PROVENANCE.json for every initial-fit job in out/jobs.txt (they run as sbatch --wrap
    # without their own record), from sacct, with each seed's fit and log; SHA is unused here
    # (each item's own snapshot is used: c_lpbf* ran from the LPBF snapshot, the rest from the first)
    source "$RUN/venv/bin/activate"
    grep -E " init " "$jobs_txt" | while read -r ts jid _ out _ range extra; do
        [ -e "$RUN/out/$out/provenance/init_$jid.json" ] && continue   # written by an earlier call
        s=${range%-*}; e=${range#*-}
        case "$out" in c_lpbf*) snap="$(ls -d "$RUN"/code/c0747d50*)";; *) snap="$RUN/code/c690d05fdd45";; esac
        globs=()
        for i in $(seq "$s" "$e"); do globs+=("seed$i.json" "fit_seed$i.log"); done
        python "$snap/benchmarks/partial_kgfn/orc/init_provenance.py" --run "$RUN" --code "$snap" --job "$jid" \
            --out "$RUN/out/$out/provenance/init_$jid.json" --outputs "$RUN/out/$out/init" --glob "${globs[@]}" \
            --command "for s in $(seq -s ' ' "$s" "$e"); do python -m benchmarks.partial_kgfn.orc.step3 init --out out/$out --seeds \$s $extra > out/$out/init/fit_seed\$s.log 2>&1 & done; wait"
    done
    ;;
*)
    echo "unknown action $ACTION" >&2; exit 1 ;;
esac
