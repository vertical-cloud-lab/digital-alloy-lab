#!/bin/bash
#SBATCH --job-name=dal503-archive
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --output=logs/archive_%A_%a.out
# Bundle finished issue 503 cases out of ~/nobackup/autodelete into ~/nobackup/archive (no autodelete; 20 TB, 1M-file
# quota), one tar --zstd per case. Usage, from the run folder:
#   sbatch --array=1-N%8 orc/archive.sbatch LIST       (LIST: lines "study case", e.g. "melt m-6061-L200-s76-dx5")
# Each task writes <archive>/<study>/<case>.tar.zst and a line "study,case,bytes,sha256,files" to <archive>/manifest/.
# The source folder is left in place (nothing is deleted).
set -euo pipefail
R=$(readlink -f ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681})
A=$(readlink -f $HOME/nobackup/archive)/dal_hpc/runs/503-49981034681
read study case < <(sed -n "${SLURM_ARRAY_TASK_ID}p" "$1")
mkdir -p $A/$study $A/manifest
out=$A/$study/$case.tar.zst
n=$(find $R/cases/$study/$case | wc -l)
tar -C $R/cases/$study -cf - $case | zstd -q -T8 -10 -o $out.part -f
mv -f $out.part $out
zstd -q -t $out
s=$(sha256sum $out | cut -d' ' -f1); b=$(stat -c %s $out)
echo "$study,$case,$b,$s,$n" > $A/manifest/$study--$case.csv
echo "ok $study $case $b $s files=$n"
