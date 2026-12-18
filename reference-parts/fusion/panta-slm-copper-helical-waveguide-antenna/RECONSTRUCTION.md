# NIFS Ku-band phased-array antenna for Doppler reflectometry: SLM copper (C18150) 3-turn coiled waveguide with radiating slots, tried on PANTA: reconstruction

Frequency-scanned phased-array antenna: the beam angle follows the frequency, so a Doppler reflectometer can steer its probe beam without moving parts.

Catalog row `panta-slm-copper-helical-waveguide-antenna` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material C18150. **Fidelity B**: the coil's outside and inside diameters, height, pitch, turn count, the boss width and the 48 mm leg spacing are labeled on S1 fig. 5(a) or stated in S1's text; the waveguide's inside height (WR-62), the slot size, boss height, leg length and flange are estimated from the drawing.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `panta-slm-copper-helical-waveguide-antenna.step` and `panta-slm-copper-helical-waveguide-antenna.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D metal powder additive manufacturing phased array antenna for multichannel Doppler reflectometer (Rev. Sci. Instrum. 93, 113535; DOI 10.1063/5.0101723)](https://nifs-repository.repo.nii.ac.jp/record/11604/files/13439_Rev.Sci.Instr.pdf) (National Institute for Fusion Science (NIFS) with Kyushu University, Kyoto University, the University of Tokyo and QST, 2022-11) | CC BY 4.0 | SLM280PS, C18150 copper powder, 30 um layers, built at a 45 degree tilt; three turns, 12.4 mm between apertures, 118 mm turn diameter; design waveguide width 15.8 mm; inner Ra 12.5-25 um; fig. 5(a) drawing (118, 82.4, 34.6, 12.4, 18, 48); fig. 5(b) 16-turn photo; installed in a trial on PANTA |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The three fused passes are one 34.6 mm tall rectangular section swept one turn along a 12.4 mm pitch helix (two half-turn sweeps fused); the WR-62 channel is a 15.8 x 7.9 mm rectangle swept three turns along the same helix and cut out. A straight leg at the entry and a revolved U-bend at the exit run down to a base flange; raised bosses carry one obround slot per turn at the top.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 118 mm | S1 text and fig. 5(a): turn diameter 118 mm (outside) | +-0 |
| `id` | 82.4 mm | S1 fig. 5(a): inside diameter 82.4 mm | +-0 |
| `pitch` | 12.4 mm | S1: 12.4 mm between apertures, one per turn (fig. 5(a)) | +-0 |
| `turns` | 3 count | S1: three turns | +-0 |
| `coil_h` | 34.6 mm | S1 fig. 5(a): coil height 34.6 mm (= 2 x 12.4 + 9.8, three passes of the waveguide) | +-0 |
| `wg_rad` | 17.8 mm | derived from S1 fig. 5(a): (118 - 82.4) / 2 = 17.8 mm, the WR-62 outside broad wall | +-0 |
| `wg_ax` | 9.8 mm | derived from S1 fig. 5(a): 34.6 - 2 x 12.4 = 9.8 mm, the WR-62 outside narrow wall | +-0.1 |
| `in_broad` | 15.8 mm | S1: design inside width 15.8 mm (WR-62) | +-0 |
| `in_narrow` | 7.9 mm | est.: WR-62 standard inside height 7.9 mm | +-0.2 |
| `boss_w` | 18 mm | S1 fig. 5(a): aperture boss 18 mm wide | +-0 |
| `boss_h` | 5 mm | est.: boss stands about 5 mm proud, scaled from S1 fig. 5(a) | +-1.5 |
| `boss_ax` | 9.8 mm | est.: boss as tall as one waveguide pass (S1 fig. 5(a) top view) | +-1 |
| `slot_l` | 16 mm | est.: obround slot about 16 mm long, scaled from S1 fig. 5(a) | +-2 |
| `slot_w` | 6.5 mm | est.: slot about 6.5 mm wide, scaled from S1 fig. 5(a) | +-1 |
| `leg_gap` | 48 mm | S1 fig. 5(a): 48 mm between the two legs' centerlines | +-0 |
| `leg_drop` | 82 mm | est.: flange face about 82 mm below the coil axis, scaled from S1 fig. 5(a) (2.9 px/mm) | +-4 |
| `flange_x` | 83 mm | est.: base flange about 83 x 73 mm, scaled from S1 fig. 5(a) | +-4 |
| `flange_z` | 73 mm | est.: see flange_x | +-4 |
| `flange_t` | 5 mm | est.: flange about 5 mm thick, scaled from S1 fig. 5(a) | +-1.5 |
| `hole_d` | 3.4 mm | est.: six flange holes for M3 screws | +-0.5 |

## What the evidence pins down

- SLM (SLM280PS) in C18150 copper, 30 um layers, built at a 45 degree tilt (S1)
- 3 turns, 118 mm turn diameter, 12.4 mm between apertures; a 16-turn twin with the same spacing (S1)
- inside roughness Ra 12.5-25 um measured after cutting the 3-turn antenna open (S1)

## Still guessed

- how the slots couple to the waveguide (size, tilt)
- the leg and flange details
- whether the turns are fused along their whole length (the 16-turn photo shows a smooth tube)
- **Plausible, not from evidence:** a uniform helix (the 34.6 mm coil height matches three passes at any angle)
- **Plausible, not from evidence:** the hand of the helix
- **Plausible, not from evidence:** obround slots 16 x 6.5 mm
- **Plausible, not from evidence:** six M3 holes in the flange

## Model and FT-1

- Bounding box 174.6 × 151.0 × 73.0 mm, volume 117.7 cm³ (1046.1 g in C18150 by handbook density; 314.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.176x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.151 (up axis z, height 73.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.176 (up axis z, height 73.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.102 (up axis z, height 73.0 mm)
- Fine features: smallest wall 0.176 mm at 0.176 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the top cap of the coil with the three bosses (a box over the bosses, 11 mm tall)

## Printing it on FT-1

118 mm across and about 145 mm tall with the legs: no FT-1 bed takes it at full size. A top cap of the coil with the three slot bosses shows the slots breaking into the waveguide passes.
