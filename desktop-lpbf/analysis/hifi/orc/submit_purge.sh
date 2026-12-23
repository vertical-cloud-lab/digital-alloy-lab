#!/bin/bash
# Write and submit the issue 503 purge matrix (run on an ORC login node from anywhere). Job IDs go to $R/jobs_purge.txt.
#   strict: Courant <= 0.9, 2 PIMPLE outer correctors (the full-fidelity reference; days of wall time; m12 caps a job at
#           3 days, so a case that needs longer is resubmitted with ONLY=<name> and resumes from its latest write)
#   co25:   Courant <= 2.5, 3 outer correctors (checked against the strict runs where they overlap)
#   co5:    Courant <= 5, 3 outer correctors, 128 cores on the L1 mesh: the answer within one session (measured: strict L1
#           ~39 h and co25 L1 ~20 h of wall time for 10 min of purge on 64 cores)
# Names: <bed>-<mesh>-<vent><L/min>[-co25]; vent LD = door-top vent (the design since PR 509), LH = high wall vent (R3.3).
set -u
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
cd $R
W=$R/repo/desktop-lpbf/analysis/hifi/purge/make_purge.py
#      name               geom res vent       lpm maxCo nOuter np  mem   time
CASES="d40-L1-LD20        d40  L1  vent_door  20  0.9   2      64  128G  3-00:00:00
d40-L2-LD20               d40  L2  vent_door  20  0.9   2      128 250G  3-00:00:00
d40-L3-LD20               d40  L3  vent_door  20  0.9   2      128 250G  3-00:00:00
d40-L2-LH20               d40  L2  vent_high  20  0.9   2      128 250G  3-00:00:00
d40-L2-LD27               d40  L2  vent_door  27  0.9   2      128 250G  3-00:00:00
t3-L2-LD20                t3   L2  vent_door  20  0.9   2      128 250G  3-00:00:00
d40-L1-LD20-co25          d40  L1  vent_door  20  2.5   3      64  128G  3-00:00:00
d40-L2-LD20-co25          d40  L2  vent_door  20  2.5   3      128 250G  3-00:00:00
d40-L1-LH20-co25          d40  L1  vent_high  20  2.5   3      64  128G  3-00:00:00
t3-L1-LD20-co25           t3   L1  vent_door  20  2.5   3      64  128G  3-00:00:00
d40-L1-LD20-co5           d40  L1  vent_door  20  5     3      128 250G  3-00:00:00
d40-L1-LH20-co5           d40  L1  vent_high  20  5     3      128 250G  3-00:00:00
t3-L1-LD20-co5            t3   L1  vent_door  20  5     3      128 250G  3-00:00:00"
echo "$CASES" | while read name geom res vent lpm co nout np mem tl; do
  [ -z "$name" ] && continue
  [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $name "* ]] && continue
  if [ ! -f cases/purge/$name/case_meta.json ]; then
    python3 -I $W --geom geom/$geom --res $res --vent $vent --lpm $lpm --t-end 600 --t-write 30 --max-co $co \
      --n-outer $nout --np $np --out cases/purge/$name > /dev/null || { echo "$name: case writer failed"; continue; }
  fi
  j=$(sbatch --parsable --job-name=dal503-p-$name --cpus-per-task=$np --mem=$mem --time=$tl \
        --output=$R/logs/purge_${name}_%j.out $R/repo/desktop-lpbf/analysis/hifi/orc/purge.sbatch $name $np)
  echo "$j $name np=$np maxCo=$co nOuter=$nout time=$tl" | tee -a $R/jobs_purge.txt
done
