# Cluster job: twenty layers with a melting part, dose chamber against hopper (issue 422)

**Not started.** This is a ready-to-run spec for BYU's ORC. The runner could afford one layer per case (about 50 min a
case on one core); the steady state needs about twenty.

## What it answers

The one-layer DEM (`dem/dose_spread.py`) compares one stroke from a freshly raised dose with one stroke from the
hopper's pile. A build is many strokes over a part that shrinks as it melts. Each new layer then has to fill a deeper
gap over the part than over loose powder: NIST and inspire AG/ETH find a steady effective layer after about ten
layers (literature notes in the README). Three questions need that steady state:

1. Does the chamber's dose keep up over the part layer after layer at dose factor 1.5 and 2, or does the far edge go
   short (Concept Laser's operators: "Feed factor 100% causes lack of powder behind the part")?
2. Does a tapped chamber's denser dose still show up in the layer once the layer is thick, or does the cord's shear
   erase it (Ovarlez et al. 2001; Fouda and Bayly 2020)?
3. Is the hopper's pile, which is the same every stroke, as good as the chamber over many layers?

## The model

`dem/multilayer.py` runs dose_spread.py's "plate" strip (chamber 2.4 mm, a 0.5 mm land, plate 4.8 mm, overflow;
0.40 mm periodic across; JKR 1 mJ/m², E 1 MPa, the 3 mm silicone cord at 40 mm/s, AlSi10Mg 20–75 µm) for 20 layers.
Between strokes it:

- melts the part: grains over its footprint (x 4.9–7.3 mm, half the plate) are removed, and their solid raises a
  flat block, so the part is fully dense (no spatter or denudation, so the layer is a lower bound);
- steps the plate (grains, rough floor and part) down 30 µm;
- doses: the chamber's grains rise by delta = DF × 30 µm × 2; for the hopper, a new pile of the same nominal solid is
  placed in front of the cord;
- returns the cord to its start without simulating the return.

Per layer it records the solid laid over loose powder and over the part, the powder's thickness and packing over the
part (the effective layer), coverage, the part's height and what reached the overflow.

| Array task | Case | Feed | Fill | Dose factor |
|---:|---|---|---|---:|
| 0 | `ml_pl_df2` | chamber | loose | 2.0 |
| 1 | `ml_pt_df2` | chamber | tapped | 2.0 |
| 2 | `ml_pl_df15` | chamber | loose | 1.5 |
| 3 | `ml_h_df2` | hopper | (the loose chamber's nominal dose as a pile) | 2.0 |
| 4 | `ml_h_df15` | hopper | (as above) | 1.5 |

**Run each case twice.** On the runner, single first layers of one case differ by 0.02–0.05 in packing from run
to run (the `*_r2` cases in `out/dem/dose_spread.md`), as much as the feeds or the fills do. Twenty layers average
some of that out, but not all. `FP_REP=2` reruns a case with other floor bumps, another tiling of the fill and
other hopper piles, and writes `<case>_r2.json`. Each layer's hopper pile has its own seeds.

## Cost (estimate)

- **Fills (once):** 14,000 grains in the 0.4 × 0.4 mm column (it settles to about 3.6 mm, enough for 20 doses of
  120 µm). About 1 h on 4 ranks. This scales from the runner's 4,600-grain loose fill: 9.3 min on one core.
- **Each case:** the runner's single layer took about 50 min on one core (9,880 grains, 413,000 steps; `out/dem/`
  meta). The bed on the plate deepens by about 1,100 grains a layer, so later layers cost up to about twice as much.
  That makes 20 layers about 30 h on one core, or 5–8 h on 8 MPI ranks, depending on how well LAMMPS's granular
  pair style scales at about 2,000 grains per rank.
- **Total:** about 5 × 8 × 8 = 320 core-hours a run of the five cases, so about 640 for two runs of each, plus
  about 5 for the fills. The dumps are 10–20 GB a run.

## How to run (do not start without a go)

Follow CLAUDE.md's ORC section: Sterling starts the session, everything lives in `~/dal_hpc/runs/<thread>-<run id>`
with a worktree of this repo at the commit that holds this folder, and provenance is kept.

```bash
RUN_DIR=~/dal_hpc/runs/issue422-<run id>
git -C ~/digital-alloy-lab fetch origin claude/feed-piston-20261216
git -C ~/digital-alloy-lab worktree add -q --detach $RUN_DIR/repo <commit>
cd $RUN_DIR/repo/desktop-lpbf/fast-track/feed-piston
module avail lammps          # else: conda create -n dal-lammps -c conda-forge lammps openmpi numpy matplotlib
export RUN_DIR DEPOSIT_WORK=$RUN_DIR/work
# 1. the fills (once)
sbatch --job-name=fp-fills --ntasks=4 --time=06:00:00 --constraint=zen3 \
       --wrap "FP_NP=4 OMP_NUM_THREADS=1 python dem/multilayer.py fills"
# 2. one case for an hour, to measure the throughput, then the array
sbatch --array=0 --time=01:00:00 cluster/dem_multilayer.slurm
sbatch --array=0-4 --dependency=afterok:<fills job> cluster/dem_multilayer.slurm
sbatch --array=0-4 --dependency=afterok:<fills job> --export=ALL,FP_REP=2 cluster/dem_multilayer.slurm   # second runs
# 3. results
python dem/multilayer.py post      # out/multilayer/multilayer.md from the per-case JSON
```

Smoke test (on any machine with LAMMPS, minutes): `python dem/multilayer.py run --case ml_smoke --steps 300`. It ran
on the runner on 2026-12-16 (two layers, LAMMPS rc 0, the part's wall inserted from layer 2), and again on
2026-12-17 with `FP_REP=2` for `ml_smoke` and `ml_smoke_h` (rc 0).

## Bring back and keep

- **Commit:** `out/multilayer/*.json`, `multilayer.md`, the `env-*.txt` files and each layer's `meta.json` and
  `log.lammps`, a few MB in all.
- **Archive, don't commit:** the dumps go in per-case `tar --zstd` bundles, with `PROVENANCE.json` and
  `MANIFEST.csv` as CLAUDE.md's "ORC provenance and archiving" asks.
