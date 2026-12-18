# SLM CoCr cylindrical crown coping (BEGO Wirobond C+; in-vitro fit study on a 6 deg brass die): reconstruction

A metal-ceramic crown coping printed in BEGO's Wirobond C+ CoCr, made in S1 to compare the marginal fit of laser-melted copings (67 um mean marginal gap) with cast ones (133 um). The same alloy and process make BEGO's commercial crown and bridge frameworks.

Catalog row `bego-wirobond-cplus-slm-coping` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity B**: the die (10 and 8 mm diameters, 10 mm axial wall, 0.5 mm shoulder) and the coping (0.5 mm walls, 30 um cement space from 1 mm above the margin) are stated in S1's Methods. Estimated: only the 0.5 mm rounding of the die's occlusal edge.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bego-wirobond-cplus-slm-coping.step`](bego-wirobond-cplus-slm-coping.step), [`bego-wirobond-cplus-slm-coping.stl`](bego-wirobond-cplus-slm-coping.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fit of cobalt-chromium copings fabricated by the selective laser melting technology and casting method: a comparative evaluation using a profilometer (Dent Res J 17(3):200-207)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7386369/) (Gholamrezaei K, Vafaee F, Fathi Afkari B, Firouz F, Seif M, 2020-05) | CC BY-NC-SA 4.0 (cited only; no figure reproduced) | Methods: brass die 8 mm across at the tip and 10 mm at the base, 10 mm axial wall, 6 deg taper, 0.5 mm round shoulder; coping walls and occlusal surface 0.5 mm; 30 um cement space starting 1 mm above the margin; Wirobond C+ (Co 63.9, Cr 24.7, W 5.4, Mo 5 wt%), 20 um layers. Fig. 1 die, Fig. 4 CAD coping |
| S2 | [510(k) K123929, BEGOPAL+ (palladium-containing CoCr powder for selective laser melting); its predicate list names Wirobond C+ as 510(k)-exempt](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID=K123929) (US FDA, 2013-03-14) | US-gov public domain | regulatory route for SLM CoCr dental alloys (21 CFR 872.3710, product code EJH) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 dimensions the brass master die: 10 mm at the base, 8 mm at the tip, a 10 mm axial wall (6 deg taper) and a
   0.5 mm round shoulder. The die is drawn with a short root below the shoulder.
2. The coping's inside follows the die with no gap for the first 1 mm above the margin and a 30 um cement space
   above that; its outside is 0.5 mm further out (shapely buffers of the half-profile, revolved). It ends flush
   with the outer edge of the shoulder.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `die_base_dia` | 10 mm | S1 Methods (stated): 10 mm at the base | +-0.05 mm |
| `die_tip_dia` | 8 mm | S1 Methods (stated): 8 mm at the tip | +-0.05 mm |
| `axial_wall` | 10 mm | S1 Methods (stated): 10 mm axial wall length (6 deg taper) | +-0.1 mm |
| `shoulder_w` | 0.5 mm | S1 Methods (stated): 0.5 mm round shoulder margin | +-0.1 mm |
| `tip_edge_r` | 0.5 mm | est.: a turned die's rounded occlusal edge (not stated) | +-0.3 mm |
| `wall` | 0.5 mm | S1 Methods (stated): coping walls and occlusal surface 0.5 mm | +-0.02 mm |
| `cement_gap` | 0.03 mm | S1 Methods (stated): 30 um cement space | +-0.01 mm |
| `gap_starts_above` | 1 mm | S1 Methods (stated): the cement space starts 1 mm above the margin | +-0.1 mm |

## What the evidence pins down

- an 11 mm across, 10.5 mm tall CoCr thimble with 0.5 mm walls and a shoulder margin (S1)
- the zero-gap band 1 mm tall at the margin, then a 30 um cement space (S1)

## Still guessed

- the build orientation and supports (not stated)
- S1 says the files went to BEGO but names an EOSINT M270 as the machine; which machine built the copings is not settled
- **Plausible, not from evidence:** the rounded occlusal edge of the die (0.5 mm)
- **Plausible, not from evidence:** the coping's margin ending flush with the shoulder's outer edge

## Model and FT-1

- Bounding box 11.0 × 11.0 × 10.5 mm, volume 0.2 cm³ (1.5 g in CoCr by handbook density; 0.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.04 (up axis z, height 10.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.42 (up axis z, height 10.53 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.42 (up axis z, height 10.53 mm)
- Fine features: none flagged
- Full-size section that fits: the whole coping at full size: 11 mm across and 10.5 mm tall, on the D25 sleeve or D40 plate

## Printing it on FT-1

About 11 mm across and 10.5 mm tall: it fits whole at full size on all three FT-1 beds (upright on the D25 sleeve
or D40 plate; within the T3 plate's 11 mm only lying on its side). Upright, the closed occlusal end is a 10 mm
flat roof over the cavity and needs supports inside, or print it tilted. The 0.5 mm walls are a fair test.
