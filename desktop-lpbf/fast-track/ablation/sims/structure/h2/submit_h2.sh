#!/bin/bash
# on ORC: source env.sh; bash submit_h2.sh [variants...]   (first run: baseline only)
H=$ABL_RUN/structure/h2; mkdir -p $H
if [ ! -d $H/desktop-lpbf ]; then mkdir -p $H/desktop-lpbf; cp -r $ABL_CODE/desktop-lpbf/fast-track $ABL_CODE/desktop-lpbf/cad $H/desktop-lpbf/; fi  # copy; ft_model needs ../../cad
for v in "$@"; do
sbatch -p m12 --constraint=zen3 --mem 32G -c 2 -t 03:00:00 -J abl558-structure-h2-$v --chdir $H --output $H/slurm-$v-%j.out \
 --export=ALL,OMP_NUM_THREADS=2,ABL_INPUTS="$H/h2_run.py $H/desktop-lpbf/fast-track/analysis/fea/ft_thermal.py" \
 --wrap "$ABL_TOOLS/jobwrap.sh structure-h2 $v -- $ABL_PY $H/h2_run.py $v $H/desktop-lpbf/fast-track/analysis/fea/ft_thermal.py"
done
