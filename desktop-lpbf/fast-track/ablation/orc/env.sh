# Environment for the FT-1 ablation study's ORC jobs (issue 558). Source it in every job:
#   source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
# Home is at its file quota and ~/nobackup/autodelete refused writes on 2026-12-18, so everything
# this study writes goes under ~/nobackup/archive (not auto-deleted).
export ABL_RUN=$HOME/nobackup/archive/dal_hpc/runs/558-50184435306
export ABL_CODE=$ABL_RUN/repo                 # repo clone at the study's commit (read-only)
export ABL_TOOLS=$ABL_RUN/code/orc            # this folder, synced from the runner
export ABL_PY=$HOME/nobackup/autodelete/dal_hpc/runs/558-50012939154/venv/bin/python   # the first session's venv (read-only)
export PYTHONDONTWRITEBYTECODE=1
export NUMBA_CACHE_DIR=$ABL_RUN/cache/numba MPLCONFIGDIR=$ABL_RUN/cache/mpl XDG_CACHE_HOME=$ABL_RUN/cache/xdg
export APPTAINER_CACHEDIR=$ABL_RUN/cache/apptainer TMPDIR=${TMPDIR:-$ABL_RUN/cache/tmp}
mkdir -p "$NUMBA_CACHE_DIR" "$MPLCONFIGDIR" "$XDG_CACHE_HOME" "$APPTAINER_CACHEDIR" "$TMPDIR" 2>/dev/null
# Tools other sessions built (read-only use):
export OF_SIF=$HOME/dal_hpc/runs/503-49969237999/apps/of2506dev.sif           # OpenFOAM v2506 (issue 503)
export LBF_BIN=$HOME/dal_hpc/runs/503-49969237999/apps/lbf/bin/laserbeamFoam  # laserbeamFoam (issue 503)
export CCX_BIN=$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681/envs/ccx/bin/ccx  # CalculiX 2.24 (issue 503)
