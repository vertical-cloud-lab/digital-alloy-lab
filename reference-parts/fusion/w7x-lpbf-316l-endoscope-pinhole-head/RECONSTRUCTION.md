# W7-X divertor-monitoring endoscope: L-PBF 316L (EN 1.4404) water-cooled pinhole head: reconstruction

Plasma-facing front of a divertor-viewing endoscope: carries the pinhole, keeps the optics behind it cool.

Catalog row `w7x-lpbf-316l-endoscope-pinhole-head` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity C**: the 8 mm wall, six 3.4-3.5 mm channels, the 10 x 28 mm elliptical pinhole and the 10 mm supply line are stated (S1); the head's diameter and length are scaled from S1's figures against the DN250CF flange; the slanted front and the channel path are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `w7x-lpbf-316l-endoscope-pinhole-head.step` and `w7x-lpbf-316l-endoscope-pinhole-head.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design of endoscopes for monitoring water-cooled divertor in W7-X (Fusion Eng. Des. 158, 111841)](https://doi.org/10.1016/j.fusengdes.2020.111841) (Max Planck Institute for Plasma Physics (IPP), with Fraunhofer IOF, 2020-09) | copyrighted, cited only (accepted manuscript public in MPG PuRe) | accepted manuscript (https://pure.mpg.de/rest/items/item_3246580_5/component/file_3256568/content), read in full: the head with the pinhole is a 3D-printed part of EN 1.4404 made by SLM (voxel about 50 um); six parallel channels of 3.4 to 3.5 mm within the 8 mm wall, whose summed cross section matches the 10 mm supply line; table 1 gives the pinhole as an ellipse, 10 x 28 mm; plug-in on a DN250CF vacuum flange (fig. 2-3); pressure loss at 0.2 l/s 1.1 bar in the head by hand estimate, 1.3 bar by CFD and 2 bar measured on a full-scale AlSi10Mg prototype (fig. 10), W7-X limit 6 bar; head mostly below 100 C with peaks of about 200 C in steady state, stresses below 120 MPa from water pressure and below 300 MPa with heating; 100 mm samples of printed 10 x 1 mm EN 1.4404 pipe qualified the material: 290 ppm cobalt, permeability below 1.01, good weldability, pressure test to the 1000 bar limit; pneumatic shutter closes the pinhole |
| S2 | [Qualification of the laser powder bed fusion (L-PBF) manufacturing process for water-cooled protective components made from 316 L for plasma-exposed use in the Stellarator fusion device Wendelstein 7-X (Fusion Eng. Des. 196, 114018)](https://doi.org/10.1016/j.fusengdes.2023.114018) (Max Planck Institute for Plasma Physics (IPP), 2023-11) | CC BY-NC 4.0 (open access) | abstract: multi-stage qualification of L-PBF for water-cooled 316L protective parts of W7-X diagnostics (mechanical properties, helium tightness, burst pressure, weldability, corrosion, thermal cycling, microwave durability, machinability, roughness, channel pressure loss, outgassing, magnetic permeability, cobalt content, internal defects, geometric accuracy); 13 L-PBF parts of four types with internal cooling channels then made and installed in the W7-X plasma vessel. Its 32 figures (publisher's CC BY-NC image files) show the printed parts, scans and CT; the captions were not readable here |
| S3 | [Manufacturing, installation, commissioning and operation of endoscopes for monitoring water-cooled divertor in Wendelstein 7-X (Fusion Eng. Des. 203, 114413)](https://doi.org/10.1016/j.fusengdes.2024.114413) (Max Planck Institute for Plasma Physics (IPP), 2024-06) | CC BY 4.0 (open access) | abstract: IR and visible light leave through a pinhole in a water-cooled plasma-facing head; field of view about 120 degrees across the whole target; the first two endoscopes (AEA ports) operated in OP2.1 (2022); the AEF-port endoscopes to be installed in 2025 |
| S4 | [Infrared imaging systems for wall protection in the W7-X stellarator (invited), Rev. Sci. Instrum. (LANL accepted manuscript LA-UR-18-20296)](https://www.osti.gov/pages/servlets/purl/1481978) (IPP, LANL and partners, 2018) | accepted manuscript, cited only | sec. III: endoscopes for the water-cooled divertor view it through a pinhole; the plasma-facing front of the immersion tube is water cooled to keep the front head and cold aperture below 150 C; prototype pinhole 10 mm, the OP2 design uses a larger pinhole; optics thermally and mechanically isolated from the water-cooled head; shutter closes the pinhole after discharges and during conditioning; fig. 10 OP2 endoscope CAD |
| S5 | [Rosswag produces AM cooling heads for Wendelstein 7-X fusion reactor (Metal AM; also Additive Manufacturing Media, 'Experimental fusion reactor to use Rosswag AM cooling heads')](https://www.metal-am.com/rosswag-produces-am-cooling-heads-for-wendelstein-7-x-fusion-reactor/) (Metal AM magazine, 2022 (est.)) | copyrighted, cited only | both pages refused the runner (HTTP 403), so read through search summaries: Rosswag Engineering (Pfinztal, Germany) makes the plasma-exposed water-cooled heads that serve the thermal monitoring of W7-X's divertors and protect the mirrors inside, with printing, CNC machining and material analysis all in house; the heads had to meet corrosion, tolerance, magnetic, heat and radiation requirements |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 316L cup 200 mm across and 120 mm long, both scaled from S1's figures, with 8 mm walls; the front plate is slanted 20 degrees to the plug-in axis. The 10 x 28 mm elliptical pinhole flares outward at the 120 degree field of view. Six 3.45 mm channels cross the plate at mid-thickness, three each side of the pinhole at 5.5 mm pitch, between two manifolds; each manifold is fed through a short radial channel from a 5 mm bore up the side wall to the back, where the 10 mm supply pipes attach.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 8 mm | S1: six parallel cooling channels within the 8 mm wall thickness | +-0 |
| `n_ch` | 6 count | S1: six parallel cooling channels | +-0 |
| `ch_d` | 3.45 mm | S1: channels of 3.4 to 3.5 mm | +-0.05 |
| `pin_a` | 28 mm | S1 table 1: pinhole an ellipse, 10 x 28 mm (long axis) | +-0 |
| `pin_b` | 10 mm | S1 table 1: pinhole an ellipse, 10 x 28 mm (short axis) | +-0 |
| `cone` | 120 deg | est.: included angle of the outward flare around the pinhole, set to the field of view of about 120 degrees (S3) | +-20 |
| `od` | 200 mm | est.: scaled from S1 figs. 2-3, where the support tube and head are about two thirds the width of the DN250CF flange (305 mm across) | +-25 |
| `len` | 120 mm | est.: head length along the plug-in axis, scaled from S1 figs. 3 and 10 | +-30 |
| `tilt` | 20 deg | est.: the front plate is slanted to the plug-in axis (S1 figs. 2 and 10 show a slanted front) | +-10 |
| `pitch` | 5.5 mm | est.: channel pitch, 3.45 mm channels with 2 mm webs | +-1 |
| `bore` | 5 mm | est.: feed bores up the side wall from the 10 mm supply pipes (S1 gives the 10 mm supply line; a 10 mm bore would not fit the 8 mm wall) | +-1.5 |

## What the evidence pins down

- printed in EN 1.4404 (316L) by SLM, voxel about 50 um (S1, S2); made by Rosswag Engineering (S5)
- six parallel 3.4-3.5 mm cooling channels in the 8 mm wall, summed cross section matching the 10 mm supply line (S1)
- elliptical pinhole 10 x 28 mm (S1 table 1)
- pressure loss at 0.2 l/s: 1.3 bar by CFD, 2 bar measured on a full-scale AlSi10Mg prototype (S1)
- installed and operated in W7-X; first water-cooled printed plasma-facing part there (S1, S3)
- field of view about 120 degrees (S3)

## Still guessed

- the head's exact diameter, length and front angle (scaled, +-25 mm and +-30 mm)
- the channel path: S1's figs. 2 and 10 show the six channels running as a band around the side wall and across the front, not the straight runs modeled here
- the cutout in front of the pinhole and the shutter and mirror mounts inside
- **Plausible, not from evidence:** a 200 mm cup, 120 mm long, with its front plate slanted 20 degrees to the plug-in axis
- **Plausible, not from evidence:** the six channels straight across the front plate at 5.5 mm pitch, three each side of the pinhole, between two manifolds
- **Plausible, not from evidence:** an outward 120 degree flare around the pinhole (the field of view, S3)
- **Plausible, not from evidence:** 5 mm feed bores running up the side wall to the 10 mm supply pipes at the back

## Model and FT-1

- Bounding box 200.0 × 241.4 × 146.9 mm, volume 785.7 cm³ (6246.2 g in 316L by handbook density; 2097.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.102x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0749 (up axis z, height 146.92 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.102 (up axis z, height 146.92 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0862 (up axis z, height 146.92 mm)
- Fine features: smallest wall 0.204 mm at 0.102 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.352 mm at 0.102 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 40 x 80 x 8 mm band of the front plate with the pinhole and all six channels

## Printing it on FT-1

Does not fit FT-1 whole (200 mm across). Two full-size pieces of the 8 mm front plate are cut (print/): a 40 x 80 mm band with the elliptical pinhole and all six 3.45 mm channels, and a 30 x 22 mm piece with three channels; the channels are open at both ends.
