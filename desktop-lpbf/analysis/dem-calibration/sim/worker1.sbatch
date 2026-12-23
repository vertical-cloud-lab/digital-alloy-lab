#!/bin/bash
# One-GPU worker (issue 501): fits into GPUs left free on nodes the account already holds (the per-user cap counts distinct nodes).
#SBATCH --job-name=dal501-cal1
#SBATCH --nodes=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=6
#SBATCH --mem=28G
#SBATCH --time=2-00:00:00
#SBATCH --output=logs/%x-%A_%a.out
source jobs/env.sh
cd $W
nvidia-smi --query-gpu=index,name,memory.total --format=csv,noheader
NG=$(nvidia-smi -L | wc -l)
for g in $(seq 0 $((NG-1))); do
  # one DEME kernel cache per lane: lanes never write the same cache file
  DEME_JIT_CACHE_DIR=$W/cache/jit_${SLURM_JOB_ID}_g$g DEME_PERSISTENT_JITIFY_CACHE=$W/cache/jitify_${SLURM_JOB_ID}_g$g.bin \
  $PY code/lane.py --gpu $g --idle-exit ${IDLE_EXIT:-1800} > logs/lane-${SLURM_JOB_ID}-g$g.log 2>&1 &
done
wait
echo "all lanes done $(date -u +%H:%M:%S)"
