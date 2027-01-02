# pKGFN's first passes, old and new code side by side (PR 468): step3 with the stored (a) and (d)
# settings, 12 steps, 1 thread, zen3. Usage: bash submit_pk.sh NEWSHA
set -e
R=~/dal_hpc/runs/468-53239380944
OLD=$R/code/f1db2f287043
NEW=$R/code/$1
SEEDS="0 21 47"
PK0="--problem lpbf --n-init 16 --no-wilson --grid 128 --inner-local 128 --sab-sigma 0.025 --n-cand 16 --window-draws 16"
sub() { sbatch --parsable --export=ALL,RUN=$R,CODE=$3,OUTDIR=$2,NAME=$1,CMD="$4" -o $R/$2/slurm/%x-%j.out $R/refactor_check.sbatch; }
for side in old new; do
  CODE=$OLD; [ $side = new ] && CODE=$NEW
  mkdir -p $R/out/$side/pk/init $R/out/$side/slurm
  for s in $SEEDS; do cp -n $OLD/benchmarks/partial_kgfn/orc/results_followup/c_lpbf/init/seed$s.json $R/out/$side/pk/init/; done
  cp -n $OLD/benchmarks/partial_kgfn/orc/results_followup/c_lpbf/optimum.json $R/out/$side/pk/
  for s in $SEEDS; do
    j=$(sub pk_a_seed$s out/$side $CODE "python -m benchmarks.partial_kgfn.orc.step3 run --out out/$side/pk $PK0 --chunk 2 --family pkgfn --method pending --q 1 --seed $s --max-batches 12 --tag _first12")
    echo "$(date -u +%FT%TZ) $j $side pk_a seed $s" >> $R/jobs.txt; echo "$side pk_a seed $s: $j"
    j=$(sub pk_d_seed$s out/$side $CODE "python -m benchmarks.partial_kgfn.orc.step3 run --out out/$side/pk $PK0 --nodes point --family pkgfn --method pending --q 1 --seed $s --max-batches 12 --tag _first12")
    echo "$(date -u +%FT%TZ) $j $side pk_d seed $s" >> $R/jobs.txt; echo "$side pk_d seed $s: $j"
  done
done
