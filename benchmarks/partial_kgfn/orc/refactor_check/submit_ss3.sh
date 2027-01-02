# pKGFN (a) saved states at 2 threads, the stored runs' count, old and new code side by side (PR 468).
# Same states as submit_ss.sh; run after submit_pk_t2.sh, which writes refactor_check_t2.sbatch.
# Usage: bash submit_ss3.sh NEWSHA
set -e
R=~/dal_hpc/runs/468-53239380944
OLD=$R/code/f1db2f287043
NEW=$R/code/$1
ST=$R/ss/stored
sub() { sbatch --parsable --export=ALL,RUN=$R,CODE=$3,OUTDIR=out/ss3,NAME=$1,CMD="$2" -o $R/out/ss3/slurm/%x-%j.out $R/refactor_check_t2.sbatch; }
mkdir -p $R/out/ss3/slurm
while read method seed b steps stored; do
  for side in old new; do
    CODE=$OLD; [ $side = new ] && CODE=$NEW
    name=${side}_${method}_s${seed}_b${b}
    j=$(sub $name "python $R/ss3/saved_state.py --code $side --method $method --seed $seed --b $b --steps $steps --stored $ST/$stored --out out/ss3/$name.json --threads 2" $CODE)
    echo "$(date -u +%FT%TZ) $j $side ss3 $method seed $seed b $b 2 threads" >> $R/jobs.txt; echo "$name: $j"
  done
done <<'LIST'
pk_a 0 44 3 pending_long_seed0.json.gz
pk_a 0 171 2 pending_long_seed0.json.gz
pk_a 0 286 1 pending_long_seed0.json.gz
LIST
