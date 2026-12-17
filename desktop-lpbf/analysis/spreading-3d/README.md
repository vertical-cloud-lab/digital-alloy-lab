# FT-1 powder spreading in 3D, at real particle size (issue 502)

**Status: in progress (17 December 2026).** The answer goes here once the layer-by-layer cases are in; until then
this file says what is run and how. Every number is labeled: *simulated* (this DEM), *model* (a calculation from
simulated or drawn numbers), *measured* (lab or ORC timings), or *estimate*.

## What is run

[`s3d.py`](s3d.py) runs FT-1's recoat in 3D on one GPU with Chrono DEM-Engine 3.2 (pyDEME), one sphere per powder
particle (no coarse-graining), layer after layer:

- **The strip.** A strip of the bed along the stroke, 1 mm wide (0.5 mm on the T3 full plate), closed across by
  frictionless, non-cohesive mirror planes as in #346 (DEME has no periodic boundary). Along the stroke, as drawn:
  end land, overflow slot, land, piston gap, build plate, piston gap, land, overflow slot. The plate starts one layer
  below the land and steps down a layer after every stroke. Powder buried deeper than 2.5 D50 freezes onto the
  plate, and powder in the slots and gaps is counted and removed.
- **The beds** (`cad/geometry.json`, from the fab models): the T3's 112 mm plate, the Ø40's 39.8 mm plate, and a
  12 mm section of plate with the T3's lands and slots (`sec`), which the many-case matrix uses.
- **Recoaters** (`--tool`): FT-1's 3 mm silicone cord in its clamp, as cut from the CAD
  ([`cad/`](cad/README.md)); a rigid 1 mm steel blade; a 2 mm rubber blade; a brush (three staggered rows of 60 µm
  bundles, #346's geometry); a Ø10 mm counter-rotating roller.
- **Feeds** (`--feed`): the hopper's sheet as #346's real-size slit lays it (0.95 mm tall at 0.5 solid); a pile; a
  doser line (a narrow 35° heap, as the powder-doser line lays it); the feed piston's dose chamber (PR 474: a chamber
  in the land whose floor rises each layer); two-sided recoat (the dose alternates sides and every pass spreads).
- **Powders:** #346's spec PSD (D50 37 µm, 20–75 µm) by default; a commercial 20–63 µm cut; the seven lab lots
  (`feedstock-mechanisms/data/al-lots-psd/`) sieved to 20–63 µm. As atomized, the lots run to 280 µm (D50 ~100 µm
  by volume), far coarser than a 30 µm layer, so they are not run unsieved.
- **Contact model:** Hertz–JKR with Mindlin friction and rolling resistance (`powder/deposit/gpu/deme_common.py`,
  #346's LAMMPS model ported to DEME). The base set is #346's: work of adhesion 1 mJ/m², sliding friction 0.5
  (0.4 on walls), rolling friction 0.2, E softened to 1 MPa. Issue 501's `posterior_v0.json` (17 Dec) is still its
  prior, and its lab-lot point is this base set. Until its posterior lands, the matrix runs a prior ensemble
  around it, plus 501's point for commercial AlSi10Mg (w 0.2 mJ/m², μ 0.4, μr 0.05).
- **Cord and roller overlap cap.** The rigid cord and roller sit at zero clearance on the rigid land, and crushed
  grains wedged under them. Their contacts cap the overlap at 0.15 of the grain's radius (`p_dcap`), so a wedged
  grain passes under at a bounded force, as it would under silicone.
- **Motion:** prescribed in-kernel (DEME family velocities) at ftctl's 40 mm/s. The return is either instantaneous
  (default) or simulated at 104 mm/s before the plate steps down, as FT-1 runs it (`--ret sim`).
- **Hopper vibration:** [`powder/deposit/gpu/hopper_deme.py`](../powder/deposit/gpu/hopper_deme.py) runs #346's
  hopper slice at real size, shaken by MuJoCo's model of the QFF-130DHVZ motor. `--f-hz` and `--a-scale` time-warp
  and scale its waveform, so frequency and amplitude can be swept apart.

## The cases ([`matrix.py`](matrix.py))

| Set | Cases | What |
|---|---:|---|
| m1 A | 25 | every tool × every feed: 12 mm section, 30 µm layers, 40 mm/s, 10 layers |
| m1 B | 8 | 20 µm layers (all tools, sheet); 15 µm (cord, steel, roller) |
| m1 C | 4 | 20 and 80 mm/s (cord, steel) |
| m1 D | 4 | the tool 10 and 20 µm above the land (cord, steel) |
| m1 E | 8 | commercial 20–63 µm and the seven lab lots (cord, sheet) |
| m1 F | 9 | prior ensemble: w 0.5/2/3 mJ/m², low and high friction (cord, sheet; cord, chamber; steel, sheet) |
| m1 G | 2 | the return simulated before the step, 30 and 20 µm |
| m1 H | 2 | dose 1.5× and 3× a layer |
| x | 3 | 501's commercial AlSi10Mg point; E 5 and 25 MPa |
| fl | 5 | the full Ø40 plate (cord or steel on the sheet; cord on the chamber; cord at 20 µm), 10 layers; the full T3 plate, 4 layers |
| hopper | 24 | T3 and Ø40: 6–12 V, frequency 100/169/250 Hz × amplitude 0.5/1/2×, w 0.5/2, pulse braked at 0.15 s, motor off |

## Running it on ORC

[`orc/`](orc/) holds the Slurm scripts. Every job sources `orc/env_s3d.sh`, which keeps every write (DEME's JIT
cache, CUDA's cache, matplotlib) under the run folder on scratch: ORC's home folder is at its file-count quota.

```bash
export RUN_DIR=~/nobackup/archive/dal_hpc/runs/<thread>-<run id>
RUN_DIR=$RUN_DIR CASES_FILE=$RUN_DIR/jobs/cases_m1.txt sbatch -p m13l,m9g --gpus=1 --array=0-61 \
    --time=1-00:00:00 --output=$RUN_DIR/logs/%x_%A_%a.out orc/s3d.sbatch
python orc/status.py $RUN_DIR/s3d m1_                      # progress and finish estimates
RUN_DIR=$RUN_DIR sbatch -p m12 --constraint=zen3 orc/post.sbatch   # post.py on every case (CPU)
python collect.py $RUN_DIR/s3d out && python figures.py out
python render.py anim out/cord_sheet.gif $RUN_DIR/s3d/m1_cord_sheet:cord
```
