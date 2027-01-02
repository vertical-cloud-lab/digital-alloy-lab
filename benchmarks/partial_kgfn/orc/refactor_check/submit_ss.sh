# Saved-state checks, old and new code side by side (PR 468): saved_state.py at early, middle and late steps
# of stored runs, 1 thread, zen3. Usage: bash submit_ss.sh NEWSHA
set -e
R=~/dal_hpc/runs/468-53239380944
OLD=$R/code/f1db2f287043
NEW=$R/code/$1
ST=$R/ss/stored
sub() { sbatch --parsable --export=ALL,RUN=$R,CODE=$3,OUTDIR=out/ss,NAME=$1,CMD="$2" -o $R/out/ss/slurm/%x-%j.out $R/refactor_check.sbatch; }
mkdir -p $R/out/ss/slurm
while read method seed b steps stored; do
  for side in old new; do
    CODE=$OLD; [ $side = new ] && CODE=$NEW
    name=${side}_${method}_s${seed}_b${b}
    j=$(sub $name "python $R/ss/saved_state.py --code $side --method $method --seed $seed --b $b --steps $steps --stored $ST/$stored --out out/ss/$name.json" $CODE)
    echo "$(date -u +%FT%TZ) $j $side ss $method seed $seed b $b" >> $R/jobs.txt; echo "$name: $j"
  done
done <<'LIST'
eifn_new 21 0 1 pending_sab_s025_seed21.json
eifn_new 21 12 1 pending_sab_s025_seed21.json
eifn_new 21 23 1 pending_sab_s025_seed21.json
reuse 21 0 1 reuse_seed21.steps.jsonl.gz
reuse 21 16 1 reuse_seed21.steps.jsonl.gz
reuse 21 32 1 reuse_seed21.steps.jsonl.gz
choice 0 0 1 choice_seed0.steps.jsonl.gz
choice 0 16 1 choice_seed0.steps.jsonl.gz
choice 0 31 1 choice_seed0.steps.jsonl.gz
pk_a 0 44 3 pending_long_seed0.json.gz
pk_a 0 171 2 pending_long_seed0.json.gz
pk_a 0 286 1 pending_long_seed0.json.gz
pk_d 21 30 3 pending_point_long_seed21.json.gz
pk_d 21 146 2 pending_point_long_seed21.json.gz
pk_d 21 267 1 pending_point_long_seed21.json.gz
LIST
