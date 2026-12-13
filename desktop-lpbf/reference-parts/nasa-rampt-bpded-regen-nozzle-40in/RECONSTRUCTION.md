# NASA RAMPT 40 in (1,016 mm) x 38 in (965 mm) blown-powder DED integral-channel nozzle, NASA HR-1: reconstruction

Manufacturing demonstrator for RAMPT: a 40K-lbf-class regeneratively cooled channel-wall nozzle whose liner, channels and closeout were deposited in one blown-powder DED operation in NASA HR-1 (hydrogen-resistant Fe-Ni superalloy), meant to bolt to a GRCop-42 L-PBF chamber and replace brazed-tube or slotted-and-closed nozzles. Built at RPM Innovations in about 30 days (S11). Not hot-fired at this scale as of 2020-2021.

Catalog row `nasa-rampt-bpded-regen-nozzle-40in` in [`../catalog.md`](../catalog.md). Process DED-powder, material NASA HR-1. **Fidelity D**: the overall diameter (40 in) and length (38 in) are stated (S1, S11, S12), but the inlet, contour, channel count and sizes and the manifolds are not; the shape is a plausible 40K-class bell with integral channels.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-rampt-bpded-regen-nozzle-40in.step`](nasa-rampt-bpded-regen-nozzle-40in.step), [`nasa-rampt-bpded-regen-nozzle-40in.stl`](nasa-rampt-bpded-regen-nozzle-40in.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Lightweight Thrust Chamber Assemblies using Multi-Alloy Additive Manufacturing and Composite Overwrap (RAMPT slides)](https://ntrs.nasa.gov/citations/20205005682) (NASA MSFC, 2020-08-24) | US-gov public domain | slide 8: 40 in diameter x 38 in long BP-DED nozzle (photo); slide 7: 40K-lbf nozzle |
| S11 | [Lightweight Thrust Chamber Assemblies using Multi-Alloy Additive Manufacturing and Composite Overwrap (AIAA paper, NTRS copy)](https://ntrs.nasa.gov/citations/20205004830) (NASA MSFC, 2020) | US-gov public domain | Fig. 10 and text: 40 in (1016 mm) x 38 in (965 mm), various channel sizes and transitions, about 30 days, deviations under 0.02 in; Fig. 7 40k-lbf JBK-75 nozzle; Fig. 28 |
| S12 | [Process Development and Hot-fire Testing of Additively Manufactured NASA HR-1 for Liquid Rocket Engine Applications](https://ntrs.nasa.gov/citations/20210018424) (NASA MSFC, 2021) | US-gov public domain | 40 in / 38 in nozzle; LP-DED minimum wall 0.040 in (1 mm); bifurcated channels as the diameter grows; constant land with continuously varying channel width (65 % MTD) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated: 40 in diameter and 38 in length (S1 slide 8, S11 Fig. 10, S12). The 40 in is taken as the largest
   diameter (aft manifold); the exit bore is that less the manifold and wall (estimates).
2. The inlet (10.5 in) is an estimate for a 40K-lbf-class attach plane, given the 15.6 in OD limit of the L-PBF
   chambers (S11). The wall is a quadratic-Bezier bell, 25 deg at the inlet to 8 deg at the exit.
3. Hot wall 1 mm (S12: LP-DED minimum wall 0.040 in); channel and outer wall are estimates. Channels drawn only on a
   45 deg sector (30 of 240) to keep the 1 m boolean light.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `exit_od` | 1016 mm | S1 slide 8, S11 Fig. 10, S12: '40 in (1016 mm) diameter' (stated; taken as the largest diameter, at the aft manifold) | +-0.5 in |
| `length` | 965.2 mm | S1, S11, S12: '38 in (965 mm)' long (stated) | +-0.5 in |
| `inlet_id` | 266.7 mm | est.: attach diameter of a 40K-lbf-class nozzle to an L-PBF GRCop-42 chamber limited to 15.6 in OD (S11) | +-2 in |
| `inlet_angle` | 25 deg | est.: bell wall angle at the attach plane | +-5 deg |
| `exit_angle` | 8 deg | est.: bell exit angle | +-4 deg |
| `hot_wall` | 1 mm | S12: LP-DED minimum wall 0.040 in (1 mm) (stated as typical; taken as the hot wall) | +-0.3 |
| `chan_h` | 3 mm | est. | unknown |
| `outer_wall` | 1.5 mm | est. | +-0.5 |
| `chan_w_inlet` | 1.8 mm | est.: grows with radius (constant angular width) to about 6.5 mm at the exit; the real part bifurcates the channels instead (S12) | unknown |
| `chan_count` | 240 count | plausible, not published | unknown |
| `manifold_w` | 40 mm | est. | +-15 |
| `manifold_h` | 25 mm | est. | +-10 |
| `flange_od` | 355.6 mm | est.: bolted joint to the chamber (S11: de-coupled hardware has a bolted joint) | +-2 in |
| `flange_t` | 25.4 mm | est. | +-0.3 in |
| `bolts` | 36 count | est. | +-8 |
| `bolt_hole` | 13.462 mm | est.: 1/2 in bolts |  |
| `exit_id` | 951 mm | derived: the stated 40 in less the aft manifold and wall (est.) | +-1 in |

## What the evidence pins down

- 40 in (1,016 mm) largest diameter and 38 in (965 mm) length (stated)
- integral channels formed during deposition, no closeout; about 30 days of deposition; within 0.02 in (0.51 mm) of nominal after build (S11, S12)

## Still guessed

- throat and attach area ratio (the nozzle's own area ratio here is 12.7 from inlet to exit)
- channel layout
- manifold design
- **Plausible, not from evidence:** 240 channels of constant angular width (1.8 mm at the inlet, about 6.4 mm at the exit, 3 mm tall); only a representative 45 deg sector of them is drawn to keep the 1 m model light; S12 says the real nozzles keep a constant land and vary the width, bifurcating as the diameter grows
- **Plausible, not from evidence:** inlet diameter, bell angles, manifolds and the bolted forward flange

## Model and FT-1

- Bounding box 1007.7 × 1008.2 × 967.7 mm, volume 12090.2 cm³ (95513.0 g in NASA HR-1 by handbook density; 32281.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0155x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0114 (up axis z, height 965.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0155 (up axis z, height 965.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0155 (up axis z, height 965.2 mm)
- Fine features: smallest wall 0.0155 mm at 0.0155 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0279 mm at 0.0155 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall ring sector of the inlet wall (about 100 mm of arc, 1.8 mm channels) on the T3 plate

## Printing it on FT-1

A 1 m nozzle: nothing close to whole on FT-1. A full-size 11 mm-tall, 100 mm arc of the wall with its channels on the
T3 plate shows the integral-channel cross section (FT-1 is a powder-bed machine, so this checks geometry, not the
DED process). NASA HR-1 is not an FT-1 alloy; 316L is the nearest stand-in.

## Notes

Channels are drawn on a 45 deg sector only (30 of the 240 plausible channels); the rest of the wall is solid.
