#!/bin/bash
# on ORC: source env.sh; bash submit_h2.sh [variants...]   (first run: baseline only)
H=$ABL_RUN/structure/h2; mkdir -p $H
[ -d $H/ft ] || cp -r $ABL_CODE/desktop-lpbf/fast-track $H/ft   # copy; out/ folders left in place, written only under $H/out
for v in "$@"; do
sbatch -p m12 --constraint=zen3 --mem 32G -c 2 -t 03:00:00 -J abl558-structure-h2-$v --chdir $H --output $H/slurm-$v-%j.out \
 --export=ALL,OMP_NUM_THREADS=2,ABL_INPUTS="$H/h2_run.py $H/ft/analysis/fea/ft_thermal.py" \
 --wrap "$ABL_TOOLS/jobwrap.sh structure-h2 $v -- $ABL_PY $H/h2_run.py $v $H/ft/analysis/fea/ft_thermal.py"
done
