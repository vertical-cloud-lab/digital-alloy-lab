# Fleet Space Alpha satellite RF patch antenna (LPBF AlSi10Mg / Al6061-RAM2, DMP Flex 350, 2022): reconstruction

One of up to 64 printed aluminum patch antennas in the communication array of each Fleet Space Alpha smallsat, the company's planned IoT constellation. 3D Systems developed the print processes for AlSi10Mg and Al6061-RAM2 on a DMP Flex 350, printing 55 antennas per build, and took the design to small-batch production in three weeks (S1).

Catalog row `fleet-space-alpha-printed-patch-antenna` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: The face (a square tile with a four-tier stepped cavity and a center feed hole) and its proportions come from 3D Systems' photo, and the 8 x 8 panel from Fleet's mock-up photo (S1); the size is scaled from a person beside the mock-up (about +-20 %) and the cavity depth from an assumed wall angle, so the absolute size is still an estimate. No dimension or band is published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fleet-space-alpha-printed-patch-antenna.step`](fleet-space-alpha-printed-patch-antenna.step), [`fleet-space-alpha-printed-patch-antenna.stl`](fleet-space-alpha-printed-patch-antenna.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D Systems and Fleet Space partner to 3D print patch antennas for satellites](https://3dprintingindustry.com/news/3d-systems-and-fleet-space-partner-to-3d-print-patch-antennas-for-satellites-212708/) (3D Printing Industry, 2022-07-22) | copyrighted, cited only (photos used for proportions, copies in the private cache) | alloys, DMP Flex 350, 55 per build, up to 64 per satellite; geometry only possible by AM; 3D Systems' photo of one antenna's face (stepped square cavity, center hole) and Fleet Space's photo of the Alpha mock-up (8 x 8 panel of these tiles, two people beside it) |
| S2 | [Constellation of world's first fully 3D printed smallsats to be developed and launched by Fleet Space](https://satnews.com/2021/12/03/constellation-of-worlds-first-fully-3d-printed-smallsats-to-be-developed-launched-by-fleet-space/) (SatNews, 2021-12-03) | copyrighted, cited only | Alpha program context |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 carries 3D Systems' photo of one antenna's face: a square tile with a narrow rim and a cavity of four nested
   square tiers, each a steep wall and a flat tread, with a small hole at the center. Ratios to the 648 px face:
   opening 0.95, tiers 0.61, 0.40 and 0.20, hole 0.035. The far walls look wider than the near ones, so the tiers step
   down into the face (a recess), not up.
2. Fleet's photo of the Alpha mock-up (also on S1's page) shows 64 such tiles in an 8 x 8 panel. The man beside it
   gives about 1.8 mm/px (head and shoulders), so the panel is about 0.42 m and a tile about 52 mm; drawn at 50 mm
   (est.). Standing on edge, 11 x 5 of them fill the 275 mm DMP Flex 350 plate, matching S1's 55 per build.
3. The photo shows each tier's steep wall in plan; drawn at 60 deg (est.), the cavity is 13.0 mm deep and the tile
   15.0 mm thick with a 2 mm floor.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `side` | 50 mm | est.: S1 mock-up photo, 8 x 8 tiles on a panel about 230 px across, scaled by the man beside it (head about 85 px for 15 cm, shoulders 255 px for 46 cm: about 1.8 mm/px), so about 52 mm a tile; also fits 55 per build standing on edge, 11 x 5 on the 275 mm plate | +-10 mm |
| `aperture` | 47.5 mm | S1 3D Systems photo: cavity opening 616 px of the 648 px face (ratio), scaled to the estimated side | +-3 % |
| `tier2` | 30.5 mm | S1 3D Systems photo: second square 395 px (ratio) | +-3 % |
| `tier3` | 20.1 mm | S1 3D Systems photo: third square 260 px (ratio) | +-3 % |
| `tier4` | 9.9 mm | S1 3D Systems photo: innermost square 128 px (ratio) | +-5 % |
| `feed_hole` | 1.8 mm | S1 3D Systems photo: center hole 23 px (ratio); probe feed from the back | +-0.4 mm |
| `walls` | 3.2 mm | S1 3D Systems photo: steep (layer-striated) strip of the outer tier, 33 px on the left side and 50 px on the top side (the tilt of the camera), mean 41 px; inner tiers 20, 13 and 23 px | +-30 % |
| `wall_angle` | 60 deg | est.: steep walls drawn at 60 deg from the face; sets the depth, which the photo does not show | +-15 |
| `floor` | 2 mm | est.: floor under the innermost recess | +-1 mm |

## What the evidence pins down

- printed in AlSi10Mg or Al6061-RAM2 on a DMP Flex 350, 55 per build, up to 64 per satellite (S1)
- the face: square tile, narrow rim, four nested square tiers with a center feed hole (S1 3D Systems photo, proportions within a few percent)
- an 8 x 8 panel of these tiles on the Alpha mock-up (S1)
- a geometry that only AM can make (S1)

## Still guessed

- absolute size and depth
- band
- back face, connector and mounting
- **Plausible, not from evidence:** the size (about 50 mm square, from a person in the mock-up photo)
- **Plausible, not from evidence:** the cavity depth (steep walls drawn at 60 deg; one top-down photo cannot show depth)
- **Plausible, not from evidence:** a recessed cavity rather than a raised pyramid (read from the parallax of the walls in the photo)
- **Plausible, not from evidence:** the back face (not shown; drawn flat)
- **Plausible, not from evidence:** operating band (not published)

## Model and FT-1

- Bounding box 50.0 × 50.0 × 15.0 mm, volume 23.5 cm³ (62.8 g in AlSi10Mg by handbook density; 62.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.735x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.735 (up axis z, height 14.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.506 (up axis z, height 14.96 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.3 (up axis x, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 25 mm strip through the center (50 x 25 mm), the face side 11 mm deep, on the T3 plate

## Printing it on FT-1

At about 50 x 50 x 15 mm (est.) the tile is wider than the T3 plate's usable 47 mm and thicker than its 11 mm
builds. A full-size option is a 25 mm strip through the center, cut 11 mm deep from the face: it shows the rim, the
tiers and the feed hole in profile. Printed face-up, the 60 deg walls need no supports.
