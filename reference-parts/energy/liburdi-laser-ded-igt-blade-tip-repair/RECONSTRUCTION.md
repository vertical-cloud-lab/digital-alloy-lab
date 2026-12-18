# Liburdi laser-DED blade-tip rebuild on a generic row-1 industrial gas turbine blade (tip region): reconstruction

Tip region of a row-1 turbine blade of an industrial gas turbine after Liburdi's laser-DED repair: the worn tip is cut down and a new squealer rim is deposited from a weldable superalloy powder (LW-series or 4275M72). The deposit is drawn as a separate body fused to the blade (S1, S2).

Catalog row `liburdi-laser-ded-igt-blade-tip-repair` in [`../catalog.md`](../catalog.md). Process laser DED (repair), material Ni-based (alloy not stated). **Fidelity D**: S1 and S2 describe the repair alloys, deposits and properties; neither shows a blade drawing or dimensions. The blade tip region and the squealer are a typical row-1 shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`liburdi-laser-ded-igt-blade-tip-repair.step`](liburdi-laser-ded-igt-blade-tip-repair.step), [`liburdi-laser-ded-igt-blade-tip-repair.stl`](liburdi-laser-ded-igt-blade-tip-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The development of weldable nickel-based superalloys and technologies for repair and additive manufacturing of turbine engine components](https://doi.org/10.31399/asm.cp.am-epri-2024p0650) (Liburdi, ASM/EPRI Advances in Materials Technology for Fossil Power Plants 2024, 2024) | copyrighted, cited only | LW-series repair alloys; tip repairs on IGT row-1 and single-crystal HP blades (catalog row; not read for this reconstruction) |
| S2 | [Turbine blade tip repair by laser directed energy deposition additive manufacturing using a Rene 142-MERL 72 powder blend](https://doi.org/10.3390/jmmp5010021) (J. Manuf. Mater. Process. 5(1):21, 2021) | CC BY 4.0 | 4275M72 (75 wt% Rene 142 + 25 wt% MERL 72) laser DED deposits on Haynes 230 plates, creep at 1,255 K; no blade drawing (catalog row; figures not scaled for this model) |
| S3 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give the repair process, powders and properties on plates and blade tips; no blade geometry is public.
2. A hollow cambered airfoil (62 mm chord, two passages, 2.5 mm cap) is cut at a plane; the deposit is a 4 mm tall,
   1.2 mm thick squealer rim along the outer profile, unioned to the blade. All sizes are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chord` | 62 mm | est.: row-1 blade of a ~100 MW class machine | +-30 % |
| `tmax` | 0.24 - | est.: max thickness / chord at the tip | +-0.06 |
| `turning` | 55 deg | est.: typical rotor camber | +-15 |
| `te_thk` | 1.2 mm | est. | +-0.4 |
| `span_kept` | 40 mm | est.: blade height kept below the cut-down plane (the model starts there) | +-30 % |
| `cap` | 2.5 mm | plausible: original tip cap thickness | +-1 |
| `wall` | 1.6 mm | plausible: airfoil wall at the tip | +-0.6 |
| `rim_h` | 4 mm | plausible: rebuilt squealer rim height | +-1.5 |
| `rim_t` | 1.2 mm | plausible: rebuilt squealer rim wall (laser DED bead width ~1 mm) | +-0.5 |
| `cool_hole` | 0.9 mm | plausible: tip-cap cooling holes | unknown |

## What the evidence pins down

- tip rebuilt by laser DED on a cut-down blade (S1, S2)
- powders LW-series and 4275M72 (75 wt% Rene 142 + 25 wt% MERL 72) (S1, S2)
- deposits tested to 1,366 K, creep at 1,255 K (S2)
- IGT row-1 and HP single-crystal blade tips (S1)

## Still guessed

- the blade
- deposit height and wall
- internal cooling
- the cut-down plane
- **Plausible, not from evidence:** 62 mm chord, 24 % thick, 55 deg turning airfoil, 40 mm of span kept
- **Plausible, not from evidence:** two internal passages with 1.6 mm walls and a 2.5 mm tip cap with 0.9 mm holes
- **Plausible, not from evidence:** squealer rim 4 mm tall, 1.2 mm thick
- **Plausible, not from evidence:** alloy: the real repair uses LW-series or 4275M72 powder (S1, S2) on Rene 80 / GTD111 / IN738 substrates; the model uses generic Ni-based density

## Model and FT-1

- Bounding box 55.6 × 35.1 × 44.0 mm, volume 13.9 cm³ (113.7 g in Ni-based (alloy not stated) by handbook density; 37.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.428x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.314 (up axis y, height 35.06 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.428 (up axis y, height 35.06 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.331 (up axis z, height 44.0 mm)
- Fine features: smallest channel/hole 0.385 mm at 0.428 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole tip region 11 mm tall (z 35-46): 62 x 20 mm outline with the cap, rim and holes, full size on the T3 plate

## Printing it on FT-1

The model is 44 mm tall; print the top 11 mm (cap and squealer, z 35-46) at full size on the T3 plate. The 1.2 mm
rim is above FT-1's wall limit; 0.9 mm holes are near the hole limit.
