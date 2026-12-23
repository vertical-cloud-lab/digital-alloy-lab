# Airbus A350 XWB pylon bracket (Arconic, Ti-6Al-4V LPBF; pocketed foot and triangular leg): reconstruction

A small non-load-bearing titanium bracket on the A350 XWB engine pylon (the wing-to-engine junction): a pocketed foot bolted to the pylon's machined web and a triangular leg with three holes for the equipment it carries. Printed by Arconic in Austin, Texas (laser powder bed, then machined) and installed on a series-production A350 XWB in September 2017, the first titanium printed part on a production Airbus (S1, S10).

Catalog row `a350-xwb-pylon-bracket-arconic` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity C**: shape from Airbus's two installation photos (S9), which S10 captions as the printed bracket; scale from the installer's gloved hand and the socket on the bolt, which agree within 10 % (0.32 and 0.29 mm/px; a collar fastener suggests 0.21), so +-30 %. Stated: Ti-6Al-4V, laser powder bed then machined, non-load-bearing, in the pylon (S10, S1). Scaled: foot length and width, pocket split, rim and leg thickness, leg height and hole positions. Estimated: foot height, pocket floor and fastener hole sizes. That the triangular leg in photo 2 belongs to the bracket in photo 1 is our reading of the two photos.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`a350-xwb-pylon-bracket-arconic.step`](a350-xwb-pylon-bracket-arconic.step), [`a350-xwb-pylon-bracket-arconic.stl`](a350-xwb-pylon-bracket-arconic.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [First titanium 3D-printed part installed into serial production aircraft](https://airbus.com/en/newsroom/press-releases/2017-09-first-titanium-3d-printed-part-installed-into-serial-production) (Airbus, 2017-09-13) | copyrighted, cited only | the bracket is part of the A350 XWB pylon (the wing-to-engine junction); first titanium printed part on a series-production Airbus |
| S2 | [Arconic and Airbus achieve 3D printing first (via search summary)](https://arconic.com/-/arconic-and-airbus-achieve-3d-printing-first) (Arconic, 2017-09) | copyrighted, cited only | context and stated facts only |
| S3 | [Pioneering bionic 3D printing](https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing) (Airbus, 2016-03-03) | copyrighted, cited only | context only |
| S9 | [ALM Bracket Assembly 1 and 2 (Airbus press photos, F. Lancelot / master films), as reproduced by 3D Printing Industry](https://3dprintingindustry.com/news/airbus-installs-first-3d-printed-titanium-bracket-production-a350-aircraft-121212/) (Airbus, 2017-09) | copyrighted, cited only (copies in the private vendor cache, not committed) | photo 1: an installer tightens the bracket's bolt with a socket wrench (pocketed foot, bolt and collar fastener, upright leg along one edge seen edge-on); photo 2: the triangular upright leg with three small holes, standing on the pylon flange beside the pocket with the nut |
| S10 | [Arconic 3D prints part for Airbus production aircraft](https://aerospacemanufacturinganddesign.com/article/arconic-3d-prints-part-for-airbus-production-aircraft) (Aerospace Manufacturing and Design, 2017-09) | copyrighted, cited only | a non-load-bearing component in the engine pylon; Ti-6Al-4V by laser powder bed, then machined; printed at Arconic's Austin, Texas facility; its photo 1 is the installation photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S9 photo 1 shows the installer tightening the bracket's bolt: a pocketed foot (a bolt pocket and a collar-fastener
   pocket split by a cross rib) with a thin upright leg along one edge, seen edge-on. S10 captions this photo as the
   printed bracket. Photo 2 shows the leg face-on: a right triangle with three small holes near its tall end.
2. Scale in photo 1: the gloved palm (about 95 mm over about 300 px) gives 0.32 mm/px and the 3/8 in drive socket
   (about 23 mm over 84 px) 0.29; the collar fastener suggests 0.21. The mean, 0.27 mm/px (+-30 %), is used.
3. The foot is 420 x 190 px (113 x 51 mm), with the bolt pocket taking 0.56 of the length and 3 mm rims. The leg's
   height is 0.43 of its length (photo 2), so about 49 mm; its three 4.5 mm holes are placed from photo 2.
4. Foot height, pocket floors and the fastener holes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `foot_len` | 113.4 mm | S9 photo 1, foot about 420 px long; scale from the glove and the socket — sets the scale | +-30 % |
| `foot_w` | 51.3 mm | S9 photo 1, foot 150-230 px wide (tapered; mean used) | +-30 % |
| `foot_h` | 8 mm | est.: rim height of the pocketed foot (the rims read 3-4 mm wide in photo 1) | +-3 mm |
| `floor_t` | 3 mm | est.: pocket floor under the fasteners | +-1 mm |
| `rim_t` | 3.24 mm | S9 photo 1, pocket rims about 12 px | +-1 mm |
| `pocket1_frac` | 0.56 ratio | S9 photo 1, bolt pocket 235 of 420 px | +-0.05 |
| `bolt_hole` | 9.7 mm | est.: 3/8 in bolt clearance (the socket hides the bolt) | +-2 mm |
| `collar_hole` | 9.7 mm | est.: same size for the collar fastener | +-2 mm |
| `web_t` | 2.7 mm | S9 photo 1, the upright leg's edge about 10 px | +-1 mm |
| `web_h` | 48.762 mm | S9 photo 2, leg height 0.43 of its length (270 of 630 px) | +-30 % |
| `web_land` | 8.96825 mm | S9 photo 2, the leg's low end about 50 px tall | +-30 % |
| `web_hole` | 4.48413 mm | S9 photo 2, three holes about 25 px across | +-1 mm |

## What the evidence pins down

- the topology: an angle bracket with a two-pocket foot (one bolt, one collar fastener) and a thin triangular upright leg with three small holes near its tall end (S9)
- size about 113 x 51 mm foot and a 49 mm leg (+-30 %)

## Still guessed

- absolute scale (+-30 %)
- foot height, pocket depth, fastener sizes
- what attaches to the leg's three holes (a harness or pipe clamp, est.)
- whether the leg and the foot in the two photos are one part
- **Plausible, not from evidence:** the foot height (8 mm) and the 3 mm pocket floors
- **Plausible, not from evidence:** the 9.7 mm fastener holes (hidden by the socket and collar)
- **Plausible, not from evidence:** the leg standing along the full foot length

## Model and FT-1

- Bounding box 113.4 × 51.3 × 56.8 mm, volume 31.4 cm³ (139.2 g in Ti-6Al-4V by handbook density; 83.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.292x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.214 (up axis y, height 51.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.292 (up axis y, height 51.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.174 (up axis z, height 56.76 mm)
- Fine features: none flagged
- Full-size section that fits: the foot's bolt pocket with the leg root, an 11 mm-tall slice about 63 x 51 mm, at full size on T3

## Printing it on FT-1

At about 113 x 51 x 57 mm the bracket lies on the T3 plate's footprint but is far taller than its 11 mm builds.
Print the foot alone (113 x 51 x 8 mm, two pockets and holes) at full size on T3 (it just fits the 47 mm usable width
at 0.9x, or turned on the diagonal), or the leg lying flat (113 x 57 x 2.7 mm) with its three 4.5 mm holes, which
tests a thin titanium-like web. AlSi10Mg is a shape check only; the real part is Ti-6Al-4V.
