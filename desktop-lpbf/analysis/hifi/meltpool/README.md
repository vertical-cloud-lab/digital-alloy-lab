# Powder-resolved melt pools (issue 503, audit item 1)

**Answer (simulated, laserbeamFoam on a DEM-made bed, 5 µm cells, 72 tracks).**

**The fast track's set holds as a track, but its pools are narrower and shallower than the repo's model says.**
The fast track's set is AlSi10Mg at 255 W at the bed, 1.25 m/s, a 110 µm spot and a 200 °C plate.

- **The track itself (simulated).** It is continuous, conduction mode and free of pores. It fuses 126 µm wide and 38 µm
  into the layer below. The vapor depression is 13 µm and the pool is 367 µm long.
- **The repo's model is wider and deeper (model).** Eagar–Tsai at A = 0.20 gives the same track 183 µm wide and 80 µm deep.
- **The width settles at 5 µm (simulated).** A 3.5 µm rerun gives 126 µm and 34 µm.

**The ray tracer absorbs less than the repo assumes.** Its absorbed share is A = 0.14 (simulated), against the A = 0.20
the repo fitted to published track widths.

- To reproduce the simulated width, Eagar–Tsai needs A ≈ 0.10 at this point.
- Across the matrix the simulated A is 0.12–0.22: 0.12–0.16 at 110 and 150 µm spots, and up to 0.22 at 400 W on
  76 µm, where a vapor depression forms.

