# DTT ECRH connection-line mirror: LPBF CuCrZr ellipse with a spiral half-circular cooling channel: reconstruction

Water-cooled quasi-optical mirror of DTT's 170 GHz ECRH connection line (gyrotron to RF load).

Catalog row `dtt-ecrh-lpbf-cucrzr-spiral-cooled-mirror` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity B**: the 178 x 126 mm outline, the 7.5 mm thickness, the 7 mm half-circular channel and the central inlet are stated in S1's text; the spiral's turns and pitch, the outlet and the back features are scaled from S1 fig. 9.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `dtt-ecrh-lpbf-cucrzr-spiral-cooled-mirror.step` and `dtt-ecrh-lpbf-cucrzr-spiral-cooled-mirror.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [First RF operations of the gyrotron for the DTT ECRH System (Fusion Eng. Des. 222, 115488)](https://doi.org/10.1016/j.fusengdes.2025.115488) (CNR-ISTP, Fusion for Energy, INFN Padova, Swiss Plasma Center (EPFL), DTT S.C.a r.l., ENEA, 2026) | CC BY 4.0 (open access) | sec. 4.1: elliptical mirror 178 x 126 mm, CuCrZr 7.5 mm thick, EOSINT M280; spiral channel of half-circular section 7 mm across, inlet at the center; fig. 9 CAD section (channel, welded tube joints, threaded holes for the cradle); fig. 11 two as-printed mirrors and one milled; 4.2 l/min, 0.86 bar; 52 C maximum at 1 MW |
| S2 | [Overview of the design and procurement of ECRH system for DTT (IAEA FEC 2025 pre-print)](https://conferences.iaea.org/event/392/papers/36082/files/13565-Manuscript_ECRH-DTT_v.1.1.pdf) (CNR-ISTP, DTT S.C.a r.l., ENEA, 2025) | copyrighted, cited only | spiral channels chosen as the baseline for the transmission-line mirrors; the second LPBF CuCrZr prototype has a TPMS cooling structure; launcher mirrors M1 and M2 to be printed with spiral channels |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical plate 178 x 126 x 7.5 mm. A half-disc profile (7 mm across, flat side 1.5 mm under the face) is swept along an elliptical Archimedean spiral of six turns from a short lead-in at the center to the major axis near the rim. The back carries a round pad and a tube at the inlet, a block and a tube at the outlet, two bosses with M6 tap-drill holes for the cradle and one bracing rib.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `a` | 178 mm | S1 sec. 4.1: elliptical mirror, 178 mm major axis | +-0.5 |
| `b` | 126 mm | S1 sec. 4.1: 126 mm minor axis | +-0.5 |
| `t` | 7.5 mm | S1 sec. 4.1: CuCrZr 7.5 mm thick (taken as the plate) | +-0.5 |
| `ch_w` | 7 mm | S1 sec. 4.1: half-circular channel section, 7 mm across | +-0.2 |
| `skin` | 1.5 mm | est.: reflecting face to the channel's flat side, scaled from S1 fig. 9 | +-0.5 |
| `turns` | 6 count | est.: about 5 to 7 channel crossings each side of the center on S1 fig. 9's section | +-1 |
| `rim` | 7 mm | est.: rim to the outermost channel edge, S1 fig. 9 | +-2 |
| `tube_od` | 10 mm | est.: S1 fig. 9, in proportion to the 7 mm channel | +-2 |
| `tube_id` | 7 mm | est.: S1 fig. 9 | +-1 |
| `tube_len` | 45 mm | est.: tube stubs as drawn in S1 fig. 9 (the real tubes run on to the flange) | +-15 |
| `pad_d` | 18 mm | est.: round pad around the inlet joint, S1 fig. 9 | +-3 |
| `pad_h` | 5 mm | est.: pad and block height, S1 fig. 9 | +-2 |
| `blk` | 18 mm | est.: square block around the outlet joint at the rim, S1 fig. 9 | +-4 |
| `boss_d` | 16 mm | est.: bosses for the cradle screws, S1 fig. 9 | +-3 |
| `boss_h` | 14 mm | est.: S1 fig. 9 | +-4 |
| `boss_x` | 35 mm | est.: bosses on the major axis either side of the center, S1 fig. 9 | +-8 |
| `thread` | 5 mm | est.: tap drill of an M6 thread (the threaded holes are named in S1 fig. 9's caption) | +-1 |
| `rib_t` | 4 mm | est.: radial rib bracing one boss, S1 fig. 9 | +-1.5 |

## What the evidence pins down

- elliptical CuCrZr mirror 178 x 126 mm, 7.5 mm thick, printed on an EOSINT M280 (S1)
- one channel of half-circular section 7 mm across, spiraling from an inlet at the center (S1)
- face milled to 300 +- 20 nm roughness; tubes electron-beam welded to the back (S1)

## Still guessed

- the face curvature
- channel pitch and turn count
- the cradle interface
- **Plausible, not from evidence:** elliptical Archimedean spiral of six turns
- **Plausible, not from evidence:** outlet on the major axis at the rim
- **Plausible, not from evidence:** pads, bosses, rib and tube stubs on the back
- **Plausible, not from evidence:** flat reflecting face (the real face is a shaped quasi-optical surface; its sag is not published)

## Model and FT-1

- Bounding box 178.0 × 125.9 × 57.5 mm, volume 121.0 cm³ (1075.6 g in CuCrZr by handbook density; 323.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.201x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.191 (up axis z, height 57.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.201 (up axis z, height 57.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.117 (up axis z, height 57.5 mm)
- Fine features: smallest wall 0.302 mm at 0.201 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 x 45 mm slab of the 7.5 mm plate across the center, face down (spiral crossings)

## Printing it on FT-1

The mirror is 178 x 126 mm: print an 11 mm slab of the plate-and-channel layer across the center (the spiral crossings and the inlet bore) on T3, face down, or the whole mirror at 0.56 scale on T3 is too thin to keep the channel.
