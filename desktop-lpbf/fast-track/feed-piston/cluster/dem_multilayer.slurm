#!/bin/bash
# Issue 422: the dose-chamber and hopper strips over 20 layers with a melting part (dem/multilayer.py), one case per
# array task. Ready to run on BYU's ORC; NOT started by the run that wrote it. See cluster/README.md.
#
#   sbatch --array=0-4 cluster/dem_multilayer.slurm            # the five cases below
#   sbatch --array=0 --time=01:00:00 cluster/dem_multilayer.slurm   # one case first, to check the throughput
#   sbatch --array=0-4 --export=ALL,FP_REP=2 cluster/dem_multilayer.slurm   # a second run of each, other seeds
#
# Before the array: the taller chamber fills, once (they set the chamber's packing for every case):
#   sbatch --job-name=fp-fills --ntasks=4 --time=06:00:00 --wrap "FP_NP=4 python dem/multilayer.py fills"
#SBATCH --job-name=fp-multilayer
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=2G
#SBATCH --time=12:00:00
#SBATCH --constraint=zen3
#SBATCH --output=logs/%x-%A_%a.out
set -euo pipefail

CASES=(ml_pl_df2 ml_pt_df2 ml_pl_df15 ml_h_df2 ml_h_df15)
CASE=${CASES[$SLURM_ARRAY_TASK_ID]}
REP=${FP_REP:-1}                       # a replicate (multilayer.py): other seeds, written as <case>_r<REP>
TAG=$CASE; [ "$REP" = 1 ] || TAG=${CASE}_r$REP

# the run's own folder (CLAUDE.md: ~/dal_hpc/runs/<thread>-<run id>, with its own worktree of this repo)
RUN_DIR=${RUN_DIR:?set RUN_DIR to this run folder, e.g. ~/dal_hpc/runs/issue422-<run id>}
cd "$RUN_DIR/repo/desktop-lpbf/fast-track/feed-piston"
mkdir -p logs

# LAMMPS with GRANULAR and MPI: an ORC module if there is one (module avail lammps), else conda-forge's build
if module avail lammps 2>&1 | grep -qi lammps; then
  module load lammps
else
  source "$HOME/dal_hpc/miniforge3/etc/profile.d/conda.sh"
  conda activate dal-lammps            # conda create -n dal-lammps -c conda-forge lammps openmpi numpy matplotlib
fi
lmp -h | grep -q GRANULAR || { echo "this lmp has no GRANULAR package"; exit 2; }

export DEPOSIT_WORK="$RUN_DIR/work"   # fills, per-layer LAMMPS folders, dumps
export FP_NP=$SLURM_NTASKS            # MPI ranks per LAMMPS run (the strip is decomposed along x)
export OMP_NUM_THREADS=1

python - <<'EOF' > "$DEPOSIT_WORK/env-$SLURM_ARRAY_JOB_ID-$SLURM_ARRAY_TASK_ID.txt" 2>&1 || true
import platform, subprocess, sys
print(platform.platform(), sys.version)
print(subprocess.run(["lmp", "-h"], capture_output=True, text=True).stdout[:2000])
EOF
module list >> "$DEPOSIT_WORK/env-$SLURM_ARRAY_JOB_ID-$SLURM_ARRAY_TASK_ID.txt" 2>&1 || true
git -C "$RUN_DIR/repo" rev-parse HEAD >> "$DEPOSIT_WORK/env-$SLURM_ARRAY_JOB_ID-$SLURM_ARRAY_TASK_ID.txt"

start=$(date -u +%FT%TZ)
python dem/multilayer.py run --case "$CASE"
end=$(date -u +%FT%TZ)
echo "{\"job\": \"$SLURM_ARRAY_JOB_ID\", \"task\": $SLURM_ARRAY_TASK_ID, \"case\": \"$CASE\", \"rep\": $REP, \"start\": \"$start\", \"end\": \"$end\"}" \
  > "out/multilayer/$TAG.slurm.json"
