# Microstructure: ExaCA grains on Finch thermal histories (issue 503)

**Answer.** The study used the fast track's settings: 261 W at the bed, 1.25 m/s, a 110 µm spot, a 0.1 mm hatch and
30 µm layers. At those settings ExaCA gives 6061, 7075, 2024 and 5083 the same backbone (simulated):

- epitaxial columnar grains grow up through 6–7 of the 8 bulk layers (volume-weighted);
- finer equiaxed grains sit at the track tops and edges.

**The 200 °C plate does not remove the columnar backbone.** Epitaxial grains still span 6.2–6.8 layers, against
6.9–7.2 on a 25 °C plate (simulated). What the plate does change depends on the freezing range:

- **7075 and 2024** (158 K and 136 K; tip undercooling 24–26 K at 0.1 m/s, model):
  - the equiaxed volume share about doubles: 0.29 → 0.60 and 0.36 → 0.67;
  - grains get about 30 % finer: 79 → 54 µm and 79 → 57 µm (area-weighted ECD in five transverse sections).
- **6061 and 5083** (70 K and 64 K; 16–19 K at 0.1 m/s, model) change little:
  - equiaxed share 0.39 → 0.41 and 0.36 → 0.43;
  - grains 21 % and 8 % coarser: 66 → 80 µm and 85 → 92 µm.
- **Cells:** cooling rates fall 2.5–3.3× on the 200 °C plate. This is the median over each cell's last solidification:
  for example 6061 goes from 8.5 to 2.9 × 10⁵ K/s (simulated). With λ ∝ Ṫ^−0.324, cells come out 34–49 % coarser
  (model).

**What this changes.** It changes no alloy decision. The audit (row 7) and `200w-induction` say "6061, 7075 and 2024
crack" and "FT-1's 200 °C plate will not stop hot cracking". Both stand:

- Hot cracks run along the boundaries of long columnar grains. Here those grains span six or more layers in every
  alloy, on either plate.
- The repo's "cells 43–49 % coarser at the matched preheat" holds for 6061 (41–43 %) and 5083 (47–49 %).
  For 7075 and 2024 it is 34–36 % (model on simulated cooling rates).

