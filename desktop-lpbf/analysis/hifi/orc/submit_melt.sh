#!/bin/bash
# Write and submit issue 503 melt-pool cases. Each line of the case list (stdin or $1):
#   name alloy power_W speed_m_s spot_um dx_um np mem time [extra make_meltpool.py args]
# Job IDs go to $R/jobs_melt.txt. Cases already written are only resubmitted (they resume from their latest write).
set -u
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
cd $R
W=$R/repo/desktop-lpbf/analysis/hifi/meltpool/make_meltpool.py
TUT=$SRC/LaserbeamFoam/tutorials/laserbeamFoam/LPBF_small
BED=${BED:-$R/beds/bed_1200x400_b55.dump}
cat ${1:-/dev/stdin} | while read name alloy P v spot dx np mem tl extra; do
  [ -z "$name" ] || [[ "$name" == \#* ]] && continue
  if [ ! -f cases/melt/$name/case_meta.json ]; then
    python3 -I $W --alloy $alloy --power $P --speed $v --spot ${spot}e-6 --dx ${dx}e-6 --blade 55e-6 --bed $BED \
      --tutorial $TUT --np $np --out cases/melt/$name $extra | sed -e "s#$HOME#~#g" || { echo "$name: case writer failed"; continue; }
  fi
  j=$(sbatch --parsable --job-name=dal503-m-$name --cpus-per-task=$np --mem=$mem --time=$tl \
        --output=$R/logs/melt_${name}_%j.out $R/repo/desktop-lpbf/analysis/hifi/orc/meltpool.sbatch $name $np)
  echo "$j $name $alloy ${P}W ${v}m/s spot${spot} dx${dx} np=$np" | tee -a $R/jobs_melt.txt
done
