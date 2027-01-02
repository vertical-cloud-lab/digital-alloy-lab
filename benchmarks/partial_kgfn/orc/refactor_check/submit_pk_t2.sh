# pKGFN (a) at 2 threads, as the stored (a) runs: the first 6 steps, old and new code side by side (PR 468).
# Usage: bash submit_pk_t2.sh NEWSHA
set -e
R=~/dal_hpc/runs/468-53239380944
OLD=$R/code/f1db2f287043
NEW=$R/code/$1
sed -e 's/--cpus-per-task=1/--cpus-per-task=2/' -e 's/OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1/OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2/' \
    -e 's/one torch thread/two torch threads/' $R/refactor_check.sbatch > $R/refactor_check_t2.sbatch
PK0="--problem lpbf --n-init 16 --no-wilson --grid 128 --inner-local 128 --sab-sigma 0.025 --n-cand 16 --window-draws 16"
sub() { sbatch --parsable --export=ALL,RUN=$R,CODE=$3,OUTDIR=$2,NAME=$1,CMD="$4" -o $R/$2/slurm/%x-%j.out $R/refactor_check_t2.sbatch; }
for side in old new; do
  CODE=$OLD; [ $side = new ] && CODE=$NEW
  mkdir -p $R/out/$side/pk2/init $R/out/$side/slurm
  for s in 0 21; do cp -n $OLD/benchmarks/partial_kgfn/orc/results_followup/c_lpbf/init/seed$s.json $R/out/$side/pk2/init/; done
  cp -n $OLD/benchmarks/partial_kgfn/orc/results_followup/c_lpbf/optimum.json $R/out/$side/pk2/
  for s in 0 21; do
    j=$(sub pk_a_t2_seed$s out/$side $CODE "python -m benchmarks.partial_kgfn.orc.step3 run --out out/$side/pk2 $PK0 --chunk 2 --family pkgfn --method pending --q 1 --seed $s --max-batches 6 --tag _first6_t2")
    echo "$(date -u +%FT%TZ) $j $side pk_a 2 threads seed $s" >> $R/jobs.txt; echo "$side pk_a t2 seed $s: $j"
  done
done
