#!/bin/bash
#SBATCH --job-name=ft-cpl-precice
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem=12G
#SBATCH --time=12:00:00
#SBATCH --output=logs/%x_%A_%a.out
# Group D of cases.csv (rows 48-53): the bed in CalculiX coupled two ways to the fine gas case through preCICE
# (Robin-Robin, serial-explicit; precice/README.md). One row per array task:
#   sbatch --array=48-53 precice_bed.sbatch
# Needs the dal-precice image as $PSIF (BRIEF.md, "Setup": built from precice/Dockerfile) and the row's uncoupled fine
# gas case finished first (group B: REF86_200_fine or OPT100_200_fine) as the fluid's start.
set -euo pipefail
REPO=${REPO:?export REPO=<campaign>/repo (the worktree, BRIEF.md)}
source "$REPO/desktop-lpbf/fast-track/analysis/coupled/orc/lib.sh"; cpl_paths
module load miniforge3 > /dev/null 2>&1 || true
eval "$(conda shell.bash hook 2> /dev/null)" && conda activate "$W/env" 2> /dev/null || true
CSV=$CPL/orc/cases.csv
read -r NAME NOZ LPM COUPLED < <(python3 -I - "$CSV" "$SLURM_ARRAY_TASK_ID" << 'PY'
import csv, sys
r = list(csv.DictReader(open(sys.argv[1])))[int(sys.argv[2]) - 1]
print(r["case"], r["nozzle"], r["lpm"], r["coupled"])
PY
)
A=${COUPLED#precice_A}
LPMI=${LPM%.*}
SRC=$C/runs/${NOZ}${LPMI}_200_fine
RUN=$C/runs/$NAME
LOCK=$C/logs/env_lock_${SLURM_JOB_ID}.txt
env_lock "$LOCK"
P=$CPL/precice
"${PROV[@]}" begin "$RUN" --job "$NAME" --lock "$LOCK" --script "$0" --input "$CSV" --command precice "$A" "$SRC"
set +e
{
  bash "$P/prep_fluid.sh" "$RUN" "$SRC" &&
  python3 -I "$P/setup_case.py" "$RUN" --A "$A" &&
  apptainer exec --cleanenv --bind "$RUN" "$PSIF" bash -c "source /usr/lib/openfoam/openfoam2406/etc/bashrc > /dev/null 2>&1; \
      python3 $P/run_coupled.py $RUN fluid-openfoam solid-calculix --timeout 36000" &&
  python3 -I "$P/post_case.py" "$RUN" 0
} > "$RUN.driver.log" 2>&1
RC=$?
set -e
mv "$RUN.driver.log" "$RUN/driver.log" 2> /dev/null || true
keep_checkpoints "$RUN/fluid-openfoam"
"${PROV[@]}" scrub "$RUN"/*/log.* "$RUN"/driver.log "$RUN"/*.json > /dev/null 2>&1 || true
"${PROV[@]}" end "$RUN" --exit "$RC"
exit "$RC"
