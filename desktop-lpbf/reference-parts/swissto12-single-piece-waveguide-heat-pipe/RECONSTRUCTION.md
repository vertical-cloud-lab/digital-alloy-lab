# SWISSto12 monolithic waveguide assembly with integral heat pipe (US 12,294,161 B2 Figs. 4a-4c; WR-42 assumed): reconstruction

Satellite payload structure that routes RF waveguides between two pieces of equipment and keeps them at temperature: a heat pipe printed into the same piece carries heat from or to the guides, and links replace the brackets that normally hold a waveguide run.

Catalog row `swissto12-single-piece-waveguide-heat-pipe` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: topology and proportions now follow the patent's own embodiment, Figs. 4a-4c (S2; public-domain drawings): an inclined interface plate with a foot, windows and bolt holes; three S-bent waveguides and the grooved heat pipe; a compact bolted flange; links between them. The patent states no dimension and names no band, so the size rests on assuming WR-42 guides (S3), which scale Fig. 4a at 0.135 mm/px; every length is an estimate (+-25 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`swissto12-single-piece-waveguide-heat-pipe.step`](swissto12-single-piece-waveguide-heat-pipe.step), [`swissto12-single-piece-waveguide-heat-pipe.stl`](swissto12-single-piece-waveguide-heat-pipe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [US 12,294,161 B2: Arrangement of a waveguide assembly and its manufacturing process](https://patentsgazette.uspto.gov/week18/OG/html/1534-1/US12294161-20250506.html) (SWISSto12 SA (USPTO Official Gazette), 2025-05-06) | US patent (public domain drawings) | claims: waveguides, fixation interfaces, links (each joins the heat pipe to a waveguide or two waveguides) and a heat pipe that heats or cools the waveguides, one piece by 3D printing |
| S2 | [US 12,294,161 B2 full text and drawings (Google Patents)](https://patents.google.com/patent/US12294161B2/en) (SWISSto12 SA (USPTO), 2025-05-06) | US patent (public domain drawings) | Figs. 4a-4c (sheet 5): embodiment 310 with waveguides 312, links 314, heat pipe 316 (a hermetic enclosure with grooves or fins on its inner surface) and fixation interfaces 320; topology and proportions read from them; no dimensions or band stated anywhere in the text |
| S3 | [WR-42 rectangular waveguide (18-26.5 GHz): inner 10.668 x 4.318 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard (EIA WR-42), n/a) | standard dimensions (cited only) | assumed guide size; it sets the drawing's scale (the patent names no band) |

Committed reference images (public domain or openly licensed only):

- [`ref-us12294161-figs4a-4c.png`](ref-us12294161-figs4a-4c.png): sheet 5 of US 12,294,161 B2: Figs. 4a (side view), 4b and 4c (two perspective views) of embodiment 310 (S2; US patent drawing (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from the patent's embodiment 310 (S2 Figs. 4a-4c; claims in S1): a large interface plate (with a foot,
   two windows and bolt holes) and a compact bolted flange, joined by S-bent waveguides and a heat pipe whose grooved
   (star-shaped) bore shows at both interfaces; links tie guides to guides and guides to the pipe.
2. Scale (est.): the patent gives no size or band. The guides are taken as WR-42 (S3; 12.67 x 6.32 mm outside with
   1 mm walls); their narrow side spans about 47 px in the side view Fig. 4a, so 0.135 mm/px.
3. Read from Fig. 4a at that scale: plate 65.5 mm long at 59.7 deg, foot 17.7 mm at right angles, compact flange
   99 mm from the plate's top edge and 4 mm thick. Guide routes: the upper pair rises from the plate's top ports to
   an apex at 57.6 mm and falls to the flange's top row; the third guide and the pipe leave the plate's middle and
   level off into the flange's bottom row (2 x 2 cluster, as in Fig. 4c).
4. Widths across the plate and flange (48 mm), bolt holes (M3 clearance), windows, the 8 mm pipe with a 12-groove
   bore closed 1 mm short of each face, and the link rods are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wr_a` | 10.668 mm | S3 WR-42 inner width (assumed; the patent names no band) | assumed |
| `wr_b` | 4.318 mm | S3 WR-42 inner height (assumed) | assumed |
| `wall` | 1 mm | est.: printed guide wall | +-0.4 |
| `plate_angle` | 59.7 deg | S2 Fig. 4a: the large interface plate leans 59.7 deg from horizontal (side view, read) | +-3 |
| `plate_len` | 65.5 mm | S2 Fig. 4a, plate 485 px long in the side view | +-25 % (scale) |
| `plate_w` | 48 mm | S2 Fig. 4b: the two top ports take about 60 % of the plate's width (est.) | +-10 |
| `plate_t` | 2.5 mm | est.: plate thickness (about 15 px in Fig. 4a) | +-1 |
| `foot_len` | 17.7 mm | S2 Fig. 4a, foot 131 px long, at right angles to the plate | +-25 % (scale) |
| `flange_x` | 99.2 mm | S2 Fig. 4a, 735 px from the plate's top edge to the compact flange | +-25 % (scale) |
| `flange_t` | 4.1 mm | S2 Fig. 4a, compact flange 30 px thick | +-30 % |
| `flange_h` | 30 mm | S2 Fig. 4a/4c: the flange is about 164 px (22 mm) tall plus bolt lugs; drawn 30 mm with its holes clear of the 2 x 2 port cluster (est.) | +-6 |
| `flange_w` | 48 mm | S2 Fig. 4c: flange about 2.2 times as long as it is tall (est.) | +-10 |
| `hp_od` | 8 mm | est.: heat pipe outer diameter (about the guides' narrow side plus walls in Figs. 4b-4c) | +-3 |
| `hp_groove_r` | 3 mm | est.: grooved bore, 12 axial grooves between 2.5 and 3.0 mm radius (S1: grooves or fins on the inner surface; the star-shaped bore shows at both interfaces in Figs. 4b-4c) | +-0.5 |
| `bolt` | 3.4 mm | est.: M3 clearance holes in both interfaces (sizes not stated) | +-0.5 |
| `link` | 3 mm | est.: square link rods (S2 Figs. 4a-4c show links 314 between guides and the pipe) | +-1 |

## What the evidence pins down

- the elements and how they connect (S1 claim 1; S2 Figs. 4a-4c): waveguides between two fixation interfaces, a heat pipe with a grooved bore alongside them, links joining guide to guide and guide to pipe, all one printed piece
- the layout read from S2 Fig. 4a: the large plate leans about 60 deg, a foot at right angles at its bottom; the upper guides rise out of the plate and fall to the compact flange, the lower guide and the pipe rise and level off; at the flange the ports form a tight cluster (Fig. 4c)

## Still guessed

- every absolute size (no band or dimension in the patent)
- the number of guides (three drawn; Fig. 4b may show a fourth leaving the foot)
- the heat pipe's working fluid and wick details
- **Plausible, not from evidence:** the band and therefore the scale (WR-42 assumed)
- **Plausible, not from evidence:** the guides' rectangular sections (the figures show obround ports) and their exact routes between the two interfaces
- **Plausible, not from evidence:** the material: AlSi10Mg is drawn; the patent also allows polymer or ceramic cores with a metal layer
- **Plausible, not from evidence:** the heat pipe's 12-groove bore, its closed ends and the missing fill port
- **Plausible, not from evidence:** bolt-hole sizes and positions, window sizes, link positions

## Model and FT-1

- Bounding box 103.3 × 48.0 × 60.8 mm, volume 23.9 cm³ (63.8 g in AlSi10Mg by handbook density; 63.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.312x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.229 (up axis y, height 48.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.312 (up axis y, height 48.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.194 (up axis y, height 48.0 mm)
- Fine features: smallest wall 0.312 mm at 0.312 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.156 mm at 0.312 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the compact flange with 15 mm of the four tubes behind it (about 48 x 30 x 15 mm), full size on the T3 plate standing on the flange face

## Printing it on FT-1

The assembly is about 105 x 48 x 66 mm at the assumed WR-42 scale: too tall and deep for FT-1's beds whole (best
about 0.17 scale on the T3 plate, which would shrink the 1 mm walls below the resolution). Full-size option: the
compact flange with 15 mm of the three guides and the heat pipe behind it, standing on the flange face: it tests the
1 mm guide walls, the 4.3 mm guide roofs bridging, and the heat pipe's 0.5 mm grooves (at FT-1's limit). The
original is printed metal (or a printed core with a metal layer); AlSi10Mg is FT-1's stand-in.
