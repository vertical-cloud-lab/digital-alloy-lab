# Airbus Eurostar Neo waveguide switch-assembly network (plausible two-layer WR-75 manifold): reconstruction

Passive RF manifold of a telecom payload (Eurostar Neo, Eutelsat Hotbird): waveguide channels and the seats of coaxial switches, printed as one block instead of many machined and brazed pieces.

Catalog row `airbus-eurostar-neo-waveguide-switch-networks` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: Only the material, the process and a 100-300 mm size range are published (S1, S2); the channel layout is a plausible stand-in for a multi-waveguide block with switch seats.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`airbus-eurostar-neo-waveguide-switch-networks.step`](airbus-eurostar-neo-waveguide-switch-networks.step), [`airbus-eurostar-neo-waveguide-switch-networks.stl`](airbus-eurostar-neo-waveguide-switch-networks.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Large-scale 3D printing goes to space on Airbus' Eurostar Neo satellites](https://www.airbus.com/en/newsroom/stories/2021-02-large-scale-3d-printing-goes-to-space-on-airbus-eurostar-neo-satellites) (Airbus, 2021-02) | copyrighted, cited only | about 500 printed RF parts for two satellites, more than 100 waveguide designs, parts from about 100 to about 300 mm, AlSi10Mg by selective laser melting |
| S2 | [Airbus deploys additive manufacturing for RF components with help from 3D Systems](https://www.digitalengineering247.com/article/airbus-deploys-additive-manufacturing-for-rf-components-with-help-from-3d-systems/Additive-Manufacturing) (Digital Engineering 24/7, 2021-02) | copyrighted, cited only | switch assembly networks printed in LaserForm AlSi10Mg on DMP Factory 350 machines; thin walls with large mass concentrations |
| S3 | [WR-75 rectangular waveguide, standard inner size 19.05 x 9.525 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard, n/a) | standard dimensions (cited only) | assumed guide |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Size picked from the published range (150 mm of the 100-300 mm family); AlSi10Mg per S1, S2.
2. Plausible layout: a WR-75 manifold in two layers (z = wall and 2 walls + b) so that guides do not cross; each layer
   merges two inputs into one output through a round switch seat, with four bolt holes.
3. Four mounting ears; walls 1.5 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wr_a` | 19.05 mm | WR-75 inner width (standard, Ku band assumed) | assumed |
| `wr_b` | 9.525 mm | WR-75 inner height | assumed |
| `block_len` | 150 mm | S1 (family spans about 100-300 mm); mid value chosen | +-60 |
| `block_w` | 64 mm | plausible, from four guides side by side | +-15 |
| `wall` | 1.5 mm | plausible | +-0.5 |
| `layers` | 2 count | plausible, avoids crossing guides in one plane | unknown |
| `switch_cavity_dia` | 22 mm | plausible for a coaxial/waveguide R-switch seat | +-4 |
| `mount_ear_hole` | 4.5 mm | plausible | +-1 |

## What the evidence pins down

- AlSi10Mg LaserForm on a DMP Factory 350 (S2); parts from about 100 to about 300 mm (S1)

## Still guessed

- the band, channel layout, flanges, wall thickness, switch type and seat
- **Plausible, not from evidence:** WR-75 guide, two layers, the junction layout, switch seats, ears: all drawn, none published

## Model and FT-1

- Bounding box 150.0 × 88.0 × 23.6 mm, volume 151.6 cm³ (404.8 g in AlSi10Mg by handbook density; 404.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.467x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.467 (up axis z, height 23.55 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.22 (up axis z, height 23.55 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.137 (up axis y, height 88.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 60 x 40 mm block around one switch seat, cut at the lower layer's mid-height, on the T3 plate

## Printing it on FT-1

The block is 150 x 88 x 24 mm: is 150 mm long and 23.6 mm tall, so the T3 plate (11 mm builds) takes it only at
about 0.45 scale (the build height limits it). At 0.45 scale the guide is 8.9 x 4.4 mm and the 1.5 mm walls
become 0.7 mm: workable for FT-1. Full-size alternative: one switch-seat junction cropped to 100 x 47 mm, which checks
the guide size, the round seat and the layer stacking. Horizontal guides 9.5 mm tall are a large overhang
(ceiling 19 mm wide): print on edge, or print the roof with a rounded or teardrop profile as the real parts do.
