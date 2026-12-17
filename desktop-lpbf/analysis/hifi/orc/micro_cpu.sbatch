#!/bin/bash
#SBATCH --job-name=dal503-micro-cpu
#SBATCH --partition=physics2,m12
#SBATCH --qos=standby
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --requeue
#SBATCH --output=logs/micro_%j.out
# micro.sbatch on a zen3 CPU node (Kokkos OpenMP builds from build_cpu.sbatch). standby jobs can be preempted and
# are then requeued; micro.sbatch skips Finch when its output is already there. Usage, from the run folder:
#   sbatch --time=.. orc/micro_cpu.sbatch CASE        (CASE under $R/cases/micro)
export BACKEND=cpu
exec bash ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/micro.sbatch "$@"
