#!/bin/bash
# Issue 343 on BYU's supercomputer (ORC): the login-node entry point, after byu-vcl's
# hpc/byu_rc/orc.sh. A claude-orc session runs it over the open SSH connection:
#   ssh orc 'bash -lc "RUN=~/dal_hpc/runs/<thread>-<run id> bash <code>/benchmarks/partial_kgfn/orc/orc.sh status"'
#
#   orc.sh setup                      Python 3.12 venv with the pinned stack (torch 2.15.0 CPU, BoTorch
#                                     0.17.2, GPyTorch 1.15.2, Pyro 1.9.2) and the environment lock in env/
#   orc.sh code SHA < tarball         unpack `git archive SHA benchmarks` (from the runner) into code/SHA12
#   orc.sh seed-inputs SHA            copy the hosted run's initial fits (seeds 0-11) and optimum.json
#                                     from the snapshot into out/step3, so both runs share them
#   orc.sh submit init SHA SEEDS      one CPU job fitting the initial SAAS models for SEEDS (in parallel)
#   orc.sh submit step3 SHA FAMILY ARRAY [DEPENDENCY]
#                                     the step 3 array for FAMILY (eifn or pkgfn), one seed per task
#   orc.sh submit job SHA SCRIPT [ARGS...]
#                                     a one-off job running SCRIPT (an .sbatch in this folder)
#   orc.sh status                     this session's jobs, and how many result files each part has
#   orc.sh pack                       a tarball of out/ (results, logs, provenance), scrubbed of home paths
#
# Every job runs from the code snapshot named by SHA, so later commits never change a queued job.
# Settings: RUN (required: this session's folder), CONSTRAINT (default zen3), TIME, MEM, CPUS.

set -eo pipefail
: "${RUN:?set RUN to the folder of this session}"
ACTION="${1:-}"
WHAT="${2:-}"
CONSTRAINT="${CONSTRAINT:-zen3}"
die() { echo "$*" >&2; exit 1; }
scrub() { sed -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$(id -u)\b#<uid>#g"; }
code_dir() { echo "$RUN/code/${1:0:12}"; }

mkdir -p "$RUN/out/slurm" "$RUN/env" "$RUN/code"
case "$ACTION" in
setup)
    module load python/3.12
    if [ ! -x "$RUN/venv/bin/python" ]; then
        python3 -m venv "$RUN/venv"
        "$RUN/venv/bin/pip" install -q --upgrade pip
        "$RUN/venv/bin/pip" install -q torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
        "$RUN/venv/bin/pip" install -q botorch==0.17.2 gpytorch==1.15.2 pyro-ppl==1.9.2 scipy numpy
    fi
    "$RUN/venv/bin/pip" freeze > "$RUN/env/pip_freeze.txt"
    (module list 2>&1; "$RUN/venv/bin/python" --version) | scrub > "$RUN/env/module_list.txt"
    sha256sum "$RUN/env/"*.txt | scrub
    ;;
code)
    [ -n "$WHAT" ] || die "usage: orc.sh code SHA < tarball"
    d="$(code_dir "$WHAT")"
    [ -e "$d/COMMIT" ] && { echo "code snapshot ${WHAT:0:12} exists"; exit 0; }
    mkdir -p "$d"
    tar -x -C "$d"
    echo "$WHAT" > "$d/COMMIT"
    echo "code snapshot ${WHAT:0:12}: $(find "$d" -type f | wc -l) files"
    ;;
seed-inputs)
    d="$(code_dir "$WHAT")"
    mkdir -p "$RUN/out/step3/init"
    cp -n "$d/benchmarks/partial_kgfn/results/mcmc_batch/optimum.json" "$RUN/out/step3/"
    cp -n "$d/benchmarks/partial_kgfn/results/mcmc_batch/init/"seed*.json "$RUN/out/step3/init/"
    ls "$RUN/out/step3/init" | wc -l
    ;;
submit)
    sha="${3:?SHA}"
    d="$(code_dir "$sha")"
    [ -e "$d/COMMIT" ] || die "no code snapshot for $sha"
    here="$d/benchmarks/partial_kgfn/orc"
    common=(--parsable --constraint="$CONSTRAINT" --export=ALL,RUN="$RUN",CODE="$d" -o "$RUN/out/slurm/%x-%A_%a.out")
    case "$WHAT" in
    init)
        shift 3
        seeds="$*"
        o="out/${OUTNAME:-step3}"
        mkdir -p "$RUN/$o/init"
        sbatch "${common[@]}" --job-name=dal343-init --cpus-per-task="${CPUS:-12}" --mem="${MEM:-48G}" \
            --time="${TIME:-00:30:00}" --wrap "cd $RUN && source venv/bin/activate && export PYTHONPATH=$d OMP_NUM_THREADS=1 && ulimit -c 0 && \
for s in $seeds; do python -m benchmarks.partial_kgfn.orc.step3 init --out $o --seeds \$s ${EXTRA:-} > $o/init/fit_seed\$s.log 2>&1 & done; wait; \
sed -i -e \"s#\$HOME#~#g\" -e \"s#\\b\$USER\\b#<user>#g\" $o/init/fit_seed*.log; ls $o/init | wc -l"
        ;;
    step3)
        fam="${4:?FAMILY}"; array="${5:?ARRAY}"; dep="${6:-}"
        extra=()
        [ -n "$dep" ] && extra+=(--dependency="$dep")
        [ -n "${TIME:-}" ] && extra+=(--time="$TIME")
        [ -n "${CPUS:-}" ] && extra+=(--cpus-per-task="$CPUS")
        [ -n "${MEM:-}" ] && extra+=(--mem="$MEM")
        sbatch "${common[@]}" "${extra[@]}" --job-name="dal343-$fam" --array="$array" \
            --export=ALL,RUN="$RUN",CODE="$d",FAMILY="$fam" "$here/step3.sbatch"
        ;;
    job)
        script="${4:?SCRIPT}"; shift 4
        extra=()
        [ -n "${TIME:-}" ] && extra+=(--time="$TIME")
        [ -n "${MEM:-}" ] && extra+=(--mem="$MEM")
        [ -n "${CPUS:-}" ] && extra+=(--cpus-per-task="$CPUS")
        [ -n "${ARRAY:-}" ] && extra+=(--array="$ARRAY")
        [ -n "${DEPENDENCY:-}" ] && extra+=(--dependency="$DEPENDENCY")
        sbatch "${common[@]}" "${extra[@]}" "$here/$script" "$@"
        ;;
    *) die "submit init|step3|job" ;;
    esac
    ;;
status)
    squeue --me -o "%.18i %.12j %.8T %.10M %.10l %.4C %.7m %R" | grep -E "JOBID|dal343" | sed -E 's/ m[0-9]+-[0-9]+-[0-9]+/ (node)/' || true
    for p in step3/eifn step3/pkgfn scaling wilson; do
        [ -d "$RUN/out/$p" ] && echo "$p: $(find "$RUN/out/$p" -name '*.json*' | wc -l) result files"
    done
    true
    ;;
pack)
    cd "$RUN"
    tar --exclude='*.tmp' -czf "$RUN/pack.tgz" out
    sha256sum "$RUN/pack.tgz" | scrub
    ;;
*)
    sed -n '2,24p' "$0"
    ;;
esac
