#!/bin/bash
# The doser line's GPU DEM on BYU's ORC (issue #347), following byu-vcl's hpc/byu_rc/orc.sh. Run on the login node over
# the claude-orc session's connection:  ssh orc 'bash -lc "bash ~/digital-alloy-lab/desktop-lpbf/analysis/doser-line/orc/orc_doser.sh <cmd>"'
#   setup              conda env dal-deme: python 3.11, numpy, DEME[cuda12] (DEM-Engine's wheels); makes doser4's inputs
#   smoke              the three cases at --smoke size, one GPU job each
#   submit CASE [ARGS] one case at full size (strip | push4 | doser4)
#   status             the queue and the newest results
#   pack               tarball of ~/dal_hpc/doser-line for scp back to the runner
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT=~/dal_hpc/doser-line
mkdir -p "$ROOT" ~/dal_hpc/logs
die() { echo "$*" >&2; exit 1; }
cmd="${1:-}"; shift || true
case "$cmd" in
  setup)
    module purge; module load miniforge3; eval "$(conda shell.bash hook)"
    conda env list | grep -q "^dal-deme " || conda create -y -q -n dal-deme python=3.11 numpy
    conda activate dal-deme
    pip install -q "DEME[cuda12]"
    python -c "import numpy; print('numpy', numpy.__version__)"
    python "$HERE/make_inputs.py"     # doser4's tube mesh and CG-4 fill (gitignored; numpy only)
    ;;
  smoke)
    for c in strip push4 doser4; do
      extra=""
      [ "$c" = push4 ] && extra="--profile $HERE/../out/dem/L3_micro_primed_profile.npz"
      [ "$c" = doser4 ] && extra="--tube-obj $HERE/../out/dem/micro_tube_world.obj --fill $HERE/../out/dem/micro_fill_cg4.npy"
      (cd ~/dal_hpc && CASE=$c OUT="$ROOT/smoke_$c" HERE="$HERE" ARGS="--smoke $extra" \
         sbatch --export=ALL "$HERE/deme_doser.sbatch")
    done
    ;;
  submit)
    c="${1:?strip | push4 | doser4}"; shift || true
    stamp=$(date -u +%Y%m%dT%H%M%SZ)
    (cd ~/dal_hpc && CASE=$c OUT="$ROOT/${c}_$stamp" HERE="$HERE" ARGS="$*" sbatch --export=ALL "$HERE/deme_doser.sbatch")
    ;;
  status)
    squeue --me -o "%.10i %.12j %.8T %.10M %.12P %R" || true
    ls -t "$ROOT" | head -10
    ;;
  pack)
    tar -czf ~/dal_hpc/doser-line.tgz -C ~/dal_hpc doser-line --exclude='*_0[0-3][0-9][0-9].csv'
    echo ~/dal_hpc/doser-line.tgz
    ;;
  *) die "usage: orc_doser.sh setup | smoke | submit CASE [ARGS] | status | pack" ;;
esac
