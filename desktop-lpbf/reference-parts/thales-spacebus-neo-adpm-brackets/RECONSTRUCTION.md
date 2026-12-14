# Spacebus Neo ADPM ('mechanism') bracket, aluminum version (Thales Alenia Space / LISI Aerospace AM, LPBF AlSi7Mg0.6, 2019): reconstruction

Bracket that carries an antenna deployment and pointing mechanism (ADPM) on Thales Alenia Space's Spacebus Neo platform: the mechanism's rotary drive sits in the banded ring and its deployment arm bolts to the flange, while six tubular bosses screw to the satellite structure. Sixteen per platform (four aluminum, printed in series in AlSi7Mg0.6 by LISI Aerospace AM; twelve titanium), each with orientation angles and interfaces tailored to its position and connector fittings printed in (S1, S2). CNES, TAS and LISI used the same bracket as the first Scalmalloy demonstrator (S2).

Catalog row `thales-spacebus-neo-adpm-brackets` in [`../catalog.md`](../catalog.md). Process LPBF (LISI Aerospace Additive Manufacturing), material F357. **Fidelity C**: topology from the EUCASS 2019 paper's figures of the Spacebus Neo mechanism bracket (S2): banded ring with a bolted flange, six legs to six tubular bosses, connector tab; sizes scaled from the 250 mm EOS M290 plate in its Fig. 12 (+-5 % in plan); heights and the interface-plane tilt are estimates. Identifying this bracket as the ADPM bracket of S1 is our reading (S2 calls it a mechanism bracket with one cylindrical interface to the mechanism deployment arm).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`thales-spacebus-neo-adpm-brackets.step`](thales-spacebus-neo-adpm-brackets.step), [`thales-spacebus-neo-adpm-brackets.stl`](thales-spacebus-neo-adpm-brackets.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Thales Alenia Space takes 3D printing into series production (press release)](https://www.thalesgroup.com/en/news-centre/press-releases/thales-alenia-space-takes-3d-printing-series-production) (Thales Alenia Space / Thales Group, 2019-03-21) | copyrighted, cited only (read through the lab network 2026-12-13) | 16 ADPM brackets per Spacebus Neo (4 aluminum, 12 titanium); orientation angles and interfaces adjusted per position; connector and cable fittings printed in |
| S2 | [Additive manufacturing of Scalmalloy satellite parts (EUCASS 2019, DOI 10.13009/EUCASS2019-677)](https://www.eucass.eu/doi/EUCASS2019-0677.pdf) (CNES, Thales Alenia Space France, LISI Aerospace Additive Manufacturing, 2019) | copyrighted (authors), cited only (figures kept in the private cache) | Sec. 4.1 and Figs. 10-16: the Spacebus Neo mechanism bracket made in series in AlSi7Mg0.6 by LISI AM: six screwed interface points to the satellite structure, one large cylindrical interface to the mechanism deployment arm, post-machined interfaces, fits an EOS M290 (250 x 250 x 300 mm); Fig. 12 shows it on the M290 plate (scale), Fig. 10 the series with connector tabs, Figs. 14-15 the part |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 (EUCASS 2019) describes the Spacebus Neo mechanism bracket made in series by LISI AM in AlSi7Mg0.6: six screwed
   interface points to the satellite, one large cylindrical interface to the mechanism deployment arm, size within an
   EOS M290 (250 x 250 x 300 mm). Its Fig. 10 shows the series (banded rings on six legs, connector tabs), Fig. 12 the
   CAD on the M290 plate, Figs. 14-15 the printed part. S1's ADPM brackets (16 per platform, connector fittings
   integrated) match this description; the identification is ours.
2. Scale: the M290 plate (250 mm) spans Fig. 12's 365 px image, 0.685 mm/px.
3. Read off Fig. 12: flange 185 px OD and 145 px ID (127, 99 mm), bosses 30 px (21 mm) with 8 px bores (M5), and the
   plan positions of the six bosses relative to the ring center.
