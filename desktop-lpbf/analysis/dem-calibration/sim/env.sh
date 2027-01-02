# sourced by every job (issue 501, session 3): all writes go to the scratch work folder (home is at its inode limit)
export W=~/nobackup/archive/dal_hpc/runs/501-50179122576
export PY=~/dal_hpc/envs/deme/bin/python
export XDG_CACHE_HOME=$W/xdg CUDA_CACHE_PATH=$W/xdg/nv PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
