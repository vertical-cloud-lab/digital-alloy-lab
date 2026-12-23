# GE F110 sump cover, cobalt-chrome L-PBF (Pacer Edge Phase 1a): reconstruction

Cover (cap) on a bearing sump of the F110 engine (F-16, F-15) in the oil lubrication system: it has to be durable and seal (S4). The first Pacer Edge part: GE printed it in cobalt-chrome on a Concept Laser M2 in place of an aluminum casting with long lead times, and the Air Force approved it through airworthiness in 2021; it flies on F-16s (S1-S4).

Catalog row `ge-f110-sump-cover` in [`../catalog.md`](../catalog.md). Process LPBF, material CoCr. **Fidelity D**: the shape (cup, rim lugs, central cone standing proud of the rim, groove round its base) is read from GE's captioned photo of the printed cover (S4, S5) and checked against a US Air Force photo of a sectioned sample with the same engraved marking (S3); no dimension is published, so the size is an estimate (about +-20 %) and the hidden walls are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-f110-sump-cover.step`](ge-f110-sump-cover.step), [`ge-f110-sump-cover.stl`](ge-f110-sump-cover.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [First critical jet engine part made with metal 3D printing receives Air Force approval](https://3dprint.com/282283/first-critical-jet-engine-part-made-with-metal-3d-printing-receives-air-force-approval/) (3DPrint.com, 2021-06-09) | copyrighted (cited only) | cobalt-chrome on Concept Laser M2; Air Force approval in 2021 |
| S2 | [Accelerating additive: GE 3D-printed metal part receives Air Force airworthiness qualification](https://www.geaerospace.com/news/articles/manufacturing-technology/accelerating-additive-ge-3d-printed-metal-part-receives-air-force) (GE Aerospace, 2021-06-09) | copyrighted (cited only) | Engineering Change Proposal approval; first metal AM engine part qualified by a US DoD entity |
| S3 | [RSO, Propulsion partnership yields results (AFLCMC Public Affairs, on dla.mil)](https://www.dla.mil/About-DLA/News/News-Article-View/Article/2841785/rso-propulsion-partnership-yields-results/) (Defense Logistics Agency / AFLCMC, 2021-11-12) | US government work, public domain (photo 211112-F-ZU869-0002 committed) | Pacer Edge with GE; the F110 sump pump cover approved through airworthiness in 2021 and flying on F-16s; photo 211112-F-ZU869-0002 of printed parts, among them a sectioned sump cover |
| S4 | [Sump it up: GE teams up with US Air Force to 3D print parts for fighter planes](https://www.ge.com/news/reports/sump-it-up-ge-teams-up-with-us-air-force-to-3d-print-parts-for-fighter-planes) (GE Reports, 2020) | copyrighted (cited only; photo GEADPR035a not committed) | 'the sump cover is basically a cap' in the oil lubrication system, conventionally cast from aluminum, printed in cobalt-chrome on a Concept Laser M2; photo of the printed cover on its build plate |
| S5 | [U.S. Air Force, GE collaborate on parts certification, produce 3D printed F110 sump cover](https://3dprint.com/267470/u-s-air-force-ge-collaborate-parts-certification-produce-3d-printed-f110-sump-cover/) (3DPrint.com, 2020) | copyrighted (cited only) | caption identifying photo GEADPR035 as the cobalt-chrome F110 sump cover |

Committed reference images (public domain or openly licensed only):

- [`ref-dla-211112-F-ZU869-0002-sectioned-sample.jpg`](ref-dla-211112-F-ZU869-0002-sectioned-sample.jpg): S3 photo 211112-F-ZU869-0002: a sectioned printed F110 sump cover (back) with two printed links engraved NOT FOR FLIGHT, SAMPLE ONLY; identified by its shape and engraved marking matching S4's captioned photo (S3; U.S. Air Force photo, public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S5's caption identifies GE photo GEADPR035 (S4) as the printed cobalt-chrome F110 sump cover. It shows the
   cover on its build plate, open side up: a cup with four raised lugs on the rim, a tall cone inside with a
   textured groove round its base, an engraved marking (7LNE5 SER FT.A00..) on the rim, and a scalloped support
   ring at the base.
2. S3's US Air Force photo 211112-F-ZU869-0002 shows a sectioned half of the same design (rim lugs, cone, the same
   7LNE5 / S/N FT.A00.. marking) lying on its cut face; there the cone tip sits in front of the rim, so it stands
   proud of the rim plane, as S4 suggests.
3. From S4 (camera about 42 deg above the rim, 935 px rim): height 0.24 D, depth to the floor 0.21 D, rim 0.059 D
   wide, cone base 0.64 D across with its apex 0.20 D above the rim, lugs 0.13 D long and 0.05 D tall.
4. D = 180 mm is an estimate bounded by the M2's 250 mm plate (the cover spans about 0.8 of the visible plate).
5. One revolved section (floor, wall, lip, cone hollow from below) plus four lug sectors on the rim.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rim_od` | 180 mm | estimate: no dimension is published. S4's cover spans about 0.8 of the visible width of its build plate and the M2's plate is 250 mm square, so at most about 210 mm; the engraved marking's character pitch (if 2-2.5 mm characters) gives 160-205 mm | +-20 % |
| `height` | 43.2 mm | S4, outer wall about 210 px tall at the front of a 935 px rim (0.24-0.27 of the rim diameter after the 42 deg view correction, less the support ring) | +-15 % |
| `depth` | 37.8 mm | S4, back inner wall about 150 px from the rim to the floor groove, 0.21 of the rim diameter after the view correction | +-15 % |
| `wall` | 5 mm | plausible for a part replacing an aluminum casting, not published | unknown |
| `floor` | 5.4 mm | height less depth | +-50 % |
| `lip_w` | 10.62 mm | S4, flat rim about 55 px wide at the side (no foreshortening there) | +-25 % |
| `lip_h` | 6 mm | S4, inner rim chamfer band (est.) | +-3 mm |
| `lug_count` | 4 count | S4, four raised lugs visible on the rim; S3's half section shows three to four on its half, so there may be more hidden | +-2 |
| `lug_len` | 23.4 mm | S4, lugs about 120 px long round the rim | +-25 % |
| `lug_h` | 9 mm | S4, lugs stand about 40 px proud (after the view correction) | +-30 % |
| `cone_base_r` | 57.6 mm | S4, cone base about 600 px across inside the 935 px rim | +-10 % |
| `cone_above_rim` | 36 mm | S4 (apex about 170 px above the rim ellipse's center) and S3 (apex in front of the rim ends on the table): the apex stands proud of the rim | +-50 % |
| `groove_w` | 5.4 mm | S4, textured groove round the cone base, about 30 px | +-40 % |
| `groove_d` | 2 mm | S4, shallow (est.) | +-1.5 mm |

## What the evidence pins down

- a cap: a round cup whose rim carries raised lugs, with a tall cone inside whose tip stands proud of the rim and a groove round its base (S4 photo, S3 sectioned sample)
- cobalt-chrome on a Concept Laser M2, printed open side up on the plate (S1, S4)
- it replaced an aluminum casting (S4) and was approved through airworthiness in 2021 (S2, S3)

## Still guessed

- every absolute dimension (no scale in either photo)
- how it is held (no bolt holes are seen; the lugs may be bayonet or anti-rotation lugs)
- the row of small holes or dimples along the rim in S3's section
- the support ring of scallops at the base in S4 is taken as build support
- **Plausible, not from evidence:** 5 mm walls and floor, and a cone hollow from below (uniform walls, as in the aluminum casting it replaced); the outside of the floor is not seen in any photo
- **Plausible, not from evidence:** the 180 mm size
- **Plausible, not from evidence:** lug angles and count (four seen in S4)
- **Plausible, not from evidence:** a 6 mm deep rim lip

## Model and FT-1

- Bounding box 180.2 × 180.3 × 80.4 mm, volume 291.6 cm³ (2420.0 g in CoCr by handbook density; 778.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.189x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.139 (up axis z, height 79.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.189 (up axis z, height 79.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.116 (up axis z, height 79.2 mm)
- Fine features: smallest channel/hole 0 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0 mm at 0.189 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 40 mm wide arc of the rim with one lug and the wall, cut to 11 mm tall (T3), or the top 15 mm of the cone at full size on the D40 plate (about 24 mm across)

## Printing it on FT-1

At about 180 x 180 x 77 mm (estimated) the cover is far too big for FT-1 whole; the best whole-part scale is about
0.2 on the D40 plate. Full-size features that test the process: the rim with a lug (a 5-10 mm wall with a proud
block), and the cone tip (a steep 38 deg half-angle cone, printed tip-up as GE did). GE printed it open side up on
a scalloped support ring. CoCr is not an FT-1 alloy yet; 316L stands in for geometry.
