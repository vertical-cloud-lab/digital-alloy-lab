#!/bin/bash
# One-GPU standby worker (issue 501): QOS standby (ORC maps GPU jobs to gstandby) has no per-user node cap, so it can use idle GPUs beyond the
# gpu QOS's 20 nodes; it can be preempted (requeued). lane.py re-queues its task on SIGTERM; requeue_stale.py
# catches the rest. Partition(s): m13l,m13h.
#SBATCH --job-name=dal501-sbL
#SBATCH --qos=standby
#SBATCH --partition=m13l,m13h
#SBATCH --requeue
#SBATCH --nodes=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=2-00:00:00
#SBATCH --output=logs/%x-%A_%a.out
source jobs/env.sh
cd $W
nvidia-smi --query-gpu=index,name,memory.total --format=csv,noheader
DEME_JIT_CACHE_DIR=$W/cache/jit_${SLURM_JOB_ID}_g0 DEME_PERSISTENT_JITIFY_CACHE=$W/cache/jitify_${SLURM_JOB_ID}_g0.bin \
  exec $PY code/lane.py --gpu 0 --idle-exit ${IDLE_EXIT:-1800} >> logs/lane-${SLURM_JOB_ID}-g0.log 2>&1
