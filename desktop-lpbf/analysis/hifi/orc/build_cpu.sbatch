#!/bin/bash
#SBATCH --job-name=dal503-build-cpu
#SBATCH --partition=physics2,m12
#SBATCH --qos=standby
#SBATCH --nodes=1
#SBATCH --cpus-per-task=64
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=logs/build_cpu_%j.out
# CPU (Kokkos OpenMP, zen3) builds of Kokkos -> Cabana (Grid) -> Finch -> ExaCA, from the same source commits as
# the L40S build (apps/gpu). For when the GPU nodes are full: on 2026-12-17 the account's gpu QOS (20 nodes a
# user) was taken by a sibling session's arrays, while the physics2 zen3 nodes sat idle and take standby jobs.
# Run from the run folder: sbatch repo/desktop-lpbf/analysis/hifi/orc/build_cpu.sbatch (json is header-only: the GPU install is reused)
set -euo pipefail
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
module load gcc/13.2.0-hlknow5 openmpi/5.0.3-k3xnqaz cmake/3.28
P=$R/apps/cpu B=$R/build N=${SLURM_CPUS_PER_TASK:-16}
mkdir -p $P $B $R/logs
CXX=$(which g++)
for d in kokkos Cabana Finch ExaCA; do echo "$d $(git -C $SRC/$d rev-parse --short HEAD)"; done
[ -f $P/kokkos/lib64/cmake/Kokkos/KokkosConfig.cmake ] || cmake -S $SRC/kokkos -B $B/kokkos-cpu -DCMAKE_INSTALL_PREFIX=$P/kokkos -DCMAKE_CXX_COMPILER=$CXX \
  -DCMAKE_CXX_STANDARD=17 -DCMAKE_BUILD_TYPE=Release -DKokkos_ENABLE_OPENMP=ON -DKokkos_ENABLE_SERIAL=ON \
  -DKokkos_ARCH_ZEN3=ON > $R/logs/kokkos_cpu_cmake.log 2>&1
[ -f $P/kokkos/lib64/cmake/Kokkos/KokkosConfig.cmake ] || cmake --build $B/kokkos-cpu -j $N > $R/logs/kokkos_cpu_build.log 2>&1 && cmake --install $B/kokkos-cpu >> $R/logs/kokkos_cpu_build.log 2>&1
echo KOKKOS_OK
cmake -S $SRC/Cabana -B $B/cabana-cpu -DCMAKE_INSTALL_PREFIX=$P/cabana -DCMAKE_PREFIX_PATH=$P/kokkos \
  -DCMAKE_CXX_COMPILER=$CXX -DCMAKE_BUILD_TYPE=Release -DCabana_ENABLE_GRID=ON -DCabana_REQUIRE_MPI=ON \
  -DCabana_ENABLE_TESTING=OFF -DCabana_ENABLE_EXAMPLES=OFF > $R/logs/cabana_cpu_cmake.log 2>&1
cmake --build $B/cabana-cpu -j $N > $R/logs/cabana_cpu_build.log 2>&1 && cmake --install $B/cabana-cpu >> $R/logs/cabana_cpu_build.log 2>&1
echo CABANA_OK
cmake -S $SRC/Finch -B $B/finch-cpu2 -DCMAKE_INSTALL_PREFIX=$P/finch -DCMAKE_PREFIX_PATH="$APPS/gpu/json;$P/cabana;$P/kokkos" \
  -DCMAKE_CXX_COMPILER=$CXX -DCMAKE_BUILD_TYPE=Release > $R/logs/finch_cpu_cmake.log 2>&1
cmake --build $B/finch-cpu2 -j $N > $R/logs/finch_cpu_build.log 2>&1 && cmake --install $B/finch-cpu2 >> $R/logs/finch_cpu_build.log 2>&1
echo FINCH_OK
cmake -S $SRC/ExaCA -B $B/exaca-cpu -DCMAKE_INSTALL_PREFIX=$P/exaca -DCMAKE_PREFIX_PATH="$APPS/gpu/json;$P/kokkos" \
  -DCMAKE_CXX_COMPILER=$CXX -DCMAKE_BUILD_TYPE=Release -DExaCA_REQUIRE_EXTERNAL_JSON=ON \
  -DCMAKE_DISABLE_FIND_PACKAGE_Finch=ON > $R/logs/exaca_cpu_cmake.log 2>&1
cmake --build $B/exaca-cpu -j $N > $R/logs/exaca_cpu_build.log 2>&1 && cmake --install $B/exaca-cpu >> $R/logs/exaca_cpu_build.log 2>&1
echo EXACA_OK
ls $P/finch/bin $P/exaca/bin