**New, and conditional.** For 7075 and 2024, the 200 °C plate makes the structure markedly more equiaxed. That
happens only because the model has nuclei ahead of the front: ExaCA's example law, 10¹⁴ m⁻³ at a 5 K mean
undercooling (estimate). Uninoculated 7075 and 6061 grow columnar and crack in LPBF. Inoculants such as Zr-based
nanoparticles give equiaxed, crack-free builds ([Martin et al. 2017](https://doi.org/10.1038/nature23894)). Read this
result as "a hot plate helps 7075 and 2024 if there are nucleants". That points to inoculated feedstock, not to the
plate alone.

![grain maps and statistics](out/micro.png)

## What ran

Each case ran in two steps:

1. **Finch** solved heat transfer for a 5-track patch: 1 mm tracks, 0.1 mm hatch and 100 µs between tracks (estimate).
   It used 2.5 µm cells and a moving Gaussian volumetric source with A = 0.3 and a 40 µm depth (estimate).
2. **ExaCA** grew grains on that thermal history for 10 layers of 30 µm, reusing the one Finch layer for each
   layer, with 2.5 µm cells.

The rest of the set-up:

- **Growth laws** come from `irf.py` (model), a multicomponent dendrite-tip fit. It reproduces ExaCA's shipped
  AlSi10Mg law: 34.4, 72.3 and 116.1 K at 0.01, 0.1 and 1 m/s, against 34.5, 68.8 and 137.0 K.
- **Nucleation** is the same for every alloy: 10¹⁴ m⁻³, mean undercooling 5 ± 0.5 K (ExaCA's example, estimate).
- **Properties** are the repo's effective constants (`make_exaca.py`).
- **Cases:** 6061, 7075, 2024 and 5083 on a 25 °C and a 200 °C plate. AlSi10Mg is missing (see below).

`post_micro.py` measures the bulk only: x 0.25–0.75 mm, the middle three tracks (|y| ≤ 0.15 mm), and z 30–240 µm
(layers 2–9). It counts only cells that melted. It reports:

- the volume share of nucleated grains, which ExaCA marks with a negative grain ID;
- each grain's bounding-box extents and how many layers it spans;
- equivalent circle diameters of the grain pieces in five transverse and three longitudinal sections;
- the share with a ⟨100⟩ within 15° of the build direction (random is 0.10);
- Finch's cooling rates.

| Alloy | Plate | Equiaxed volume share | Grain size, area-weighted ECD (µm) | Number-mean ECD (µm) | Layers an epitaxial grain spans | z extent (µm) | Aspect z/y | ⟨100⟩ within 15° of z | Median cooling rate (10⁵ K/s) | Pool bottom below layer 1 (µm) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6061 | 25 °C | 0.39 | 66 | 8.0 | 7.2 | 191 | 2.5 | 0.059 | 8.5 | 90 |
| 6061 | 200 °C | 0.41 | 80 | 9.9 | 6.8 | 185 | 2.6 | 0.120 | 2.9 | 120 |
| 7075 | 25 °C | 0.29 | 79 | 8.6 | 6.9 | 198 | 2.7 | 0.028 | 9.6 | 92 |
| 7075 | 200 °C | 0.60 | 54 | 9.4 | 6.5 | 176 | 2.7 | 0.111 | 3.9 | 122 |
| 2024 | 25 °C | 0.36 | 79 | 8.9 | 6.9 | 196 | 2.7 | 0.029 | 8.2 | 95 |
| 2024 | 200 °C | 0.67 | 57 | 9.4 | 6.3 | 169 | 2.6 | 0.120 | 3.3 | 122 |
| 5083 | 25 °C | 0.36 | 85 | 9.9 | 6.9 | 197 | 2.8 | 0.039 | 4.7 | 100 |
| 5083 | 200 °C | 0.43 | 92 | 9.7 | 6.2 | 188 | 2.1 | 0.110 | 1.4 | 135 |

All numbers are simulated, except the growth-law undercoolings (model) and the cell-size ratios (model on simulated
cooling rates). ExaCA's own whole-domain nucleated volume fraction (`micro.json`) is lower than the bulk share above
(0.16–0.31), because the bulk window leaves out layer 1, which grows from the substrate. The z extents are clipped at
the 210 µm window, so 170–200 µm means "most of the window".

Texture is weak throughout. About 11–12 % of the volume has a ⟨100⟩ within 15° of the build direction on the 200 °C
plate, against 10 % for random. On the 25 °C plate it is 3–6 %, below random. The surviving columns there are likely
tilted toward the steeper pool walls.

## Caveats

- **Finch's pools are larger than the powder-resolved ones.** Finch conducts heat only, with A = 0.3, the repo's
  heat-balance value. This session's laserbeamFoam tracks at these settings absorb 0.13–0.15 (simulated) and fuse
  23–38 µm into the layer below (`../meltpool/`, 300 W laser and 110 µm spot). Finch's first-layer pools reach
  90–135 µm. Larger pools
  cool more slowly, so the grain sizes and equiaxed shares here lean coarse and equiaxed. The 200 °C against 25 °C
  comparison uses the same A for both, so its direction is firmer than its size.
- **Nucleation is one assumed law for all alloys** (estimate). The equiaxed shares scale with it. Calibrating it needs
  a measured grain size from a printed coupon.
- **No heat builds up from layer to layer.** All 10 layers reuse one Finch layer with the same 5-track pattern and no
  rotation.
- **ExaCA predicts grains, not cracks.** It models no strain, no liquid feeding and no cracking criterion.

## AlSi10Mg: no result yet

- **25 °C plate (job 16479284):** this run is still going after 14 h. It has been in ExaCA's first layer the whole
  time, at 3.5 × 10⁸ steps with 257 liquid cells left.
  - Its Finch data hold 48,663 melt events with cooling rates under 100 K/s, down to 7 × 10⁻⁴ K/s.
  - AlSi10Mg's growth law needs 66 K of tip undercooling at 0.1 m/s (model).
  - At those cooling rates the stuck cells need on the order of 10⁴ s of cellular-automaton time. The run will not
    finish.
- **200 °C plate:** the GPU run (16478413) left no ExaCA output and a core dump, and its Finch data hold 75,231 such
  events. The CPU retry (16479197) hit its 4 h limit.
- **Other alloys:** 6061 on the 25 °C plate has no event under 10³ K/s.

The near-zero rates likely come from AlSi10Mg's narrow (13 K) freezing range: latent heat holds the temperature near
the liquidus, so the rate at the liquidus crossing is close to zero. A rerun needs Finch's cooling rate floored before
ExaCA reads it, for example at 10³ K/s. Alternatively, sample the rate over the freezing range instead of at the
liquidus crossing.

## Cost

- **ExaCA cases (measured, `sacct`):** 1.7–2.6 h each on 64 zen3 cores (`physics2`, standby). That is 16.2 h for the
  eight cases, about 1,040 core-h allocated.
  - ExaCA's own step took 7–24 min of each (`micro.json` runtime 425–1,452 s).
  - The rest was Finch on CPU, because the account's GPU QOS was full.
- **Finch on an L40S (measured):** 16 min on `m13l` for the GPU test run (job 16478413), 0.25 GPU-h.
- **Post-processing:** a few minutes on 8 cores, most of it reading Finch's CSV files.

## Files

- `irf.py`, `out/<alloy>.json`, `out/irf.csv`: the growth laws (last session).
- `make_exaca.py`: the Finch and ExaCA case writer (last session).
- `post_micro.py`: grain and cooling-rate statistics. It writes `out/micro/micro_summary.csv` (and `.json`) and the
  mid-sections in `out/micro/sections/<case>_{yz,xz}.npz` (grain ID, layer ID, misorientation).
- `plot_micro.py`: `out/micro.png`.

To rerun, from the ORC run folder:

```
python post_micro.py cases/micro --out out/micro --jobs 8
python plot_micro.py out/micro/micro_summary.csv out/micro/sections --out out/micro.png
```

The full ExaCA fields (`micro.vtk`, 145–182 MB a case) and Finch's solidification data (`sol/data_0.csv`, about
420 MB a case) are still only on ORC, under the run folder's `cases/micro/`.
