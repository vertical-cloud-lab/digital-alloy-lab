#!/bin/bash
# PR 468 (ORC, 2026-12-27): EIFN with powder reuse on the lab's LPBF network, 48 seeds, against
# pKGFN at equal cost (reuse_eifn.py). Runs on the ORC login node, from this session's folder, with
# a code snapshot unpacked by orc.sh (`orc.sh code SHA < code.tar`) and the venv of orc.sh setup:
#
#   RUN=~/dal_hpc/runs/<thread>-<run id> bash reuse_eifn.sh pilot SHA     # 2 seeds of each arm, a few
#                                                                       # evaluations, and the stored
#                                                                       # arm repeated through this loop
#   RUN=... bash reuse_eifn.sh submit SHA ARM [ARRAY]                   # 48 seeds of one arm
#
# Every task runs one seed of one arm from C's design and initial fits (in the snapshot,
# orc/results_followup/c_lpbf/), on zen3 like the stored EIFN arm (16439780), and writes
# out/reuse/reuse/q1/{arm}{tag}_seed{S}.json and .steps.jsonl (every evaluation, with the refitted
# nodes' NUTS draws: a task submitted again resumes from it), out/reuse/logs/ and
# out/reuse/provenance/. Job ids go to out/jobs.txt.
set -eo pipefail
ulimit -c 0
: "${RUN:?set RUN to the session folder}"
ACTION="${1:?pilot|submit}"
SHA="${2:?SHA}"
d="$RUN/code/${SHA:0:12}"
P="$d/benchmarks/partial_kgfn"
ORC="$P/orc/orc.sh"
[ -e "$d/COMMIT" ] || { echo "no snapshot $SHA" >&2; exit 1; }
jobs_txt="$RUN/out/jobs.txt"
mkdir -p "$RUN/out"
log_job() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $1 $2" >> "$jobs_txt"; echo "$1 $2"; }

case "$ACTION" in
pilot)
    # the stored arm through this file's loop (new powder every time), 3 evaluations of seeds 0 and 1,
    # to compare with results_pkgfn/pk_lpbf/eifn/q1/pending_sab_s025_seed{0,1}.json
    j=$(ARRAY=0-1 ARM=new TAG=_pilot EXTRA="--max-evals 3" TIME=01:00:00 CPUS=1 MEM=16G \
        bash "$ORC" submit job "$SHA" reuse_eifn.sbatch < /dev/null)
    log_job "$j" "pilot: the stored EIFN arm (new powder every time) through reuse_eifn.py, seeds 0-1, 3 evaluations"
    for arm in reuse choice; do
        j=$(ARRAY=0-1 ARM=$arm TAG=_pilot EXTRA="--max-evals 4" TIME=01:30:00 CPUS=1 MEM=16G \
            bash "$ORC" submit job "$SHA" reuse_eifn.sbatch < /dev/null)
        log_job "$j" "pilot: EIFN $arm, seeds 0-1, 4 evaluations"
    done
    ;;
submit)
    arm="${3:?ARM}"
    j=$(ARRAY="${4:-0-47}" ARM=$arm TIME="${TIME:-08:00:00}" CPUS="${CPUS:-1}" MEM="${MEM:-16G}" \
        bash "$ORC" submit job "$SHA" reuse_eifn.sbatch < /dev/null)
    log_job "$j" "EIFN $arm, LPBF network, seeds ${4:-0-47}, ${MEM:-16G}, ${TIME:-08:00:00} cap, at ${SHA:0:8}"
    ;;
*)
    echo "unknown action $ACTION" >&2; exit 1 ;;
esac
