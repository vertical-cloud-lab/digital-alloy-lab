#!/bin/bash
# post_all.sh: run post_gas.py on every finished purge task that has no metrics yet (copies metrics.json to $ABL_RUN/gas/metrics/<task>.json)
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
mkdir -p $ABL_RUN/gas/metrics; cd $ABL_RUN/gas
grep -v '^#' purge_tasks.txt | while read T BED VENT INLET LPM REST; do
  C=$ABL_RUN/out/gas-purge/$T
  [ -f $C/PROVENANCE.json ] || [ -n "$FORCE_ALL" ] || continue
  [ -f $ABL_RUN/gas/metrics/$T.json ] && [ -z "$REDO" ] && continue
  [ -d $C/case ] || continue
  srun -p m12 --constraint=zen3 -c 2 --mem=8G -t 20 $ABL_PY post_gas.py $C/case $T $LPM < /dev/null > $C/post.log 2>&1 && cp $C/case/metrics.json $ABL_RUN/gas/metrics/$T.json && echo posted $T
done