**Is laserbeamFoam or the fitted A = 0.20 right?** That is the open question, and the validation set below (20 tracks
on Bosio et al. 2019's measured AlSi10Mg tracks) is running to settle it. Until it lands, read every simulated width
and A here as a clean-metal Drude result. Such a model has no oxide skin and no surface roughness, so it is likely a
lower bound on absorption.

Across the 8 alloys × 200/300/400 W lasers × 76/110/150 µm spots, all at the fast track's line energy (209 J/m)
(simulated):

- **No track keyholes.** The deepest vapor depression is 28 µm, at 400 W on the 76 µm spot (AlSi10Mg; depth / width
  0.16). That agrees with the repo's keyhole onset of ≈ 310 W·√(v / 1 m/s) at 76 µm, which puts the onset above 400 W
  at 1.67 m/s.
- **Lack of fusion at 200 W on the wide spots.** At 174 W at the bed and 0.83 m/s:
  - With the 150 µm spot, pure Al (1100), Al-Fe, 6061 and Al-Ce fuse 0–8 µm into the substrate. Pure Al breaks into
    6 separate beads (longest fused run 20 % of the track) and leaves gas pockets.
  - With the 110 µm spot, 1100 and Al-Fe fuse only 8 µm.
  - **On the 76 µm spot, every alloy fuses 12–33 µm.**
- **Long pools and humping at 400 W on the 76 µm spot.** At 348 W at the bed and 1.67 m/s:
  - The pool is 510–760 µm long (L/W 3.6–4.4) in AlSi10Mg, 7075, 2024 and 5083.
  - The track humps: a 75 µm bulge on AlSi10Mg (track figure, bottom row).
  - These pools are longer than half the 0.9 mm track, so they never reached a steady length here.
- **The fast track's 0.10 mm hatch is tight for the narrower tracks.** With the simulated widths, Tang's
  lack-of-fusion sum (H/W)² + (t/D)² exceeds 1 in 34 of 72 tracks. Most are at 200 W, plus the high-conductivity
  alloys (6061, 1100, Al-Ce, Al-Fe) at 300 W. Here D is the fused depth below the substrate plus the 30 µm layer.
  - At the fast track's point the sum is 0.82: under Tang's limit of 1, but well over the 0.45 margin the repo
    chose the hatch with.

![Four tracks](out/tracks.png)

![Simulated against Eagar–Tsai](out/compare.png)

## What changes

The numbers below are simulated unless marked. The validation set (below) decides which of the first two bullets stand
as written.

| Decision (where) | Before (model) | After (simulated) | Change |
|---|---|---|---|
| Fast-track set: 255–261 W, 1.25 m/s, 110 µm, 0.10 mm hatch, 30 µm (`fast-track/process/`, issue 390) | W 183 µm, D 80 µm, Tang 0.44 | W 126 µm, D_sub 38 µm, Tang 0.82; continuous, no pores, 13 µm depression | The set holds; the hatch margin shrinks from 0.45 to 0.82 of Tang's limit. Add 0.07 and 0.08 mm hatches to the first-build cube ladder (Tang 0.50 and 0.60 at these widths) |
| Effective absorptivity for the windows (`meltpool.py`, `alloys.py` `A_POWDER = 0.20`) | 0.20, fitted to 15 published tracks | Ray-traced 0.14 here; Eagar–Tsai needs 0.10 to match the simulated width | Pending validation. If laserbeamFoam matches Bosio's widths, the windows' A drops to about 0.10–0.14; if it underpredicts them, keep 0.20 and use the raised-absorption runs |
| Absorbed share for heat balances and the bed dwell (`README.md` 2.1: "use 0.3–0.6") | 0.3–0.6 (estimate) | 0.12–0.22 (ray-traced, clean metal) | Pending validation. If it stands, the heat into the bed per layer is 2–4× lower than the dwell model assumes, and the dwell shortens |
| Spot at 400 W (issue 390's 110 µm defocus) | 76 µm open up to the keyhole line | 76 µm at 400 W gives long, humped pools (L/W ≈ 4) | Confirms the 110 µm defocus at 300–400 W; don't scan the 76 µm spot at 400 W and 1.67 m/s |
| Which alloys open at 200 W (issue 450) | Windows at A = 0.20, 76 µm spot | All 8 fuse on the 76 µm spot at 174 W and 0.83 m/s; 1100, Al-Fe, 6061 and Al-Ce don't fuse on the 150 µm spot | At 200 W use the 76 µm spot, and a hatch of about 0.07 mm (Tang > 1 at 0.10 mm for most alloys) |
| Keyhole keep-out for back reflection (`analysis/optics/back-reflection/`) | Keyhole onset ≈ 310 W·√v at 76 µm | No keyhole in the matrix; deepest depression 28 µm | No change; the paraboloid depths used there (35–280 µm, estimate) are deeper than any simulated depression |

## The matrix

Each cell gives the fused width / the fused depth below the substrate's top, in µm (simulated). Flags:

- **LOF**: lack of fusion (under 10 µm into the substrate, or the longest fused run under half the track).
- **TANG**: Tang's sum over 1 at a 0.10 mm hatch and 30 µm layer.
- **HUMP**: L/W over π with a broken or humped track.
- **LONG**: the pool is longer than half the track, so it is not steady.
- **KH**: a vapor depression deeper than 25 µm.
- **CUT**: hit the 8 h limit.

Powers are the laser's rating; the bed gets 0.87 of it (174, 261 and 348 W) at 0.83, 1.25 and 1.67 m/s.

| Alloy | 200 W, 76 µm | 200 W, 110 µm | 200 W, 150 µm | 300 W, 76 µm | 300 W, 110 µm | 300 W, 150 µm | 400 W, 76 µm | 400 W, 110 µm | 400 W, 150 µm |
|---|---|---|---|---|---|---|---|---|---|
| AlSi10Mg | 120 / 33 | 120 / 28 | 121 / 18 **TANG** | 136 / 48 **HUMP LONG** | 126 / 38 | 131 / 28 | 176 / 58 **HUMP LONG KH** | 136 / 43 **LONG** | 135 / 33 **LONG** |
| 6061 | 110 / 18 **TANG** | 115 / 12 **TANG** | 115 / 8 **LOF TANG** | 116 / 28 **TANG** | 121 / 22 **TANG** | 131 / 12 **TANG** | 126 / 38 | 126 / 28 | 136 / 18 |
| 7075 | 116 / 28 **TANG** | 131 / 22 | 126 / 12 **TANG** | 126 / 38 | 121 / 32 | 140 / 22 | 141 / 52 **HUMP LONG** | 125 / 38 | 125 / 28 |
| 2024 | 116 / 28 **TANG** | 124 / 22 | 124 / 18 **TANG** | 126 / 38 | 121 / 33 | 121 / 28 | 136 / 53 **LOF HUMP LONG** | 126 / 38 **LONG** | 126 / 32 |
| AlMg5083 | 116 / 28 **TANG** | 116 / 22 **TANG** | 131 / 12 **TANG** | 121 / 43 | 120 / 33 | 141 / 28 | 145 / 53 **HUMP LONG** | 126 / 38 | 126 / 32 |
| 1100 | 115 / 12 **TANG** | 115 / 8 **LOF TANG** | 85 / 0 **LOF TANG** | 110 / 22 **TANG** | 125 / 12 **TANG** | 120 / 8 **LOF TANG** | 121 / 28 | 115 / 22 **TANG** | 130 / 12 **TANG** |
| AlCe | 110 / 22 **TANG** | 125 / 12 **TANG** | 125 / 2 **CUT LOF TANG** | 120 / 28 | 116 / 22 **TANG** | 125 / 18 **TANG** | 130 / 43 | 131 / 28 | 151 / 22 |
| AlFe | 110 / 18 **TANG** | 120 / 8 **LOF TANG** | 110 / 3 **LOF TANG** | 110 / 22 **TANG** | 120 / 18 **TANG** | 121 / 12 **TANG** | 120 / 33 | 131 / 22 | 126 / 18 **TANG** |

All numbers per track, including the absorbed share, pool length, vapor depression, continuity, pores and the
Eagar–Tsai comparison, are in [`out/flags.csv`](out/flags.csv), [`out/meltpool_summary.csv`](out/meltpool_summary.csv)
and [`out/et_compare.csv`](out/et_compare.csv).

## Validation against measured tracks (running)

[`validation.txt`](validation.txt) reruns Bosio et al. 2019's AlSi10Mg single tracks
([doi:10.1016/j.matdes.2019.107949](https://doi.org/10.1016/j.matdes.2019.107949), Table A1). Those are the tracks the
repo fitted A = 0.20 to: EOSINT M270, 100 µm spot, 100 °C platform, one 50 µm layer, with measured width and depth.

- **The bed.** The runs use a new 50 µm DEM bed ([`beds/bed_1200x400_b50.json`](beds/bed_1200x400_b50.json)).
- **Absorption, two settings:**
  - the Drude model as in the matrix;
  - the electrical conductivity halved (`--sigma-scale 0.5`). The Drude absorptivity goes roughly as 1/√σ, so this is
    about 1.4× the absorbed share. It stands in for the oxide skin and roughness a clean-metal model leaves out.
- **The tracks.** Eight tracks at 0.6–1.5 m/s run with both settings, and three slow tracks (0.3 m/s) with the first.
  The fast track's point also runs at the raised absorption.
- **Jobs.** 16496944–63, on 64 zen3 cores each, at 2.5–10 h a track (estimate).

The comparison goes into this README when they finish.

## Method

- **Solver:** laserbeamFoam (OpenFOAM v2506 in an Apptainer image of `opencfd/openfoam-dev:2506`). It solves the
  metal and argon as two phases with a volume-of-fluid free surface (isoAdvector), and includes:
  - melting and solidification with latent heat;
  - surface tension and Marangoni flow;
  - recoil pressure above boiling;
  - a ray-traced beam whose rays reflect off the metal and deposit the Fresnel share from a Drude model of each
    alloy's electrical conductivity at its local temperature.

  Absorption is an output.
- **Geometry and resolution:**
  - 1.2 × 0.4 × 0.345 mm at 5 µm: 1.32 M cells.
  - A 200 µm substrate, under a DEM-made bed of 414 spheres from the repo's powder size distribution (D50 37 µm),
    cut at a 55 µm blade.
  - One 0.9 mm track, then 0.1 ms with the beam off.
  - Plate and gas at 200 °C.
- **Mesh ladder:** 3.5 µm (finished) and 2.5 µm (job 16479435, still running) at the fast-track point.
- **Alloy properties:** in `make_meltpool.py` `ALLOYS`, each labeled repo, literature or estimate.
- **Post-processing:** `post_meltpool.py` reads the planes written every 5 µs.
  - Width and depth come from every cell that was ever liquid in the cross-section at mid-track.
  - Pool length and the vapor depression come from the mid plane while the beam is on.
  - Continuity is the share of the track with fused metal above the substrate's top at the end. Loose powder that never
    melted doesn't count, and gaps of one to three 5 µm columns are bridged (at 5 µm the mid plane lies on cell faces).
- `compare_et.py` runs the repo's Eagar–Tsai at the same points; `summarize.py` writes the flags, the table and
  `compare.png`.

**Cost (measured, `sacct`):**

- The 72-track matrix took 16.5k core-hours on zen3 nodes, 2.3–7.3 h a track on 64 cores.
- The reference track took 190 core-hours.
- The 3.5 µm ladder took 1.2k core-hours: 9.1 h on 128 cores.

## Caveats

- **The bed is sparse.** The DEM rain-and-cut bed packs at about 0.25 below the blade, against about 0.5 for a spread
  layer. So the first layer holds less metal than a real 30 µm layer at steady state, and the track stands 15–30 µm
  above the substrate.
- **The depth comparison is not like for like.** Eagar–Tsai's depth is measured from the flat top surface, and the
  simulated depth is below the substrate's top. A fair comparison adds the consolidated layer, about 30 µm, to the
  simulated depth. Even then, the simulated depth falls short at the higher energies.
- **The domain is short.** Pools longer than 450 µm (LONG) had not reached a steady length.
- **One track on a fresh bed.** There is no previous track beside it and no earlier layer, so these are single-track
  results: overlap, remelting and denudation from neighbors are not in them.
- **Absorption** is the Drude model of clean metal (see the validation set).

## Files

- `make_meltpool.py`: case writer. `dem_bed.py`: DEM bed generator. `matrix.txt`: the 72-track matrix.
  `validation.txt`: Bosio's tracks.
- `post_meltpool.py`, `compare_et.py`, `summarize.py`, `plot_tracks.py`: post-processing.
- `out/`:
  - `meltpool_summary.csv` and `.json`
  - `et_compare.csv` and `.json`
  - `flags.csv`, `matrix.md`, `compare.png`, `tracks.png`
- ORC job scripts: `../orc/meltpool.sbatch`, `../orc/submit_melt.sh`. Every case's `PROVENANCE.json` and environment
  lock are in its bundle (see `../DATA.md`).
