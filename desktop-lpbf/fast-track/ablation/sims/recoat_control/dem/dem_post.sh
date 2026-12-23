#!/bin/bash
# post.py (issue 502) on the finished layers of each calibrated-powder case; writes post.json into the case folder.
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
cd $ABL_RUN/dem/repo/desktop-lpbf/analysis/spreading-3d
for n in cal_cord_sheet cal_steel_sheet cal_cord_two-sided cal_cord_doser; do
  $ABL_PY post.py $ABL_RUN/out/dem-cal/$n/$n 2>&1 | tail -2 | cut -c1-300
done
