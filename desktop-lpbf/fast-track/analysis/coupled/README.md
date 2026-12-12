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

Two-way (the coupled CFD's heat transfer over the bed in place of the correlation) and the window follow.
