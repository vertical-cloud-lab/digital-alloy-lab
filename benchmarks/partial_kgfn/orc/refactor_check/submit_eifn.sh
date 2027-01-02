# EIFN over the full budget, old and new code side by side (PR 468): seeds 0, 21 and 47, all three arms,
# 1 thread, zen3. The old code (f1db2f28) runs the new-powder arm through step3, as the stored runs did, and
# the reuse arms through its reuse_eifn.py; the new code runs all three arms through reuse_eifn.py.
# Usage: bash submit_eifn.sh NEWSHA
set -e
R=~/dal_hpc/runs/468-53239380944
OLD=$R/code/f1db2f287043
NEW=$R/code/$1
SEEDS="0 21 47"
sub() { sbatch --parsable --export=ALL,RUN=$R,CODE=$3,OUTDIR=$2,NAME=$1,CMD="$4" -o $R/$2/slurm/%x-%j.out $R/refactor_check.sbatch; }
mkdir -p $R/out/old/eifn/init $R/out/old/slurm $R/out/new/slurm
for s in $SEEDS; do cp -n $OLD/benchmarks/partial_kgfn/orc/results_followup/c_lpbf/init/seed$s.json $R/out/old/eifn/init/; done
cp -n $OLD/benchmarks/partial_kgfn/orc/results_followup/c_lpbf/optimum.json $R/out/old/eifn/
for s in $SEEDS; do
  j=$(sub eifn_new_seed$s out/old $OLD "python -m benchmarks.partial_kgfn.orc.step3 run --out out/old/eifn --problem lpbf --n-init 16 --no-wilson --family eifn --method pending --q 1 --seed $s --sample-around-best --sab-sigma 0.025 --refine-rec --tag _sab_s025")
  echo "$(date -u +%FT%TZ) $j old eifn_new seed $s" >> $R/jobs.txt; echo "old eifn_new seed $s: $j"
  for arm in reuse choice; do
    j=$(sub eifn_${arm}_seed$s out/old $OLD "python -m benchmarks.partial_kgfn.orc.reuse_eifn --arm $arm --seed $s --out out/old/reuse")
    echo "$(date -u +%FT%TZ) $j old eifn_$arm seed $s" >> $R/jobs.txt; echo "old eifn_$arm seed $s: $j"
  done
  for arm in new reuse choice; do
    j=$(sub eifn_${arm}_seed$s out/new $NEW "python -m benchmarks.partial_kgfn.orc.reuse_eifn --arm $arm --seed $s --out out/new/reuse")
    echo "$(date -u +%FT%TZ) $j new eifn_$arm seed $s" >> $R/jobs.txt; echo "new eifn_$arm seed $s: $j"
  done
done
