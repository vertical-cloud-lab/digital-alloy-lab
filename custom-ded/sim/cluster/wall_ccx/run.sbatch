#!/bin/bash
# CalculiX 3D wall run (heat transfer, then static with element birth) for one wall_ccx row of ../cases.csv
# (issue 469). Ready to run on BYU ORC; not submitted.
#
#   cd ~/dal_hpc/runs/<thread>-<run id>
#   sbatch --export=ALL,CASE_ID=W01,REPO=$PWD/repo repo/custom-ded/sim/cluster/wall_ccx/run.sbatch
#   sbatch --array=1-4 --export=ALL,REPO=$PWD/repo repo/custom-ded/sim/cluster/wall_ccx/run.sbatch
#   LAYERS=2 sbatch ...    # a two-layer check of the decks first (minutes)
#
# CalculiX is threaded (one node): one task with 8 CPUs. It comes from `module load calculix` if ORC has it
# (check `module avail calculix`), else from a conda-forge environment made once on the login node:
#   module load miniforge3 2>/dev/null || module load anaconda3; conda create -y -p ~/dal_hpc/envs/ccx -c conda-forge calculix
# No --qos; add --constraint=zen3 for the m12 AMD nodes.
#SBATCH --job-name=ded-ccx
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=24:00:00
#SBATCH --output=slurm-%x-%A_%a.out
set -euo pipefail
: "${REPO:?set REPO to the worktree of this run}"
HERE=$REPO/custom-ded/sim/cluster
DAL_HPC=${DAL_HPC:-$HOME/dal_hpc}
PY=${PY:-python3}
if ! command -v ccx >/dev/null 2>&1; then
    module load calculix >/dev/null 2>&1 || true
fi
if ! command -v ccx >/dev/null 2>&1 && [ -x "$DAL_HPC/envs/ccx/bin/ccx" ]; then
    export PATH=$DAL_HPC/envs/ccx/bin:$PATH
fi
command -v ccx >/dev/null 2>&1 || { echo "no ccx: see the header for the conda-forge install"; exit 1; }
if [ -z "${CASE_ID:-}" ]; then
    CASE_ID=$($PY "$HERE/wall_ccx/make_deck.py" --list | sed -n "${SLURM_ARRAY_TASK_ID:?set CASE_ID or use --array}p")
fi
RUN=${RUN_DIR:-$PWD}
CASE=$RUN/$CASE_ID
$PY "$HERE/wall_ccx/make_deck.py" "$CASE_ID" --out "$CASE" --layers "${LAYERS:-80}"
cd "$CASE"
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8} CCX_NPROC_EQUATION_SOLVER=${SLURM_CPUS_PER_TASK:-8}
$PY "$HERE/common/provenance.py" start --job-dir . --repo "$REPO" --command "ccx -i heat; ccx -i mech ($(ccx -v 2>&1 | head -1))"
ccx -i heat > log.heat 2>&1
ccx -i mech > log.mech 2>&1
$PY "$HERE/wall_ccx/make_deck.py" --post mech.dat > post.json
cat post.json
$PY "$HERE/common/provenance.py" finish --job-dir . --manifest "$RUN/MANIFEST.csv"
