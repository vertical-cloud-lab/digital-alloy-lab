# ATRIUM 11 upper tie plate grid, 3D-printed stainless steel (Framatome with KSB, Forsmark 3): reconstruction

Top grid of an ATRIUM 11 BWR fuel assembly: holds the upper end plugs of the fuel rods in position and keeps larger debris out of the bundle from the top (S1).

Catalog row `framatome-ksb-am-upper-tie-plate-grid-atrium-11-forsmark-3` in [`../catalog.md`](../catalog.md). Process AM, process not stated (S1, S2); powder bed fusion likely (est.), material stainless steel (grade not stated; 316L density used). **Fidelity D**: No dimension is public. The 11 x 11 lattice comes from the product name and the boss count on the photo (S1); the pitch and width are set to fit a typical BWR channel (S3); boss sizes are scaled from the photo against the estimated pitch.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`framatome-ksb-am-upper-tie-plate-grid-atrium-11-forsmark-3.step`](framatome-ksb-am-upper-tie-plate-grid-atrium-11-forsmark-3.step), [`framatome-ksb-am-upper-tie-plate-grid-atrium-11-forsmark-3.stl`](framatome-ksb-am-upper-tie-plate-grid-atrium-11-forsmark-3.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed fuel component installed at Swedish reactor](https://world-nuclear-news.org/articles/3d-printed-fuel-component-installed-at-swedish-rea) (World Nuclear News, 2022-09-21) | copyrighted, cited only | function, KSB partnership, conventional laser-welded comb design, photo of the grid |
| S2 | [Framatome installs first 3D printed stainless steel fuel component at Forsmark NPP](https://www.neimagazine.com/news/framatome-installs-first-3d-printed-stainless-steel-fuel-component-at-forsmark-npp-10026030/) (Nuclear Engineering International, 2022-09-22) | copyrighted, cited only | installation at Forsmark 3 for a multi-year irradiation program with KSB; stainless steel; a non-structural weight-bearing part that secures the fuel rods and keeps larger debris out from the top; conventional grids are laser-welded from stamped comb-like sheets (read through the lab's network on 2026-12-18) |
| S3 | [US 5,519,746 A, Large BWR fuel channel design (background)](https://patents.google.com/patent/US5519746A/en) (General Electric Co., 1996-05-21) | US patent (public domain drawings) | background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Drawn from Framatome's photo of the printed grid (in S1, not committed), read corner-on: 11 bosses along each edge, a chamfer wall with the serial number at one corner, thin webs between the bosses and a square funnel at the center. The lattice is 11 x 11 with the central 3 x 3 positions given to the water channel (112 positions remain, one of them dropped at the chamfered corner). The pitch (11.9 mm) is the row's estimate for an 11-rod lattice inside a typical BWR channel (S3); the boss and bore diameters are scaled from the photo against that pitch using the chamfer wall, which spans one pitch diagonal. The webs are 22 straight strips (one boolean each way) and the bosses one extrusion.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rod_lattice` | 11 rods per side | est.: ATRIUM 11 is an 11x11 BWR lattice (product name); the photo (S1) shows 11 bosses along an edge — rod lattice | +-0 |
| `water_channel_rods` | 3 rods per side | est.: the central 3 x 3 rod positions are taken by a square water channel (general knowledge of ATRIUM 11, not an opened source); the photo (S1) shows a large square central opening — water channel size in rod positions | +-0 |
| `fuel_rod_pitch` | 11.9 mm | est.: ~134.5 mm channel inner width (est. from [S3]) / 11 minus edge gaps — fuel rod pitch | +-0.4 |
| `grid_outer_width` | 130 mm | est.: fits inside a BWR channel of ~134 mm inner width; photo [S1] shows a plate a little wider than a gloved hand (the model gives 10 pitches + one boss = 125 mm) — grid outer width | +-5 |
| `grid_height` | 15 mm | est. from photo [S1]: bosses about 2.5x their outer diameter tall — grid height (boss length) | +-6 |
| `boss_outer_diameter` | 6 mm | est.: photo [S1] scaled from the chamfer wall at the serial-number corner, which spans one pitch diagonal (11.9 x 1.414 = 16.8 mm = 95 px); boss 33 px across — boss outer diameter | +-1.5 |
| `boss_bore` | 4.5 mm | est.: photo [S1], bore 25 px at the same scale (receives the rod upper end plug) — boss bore | +-1 |
| `web_t` | 0.6 mm | est.: photo [S1], webs much thinner than the boss wall — web (strip) thickness | +-0.3 |
| `web_drop` | 1 mm | est.: photo [S1], boss tops stand slightly proud of the webs — boss top above the web top | +-1 |
| `funnel_bottom_half` | 16.85 mm | est.: 1.5 pitches less 1 mm, so the funnel bottom fits a 3 x 3-rod water channel — half-width of the funnel bottom opening | +-3 |
| `typical_bwr_assembly_channel_outer_width` | 140.16 mm | S3 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel) — typical BWR assembly / channel outer width | +-1 |
| `channel_inner_width` | 134.5 mm | est.: 140.16 mm outer [S3] minus two walls of ~2.5-3 mm — channel inner width (est.) | +-2 |

## What the evidence pins down

- a square open grid of thin-walled vertical bosses at the rod positions joined by thin webs, with a large square central opening framed by sloped walls (photo, S1)
- replaces a grid laser-welded from stamped comb-like strips (S1)
- non-structural but weight-bearing; secures the rods and keeps larger debris out from the top (S1)
- stainless steel, installed at Forsmark 3 in 2022 for a multi-year irradiation program (S1, S2)

## Still guessed

- pitch (+-0.4 mm) and outer width (+-5 mm)
- boss diameter and bore (+-1.5 mm), grid height (+-6 mm)
- web layout and the funnel slope
- **Plausible, not from evidence:** webs drawn as straight egg-crate strips through the boss centers along rows and columns (the photo is taken corner-on, so the square pockets read as diamonds and triangles)
- **Plausible, not from evidence:** central funnel drawn as a thin square frustum from the ring of bosses two pitches out down to a 3 x 3-rod water channel
- **Plausible, not from evidence:** one chamfered corner without a boss (the serial-number corner in the photo); the other three corners carry bosses

## Model and FT-1

- Bounding box 125.0 × 125.0 × 15.0 mm, volume 31.6 cm³ (250.9 g in stainless steel (grade not stated; 316L density used) by handbook density; 84.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.376x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.376 (up axis z, height 15.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.205 (up axis z, height 15.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.12 (up axis x, height 125.0 mm)
- Fine features: smallest wall 0.226 mm at 0.376 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 3 x 3-boss corner with the chamfer wall (about 30 x 30 x 15 mm) fits D40 as is

## Printing it on FT-1

The grid is about 125 mm square and 15 mm tall: beyond FT-1 in width. A full-size corner patch of 3 x 3 bosses with its webs and the chamfer wall (about 30 x 30 x 15 mm) fits the D40 plate and is the useful test: 0.6 mm webs and 0.75 mm boss walls at 15 mm height, printed upright as KSB would have to. The webs are near FT-1's resolution; check straightness and the 4.5 mm bores for powder.
