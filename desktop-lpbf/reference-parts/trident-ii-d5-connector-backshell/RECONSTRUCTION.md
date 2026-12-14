# Trident II D5 connector backshell (rectangular hood with cable spout, from Lockheed Martin's press photo): reconstruction

Protects the cable connectors inside the Trident II D5 fleet ballistic missile: a small aluminum hood that bolts over the rear of a rectangular connector through the connector's two mounting holes and leads the wire bundle out through a round spout. In March 2016 it was the first additively manufactured part to fly on the missile (three test flights), designed and made in about half the usual time (S1).

Catalog row `trident-ii-d5-connector-backshell` in [`../catalog.md`](../catalog.md). Process Metal powder-bed AM, material Aluminum alloy (AlSi10Mg stand-in). **Fidelity C**: shape and proportions read from Lockheed Martin's press photo of the printed part (S3), scaled from the stated 'about an inch across' (S1), taken as the ear-to-ear length (+-20 %). Stated: the 1 in size and the aluminum alloy. Scaled from S3: hood length, hole pitch and size, hood height, spout size and height (+-25-30 %). Estimated: the depth (read from a foreshortened top face, +-35 %), the 1 mm wall and the open underside (the inside is not visible).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`trident-ii-d5-connector-backshell.step`](trident-ii-d5-connector-backshell.step), [`trident-ii-d5-connector-backshell.stl`](trident-ii-d5-connector-backshell.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Big Time Savings on Small Part: First 3-D printed component flies on U.S. Navy's Trident II D5 missile](https://news.lockheedmartin.com/2016-03-18-Big-Time-Savings-on-Small-Part-First-3-D-printed-Component-Flies-on-U-S-Navys-Trident-II-D5-Missile) (Lockheed Martin, 2016-03-18) | copyrighted, cited only | text: 'measures about an inch across', aluminum alloy, protects cable connectors in the missile, flew on three test flights in March 2016 |
| S3 | [Press photo FBM-3D-Backshell-Composite-pr-large.jpg (printed backshell beside the connector it covers)](https://filecache.mediaroom.com/mr5mr_lockheedmartin/177494/FBM-3D-Backshell-Composite-pr-large.jpg) (Lockheed Martin, 2016-03-18) | copyrighted, cited only (copy in the private vendor cache, not committed) | the shape: a rectangular hood on a flat base with one mounting ear and hole at each end, and a round cable spout centered on top; the connector beside it is a rectangular two-row connector with a colored-wire pigtail. All proportions are read from this photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3 (Lockheed Martin's press photo) shows the printed backshell in a 3/4 view beside a rectangular connector with
   a colored-wire pigtail: a rectangular hood on a flat base with a mounting ear and hole at each end and a round
   cable spout centered on top. This replaces the earlier circular-backshell guess.
2. Lengths along the long axis are read as ratios of the ear-to-ear length (142 px): hood 0.745, hole pitch 0.835,
   hole 0.068, spout outside diameter 0.218, bore 0.15. Heights (hood 0.30, ear 0.097, spout 0.18) are corrected for
   an estimated 25 deg camera elevation; the depth (0.31) comes from the foreshortened top face and is the weakest.
3. The scale comes from S1's 'about an inch across', taken as the ear-to-ear length: 25.4 mm (+-20 %).
4. The interior is not visible: the hood is drawn hollow with a 1 mm wall and open underneath, where the
   connector's rear and wire terminations sit, and the spout bore runs into the cavity.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_len` | 25.4 mm | S1 'about an inch across' (stated), taken as the ear-to-ear length — sets the scale: 142 px in S3, so about 0.18 mm/px | +-20 % |
| `hood_len` | 18.923 mm | S3, hood 0.745 of the ear-to-ear length (106 of 142 px) | +-25 % |
| `hole_pitch` | 21.209 mm | S3, mounting-hole centers 0.835 of the overall length (118 of 142 px) | +-25 % |
| `hole_dia` | 1.7272 mm | S3, hole about 9-10 px across (0.068 of the overall length) | +-0.5 mm |
| `depth` | 7.874 mm | S3, hood and base depth read from the top face (foreshortened) | +-35 % |
| `base_t` | 2.4638 mm | S3, ear front face 12.5 px tall, corrected for the camera elevation | +-30 % |
| `hood_h` | 7.62 mm | S3, hood front face 39 px tall at the ends, corrected for the camera elevation | +-25 % |
| `spout_od` | 5.5372 mm | S3, spout rim ellipse 31 px wide | +-25 % |
| `spout_h` | 4.572 mm | S3, spout 23 px above the hood top, corrected for the camera elevation | +-30 % |
| `spout_bore` | 3.81 mm | S3, inner rim ellipse 21-22 px wide | +-30 % |
| `wall` | 1 mm | est.: plausible hood wall for a small printed aluminum backshell, not visible in S3 | +-0.4 mm |
| `edge_r` | 1 mm | S3, the hood's top edges and corners are visibly rounded (radius est.) | +-0.5 mm |

## What the evidence pins down

- the topology: a rectangular hood on a flat two-ear base with a through hole in each ear and one round cable spout centered on top, i.e. a hood for a rectangular (D-style) connector, not a circular-connector backshell as the earlier version assumed
- length to height to spout proportions (S3, +-10 % on the ratios)
- absolute size: about 25 x 8 x 12 mm (S1 plus S3)

## Still guessed

- which dimension 'about an inch across' refers to (if it is the hood alone, the part is about 34 mm long)
- the depth, wall thickness, interior, thread or potting features
- the connector size and series (the photo shows a two-row rectangular connector with a colored-wire pigtail, consistent with a micro-D, but S1 does not name it)
- **Plausible, not from evidence:** the hollow interior: a 1 mm wall and an underside open to the connector's rear (not visible in S3)
- **Plausible, not from evidence:** the spout bore running straight into the hood cavity
- **Plausible, not from evidence:** edge radii

## Model and FT-1

- Bounding box 25.4 × 7.9 × 12.2 mm, volume 0.6 cm³ (None g in Aluminum alloy (AlSi10Mg stand-in) by handbook density; 1.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.4 (up axis y, height 7.87 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.4 (up axis y, height 7.87 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.815 (up axis y, height 7.87 mm)
- Fine features: none flagged
- Full-size section that fits: the whole backshell at full size: about 25 x 8 x 12 mm, upright on the D40 plate or on its back on T3

## Printing it on FT-1

At about 25.4 x 7.9 x 12.2 mm the whole backshell fits FT-1 at full size: upright (spout up) on the D40 plate within
its 15 mm build height, or lying on its back on the T3 plate (7.9 mm tall). Printed upright, the open underside sits on
the plate and the hood roof bridges about 6 mm over the cavity, which may need a support or a 45 deg chamfered roof;
lying on its back, the cavity is open sideways and the spout prints horizontally. The 1 mm wall and 1.7 mm holes are
well above FT-1's limits. AlSi10Mg is close to the real part's aluminum alloy.
