# Coupled heat, gas-flow and stress model of FT-1's chamber (issue 424)

Work in progress (2026-12-12). This folder couples the gas, the bed and the optics of FT-1T3 two ways, the way
autonomous-cnt-growth's Ping J (PR 70, `simulation/coupled-cht/`) couples its reaction cell, and says where the
coupling changes an answer. The existing one-way models it builds on: the gas CFD (`../cfd/`,
`../../../pareto/gas-cfd/`), the bed's thermal FE (`../fea/ft_thermal.py`, `../out/fea/thermal_t3.md`), the optics
(`../../process/out/ft1t3-optics.md`), the 300 W process sets (`../../../pareto/process/out/thermal_300w.md`) and the
structure FE (`../fea/ft_struct.py`).

## Early numbers

### Q1, the bed over a build at 300 W: one-way (pushed first)

[`q1_bed/column.py`](q1_bed/column.py): the plate stack and the well block as two nodes with ftctl's T3 heat
capacities and conductances (the thermal FE's), the heaters under ftctl's PI gains, the rod as a transient fin, the
bars growing 30 µm a layer, and the cross-flow's share of the losses on the FE's flat-plate correlation (17.9 W/m²K,
45 °C jet). AlSi10Mg at the 300 W set (8,329 J a layer, 39.5 s layers with no dwell, 5.6 s of recoat). "Growth" is
how far the bed's top rises against the recoater between two recoats, so the powder layer after it is that much
thinner than 30 µm.

| Case (AlSi10Mg) | Plate rise | Block | Growth over the build | Worst layer (layer 1) | Layers > 3 µm | Plate-to-bore closing (of 200 µm) | Build |
|---|---:|---:|---:|---:|---:|---:|---:|
| A 0.3, no dwell | +15.3 K | 200.8 °C | 18 µm | 2.9 µm | 0 | 40 µm | 4.0 h |
| A 0.45, no dwell | +29.6 K | 201.5 °C | 35 µm | 5.0 µm | 5 | 78 µm | 4.0 h |
| A 0.6, no dwell | +61.1 K | 218.7 °C (heater off) | 73 µm | 7.2 µm | 7 | 112 µm | 4.0 h |
| A 0.45, ftctl's +5 K dwell | +5.0 K | 200.5 °C | 7 µm | 4.5 µm | 1 | 13 µm | 8.3 h |
| A 0.6, ftctl's +5 K dwell | +5.0 K | 200.5 °C | 7 µm | 5.2 µm | 1 | 14 µm | 10.5 h |
| A 0.6, block 20 K under | +61.1 K | 218.7 °C | 73 µm | 4.2 µm | 4 | 112 µm | 4.0 h |
| 316L, A 0.6, no dwell | +79.6 K | 233.8 °C | 95 µm | 11.6 µm | 7 | 121 µm | 5.9 h |

- The plate stack grows 0.66 µm/K (22 mm of 6061 and the rod's 8 mm in its socket) and the rod about 0.6 µm/K more
  as its top warms; the bars add up to 0.23 µm/K once 11 mm is built.
- **The first layers take the growth.** The plate's time constant is about 3 to 5 layers, so the first layer's powder is
  up to 7 µm thin at A 0.6 (11.6 µm for 316L), and the next six layers 3 to 6 µm. After 10 to 15 layers each layer
  grows under 1 µm. That is well inside the recoater's 40–60 µm gap (the DEM's), but the first few layers of a
  part are under-filled by up to a quarter at A 0.6.
- The dwell holds the total to 7 µm but does not stop the first layer's rise, which comes before the plate is over
  the band. Preheating the plate by the expected rise, or a few laser-off dwells in the first layers, would.
- Running the block 20 K under the plate does nothing at A 0.6: the block's heater is already off.
- These match the thermal FE's 300 W rows to a few kelvin (+18.9 / +62.6 K at A 0.3 / 0.6 with no dwell, against
  +15.3 / +61.1 K here).

### Q2, the window and the slide at 300 W: one-way (pushed second)

