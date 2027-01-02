# EIFN new-powder saved states again, with the design's later rows evaluated one at a time (PR 468).
# Usage: bash submit_ss2.sh NEWSHA
set -e
R=~/dal_hpc/runs/468-53239380944
OLD=$R/code/f1db2f287043
NEW=$R/code/$1
sub() { sbatch --parsable --export=ALL,RUN=$R,CODE=$3,OUTDIR=out/ss2,NAME=$1,CMD="$2" -o $R/out/ss2/slurm/%x-%j.out $R/refactor_check.sbatch; }
mkdir -p $R/out/ss2/slurm
for b in 0 12 23; do
  for side in old new; do
    CODE=$OLD; [ $side = new ] && CODE=$NEW
    name=${side}_eifn_new_s21_b$b
    j=$(sub $name "python $R/ss/saved_state.py --code $side --method eifn_new --seed 21 --b $b --steps 1 --stored $R/ss/stored/pending_sab_s025_seed21.json --out out/ss2/$name.json" $CODE)
    echo "$(date -u +%FT%TZ) $j $side ss2 eifn_new seed 21 b $b" >> $R/jobs.txt; echo "$name: $j"
  done
done
