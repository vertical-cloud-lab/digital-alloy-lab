# Customized double-slotted lingual bracket, upper central incisor, SLM CoCr (Nguyen and Nguyen 2023): reconstruction

One of a full set of lingual brackets bonded to the inner surfaces of the teeth, so the appliance is not seen. Each base is the tooth's own lingual surface, so it seats in one place and can be rebonded directly; the two slots take two archwires in two directions for first- and second-order control. S1 treated an adult case with a full printed set in about a year, with one bond failure.

Catalog row `nguyen-slm-cocr-customized-double-slot-lingual-bracket` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: S1 states the slots (two, 0.018 x 0.025 in), the alloy, the NCL-M1100 printer, the build angle and the finishing, and shows the design (fig. 5) without a scale. The base is the patient's own lingual surface and the body a library bracket, neither dimensioned: drawn as a typical lingual bracket on a mean upper central incisor, so D (with stated slots).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nguyen-slm-cocr-customized-double-slot-lingual-bracket.step`](nguyen-slm-cocr-customized-double-slot-lingual-bracket.step), [`nguyen-slm-cocr-customized-double-slot-lingual-bracket.stl`](nguyen-slm-cocr-customized-double-slot-lingual-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Digital workflows for 3D-printed customised double-slotted lingual appliances: a case report (Australas Orthod J 39(2):100-112)](https://doi.org/10.2478/aoj-2023-0029) (Nguyen VA, Nguyen TA, 2023) | CC BY 4.0 (cited only; no figure reproduced) | a virtual double-slotted lingual bracket set from the software library placed on the setup; the base made by selecting the lingual tooth surface and extruding or offsetting it, the stock base removed and the body joined to it (Meshmixer); printed in a cobalt-chromium alloy by selective laser melting on an NCL-M1100 (Chamlion, Nanjing); sandblasted with 50 um aluminum oxide at 3 bar and polished; 0.018 x 0.025 in double-slotted brackets; the two slots engage two archwires in two directions; build angle near 90 degrees and no supports on the bonding base (fig. 15) |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary central incisor crown: 8.5 mm mesiodistal, 7.0 mm labiolingual, 10.5 mm tall |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the slots (0.018 x 0.025 in, two per bracket) and how the base is made (an offset of the tooth's lingual
   surface joined to a library body), with no sizes for the base or body.
2. The base is a 0.4 mm shell, 6 x 5 mm, curved to a 6 mm radius, on a mean upper central incisor (S2: 8.5 mm wide).
3. The body is 3.0 x 2.4 x 3.2 mm with 0.4 mm ligature grooves; a horizontal slot (0.457 mm high, 0.635 mm deep)
   opens lingually at mid height, and a vertical one (0.457 mm wide, 0.635 mm deep) opens toward the incisal edge,
   0.9 mm from the base.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `slot_h` | 0.457 mm | S1 (stated): 0.018 in slot | exact (design) |
| `slot_d` | 0.635 mm | S1 (stated): 0.025 in slot depth | exact (design) |
| `pad_w` | 6 mm | est.: base covers most of the incisor's lingual surface mesiodistally (8.5 mm crown, S2) | +-1 mm |
| `pad_h` | 5 mm | est.: base height from the cingulum toward the incisal third | +-1 mm |
| `pad_t` | 0.4 mm | est.: base thickness offset from the tooth surface | +-0.15 mm |
| `pad_r` | 6 mm | est.: radius of the lingual surface's mesiodistal curvature the base follows | +-2 mm |
| `body_w` | 3 mm | est.: body width mesiodistally, a usual lingual bracket | +-0.5 mm |
| `body_h` | 3.2 mm | est.: body height (gingival to incisal) | +-0.5 mm |
| `body_y` | 2.4 mm | est.: body projection lingually from the base | +-0.4 mm |
| `vslot_y` | 0.9 mm | est.: vertical slot's inner wall 0.9 mm from the base | +-0.3 mm |

## What the evidence pins down

- two slots, 0.018 x 0.025 in, one per direction (S1)
- SLM CoCr on an NCL-M1100, sandblasted with 50 um alumina at 3 bar and polished (S1)
- printed near 90 degrees with no supports on the bonding base (S1 fig. 15)

## Still guessed

- the library bracket's real body and wing shape
- the base outline, which follows each tooth
- **Plausible, not from evidence:** which tooth: an upper central incisor, drawn as the example
- **Plausible, not from evidence:** the base as a 6 x 5 x 0.4 mm shell curved to a 6 mm radius
- **Plausible, not from evidence:** the body (3.0 x 2.4 x 3.2 mm) and its ligature grooves
- **Plausible, not from evidence:** where the two slots sit: horizontal at mid height opening lingually, vertical near the base opening incisally

## Model and FT-1

- Bounding box 6.0 × 3.5 × 5.0 mm, volume 0.0 cm³ (0.3 g in CoCr by handbook density; 0.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.12 (up axis y, height 3.52 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 4.26 (up axis y, height 3.52 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 3 (up axis z, height 5.0 mm)
- Fine features: smallest channel/hole 0.457 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole bracket at full size (about 6 x 3 x 5 mm)

## Printing it on FT-1

The bracket is about 6 x 2.8 x 5 mm and fits any FT-1 bed many times over. Its two 0.457 mm slots are under FT-1's
0.80 mm line for channels that are hard to clear of powder, so they test how small an open slot FT-1 can hold. S1
printed near 90 degrees with no supports on the base, which keeps the bonding surface accurate. CoCr is the real
alloy; 316L or 17-4PH are FT-1's stand-ins.
