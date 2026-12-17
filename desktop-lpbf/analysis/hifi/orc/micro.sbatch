#!/bin/bash
#SBATCH --job-name=dal503-micro
#SBATCH --partition=m13l
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=logs/micro_%j.out
# Microstructure (issue 503): Finch (GPU heat transfer) writes the solidification data, then ExaCA (GPU cellular
# automaton) grows the grains for 10 layers, then ExaCA-GrainAnalysis. Usage, from the run folder:
#   sbatch --time=.. orc/micro.sbatch CASE        (CASE under $R/cases/micro)
set -o pipefail
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
module load gcc/13.2.0-hlknow5 cuda/12.4.1-pw6cogp openmpi/5.0.3-k3xnqaz >/dev/null 2>&1
G=$APPS/gpu
export LD_LIBRARY_PATH=$G/kokkos/lib64:$G/cabana/lib64:$G/finch/lib64:$G/exaca/lib64:$G/json/lib64:${LD_LIBRARY_PATH:-}
CASE=$1
cd $R/cases/micro/$CASE || exit 2
lock env_lock.txt
$PROV begin . --job "micro-$CASE" --lock env_lock.txt --script $R/repo/desktop-lpbf/analysis/hifi/orc/micro.sbatch \
  --input finch.json exaca.json scan.txt material.json case_meta.json --command "micro.sbatch $CASE" > /dev/null 2>&1
if [ ! -s sol/data_0.csv ]; then
  /usr/bin/time -v $G/finch/bin/finch -i finch.json > log.finch 2> log.finch.time || { echo "finch failed"; tail -5 log.finch; }
fi
ls -la sol | tail -3
/usr/bin/time -v $G/exaca/bin/ExaCA exaca.json > log.exaca 2> log.exaca.time
rc=$?
echo "exaca rc=$rc"; tail -5 log.exaca
$PROV end . --exit $rc > /dev/null 2>&1
