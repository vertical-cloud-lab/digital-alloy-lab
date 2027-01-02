# Monolithic SLM CoCr coping with integrated bracket (premolar) and buccal tube (molar), Sisma Mysint100 (Misir et al. 2026; two standardized dies): reconstruction

A metal-ceramic crown substructure with the orthodontic attachment printed in one piece, so the tooth can be crowned and moved without bonding a separate bracket onto porcelain. S1 tested the shear strength of the monolithic bracket-crown against brackets bonded to porcelain and to enamel.

Catalog row `sisma-mysint100-cocr-monolithic-bracket-crown` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity B**: the two dies (molar 6.33 x 8.015 x 10.15 mm, premolar 5 x 7.2 x 9.2 mm, 6 deg convergence, 1 mm chamfer) and the 0.022 in slot are stated in S1; the copings follow the dies. Estimated: the coping thickness (0.5 mm), cement space (0.05 mm), the bracket and tube outlines and sizes, their height on the crown, and the shape of the dies' sections (taken as ellipses).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sisma-mysint100-cocr-monolithic-bracket-crown.step`](sisma-mysint100-cocr-monolithic-bracket-crown.step), [`sisma-mysint100-cocr-monolithic-bracket-crown.stl`](sisma-mysint100-cocr-monolithic-bracket-crown.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Mechanical Performance of a Monolithic 3D-Printed Orthodontic Bracket-Crown System: An In-Vitro Study (Materials 19(8):1584)](https://doi.org/10.3390/ma19081584) (Misir SE, Gorgulu S, Ayyildiz S, Duran GS, Topsakal KG, 2026) | CC BY 4.0 (cited only; no figure reproduced) | Methods: standardized dies with 6 deg convergence and a 1 mm chamfer finish line, molar 6.33 x 8.015 x 10.15 mm and premolar 5 x 7.2 x 9.2 mm; Co-Cr copings with integrated brackets or tubes by SLM on a Sisma Mysint100, Mediloy S-Co, 30 um layers, 125 W, built at 45 deg; comparison stainless brackets and tubes 0.022 in slot, Roth. Coping thickness, cement space and the integrated attachment's size are not stated |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states two dies: molar 6.33 x 8.015 x 10.15 mm and premolar 5 x 7.2 x 9.2 mm, 6 deg convergence, 1 mm chamfer.
2. Each die is an elliptical frustum (base widths as stated, 3 deg per wall); the coping is a 0.5 mm shell over it with
   a 0.05 mm cement space (both estimated).
3. The premolar gets a 3 x 3 mm bracket body 2.4 mm proud of the crown with a 0.559 mm slot (0.022 in); the molar a
   rectangular buccal tube 4 mm long with a 0.559 x 0.711 mm hole. Both are drawn at half the die height.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pm_md` | 5 mm | S1 Methods (stated): premolar die 5 mm (taken as mesiodistal, at the finish line) | +-0.05 mm |
| `pm_bl` | 7.2 mm | S1 Methods (stated): premolar die 7.2 mm (buccolingual) | +-0.05 mm |
| `pm_h` | 9.2 mm | S1 Methods (stated): premolar die height 9.2 mm | +-0.05 mm |
| `m_md` | 6.33 mm | S1 Methods (stated): molar die 6.33 mm (mesiodistal) | +-0.05 mm |
| `m_bl` | 8.015 mm | S1 Methods (stated): molar die 8.015 mm (buccolingual) | +-0.05 mm |
| `m_h` | 10.15 mm | S1 Methods (stated): molar die height 10.15 mm | +-0.05 mm |
| `conv_half` | 3 deg | S1 Methods (stated): 6 deg total convergence, 3 deg per wall | +-0.5 deg |
| `chamfer` | 1 mm | S1 Methods (stated): 1 mm chamfer finish line (not drawn: the coping ends at the margin plane) | +-0.1 mm |
| `wall` | 0.5 mm | est.: usual minimum metal-ceramic coping thickness (not stated in S1) | +-0.2 mm |
| `gap` | 0.05 mm | est.: usual cement space (not stated in S1) | +-0.03 mm |
| `slot_h` | 0.559 mm | S1 Methods (stated): 0.022 in slot of the comparison attachments (0.559 mm), assumed for the integrated ones | +-0.03 mm |
| `slot_depth` | 1.4 mm | est.: slot depth of a 0.022 in bracket | +-0.3 mm |
| `bkt_w` | 3 mm | est.: bracket mesiodistal width (typical premolar bracket) | +-0.4 mm |
| `bkt_h` | 3 mm | est.: bracket occlusogingival height | +-0.4 mm |
| `bkt_out` | 2.4 mm | est.: bracket height off the crown surface (base to slot face) | +-0.4 mm |
| `tube_l` | 4 mm | est.: buccal tube length (mesiodistal) | +-0.5 mm |
| `tube_hole_h` | 0.559 mm | S1 (stated): 0.022 in slot tube, rectangular hole 0.559 mm tall | +-0.03 mm |
| `tube_hole_w` | 0.711 mm | est.: 0.028 in, the usual width of a rectangular tube hole | +-0.03 mm |
| `tube_w` | 2.8 mm | est.: tube outer size (width, height) | +-0.4 mm |
| `top_round` | 1.5 mm | est.: rounded occlusal line angle of the die (not stated); 1.5 mm keeps the coping's dome one piece | +-0.7 mm |
| `att_z` | 4.6 mm | est.: attachment centered at about half the die height | +-1.5 mm |

## What the evidence pins down

- the two die sizes and 6 deg convergence that the copings sit on, and a 0.022 in slot (S1)
- the build: Mysint100, Mediloy S-Co, 30 um layers, 45 deg orientation (S1)

## Still guessed

- coping thickness and cement space
- bracket/tube dimensions and position
- the die cross-section shape
- **Plausible, not from evidence:** dies as elliptical frustums (S1 gives only three dimensions per die)
- **Plausible, not from evidence:** a plain rectangular bracket body with a 0.559 mm slot, and a rectangular tube with a 0.559 x 0.711 mm hole, in place of the real attachment outlines (tie wings, hook, base curvature)
- **Plausible, not from evidence:** the 1 mm chamfer not drawn (the coping ends at the margin plane)

## Model and FT-1

- Bounding box 22.8 × 11.7 × 10.9 mm, volume 0.3 cm³ (2.5 g in CoCr by handbook density; 0.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.01 (up axis z, height 10.94 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.37 (up axis z, height 10.94 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.907 (up axis z, height 10.94 mm)
- Fine features: smallest channel/hole 0.559 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the premolar coping with its bracket, about 6 x 10 x 9 mm, at full size on the D25 sleeve

## Printing it on FT-1

Each coping is about 7 x 10 x 10 mm and fits any FT-1 plate at full size; the pair fits T3 and D40 side by side.
Print occlusal end up (open margin down) or at 45 deg as S1's builds were. The 0.5 mm wall is above FT-1's 0.40 mm
near-limit line; the 0.559 mm slot is above its 0.4 mm hole limit but too fine to print true to size, which is a good
test of how a real bracket slot would come out. CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
