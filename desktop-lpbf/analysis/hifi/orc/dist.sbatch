#!/bin/bash
#SBATCH --job-name=dal503-dist
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --output=logs/dist_%j.out
# Part-scale distortion (issue 503): CalculiX 2.24 (conda-forge, in the run folder) on a make_distortion.py case.
#   sbatch --time=.. orc/dist.sbatch CASE          (CASE under $R/cases/dist)
set -o pipefail
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
CASE=$1; cd $R/cases/dist/$CASE || exit 2
{ echo "ccx: $($R/envs/ccx/bin/ccx -v 2>&1 | grep -i version)"; echo "conda env: $R/envs/ccx"; $R/envs/ccx/bin/conda list 2>/dev/null | grep -i -E "calculix|spooles|arpack" ; echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"; } 2>&1 | sed -e "s#$R#<run>#g" > env_lock.txt
$PROV begin . --job "dist-$CASE" --lock env_lock.txt --script $R/repo/desktop-lpbf/analysis/hifi/orc/dist.sbatch \
  --input model.inp case_meta.json --command "dist.sbatch $CASE" > /dev/null 2>&1
export OMP_NUM_THREADS=16 CCX_NPROC_STIFFNESS=16 CCX_NPROC_RESULTS=16 NUMBER_OF_PROCESSORS=16
/usr/bin/time -v $R/envs/ccx/bin/ccx -i model > log.ccx 2> log.ccx.time
rc=$?
$R/envs/ccx/bin/python -I $R/repo/desktop-lpbf/analysis/hifi/distortion/post_distortion.py . > post.txt 2>&1
$PROV end . --exit $rc > /dev/null 2>&1
echo "done rc=$rc"; tail -3 post.txt
