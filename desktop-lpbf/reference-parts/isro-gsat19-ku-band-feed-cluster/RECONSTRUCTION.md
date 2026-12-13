# ISRO GSAT-19 'North West Feed Cluster' (2x2 antenna feed cluster, one-piece LPBF aluminum, Wipro 3D / EOS, 2017): reconstruction

A cluster of four antenna feed horns, printed as one aluminum part, that illuminates the reflector of the GSAT-19 communication satellite's antenna (S1). Designed by ISRO and printed by Wipro 3D on an EOS machine, it replaced a multi-part assembly and launched on GSAT-19 on 5 June 2017 (S2).

Catalog row `isro-gsat19-ku-band-feed-cluster` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: only the height (320 mm), the 2 mm wall and the 2x2 cluster arrangement are public (S1, S2); horn size, spacing, the waveguide stems and the flange are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`isro-gsat19-ku-band-feed-cluster.step`](isro-gsat19-ku-band-feed-cluster.step), [`isro-gsat19-ku-band-feed-cluster.stl`](isro-gsat19-ku-band-feed-cluster.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [All you need to know about the country's first 3D printed functional component](https://businesstoday.in/technology/news/all-you-need-to-know-about-the-country-first-3d-printed-functional-component-wipro-isro-gsat-19/story/259887.html) (Business Today (India), 2017-09-07) | copyrighted, cited only | 'Feed Cluster', aluminum, 320 mm tall, 2 mm wall, EOS printer, flying on GSAT-19 |
| S2 | [3D printed components rocket with Indian satellite launch](https://3dprintingindustry.com/news/isro-uses-3d-printed-antenna-feed-on-gsat-19-satellite-120833/) (3D Printing Industry, 2017-09-04) | copyrighted, cited only | 'North West Feed Cluster', aluminum, Wipro with EOS, GSAT-19 launched 5 June 2017; SAC photos |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Height 320 mm and wall 2 mm are stated (S1); the name gives a 2x2 cluster (S2).
2. Horns are drawn as smooth cones, 60 mm aperture over a 150 mm flare from an 18 mm circular waveguide, sized for
   Ku-band at about 12 GHz (est.), packed at a 63 mm pitch so the outer walls merge.
3. Straight 22 mm OD stems join the horns to a 136 mm square, 8 mm thick rear flange with four bolt holes (est.),
   which brings the total to the stated 320 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 320 mm | S1 (stated) | +-1 mm |
| `wall` | 2 mm | S1 (stated) | +-0.2 mm |
| `aperture_id` | 60 mm | est.: about 2.4 wavelengths at 12 GHz, typical of a multi-beam Ku-band feed horn | +-15 mm |
| `throat_id` | 18 mm | est.: circular waveguide just above cutoff for Ku-band (WC75-class) | +-3 mm |
| `horn_len` | 150 mm | est.: flare length | +-40 mm |
| `pitch` | 63 mm | est.: horns packed so their outer walls merge (aperture OD 64 mm) | +-10 mm |
| `flange_side` | 136 mm | est.: square rear mounting flange spanning the 2x2 stems | +-20 mm |
| `flange_t` | 8 mm | est.: rear flange thickness | +-3 mm |

## What the evidence pins down

- overall height 320 mm and the 2 mm wall (S1)
- one aluminum piece holding four feeds (S1, S2)

## Still guessed

- horn aperture and flare profile
- how the feeds are combined or bent behind the cluster
- mounting interface
- **Plausible, not from evidence:** four smooth conical horns (real feeds may be corrugated or multimode)
- **Plausible, not from evidence:** circular waveguide stems to a common rear flange
- **Plausible, not from evidence:** Ku-band sizing: the sources do not name the band
- **Plausible, not from evidence:** AlSi10Mg: the sources say aluminum

## Model and FT-1

- Bounding box 136.0 × 136.0 × 320.0 mm, volume 375.1 cm³ (1001.4 g in AlSi10Mg by handbook density; 1001.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.103x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0809 (up axis x, height 136.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.103 (up axis x, height 136.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0601 (up axis x, height 136.0 mm)
- Fine features: smallest wall 0.207 mm at 0.103 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one full-size horn mouth ring (64 mm OD) is too big; print a 0.3x model of the cluster (41 x 41 x 96 mm) lying down, or a full-size 11 mm slice through two horn walls on the T3 plate

## Printing it on FT-1

The 2 mm walls are well within FT-1's range at full size. A full-size 11 mm tall slice of the aperture plane
(about 128 x 64 mm) is a little wider than the T3 plate's 108 mm usable length, so take a 2-horn slice (about
64 x 128 mm turned) or print the cluster at 0.3x. Thin conical walls over 45 deg from vertical need supports.
