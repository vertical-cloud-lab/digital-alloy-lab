# Large multifunctional telecom-platform bracket (Thales Alenia Space France / LISI Aerospace AM, ESA GSTP, LPBF AlSi7Mg, 2018): plausible layout: reconstruction

A large aluminum secondary structure on a Thales Alenia Space telecom platform that holds an equipment unit needing low temperatures and carries its heat to radiative surfaces. The conventional design bonds the equipment and uses a liquid-vapour system and a radiator, assembled on a costly jig; the AM redesign (ESA GSTP case study with LISI Aerospace AM) makes it one AlSi7Mg part under 2 kg (over 40 % lighter) with an appendix that adapts the equipment interface and tilt to each mission (S1).

Catalog row `tas-lisi-multifunctional-telecom-bracket` in [`../catalog.md`](../catalog.md). Process LPBF (LISI Aerospace Additive Manufacturing), material F357. **Fidelity D**: only the target envelope (280 x 554 x 343 mm), the mass goal (under 2 kg), the alloy and the functions are published (S1); no figure. The layout (feet, struts, tilted equipment plate, conductive webs, ribbed radiative plate) is plausible, not evidence.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tas-lisi-multifunctional-telecom-bracket.step`](tas-lisi-multifunctional-telecom-bracket.step), [`tas-lisi-multifunctional-telecom-bracket.stl`](tas-lisi-multifunctional-telecom-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development and test of a three and an half space applications using additive manufacturing technologies](https://orbi.uliege.be/bitstream/2268/344998/1/_1600_Bigot.pdf) (Centre Spatial de Liege (ULiege), Lambda-X, Safran Aero Boosters, Thales Alenia Space France and Belgium, 3D Systems, ESA-ESTEC, 2018) | copyrighted, cited only | Sec. 5: large multifunctional bracket for a telecom platform: target size 280 x 554 x 343 mm, AlSi7Mg, supports an equipment needing low temperatures, conducts heat to radiative surfaces (replacing a bonded design with a liquid-vapour system), custom appendix to switch equipment interfaces and add a tilt, final mass goal under 2 kg (over 40 % saving), LISI AM co-engineering; no figure |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the target size (280 x 554 x 343 mm), the alloy (AlSi7Mg), the mass goal (under 2 kg, over 40 %
   saving) and the functions; it has no figure of the bracket.
2. The model fills that envelope with a plausible layout: six bolted feet, eleven struts, a tilted equipment plate
   with a central opening and four M5 holes, two conductive webs to a 1.6 mm ribbed radiative plate on the long side.
3. Member sizes were chosen so the mass stays under the 2 kg goal (part.yaml gives the model mass).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_x` | 554 mm | S1 (stated target size 280 x 554 x 343 mm) — length | +-1 mm |
| `env_y` | 280 mm | S1 (stated) — width | +-1 mm |
| `env_z` | 343 mm | S1 (stated) — height (axis assignment is ours) | +-1 mm |
| `mass_goal` | 2000 g | S1 (stated: 'intends to be less than 2kg', over 40 % saving) | upper bound |
| `foot` | 30 mm | est.: six square feet with one M5 hole each | unknown |
| `foot_t` | 8 mm | est. | unknown |
| `hole` | 5.5 mm | est.: M5 clearance | unknown |
| `plate_x` | 220 mm | est.: equipment interface plate ('custom appendix') | unknown |
| `plate_y` | 170 mm | est. | unknown |
| `plate_t` | 5 mm | est. | unknown |
| `plate_tilt` | 10 deg | est.: S1 says the appendix can introduce an angle per mission | unknown |
| `plate_bore` | 110 mm | est.: central opening for the equipment | unknown |
| `rad_h` | 200 mm | est.: radiative plate height along the long side | unknown |
| `rad_t` | 1.6 mm | est.: radiative plate thickness (thin, ribbed) | unknown |
| `web_t` | 4 mm | est.: conductive webs from the equipment plate to the radiative plate | unknown |
| `strut_r` | 5 mm | est.: strut radius | unknown |

## What the evidence pins down

- envelope 280 x 554 x 343 mm, AlSi7Mg, under 2 kg target, mechanical and thermal functions in one part, a custom appendix for equipment interfaces and tilt (S1)

## Still guessed

- all geometry
- the supported equipment (a unit needing low temperatures; not named)
- **Plausible, not from evidence:** the whole layout and every member
- **Plausible, not from evidence:** which stated length is the height
- **Plausible, not from evidence:** a single ribbed radiative plate standing for the radiative surfaces of S1

## Model and FT-1

- Bounding box 554.0 × 280.0 × 343.0 mm, volume 730.6 cm³ (1958.0 g in F357 by handbook density; 1950.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0536x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0393 (up axis y, height 280.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0536 (up axis y, height 280.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0344 (up axis z, height 343.0 mm)
- Fine features: smallest wall 0.0858 mm at 0.0536 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.295 mm at 0.0536 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a corner of the equipment plate with a bolt hole and a strut root (about 60 x 40 x 11 mm) on the T3 plate; or a 1.6 mm radiator strip with one rib as a thin-wall test

## Printing it on FT-1

The envelope (0.55 m) is far beyond FT-1. Useful full-size pieces: an equipment-plate corner with its M5 hole and
strut root, or a strip of the thin radiative plate with a rib, which tests FT-1 on large thin aluminum walls. AlSi7Mg
is close to FT-1's AlSi10Mg.
