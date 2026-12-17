#!/bin/bash
# Microstructure matrix (issue 503): make_exaca.py writes each Finch + ExaCA case under $R/cases/micro, then one job
# per case. CPU nodes (micro_cpu.sbatch, standby on physics2 or m12) by default; GPU=1 for the L40S (micro.sbatch).
# Usage, from the run folder:  [ONLY=<case>] [GPU=1] [A=0.30] [DEPTH=40e-6] bash repo/desktop-lpbf/analysis/hifi/orc/submit_micro.sh
# The fast track's point: 261 W at the bed (300 W laser), 1.25 m/s, 110 um spot; 5 tracks x 1 mm at 100 um hatch,
# 10 layers of 30 um. A and DEPTH set Finch's conduction-only source (estimates until calibrated to laserbeamFoam).
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
H=$REPO/desktop-lpbf/analysis/hifi
A=${A:-0.30}; DEPTH=${DEPTH:-40e-6}; TAG=${TAG:-}
# name alloy T0(K): the hot-crack-prone alloys first, at the 200 C plate, then 25 C; AlSi10Mg at 200 C is the test case
CASES="
6061-T200 6061 473.15
7075-T200 7075 473.15
2024-T200 2024 473.15
6061-T25 6061 298.15
7075-T25 7075 298.15
2024-T25 2024 298.15
AlMg5083-T200 AlMg5083 473.15
AlSi10Mg-T25 AlSi10Mg 298.15
AlMg5083-T25 AlMg5083 298.15
"
cd $R
echo "$CASES" | while read -r name alloy T0; do
  [ -n "$name" ] || continue
  [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $name "* ]] && continue
  c=$name$TAG
  python3 -I $H/microstructure/make_exaca.py --alloy $alloy --T0 $T0 --power 261 --speed 1.25 --spot 110e-6 \
    --absorption $A --depth $DEPTH --exaca-src $SRC/ExaCA --out $R/cases/micro/$c || continue
  if [ -n "${GPU:-}" ]; then
    j=$(sbatch --parsable --time=12:00:00 --job-name=dal503-x-$c $H/orc/micro.sbatch $c)
  else
    j=$(sbatch --parsable --time=1-00:00:00 --cpus-per-task=${NP:-64} --mem=${MEM:-120G} --job-name=dal503-x-$c $H/orc/micro_cpu.sbatch $c)
  fi
  echo "$j $c A=$A depth=$DEPTH ${GPU:+gpu}" | tee -a $R/jobs_micro.txt
done
