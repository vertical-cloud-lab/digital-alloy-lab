# Avio M10 full-scale printed thrust chamber (two halves welded at the middle, methane-cooled): reconstruction

Thrust chamber of Avio's M10, the 98 kN LOX/methane expander-cycle engine of the Vega-E upper stage (VUS): methane cools the chamber through printed channels and then drives both turbopumps; the printed TCA was chosen as the M10 baseline over a brazed copper-liner chamber (S2) and fired 19 times for 450 s at NASA MSFC (S1).

Catalog row `avio-m10-lox-methane-tca` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: proportions from the photo of the full-scale models (S2 Fig. 5) and the two-part, two-manifold architecture from S2's text, but the scale rests on an estimated chamber pressure (60 bar): the throat follows from At = mdot c* / Pc with S3's thrust and Isp, so sizes are +-15-20 %.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`avio-m10-lox-methane-tca.step`](avio-m10-lox-methane-tca.step), [`avio-m10-lox-methane-tca.stl`](avio-m10-lox-methane-tca.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed thrust chamber passes first tests for Vega evolutions](https://esa.int/Enabling_Support/Space_Transportation/3D-printed_thrust_chamber_passes_first_tests_for_Vega_evolutions) (ESA, 2020-03-03) | copyrighted, cited only | TCA printed in two parts and welded; 19 hot firings, 450 s, NASA MSFC; 10 t class LOX/methane expander; cooling channels inspected |
| S2 | [Development status of the M10 rocket engine (EUCASS2019-315)](https://www.eucass.eu/doi/EUCASS2019-0315.pdf) (Avio (Kajon et al.), 2019) | copyrighted, cited only | Sec. 4: chamber in two parts each with an integrated manifold, welded at the middle on the liner and on the outer shell; sub-scale TCA one part and one material, 20 firings and 370 s (2018); methane-cooled expander closed cycle; Fig. 5 photo of the full-scale TCA models (proportions read here); Fig. 4 sub-scale |
| S3 | [VEGA Family: M10](https://www.avio.com/m-10) (Avio, 2026) | copyrighted, cited only | 98 kN thrust, mixture ratio 3.4, minimum Isp 362 s (via search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Mass flow from S3: 98 kN / (362 s x g) = 27.6 kg/s. With c* 1810 m/s (est.) and Pc 60 bar (est., not found),
   At = mdot c* / Pc = 8328 mm^2, Dt = 103 mm.
2. S2 Fig. 5 (photo of the full-scale models) gives the outline against the throat's outside diameter: chamber
   about 2.1x, exit about 2.8x, cylinder 2.4x and nozzle 2.0x long. Contraction ratio taken as 4, printed area
   ratio 7.8.
3. Wall (est.): 1 mm liner, 3 mm channels, 3 mm shell; 72 channels between a manifold near the
   exit and one below the flange; a weld land at the end of the cylinder where the halves meet.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 98 kN | S3 (stated), vacuum | +-2 % |
| `isp` | 362 s | S3, minimum vacuum Isp (stated) | +0/-0 |
| `pc` | 60 bar | est.: not found in the sources read; typical of a methane expander upper-stage engine | +-20 % |
| `cstar` | 1810 m/s | est.: LOX/CH4 at MR 3.4 (S3), 98 % of theoretical | +-3 % |
| `contraction` | 4 - | S2 Fig. 5: chamber about 2.1 x the throat outside diameter (read as a contraction ratio near 4, between the photo's 5 and the usual 3) | +-1 |
| `eps_printed` | 7.8 - | S2 Fig. 5: exit about 2.8 x the throat (the flight nozzle extension continues past it) | +-2 |
| `cyl_len_ratio` | 2.4 - | S2 Fig. 5: cylinder about 2.4 x the throat outside diameter | +-0.3 |
| `nozzle_len_ratio` | 2 - | S2 Fig. 5: nozzle about 2.0 x the throat outside diameter | +-0.3 |
| `conv_angle` | 30 deg | S2 Fig. 5 (about 30 deg convergence) | +-8 deg |
| `hot_wall` | 1 mm | est.: liner thickness | unknown |
| `chan_h` | 3 mm | est.: methane channel height | unknown |
| `closeout` | 3 mm | est.: outer shell | unknown |
| `chan_n` | 72 count | est.: channel count | unknown |
| `chan_frac` | 0.5 - | est.: channel share of the pitch | unknown |
| `manifold_r` | 16 mm | est.: manifold section radius (S2: each half has an integrated manifold) | +-5 mm |
| `flange_w` | 32 mm | S2 Fig. 5: top flange about 1.3 x the chamber outside diameter | +-10 mm |
| `flange_t` | 18 mm | est. | +-6 mm |
| `bolts` | 24 count | est. | +-6 |

## What the evidence pins down

- two printed halves, each with an integrated manifold, welded at the middle on liner and shell (S2)
- throat 103 mm (est.) from mdot = 27.6 kg/s (98 kN / 362 s, S3), c* 1810 m/s and Pc 60 bar
- outline ratios (chamber, exit, cylinder and nozzle lengths against the throat) from S2 Fig. 5

## Still guessed

- chamber pressure, hence the absolute scale
- channel design, manifold positions, flange
- the injector head (S2 Fig. 5 shows two printed heads beside the chambers) is not drawn
- **Plausible, not from evidence:** IN718: S2 says the sub-scale chamber is 'one part and one material' chosen against copper-liner designs, without naming the alloy
- **Plausible, not from evidence:** 72 channels of 3.0 mm, 1 mm liner, 3 mm shell
- **Plausible, not from evidence:** manifold stations and two ports each; flange bolting; the weld land drawn as a ring at the end of the cylinder

## Model and FT-1

- Bounding box 342.8 × 391.0 × 641.0 mm, volume 3686.9 cm³ (30196.1 g in IN718 by handbook density; 9844.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.044x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0323 (up axis x, height 340.72 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.044 (up axis x, height 340.72 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0298 (up axis y, height 390.99 mm)
- Fine features: smallest wall 0.044 mm at 0.044 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.104 mm at 0.044 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall, 100 mm-long arc of the throat wall with its channels on the T3 plate

## Printing it on FT-1

The chamber (about 0.3 m across, 0.6 m long) is far beyond FT-1. Print a full-size 100 mm arc of the throat wall,
10 mm tall, on the T3 plate to check channel clearing, or the weld-land region of both halves to study the joint.
