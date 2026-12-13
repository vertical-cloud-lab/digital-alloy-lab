# Sourced by cht_sweep.sbatch and precice_bed.sbatch after REPO is set (BRIEF.md, "Setup").
# Paths, the environment lock and the provenance calls. CLAUDE.md, "ORC provenance and data retention", says what each
# job must keep; BRIEF.md, "Data kept", says what these scripts keep and how often.

cpl_paths() {
    CPL=$REPO/desktop-lpbf/fast-track/analysis/coupled
    W=${CPL_WORK:-$HOME/dal_hpc/runs/ft-coupled-424}
    C=$W/campaign
    SIF=${SIF:-$W/sif/openfoam2406.sif}
    PSIF=${PSIF:-$W/sif/dal-precice2406.sif}
    export REPO CPL W C SIF PSIF RUNNER=apptainer NP=${SLURM_NTASKS:-8} CPL_RUNS=$C/runs WRITE_EVERY=${WRITE_EVERY:-200}
    export PYTHONDONTWRITEBYTECODE=1
    PROV=(python3 -I "$CPL/orc/provenance.py")
    mkdir -p "$C/runs" "$C/logs" "$C/checkpoints"
}

env_lock() {  # FILE: the lock (no times, job ids or node names, so equal environments hash equal)
    {
        echo "# environment lock, written by coupled/orc/lib.sh env_lock"
        echo "## python"; python3 -c 'import platform, sys; print(sys.version.split()[0], platform.machine())'
        echo "## pip freeze --all (the python that runs runs.py)"; python3 -m pip freeze --all 2> /dev/null | LC_ALL=C sort
        echo "## module list"; { module -t list 2>&1 || true; } | grep -v -e '^Currently Loaded' -e '^$' | LC_ALL=C sort
        echo "## apptainer"; apptainer --version 2>&1
        echo "## images (sha256 of the .sif files)"
        for f in "$SIF" "$PSIF"; do [ -f "$f" ] && echo "$(sha256sum "$f" | cut -c1-64)  $(basename "$f")"; done
        echo "## OpenFOAM inside the image"
        apptainer exec --cleanenv "$SIF" bash -c 'source /usr/lib/openfoam/openfoam2406/etc/bashrc > /dev/null 2>&1; echo "$WM_PROJECT_VERSION $WM_COMPILER $WM_MPLIB"' 2>&1
        echo "## os"; uname -srm; ldd --version 2> /dev/null | head -n 1
    } > "$1"
}

keep_checkpoints() {  # RUN: copy every written time directory aside under a dated name (CLAUDE.md: every checkpoint)
    local run=$1 t
    for t in $(ls -d "$run"/[0-9]* 2> /dev/null); do
        [ "$(basename "$t")" = 0 ] && continue
        tar --zstd -cf "$C/checkpoints/$(basename "$run")_t$(basename "$t")_$(date -u +%Y%m%dT%H%MZ).tar.zst" -C "$run" "$(basename "$t")"
    done
}
