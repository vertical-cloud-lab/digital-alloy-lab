# EBM Ti-6Al-4V transtibial prosthetic socket with an integrated male pyramid (Mid Sweden University STRC, Arcam A2, 2015): reconstruction

The rigid outer socket of a below-knee prosthesis: the residual limb in its PP inner socket sits in it, and the pyramid at its distal end connects it to the pylon and foot. S1 printed it in one piece with the pyramid, in titanium, to replace a laminated socket with a separate adapter, and tested it to the ISO 10328 static load.

Catalog row `miun-strc-arcam-a2-ebm-ti64-transtibial-socket` in [`../catalog.md`](../catalog.md). Process EBM (Arcam A2), material Ti-6Al-4V. **Fidelity D**: S1 states the 2 mm wall, the integrated pyramid and cone, the logo cut through the front, the build orientation, the masses and the strength, but no overall dimensions; the shape came from one patient's plaster cast. The cup is a typical transtibial socket of lofted ellipses, sized so the titanium plus a 3 mm PP inner socket comes close to the stated 527 g; the other sizes are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`miun-strc-arcam-a2-ebm-ti64-transtibial-socket.step`](miun-strc-arcam-a2-ebm-ti64-transtibial-socket.step), [`miun-strc-arcam-a2-ebm-ti64-transtibial-socket.stl`](miun-strc-arcam-a2-ebm-ti64-transtibial-socket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of a transtibial prosthetic socket in titanium (master's thesis, MT020A)](https://www.diva-portal.org/smash/get/diva2:901421/FULLTEXT01.pdf) (Mid Sweden University, Sports Tech Research Centre (STRC), 2015) | open access on DiVA; copyright the author (cited only; no figure reproduced) | sections 3.4-3.8 and 4.6: socket shaped from a 3D scan of the plaster cast; first design 3 mm thick with the STRC logo in the front, final design 2 mm after FEA, the logo moved to an area the stump did not need for support; male pyramid aligned from the conventional socket's scan and joined by a cone; built standing up on the pyramid on an Arcam A2, sliced at 0.05 mm; inner socket of PP about 3 mm thick; Table 4: 527 g with the inner socket (conventional socket 462 g), ultimate compressive strength over 4025 N (conventional 3170 N) in a simplified ISO 10328 P5 test; manufacturing cost 3.5 times the conventional socket's (4 times at an external bureau). No overall dimensions |
| S2 | [ISO 10328:2016 Prosthetics: structural testing of lower-limb prostheses](https://www.iso.org/standard/70205.html) (ISO, 2016) | copyrighted, cited only | the static test S1 simplified (loading level P5) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the 2 mm wall, the integrated cone and pyramid, the logo through the front, the build orientation and the
   mass (527 g with the inner socket), no overall sizes.
2. The cup is lofted through ellipses from 56 x 50 mm at its distal end to
   102 x 92 mm at the brim, 165 mm higher, with a 2 mm wall; the posterior brim is
   trimmed about 30 mm lower.
3. A hollow cone 22 mm tall narrows to 30 mm and closes on a 4 mm floor;
   below it a male pyramid 9 mm tall widens from 14 to 20 mm square.
4. The letters strc, 16 mm tall, are cut through the front wall.
5. Mass check: the titanium is 94 cm3, 415 g; a 3 mm PP inner socket lining the cup adds about
   115 g, so 530 g against S1's stated 527 g.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 2 mm | S1 (stated): final design's wall, 2 mm (first design 3 mm) | +-0.3 mm |
| `length` | 165 mm | est.: brim to the distal end of the cup (a typical transtibial socket); with the other sizes it gives a mass close to S1's stated 527 g with a 3 mm PP inner socket | +-40 mm |
| `brim_ml` | 102 mm | est.: brim width, mediolateral | +-15 mm |
| `brim_ap` | 92 mm | est.: brim depth, anteroposterior | +-15 mm |
| `distal_ml` | 56 mm | est.: distal end of the cup, mediolateral | +-12 mm |
| `distal_ap` | 50 mm | est.: distal end of the cup, anteroposterior | +-12 mm |
| `post_trim` | 30 mm | est.: posterior brim trimmed 30 mm lower than the anterior for knee flexion | +-10 mm |
| `cone_h` | 22 mm | est.: cone joining the cup to the pyramid (S1 adds a conic part to bridge the gap) | +-8 mm |
| `cone_d` | 30 mm | est.: cone diameter at the pyramid | +-6 mm |
| `floor_t` | 4 mm | est.: solid floor above the pyramid root | +-2 mm |
| `pyr_small` | 14 mm | est.: male pyramid's square at its root | +-3 mm |
| `pyr_large` | 20 mm | est.: male pyramid's square at its free end | +-3 mm |
| `pyr_h` | 9 mm | est.: male pyramid height | +-2 mm |
| `logo_h` | 16 mm | est.: height of the STRC letters cut through the front wall | +-6 mm |
| `liner_t` | 3 mm | S1 (stated, as an estimate in the thesis): PP inner socket about 3 mm thick all over | +-1 mm |
| `pp_density` | 0.905 g/cm3 | handbook value for polypropylene, for the mass check only | +-0.01 |
| `mass_stated` | 527 g | S1 Table 4 (stated): titanium socket with its inner socket | +-1 g |

## What the evidence pins down

- a 2 mm Ti-6Al-4V wall (S1)
- a male pyramid joined to the socket by a cone, so the socket and adapter are one part, built standing on the pyramid on an Arcam A2 at 0.05 mm layers (S1)
- the mass: this model's titanium (415 g) plus a 3 mm PP inner socket (115 g) is 530 g, against S1's 527 g
- over 4025 N in a simplified ISO 10328 P5 static test, against 3170 N for the conventional socket (S1)

## Still guessed

- the socket's shape and size (patient-specific)
- the logo's real outline and size
- the vacuum valve, which S1 mentions at the distal end (not drawn)
- **Plausible, not from evidence:** the cup as lofted ellipses in place of the patient's cast shape
- **Plausible, not from evidence:** the 30 mm posterior trim
- **Plausible, not from evidence:** the cone and pyramid sizes
- **Plausible, not from evidence:** the letters STRC (S1's logo is a graphic of unknown size)
- **Plausible, not from evidence:** the hollow cone open into the cup

## Model and FT-1

- Bounding box 102.0 × 91.0 × 196.0 mm, volume 93.7 cm³ (415.0 g in Ti-6Al-4V by handbook density; 250.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.165x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.121 (up axis y, height 90.95 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.165 (up axis y, height 90.95 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.102 (up axis x, height 101.97 mm)
- Fine features: smallest wall 0.33 mm at 0.165 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the pyramid, cone and distal cup (about 56 x 50 x 40 mm), or a 47 x 30 mm patch of the 2 mm wall with part of the logo, flat on T3

## Printing it on FT-1

At about 102 x 91 x 196 mm the socket is far beyond FT-1's beds. Two pieces are useful: the pyramid with the cone (the
load path of S1's compression test, printed standing on the pyramid as S1 did) at reduced scale on D40, and a patch of
the 2 mm wall with part of the cut letters, which lies flat on T3 (its curvature adds about 6 mm of height). Ti-6Al-4V
EBM is the real route; FT-1 stand-ins are 316L or 17-4PH.