4. Heights are not visible in a plan view: the boss faces are placed on a plane 100 mm above the flange, tilted
   24 deg, so the part stays inside the M290's 300 mm height. Band height (55 mm) from Fig. 15's proportions.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 126.7 mm | S2 Fig. 12, ring flange 185 px across on the 250 mm plate | +-5 % |
| `flange_id` | 99.3 mm | S2 Fig. 12, 145 px | +-5 % |
| `flange_t` | 6 mm | est.: machined flange thickness | +-2 mm |
| `flange_holes` | 10 count | S2 Fig. 12, about ten small holes round the flange | +-2 |
| `flange_hole` | 3.4 mm | S2 Fig. 12, holes about 5 px (read as M3 clearance) | +-0.6 mm |
| `band_od` | 118 mm | S2 Figs. 12, 15: band just inside the flange rim | +-5 mm |
| `band_t` | 3 mm | est.: thin band wall with diamond windows (S2 Figs. 13-15) | +-1 mm |
| `band_h` | 55 mm | S2 Fig. 15, band height about 0.45 x its diameter | +-10 mm |
| `boss_od` | 20.6 mm | S2 Fig. 12, tubular bosses about 30 px across | +-10 % |
| `boss_hole` | 5.5 mm | S2 Fig. 12, boss bores about 8 px (read as M5 clearance) | +-1 mm |
| `boss_len` | 18 mm | est.: S2 Figs. 14-15, short tubular bosses | +-5 mm |
| `boss_plane_z` | 100 mm | est.: boss faces about 100 mm above the flange (part fits the 300 mm M290 height) | +-30 mm |
| `boss_plane_tilt` | 24 deg | est.: angle between the satellite interface plane and the flange (S1: varies with position) | +-15 deg |
| `leg_r0` | 5 mm | S2 Fig. 12, legs about 14 px wide at the bosses | +-1.5 mm |
| `leg_r1` | 3.5 mm | est.: legs thinning toward the band | +-1.5 mm |
| `tab_w` | 34 mm | S2 Fig. 10: connector tab with a rectangular window on top of the band | +-8 mm |

## What the evidence pins down

- six screwed interfaces to the satellite structure and one large cylindrical interface to the deployment arm, post-machined (S2 Sec. 4.1)
- ring about 127 mm across, bosses about 20 mm with M5-size bores, plan layout of the six bosses (S2 Fig. 12 on the 250 mm plate)
- fits an EOS M290 build volume, 250 x 250 x 300 mm (S2)
- AlSi7Mg0.6 for the aluminum series (S2)

## Still guessed

- heights and tilt
- flange thickness and hole count
- band wall thickness
- **Plausible, not from evidence:** the height of the bosses above the flange (100 mm) and the tilt of their plane (24 deg); S1 says the angles differ between positions
- **Plausible, not from evidence:** leg paths drawn straight from each boss to the two nearest band nodes
- **Plausible, not from evidence:** eight diamond windows of equal size (S2 shows two staggered rows)
- **Plausible, not from evidence:** the titanium versions (12 of 16) may differ in shape

## Model and FT-1

- Bounding box 192.2 × 215.1 × 111.0 mm, volume 147.9 cm³ (396.3 g in F357 by handbook density; 394.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.135x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0992 (up axis z, height 110.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.135 (up axis z, height 110.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0916 (up axis z, height 110.84 mm)
- Fine features: smallest channel/hole 0.46 mm at 0.135 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one tubular boss with its two leg roots (about 30 x 30 x 11 mm) or a 60 deg sector of the ring flange with two holes (about 65 x 30 x 11 mm) on the T3 plate

## Printing it on FT-1

At about 0.14 x 0.2 x 0.12 m the bracket is larger than FT-1's beds; it fits whole only at about 0.08x. Full-size
sections that fit: a ring sector with its flange holes and a diamond window (T3 plate, 11 mm slice) or a boss with
its leg roots (D40 plate). AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
