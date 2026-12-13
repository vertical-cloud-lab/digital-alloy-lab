# Fleet Space Alpha satellite RF patch antenna (LPBF AlSi10Mg / Al6061-RAM2, DMP Flex 350, 2022): reconstruction

One of up to 64 printed aluminum patch antennas in the communication array of each Fleet Space Alpha smallsat, the company's planned IoT constellation. 3D Systems developed the print processes for AlSi10Mg and Al6061-RAM2 on a DMP Flex 350, printing 55 antennas per build, and took the design to small-batch production in three weeks (S1).

Catalog row `fleet-space-alpha-printed-patch-antenna` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: S1 gives the alloys, machine, batch size and count per satellite but no dimension or band; the size comes from fitting 55 parts on the build plate and the shape is a plausible one-piece air patch.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fleet-space-alpha-printed-patch-antenna.step`](fleet-space-alpha-printed-patch-antenna.step), [`fleet-space-alpha-printed-patch-antenna.stl`](fleet-space-alpha-printed-patch-antenna.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D Systems and Fleet Space partner to 3D print patch antennas for satellites](https://3dprintingindustry.com/news/3d-systems-and-fleet-space-partner-to-3d-print-patch-antennas-for-satellites-212708/) (3D Printing Industry, 2022-07-22) | copyrighted, cited only | alloys, DMP Flex 350, 55 per build, up to 64 per satellite; geometry only possible by AM |
| S2 | [Constellation of world's first fully 3D printed smallsats to be developed and launched by Fleet Space](https://satnews.com/2021/12/03/constellation-of-worlds-first-fully-3d-printed-smallsats-to-be-developed-launched-by-fleet-space/) (SatNews, 2021-12-03) | copyrighted, cited only | Alpha program context |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives 55 antennas per DMP Flex 350 build (275 mm plate), so each occupies at most about 34 mm square (est.).
2. Drawn as a 34 mm square, 1.5 mm ground plate; a 24 mm square, 1 mm patch 4 mm above it on a 3 mm center post;
   a 1.3 mm feed pin hanging from the patch through a 4.1 mm clearance hole (floating, so it prints in one piece but
   does not short); four M2 mounting holes. All dimensions are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate` | 275 mm | DMP Flex 350 build plate, 275 x 275 mm (machine spec, est. that S1's batch used the full plate) | +-0 / plate size |
| `pitch` | 34.4 mm | derived: 55 parts per plate (S1) on an 8 x 8 grid with spacing | +-20 % |
| `ground` | 34 mm | est.: ground plate side, pitch minus clearance for supports | +-6 mm |
| `ground_t` | 1.5 mm | est. | +-0.5 mm |
| `patch` | 24 mm | est.: radiating patch side (about half a wavelength near 6 GHz in air; band not published) | +-8 mm |
| `patch_t` | 1 mm | est. | +-0.4 mm |
| `gap` | 4 mm | est.: air gap between patch and ground | +-2 mm |
| `post` | 3 mm | est.: center grounding post | +-1 mm |
| `feed_pin` | 1.3 mm | est.: probe feed pin (SMA center-conductor class) | +-0.3 mm |
| `feed_hole` | 4.1 mm | est.: clearance hole in the ground for the floating feed pin (SMA dielectric bore class) | +-0.5 mm |
| `mount_hole` | 2.2 mm | est.: four M2 clearance holes | +-0.3 mm |

## What the evidence pins down

- printed in AlSi10Mg or Al6061-RAM2 on a DMP Flex 350, 55 per build, up to 64 per satellite (S1)
- a geometry that only AM can make (S1)

## Still guessed

- size and band
- feed arrangement
- mounting
- **Plausible, not from evidence:** the whole shape: ground plate, center post, air-gap patch and a floating probe pin through a clearance hole
- **Plausible, not from evidence:** every dimension (sized from 55 per plate)
- **Plausible, not from evidence:** operating band (about 6 GHz assumed)

## Model and FT-1

- Bounding box 34.0 × 34.0 × 8.5 mm, volume 2.3 cm³ (6.2 g in AlSi10Mg by handbook density; 6.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.29 (up axis z, height 8.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.745 (up axis z, height 8.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.441 (up axis x, height 34.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole antenna full size (34 x 34 x 8.5 mm) on the T3 plate

## Printing it on FT-1

At about 34 x 34 x 8.5 mm with the feed pin (est.) the antenna fits the T3 plate at full size in AlSi10Mg, one of the two alloys Fleet
uses, so FT-1 can print it as designed. The 24 mm patch overhangs the 3 mm post by 10 mm on every side and needs
supports (or a lattice under the patch); the floating feed pin must keep its clearance to the ground hole.
