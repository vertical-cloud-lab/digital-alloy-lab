# ASDEX Upgrade liquid tin module: SLM tungsten block with a 1.5 mm porous (capillary) top layer: reconstruction

Tin-filled tungsten capillary porous structure exposed as a liquid-metal divertor target in ASDEX Upgrade.

Catalog row `aug-slm-tungsten-liquid-tin-module` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity B**: the 40 x 16 x 25 mm envelope and the 1.5 mm porous layer are stated in all three sources; the heater bore is read from S2 fig. 4 and the thermocouple holes from S1 fig. 1.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aug-slm-tungsten-liquid-tin-module.step` and `aug-slm-tungsten-liquid-tin-module.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Performance of a liquid Sn divertor target during ASDEX Upgrade L-mode and H-mode operation (Nucl. Mater. Energy 37 (2023) 101522)](https://doi.org/10.1016/j.nme.2023.101522) (Eindhoven University of Technology, DIFFER, IPP Garching, 2023) | CC BY 4.0 | fig. 1 drawing (40, 16, 25, 1.5 mm; cartridge heater; holes for thermocouples; spring clamp 66 x 54 x 13 mm); 1.5 mm CPS layer, porosity 0.37, pore radius 23 um, about 1.5 g Sn; 40 x 16 mm face flush with the TZM tile |
| S2 | [Predictive and interpretative modelling of ASDEX-Upgrade liquid metal divertor experiment (Fusion Eng. Des. 2023, 113886; accepted manuscript)](https://doi.org/10.1016/j.fusengdes.2023.113886) (IPP Prague (CAS), Eindhoven University of Technology, DIFFER, IPP Garching, 2023) | accepted manuscript, cited only | 40 x 16 x 25 mm module; 1.5 mm CPS (porosity 0.37) on a 23.5 mm solid AM W bulk (porosity 0.12); drilled heater hole; fig. 4 heater band about 3.3-9.8 mm below the surface, centered across the 16 mm width |
| S3 | [Design and GLADIS testing of a liquid tin divertor module prior to exposure in ASDEX Upgrade (Nucl. Mater. Energy 2023, 101528; abstract)](https://doi.org/10.1016/j.nme.2023.101528) (Eindhoven University of Technology, DIFFER, IPP Garching, 2023) | CC BY 4.0 (abstract read) | SLM, 1.5 mm porous W layer on solid W bulk; 16 x 40 mm2 plasma-facing area; 1.54 g Sn; GLADIS 2-8 MW/m2, 1-10 s |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Box 40 x 16 x 25 mm. A blind cartridge-heater bore runs along the length from one end at the depth S2's fig. 4 shows; two thermocouple holes come up from the bottom face. The porous top layer is the same solid in the model.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 40 mm | S1 fig. 1 and S2: 40 x 16 x 25 mm | +-0 |
| `wid` | 16 mm | S1 fig. 1 and S2: 40 x 16 x 25 mm | +-0 |
| `height` | 25 mm | S1 fig. 1 and S2: 40 x 16 x 25 mm | +-0 |
| `cps_t` | 1.5 mm | S1 fig. 1, S2, S3: 1.5 mm porous W layer (porosity 0.37) on the solid bulk (the same solid in the model) | +-0 |
| `heater_d` | 6.5 mm | S2 fig. 4: heater band from about 3.3 to 9.8 mm below the surface (square proxy of the circular hole); est. | +-1 |
| `heater_z` | 6.6 mm | S2 fig. 4: heater center about 6.6 mm below the plasma face; est. | +-1 |
| `heater_depth` | 36 mm | est.: blind bore from one 16 mm end face (S1 fig. 1 shows the heater entering at one end and running nearly the full length) | +-4 |
| `tc_d` | 1.6 mm | est.: thermocouple holes (S1 fig. 1 'Hole for TC') | +-0.5 |
| `tc_depth` | 12 mm | est.: TC holes drilled up from the bottom face, ending below the heater (S1 fig. 1) | +-3 |
| `tc_x` | 12 mm | est.: TC holes about 12 mm either side of the center (S1 fig. 1) | +-3 |

## What the evidence pins down

- 40 x 16 x 25 mm W block, 1.5 mm porous layer (porosity 0.37, pore radius 23 um) on a 23.5 mm bulk (porosity 0.12) (S1, S2)
- selective laser melting; the porosity set by lowering the laser's volumetric energy density (S1, S3)
- about 1.5 g Sn; 40 x 16 mm face flush with the surrounding TZM tile (S1)

## Still guessed

- the clamp interface
- the heater bore's exact size and depth
- **Plausible, not from evidence:** heater bore depth and which end it enters
- **Plausible, not from evidence:** thermocouple hole size, depth and positions
- **Plausible, not from evidence:** the spring-clamp notches on the sides (not modeled)

## Model and FT-1

- Bounding box 40.0 × 16.0 × 25.0 mm, volume 14.8 cm³ (284.8 g in W by handbook density; 39.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.759x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis y, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.759 (up axis y, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.483 (up axis z, height 25.0 mm)
- Fine features: none flagged
- Full-size section that fits: the top 11 mm (40 x 16 x 11 mm): porous layer, bulk and heater bore

## Printing it on FT-1

The whole block is 25 mm tall: print the top 11 mm (40 x 16 x 11 mm) face up on T3, the top 1.5 mm with a lowered energy density as in S1, so the coupon carries the porous layer, the dense bulk and the heater bore (open at one end).
