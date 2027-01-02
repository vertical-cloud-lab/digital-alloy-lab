# EIFN over the full budget with the final code (PR 468), all three arms, seeds 0, 21 and 47, 1 thread, zen3:
# the same runs as submit_eifn.sh's new side, on the commit that is reviewed. Usage: bash submit_final.sh SHA12
set -e
R=~/dal_hpc/runs/468-53239380944
NEW=$R/code/$1
sub() { sbatch --parsable --export=ALL,RUN=$R,CODE=$3,OUTDIR=$2,NAME=$1,CMD="$4" -o $R/$2/slurm/%x-%j.out $R/refactor_check.sbatch; }
mkdir -p $R/out/final/slurm
for s in 0 21 47; do
  for arm in new reuse choice; do
    j=$(sub eifn_${arm}_seed$s out/final $NEW "python -m benchmarks.partial_kgfn.orc.reuse_eifn --arm $arm --seed $s --out out/final/reuse")
    echo "$(date -u +%FT%TZ) $j final eifn_$arm seed $s" >> $R/jobs.txt; echo "final eifn_$arm seed $s: $j"
  done
done