[`q2_window/window.py`](q2_window/window.py): the Ø100 × 5 mm fused-silica window and the Ø101.6 × 1 mm slide under
it as CalculiX axisymmetric disks (CAX8), each with its seat, the 18 mm pocket between them (conduction and
radiation), the bed's radiation from below, and the box's gas at 35 °C with natural convection (h 4 W/m²K). The beam
is the 300 W layer mean (the hatch sweeps a 21–24 mm disk; 33.9 s of the 39.5 s layer), or parked on the axis as a
bound. The thermal lens is the intensity-weighted parabola of dn/dT ∫ΔT dz plus the bulge, and the focus shift is
its power times F² (F 254.4 mm). Fused silica's design tensile limit is 6.9 MPa (1,000 psi).

| Case (300 W, layer mean) | Window max / seat | Window stress | Window focus shift | Slide max / seat | Slide stress | Slide focus shift |
|---|---:|---:|---:|---:|---:|---:|
| Clean (200 ppm a face) | 38.5 / 37.9 °C | 0.02 MPa | 0.002 mm | 44.3 / 40.1 °C | 0.06 MPa | 0.001 mm |
| Bound, 0.1 % a face | 46.6 / 38.7 °C | 0.08 MPa | 0.019 mm | 57.6 / 40.3 °C | 0.21 MPa | 0.003 mm |
| Slide sooted, 1 % | 52.0 / 39.5 °C | 0.13 MPa | 0.026 mm | 104.5 / 40.6 °C | 0.70 MPa | 0.010 mm |
| Slide sooted, 2 % | 68.4 / 41.0 °C | 0.31 MPa | 0.052 mm | 152.2 / 41.0 °C | 1.23 MPa | 0.014 mm |
| Parked on the axis, bound (steady) | 51.3 / 37.9 °C | 0.04 MPa | 2.09 mm | 82.0 / 40.1 °C | 0.07 MPa | 2.03 mm |

- **Stress is not a concern:** the worst layer-mean case is 1.2 MPa in the sooted slide, a sixth of the limit.
- **The layer-mean lens is small:** at most 0.05 mm, 1.3 % of the 3.88 mm Rayleigh range. The lens that matters is
  the transient one within a hatch (0.74–1.48 mm with a sooted slide at 300 W, `../../process/out/ft1t3-optics.md`),
  which builds in seconds, before the gas can carry much heat away. The gas coupling only touches the slow part.
- **A sooted slide heats the window from below:** at 2 % soot the slide reaches 152 °C and the window's center 68 °C,
  over ftctl's 55 °C warning and 65 °C fault, if those are read on the glass. Its seats stay at 41 °C, so the FKM
  gasket (200 °C) is never near its limit.
- A purge of 25 °C argon across the slide (a design option, h 12 W/m²K) takes the 2 %-sooted slide from 152 to
  125 °C and the window from 68 to 58 °C.

### Q3, first look at the gas over a hot bed: one-way

[`cht/gas_case.py`](cht/gas_case.py) turns the Pareto study's half-chamber T3 case (`../../../pareto/gas-cfd/`, REF
nozzle, 86 L/min) into a `buoyantSimpleFoam` case (OpenFOAM v2406, k-ω SST, argon with Sutherland's law, gravity on)
with the bed at 200 °C, the deck at 40 °C and the nozzle and collector at the thermal FE's 46 and 79 °C. On the
xcoarse mesh (86,526 cells, 600 iterations, 94 s on two cores), against the same mesh without heat:

- The bed gives the gas 24.4 W (the FE's correlation 21.5 W); over the plate h is 18–19 W/m²K (the FE's 17.9). The
  outlet is at 63.8 °C (the FE's energy balance 62.6 °C), the gas under the slide 37 °C, the walls 27 °C.
- The heated gas runs faster near the floor (the sheet 3 mm up: 2.45 → 2.64 m/s) and the fume capture is unchanged
  (96.0 → 95.8 %). Spatter landing back on the build rises a little (4.6 → 5.6 % by size class mean).
- Shear: plate max 0.119 Pa, bars max 0.119 Pa. The mesh study, the hotter bed and the two-way case follow.

Two-way (the coupled CFD's heat transfer over the bed in place of the correlation) follows.
