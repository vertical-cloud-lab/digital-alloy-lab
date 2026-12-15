# ORC job: spec-window Scheil sweep

Ready to run, not yet run on ORC. It repeats [`../scripts/spec_window_scheil.py`](../scripts/spec_window_scheil.py)
at 500 compositions per alloy (the runner ran 24 per alloy, in [`../data/spec_window/`](../data/spec_window/)). The
question is how far each alloy's freezing path and second-phase amounts move within its composition specification,
next to the size effect in figure B. Every Scheil sample also gets a solute mass balance. Phase amounts are kept only
where every solute above 0.5 at. % balances within 5 %. Near-eutectic Al-Si with Fe and Mg fails that check, so for
4047 only its temperatures and equilibrium fractions should be used.

**Cost:** 30 array tasks of 50 samples. On the runner a sample took 12–54 s (mean about 30 s; 6063 is the slowest at about 42 s), so a task takes about 20–35 min there and perhaps up to an hour on older nodes, inside the 1:15 limit: 12–20 CPU-hours in all, on one
core and 4 GB each. CPU only; any partition.

**Setup, once, on the login node** (the folder layout follows the repo's ORC rules):

```bash
RUN_DIR=~/dal_hpc/runs/456-<run id>
git -C ~/digital-alloy-lab fetch -q origin claude/feedstock-prelim-20261215
git -C ~/digital-alloy-lab worktree add -q --detach $RUN_DIR/repo origin/claude/feedstock-prelim-20261215
python3 -m venv ~/dal_hpc/envs/fm && source ~/dal_hpc/envs/fm/bin/activate
pip install pycalphad==0.12.0 scheil==0.3.0 numpy scipy pandas
mkdir -p ~/dal_hpc/tdb && cd $RUN_DIR/repo/feedstock-mechanisms/scripts
FM_TDB_CACHE=~/dal_hpc/tdb python -c "import scheil_powders as sp; sp.get_tdb('mc_al'); sp.get_tdb('mc_ni')"   # checks SHA-256
pip freeze > $RUN_DIR/env-lock.txt && sha256sum $RUN_DIR/env-lock.txt
```

**Run and gather:**

```bash
cd $RUN_DIR && mkdir -p logs && sbatch --export=ALL,RUN_DIR=$PWD repo/feedstock-mechanisms/orc/spec_window.slurm
# when the array is done:
cd repo/feedstock-mechanisms/scripts && python spec_window_scheil.py combine --out $RUN_DIR/out
```

Each task writes one JSON per sample and a `PROVENANCE_<alloy>_<start>-<stop>.json`. That file records the job id,
node, UTC start and end, commit, command, package versions, the database SHA-256 and every output's size and SHA-256.
The outputs are about 2 kB per sample, so all 1,500 samples and the combined CSV come to well under 50 MB and can be
committed in `data/spec_window_orc/` with a `MANIFEST.csv`, per the repo's ORC provenance rules.
