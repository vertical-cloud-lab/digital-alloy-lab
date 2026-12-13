# ISRO GSAT-19 'North West Feed Cluster' (four Ku-band horns with lattice, flanges and lugs; one-piece LPBF aluminum, Wipro 3D / EOS, 2017): reconstruction

A cluster of four Ku-band feed horns, printed as one aluminum part with its bracing lattice and mounting lugs, that illuminates the reflector of the GSAT-19 communication satellite's multibeam antenna; its flight assembly hangs the horns below a feed-network box (S2). Designed by ISRO's Space Applications Centre and printed by Wipro 3D on an EOS machine, it replaced a multi-part assembly and launched on GSAT-19 on 5 June 2017; SAC compared its pattern on ground and in orbit (S1, S2).

Catalog row `isro-gsat19-ku-band-feed-cluster` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: stated: the height (320 mm) and the 2 mm wall (S1), and the band (Ku, in the SAC caption, S2). Scaled: the horn profile (mouth about 107 mm, neck 40 mm), the flared flange heads, the pitch (mouths touching), the mid-height lugs and the X-braced lattice, read off SAC's photo of the printed cluster with the stated height as the scale (+-12-15 %; small, perspective image). Estimated: the internal throat, flange details, lug width and the bore near the neck.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`isro-gsat19-ku-band-feed-cluster.step`](isro-gsat19-ku-band-feed-cluster.step), [`isro-gsat19-ku-band-feed-cluster.stl`](isro-gsat19-ku-band-feed-cluster.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [All you need to know about the country's first 3D printed functional component](https://businesstoday.in/technology/news/all-you-need-to-know-about-the-country-first-3d-printed-functional-component-wipro-isro-gsat-19/story/259887.html) (Business Today (India), 2017-09-07) | copyrighted, cited only | 'Feed Cluster', aluminum, 320 mm tall, 2 mm wall, EOS printer, flying on GSAT-19 |
| S2 | [3D printed components rocket with Indian satellite launch](https://3dprintingindustry.com/news/isro-uses-3d-printed-antenna-feed-on-gsat-19-satellite-120833/) (3D Printing Industry, 2017-09-04) | copyrighted, cited only (SAC image via sac.gov.in; cached privately, not reused) | 'North West Feed Cluster', aluminum, Wipro with EOS, GSAT-19 launched 5 June 2017. Its SAC image, captioned '3D Printed Ku-band NW Feed cluster and final feed cluster assembly of GSAT-19 and IOT Performance Comparison', shows the printed cluster standing on its apertures (left) and the flight assembly (right) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Height 320 mm and wall 2 mm are stated (S1); the SAC caption names the band (Ku) (S2).
2. SAC's photo (S2, copyrighted, cached privately) shows the printed cluster standing on its mouths. The nearest horn
   spans 240 px from flange face to mouth, so 1.333 mm/px. Its outside diameter is read at six heights (mouth 80 px,
   then 78, 75, 70, 52 and a 30 px neck 260 mm up) and the flared head at the top (47 px).
3. The four mouths touch and merge, so the pitch is the mouth diameter less one wall (105 mm); bores follow the outside
   less the stated 2 mm wall up to the neck, then narrow to an estimated 18 mm Ku-band throat through the head.
4. Mid-height lugs (60 mm tall, 30 mm proud, triangular pockets) and three X-braces of 5 mm struts between each pair
   of adjacent horns are drawn as the photo shows them; their exact form is approximate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 320 mm | S1 (stated) | +-1 mm |
| `wall` | 2 mm | S1 (stated) | +-0.2 mm |
| `aperture_od` | 106.667 mm | S2 photo: nearest horn 80 px across at its mouth, scaled to the stated height | +-12 % |
| `od_z47` | 104 mm | S2 photo: 78 px across 47 mm above the mouth | +-12 % |
| `od_z87` | 100 mm | S2 photo: 75 px across 87 mm above the mouth | +-12 % |
| `od_z127` | 93.3333 mm | S2 photo: 70 px across 127 mm above the mouth | +-12 % |
| `od_z213` | 69.3333 mm | S2 photo: 52 px across 213 mm above the mouth | +-15 % |
| `neck_od` | 40 mm | S2 photo: narrowest, 30 px, 260 mm above the mouth | +-15 % |
| `neck_z` | 260 mm | S2 photo: neck 195 px above the mouth | +-8 mm |
| `flange_od` | 62.6667 mm | S2 photo: flared flange head 47 px across at the top | +-15 % |
| `flange_t` | 5 mm | est.: flange plate on top of the flared head | +-2 mm |
| `throat_id` | 18 mm | est.: circular waveguide just above cutoff for Ku band (WC75 class) at the flange; the photo shows only the outside | +-3 mm |
| `pitch` | 104.667 mm | S2 photo: the four mouths touch and merge into one wavy base; pitch = mouth OD less one wall so the bores keep a 2 mm web | +-12 % |
| `lug_z0` | 140 mm | S2 photo: boxy mounting lug with a triangular pocket on each horn's outer side, y = 160 | +-10 mm |
| `lug_h` | 60 mm | S2 photo: lug about 45 px tall | +-15 % |
| `lug_w` | 40 mm | est.: lug width (seen edge-on) | +-10 mm |
| `lug_out` | 30 mm | S2 photo: lug stands about 22 px proud of the horn wall | +-25 % |
| `pocket_d` | 12 mm | S2 photo: four dark pockets in each flared head, about 8-10 px | +-4 mm |
| `strut_d` | 5 mm | S2 photo: lattice struts about 3-4 px wide | +-1.5 mm |
| `x_levels` | 3 count | S2 photo: three X-braces stacked between adjacent horns from about 40 to 270 mm up | +-1 |

## What the evidence pins down

- overall height 320 mm and the 2 mm wall (S1)
- Ku band, four horns in one aluminum piece (S1, S2)
- the horns stand on their mouths, which touch and merge into one wavy base; each narrows to a neck under a flared flange head; boxy lugs with triangular pockets sit on the outer sides at mid-height; an X-braced lattice of thin struts ties adjacent horns (S2 photo)
- mouth about 107 mm across (4.1 wavelengths at 12 GHz), pitch about 105 mm (S2 photo scaled to S1)

## Still guessed

- the internal horn profile (smooth or corrugated; drawn smooth, following the outside)
- throat and flange interface
- exact lug and lattice geometry
- **Plausible, not from evidence:** the internal throat (18 mm circular waveguide) and how the bore narrows above the neck
- **Plausible, not from evidence:** the flared heads drawn hollow round a 2 mm throat tube, opened by four round pockets
- **Plausible, not from evidence:** flange plates with four M3 holes
- **Plausible, not from evidence:** lug pockets drawn as triangles through a solid box
- **Plausible, not from evidence:** three X-braces per side panel on all four sides (one panel is fully visible)
- **Plausible, not from evidence:** AlSi10Mg (S1 says aluminum)

## Model and FT-1

- Bounding box 232.9 × 232.9 × 320.0 mm, volume 1010.9 cm³ (2699.1 g in AlSi10Mg by handbook density; 2699.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0644x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0472 (up axis x, height 232.89 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0644 (up axis x, height 232.89 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0558 (up axis x, height 232.89 mm)
- Fine features: smallest wall 0.129 mm at 0.0644 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm slice through one horn's mouth (107 mm OD ring, 2 mm wall) on the T3 plate, or the neck and flange head (63 mm OD, 60 mm tall) at 0.25x on the D40 plate

## Printing it on FT-1

At about 212 x 212 x 320 mm the cluster is about 0.05x on FT-1 as a whole. The stated 2 mm walls are easy for FT-1 at
full size: an 11 mm tall ring cut from one horn mouth (107 mm OD) fits the T3 plate's 108 mm usable length only just,
so cut it to a 100 mm arc. The lattice struts (5 mm, est.) and lugs make a good 0.3x test of thin unsupported rods.
