# Dow Tarragona Ti-6Al-4V open 16-vane vacuum-pump impeller (LPBF, replacement for a stainless original): reconstruction

High-pressure-stage impeller of a vacuum pump on a hydrocarbon process line at a Dow plant, reprinted in Ti-6Al-4V as a lighter replacement for an obsolete stainless spare (S1).

Catalog row `dow-tarragona-ti64-vacuum-pump-impeller` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw RenAM 500), material Ti-6Al-4V. **Fidelity C**: S1 (via the Edison answer) states the diameter (230 mm), height (60 mm), vane count (16) and printed mass (2.990 kg), so the envelope and mass are pinned. No drawing or photo was scaled: the vane curve, thicknesses, hub and bore are estimates tuned to the stated mass, which is why this is closer to a D than a B.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dow-tarragona-ti64-vacuum-pump-impeller.step`](dow-tarragona-ti64-vacuum-pump-impeller.step), [`dow-tarragona-ti64-vacuum-pump-impeller.stl`](dow-tarragona-ti64-vacuum-pump-impeller.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Technical and economic feasibility study of metal 3D printing in the chemical industry: application to pump impellers (doctoral thesis, Hernandez)]() (as cited by the Edison answer, 2023) | copyrighted, cited only | Ti-6Al-4V impeller for pump O: 230 x 60 mm, 16 vanes, 2.990 kg (original 5.247 kg, 43% lighter), RenAM 500, 2,056 layers of 60 um, 40 h 38 min; heat treatment, machining, penetrant NDT, ISO 1940 balancing; installed June 2022; read through the Edison literature answer, not the full text |
| S2 | [Edison literature search: oil and gas](../edison/oil-gas/answer.md) (this repository, edison/oil-gas/answer.md, 2026-12-17) | search summary (ours) | summary |
| S3 | [Edison literature search: geothermal, hydropower, wind, grid and plant spares](../edison/geothermal-hydro-plant-spares/answer.md) (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary; table row 'Ti-6Al-4V impeller for centrifugal pump O' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives 230 mm x 60 mm, 16 vanes and 2.990 kg in Ti-6Al-4V; nothing else about the shape is published.
2. The hub is a revolved back disc with a conical nose and a keyed bore; 16 backward-swept vanes of constant thickness
   stand on it, trimmed by a revolved envelope so their tips taper from 60 mm at the inlet to 36 mm at the rim.
3. The back-disc thickness was tuned so that the model's mass in Ti-6Al-4V (4.43 g/cm3) lands near 2.990 kg (model: 3.08 kg, +3%; back disc 6.5 mm at the hub tapering to 4.5 mm at the rim, vanes 4.5 mm).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 230 mm | S1 (stated) | +-1 |
| `height` | 60 mm | S1 (stated) | +-1 |
| `vane_count` | 16 count | S1 (stated) | 0 |
| `mass_kg` | 2.99 kg | S1 (stated) | +-0.005 |
| `back_disc_t` | 6.5 mm | est.: tuned so the model mass matches S1's 2.990 kg | +-4 |
| `vane_t` | 4.5 mm | est.: typical for a cast/printed open impeller of this size | +-2 |
| `vane_r_in` | 42 mm | est. | +-8 |
| `vane_wrap` | 70 deg | est.: backward-swept vane wrap angle | +-20 |
| `vane_h_out` | 36 mm | est.: vane height at the rim (tapered open vanes) | +-8 |
| `boss_od` | 70 mm | est. | +-10 |
| `bore` | 35 mm | est.: shaft bore for ~11-12 kW (S1 shaft power) | +-8 |

## What the evidence pins down

- 230 mm diameter, 60 mm height, 16 vanes (S1)
- printed mass 2.990 kg in Ti-6Al-4V, 43% lighter than the 5.247 kg stainless original (S1)
- LPBF on a RenAM 500, 60 um layers, 2,056 layers (S1)
- installed 16 June 2022 and ran about four months (S1)

## Still guessed

- vane profile, thickness, wrap and tip height
- back-disc and hub thickness
- bore and keyway
- whether the vanes are shrouded at the rim
- **Plausible, not from evidence:** backward-swept vane curve (a power-law arc wrapping 70 deg)
- **Plausible, not from evidence:** 4.5 mm constant vane thickness, 36 mm rim height tapering to the inlet
- **Plausible, not from evidence:** back-disc thickness tuned to the stated mass
- **Plausible, not from evidence:** shaft bore with one keyway
- **Plausible, not from evidence:** no balancing pockets or fillets

## Model and FT-1

- Bounding box 229.9 × 229.9 × 60.0 mm, volume 695.0 cm³ (3078.7 g in Ti-6Al-4V by handbook density; 1855.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.183x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis z, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.156 (up axis z, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0904 (up axis z, height 60.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 35.8 mm circle, 15 mm tall, cut from the hub rim with two vanes (full size on the D40 plate); or one vane and rim sector 11 mm tall on T3

## Printing it on FT-1

The impeller is 230 mm across, so it does not fit FT-1 whole. A full-size sector of the rim with two vanes fits the D40
circle. Print the back face down (as the real part was, with supports only under the vane tips if tilted); the 4.5 mm
vanes are easy for FT-1, which makes this a good Ti-6Al-4V shape benchmark rather than a resolution test.
