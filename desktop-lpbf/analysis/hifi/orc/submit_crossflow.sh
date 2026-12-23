#!/bin/bash
# Write and submit the issue 503 cross-flow LES cases (run on an ORC login node). Job IDs go to $R/jobs_crossflow.txt.
# standby on the physics2 zen3 nodes by default (QOS=normal PART=m12 for the main queue). Names: <bed>-<res>-<L/min>.
set -u
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
cd $R
W=$R/repo/desktop-lpbf/analysis/hifi/crossflow/make_crossflow.py
#      name          geom res    lpm np  mem   time
CASES="t3-xf-86      t3   xfine  86  128 250G  3-00:00:00
d40-xf-27            d40  xfine  27  128 250G  3-00:00:00"
echo "$CASES" | while read name geom res lpm np mem tl; do
  [ -z "$name" ] && continue
  [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $name "* ]] && continue
  if [ ! -f cases/crossflow/$name/case_meta.json ]; then
    python3 -I $W --geom geom/$geom --res $res --lpm $lpm --t-end 0.7 --np $np --out cases/crossflow/$name > /dev/null \
      || { echo "$name: case writer failed"; continue; }
  fi
  j=$(sbatch --parsable --job-name=dal503-c-$name --partition=${PART:-physics2,m12} --qos=${QOS:-standby} --requeue \
        --cpus-per-task=$np --mem=$mem --time=$tl --output=$R/logs/crossflow_${name}_%j.out \
        $R/repo/desktop-lpbf/analysis/hifi/orc/crossflow.sbatch $name $np)
  echo "$j $name np=$np res=$res lpm=$lpm time=$tl qos=${QOS:-standby}" | tee -a $R/jobs_crossflow.txt
done
