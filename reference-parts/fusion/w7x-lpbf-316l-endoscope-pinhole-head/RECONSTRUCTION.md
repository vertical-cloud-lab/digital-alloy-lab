# W7-X divertor-monitoring endoscope: L-PBF 316L (EN 1.4404) water-cooled pinhole head (stand-in shape): reconstruction

Plasma-facing front of a divertor-viewing endoscope: carries the pinhole, keeps the optics behind it cool.

Catalog row `w7x-lpbf-316l-endoscope-pinhole-head` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: material, the 8 mm wall with six parallel cooling channels and the pinhole are known (S1 abstract, S4); the head's size, shape, channel layout and ports are a stand-in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `w7x-lpbf-316l-endoscope-pinhole-head.step` and `w7x-lpbf-316l-endoscope-pinhole-head.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design of endoscopes for monitoring water-cooled divertor in W7-X (Fusion Eng. Des. 158, 111841)](https://doi.org/10.1016/j.fusengdes.2020.111841) (Max Planck Institute for Plasma Physics (IPP), with Fraunhofer IOF, 2020-09) | copyrighted, cited only | abstract and highlights (read through search summaries; the full text was behind a bot check): the water-cooled head with the pinhole is a 3D-printed part of stainless steel EN 1.4404, with six parallel cooling channels within the 8 mm wall; pneumatic shutter closes the pinhole; front mirrors designed for 350 C cleaning; first water-cooled 3D-printed part used as a plasma-facing component in W7-X |
| S2 | [Qualification of the laser powder bed fusion (L-PBF) manufacturing process for water-cooled protective components made from 316 L for plasma-exposed use in the Stellarator fusion device Wendelstein 7-X (Fusion Eng. Des. 196, 114018)](https://doi.org/10.1016/j.fusengdes.2023.114018) (Max Planck Institute for Plasma Physics (IPP), 2023-11) | CC BY-NC 4.0 (open access) | abstract: multi-stage qualification of L-PBF for water-cooled 316L protective parts of W7-X diagnostics (mechanical properties, helium tightness, burst pressure, weldability, corrosion, thermal cycling, microwave durability, machinability, roughness, channel pressure loss, outgassing, magnetic permeability, cobalt content, internal defects, geometric accuracy); 13 L-PBF parts of four types with internal cooling channels then made and installed in the W7-X plasma vessel |
| S3 | [Manufacturing, installation, commissioning and operation of endoscopes for monitoring water-cooled divertor in Wendelstein 7-X (Fusion Eng. Des. 203, 114413)](https://doi.org/10.1016/j.fusengdes.2024.114413) (Max Planck Institute for Plasma Physics (IPP), 2024-06) | CC BY 4.0 (open access) | abstract: IR and visible light leave through a pinhole in a water-cooled plasma-facing head; field of view about 120 degrees across the whole target; the first two endoscopes (AEA ports) operated in OP2.1 (2022); the AEF-port endoscopes to be installed in 2025 |
| S4 | [Infrared imaging systems for wall protection in the W7-X stellarator (invited), Rev. Sci. Instrum. (LANL accepted manuscript LA-UR-18-20296)](https://www.osti.gov/pages/servlets/purl/1481978) (IPP, LANL and partners, 2018) | accepted manuscript, cited only | sec. III: endoscopes for the water-cooled divertor view it through a pinhole; the plasma-facing front of the immersion tube is water cooled to keep the front head and cold aperture below 150 C; prototype pinhole 10 mm, the OP2 design uses a larger pinhole; optics thermally and mechanically isolated from the water-cooled head; shutter closes the pinhole after discharges and during conditioning; fig. 10 OP2 endoscope CAD |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Stand-in: a 316L cup 110 mm across and 60 mm long with an 8 mm front plate and side wall. A 14 mm pinhole with a 120 degree outer cone pierces the front plate; six 4 mm channels run straight across the plate at mid-thickness, three each side of the pinhole at 8 mm pitch, ending in a manifold at each side that is fed through a short radial channel from a 6 mm bore up the side wall.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 8 mm | S1 (abstract): six parallel cooling channels within the 8 mm wall thickness | +-0 |
| `n_ch` | 6 count | S1 (abstract): six parallel cooling channels | +-0 |
| `ch_d` | 4 mm | est.: channel diameter that fits the 8 mm wall with 2 mm of steel each side | +-1 |
| `pinhole` | 14 mm | est.: S4 gives 10 mm for the prototype and 'a larger pinhole' for the OP2 design | +-4 |
| `od` | 110 mm | est.: head diameter, sized to the immersion tube in a W7-X port | +-30 |
| `len` | 60 mm | est.: head length | +-20 |
| `cone` | 120 deg | est.: included angle of the outer cone around the pinhole, set to the field of view of about 120 degrees (S3) | +-20 |
| `port_d` | 6 mm | est.: water inlet and outlet bores at the back | +-2 |

## What the evidence pins down

- printed in EN 1.4404 (316L) by L-PBF (S1, S2)
- six parallel cooling channels in the 8 mm wall (S1)
- installed and operated in W7-X; first water-cooled printed plasma-facing part there (S1, S3)
- field of view about 120 degrees (S3)
- front head kept below 150 C (S4)

## Still guessed

- everything about the head's outside shape and size
- channel diameter and path
- whether the six channels cross the front plate (as here) or run along the side wall
- **Plausible, not from evidence:** a 110 mm cup, 60 mm long
- **Plausible, not from evidence:** the six channels straight across the front plate at 8 mm pitch, ending in two manifolds
- **Plausible, not from evidence:** a 14 mm pinhole in a 120 degree outer cone (the field of view, S3)
- **Plausible, not from evidence:** water bores up the side wall

## Model and FT-1

- Bounding box 109.9 × 110.0 × 60.0 mm, volume 194.3 cm³ (1544.7 g in 316L by handbook density; 518.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.25x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis z, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.25 (up axis z, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.189 (up axis z, height 60.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 30 x 32 x 8 mm piece of the front plate with three of the channels

## Printing it on FT-1

Does not fit FT-1 whole (110 mm across). A full-size 30 x 32 x 8 mm piece of the front plate beside the pinhole is cut (print/), with three of the 4 mm channels inside the 8 mm plate, open at both ends: it tests closed channels printed parallel to the plate in 316L like the original.
