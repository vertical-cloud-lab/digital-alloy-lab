# FZJ / Fraunhofer IPT W plasma-facing mock-up with LMD-w (wire laser DED) tungsten armor layers, JUDITH 2 tested: reconstruction

Electron-beam test mock-up of a W divertor armor rebuilt in place by wire-fed laser deposition.

Catalog row `fzj-ipt-lmdw-tungsten-deposit-pfc-mockups` in [`../catalog.md`](../catalog.md). Process DED (wire-based laser metal deposition, LMD-w), material W (LMD-w deposit) on W tiles, Cu cooling bar. **Fidelity C**: tile faces (28 x 12 mm2 per monoblock), tile thickness (7 mm) and layer height (0.65 mm) are stated (S1, S2); the copper bar, pockets, bores, slot and bead pitch are scaled from S2's photos.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `fzj-ipt-lmdw-tungsten-deposit-pfc-mockups.step` and `fzj-ipt-lmdw-tungsten-deposit-pfc-mockups.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [High heat flux testing of wire-based laser metal deposition coated plasma-facing components (Nucl. Mater. Energy, 101983)](https://doi.org/10.1016/j.nme.2025.101983) (Forschungszentrum Juelich, Fraunhofer IPT and RWTH Aachen, 2025-09) | CC BY 4.0 | abstract: one or two stacked LMD-w layers, each about 0.65 mm high, on the top faces of W double tiles of 28 x 12 mm2 each (the plasma-facing face of a monoblock); some smoothed by laser remelting; JUDITH 2 tests with 200 and 1000 steady-state cycles at surface temperatures equal to 10 MW/m2 (about 1000 C) and 15 MW/m2 (about 1500 C) on monoblocks, and combined steady-state and transient loads (0.13-0.55 GW/m2, 1e3 to 1e5 pulses of 0.48 ms, 200-700 C base temperature); profiles and cross-sections before and after |
| S2 | [ENR-MAT.01.FZJ progress report 2023 (slides), EUROfusion Enabling Research](https://indico.euro-fusion.org/event/3001/contributions/11603/attachments/5374/9422/ENR%202021%20-%20FZJ-Report-2023-upload.pdf) (Forschungszentrum Juelich, 2023) | EUROfusion meeting slides, cited only | slide 6: LMD-w at Fraunhofer IPT Aachen with a 4 kW IR laser in argon, W on steel, W and W-wire composite; slide 10: photos of the W 'monoblock pair' tiles (8 mm reference, 7 mm for deposition), the copper cooling structure fitting the JUDITH 2 clamp, and the assembled PFC; slide 11: aims for the same surface temperatures as a monoblock with elevated cooling-water temperature, two components planned (one layer with and without remelting; two layers at 0 and 90 degrees), 10, 15 and 20 MW/m2, at least 200 cycles each |
| S3 | [Repair of heat load damaged plasma-facing material using the wire-based laser metal deposition process (Nucl. Mater. Energy, 101787)](https://doi.org/10.1016/j.nme.2024.101787) (Forschungszentrum Juelich, Fraunhofer IPT and RWTH Aachen, 2024-10) | CC BY 4.0 | abstract: earlier step on 12 x 12 x 5 mm3 W samples brazed to a copper cooling structure, pre-damaged in JUDITH 2 by 1e5 thermal shocks of 0.5 ms at 0.55 GW/m2 and 700 C, then healed by LMD-w and laser remelting |
| S4 | [Initial experiments to regenerate the surface of plasma-facing components by wire-based laser metal deposition (Nucl. Mater. Energy, 101577)](https://doi.org/10.1016/j.nme.2023.101577) (Forschungszentrum Juelich, Fraunhofer IPT and RWTH Aachen, 2023-12) | CC BY 4.0 | abstract: LMD-w chosen as the most suitable AM process for in-situ regeneration; single beads, then layers of side-by-side beads, stacking and remelting; laser power, speed, wire feed, gas flow and wire position optimized against oxidation, balling, porosity, cracking and waviness |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A copper bar 163 x 32 x 22 mm (est.) with six pockets 2 mm deep holds six 7 mm W double tiles (two 28 x 12 mm faces split by a 0.5 mm slot). Two 10 mm bores run from the near end and join near the far end. Each monoblock face carries LMD-w beads 0.65 mm high: one layer along the 28 mm direction on three tiles, and a second layer at 90 degrees on the other three.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `face_w` | 28 mm | S1 abstract: monoblock face 28 x 12 mm2 | +-0 |
| `face_l` | 12 mm | S1 abstract: monoblock face 28 x 12 mm2 (two per double tile) | +-0 |
| `tile_t` | 7 mm | S2 slide 10: 7 mm thick for deposition (8 mm reference) | +-0 |
| `layer_h` | 0.65 mm | S1 abstract: each layer about 0.65 mm high | +-0.1 |
| `n_tiles` | 6 count | S2 slide 10 photos: six double tiles in six pockets | +-0 |
| `slot_w` | 0.5 mm | est.: slot between the two monoblock faces, from the photos | +-0.3 |
| `slot_d` | 5 mm | est.: slot depth, leaving 2 mm of tile joined at the bottom | +-2 |
| `bar_w` | 32 mm | est.: copper bar width, a 2 mm rim each side of the 28 mm tiles (S2 photos) | +-3 |
| `bar_h` | 22 mm | est.: copper bar height from the end-face photo (S2) | +-4 |
| `rib` | 2 mm | est.: copper rib between pockets (S2 photos) | +-1 |
| `end` | 3 mm | est.: end wall of the bar | +-2 |
| `pocket_d` | 2 mm | est.: pocket depth | +-1 |
| `bore` | 10 mm | est.: two coolant bores side by side in the end face (S2 photos) | +-2 |
| `bead_w` | 2.8 mm | est.: LMD-w bead width (S2 slide 6: width set by power and speed) | +-1 |

## What the evidence pins down

- W double tiles, two 28 x 12 mm2 monoblock faces each (S1)
- 7 mm tiles for deposition (S2)
- one or two LMD-w layers of about 0.65 mm (S1)
- six tiles on a copper bar for the JUDITH 2 clamp (S2)

## Still guessed

- bar size, bores and pockets
- slot depth
- which tiles carry one or two layers
- bead width and pitch; remelted layers are smooth, not beaded
- **Plausible, not from evidence:** a 163 x 32 x 22 mm copper bar with six pockets and two 10 mm bores joined at the far end
- **Plausible, not from evidence:** beads 2.8 mm wide at 2.3 mm pitch
- **Plausible, not from evidence:** three tiles with one layer and three with two crossed layers

## Model and FT-1

- Bounding box 163.0 × 32.0 × 28.2 mm, volume 113.2 cm³ (None g in W (LMD-w deposit) on W tiles, Cu cooling bar by handbook density; 302.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.39x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.39 (up axis z, height 28.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.218 (up axis y, height 32.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.127 (up axis y, height 32.0 mm)
- Fine features: smallest wall 0.195 mm at 0.39 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.195 mm at 0.39 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one double tile with its two crossed bead layers on a slice of the bar

## Printing it on FT-1

Does not fit FT-1 whole (163 mm). A full-size piece of one double tile with its crossed bead layers and 4 mm of the copper bar below is cut (print/), 26.5 x 32 mm and 10.3 mm tall: it shows the bead texture of a DED repair layer and the monoblock slot, printed in 316L as a fit and look model.
