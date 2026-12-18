# 3D-printed CoCr tooth-borne hyrax expander (DDMPTBE; Georgieva et al. 2026; Wirobond C+, Truprint 1000): reconstruction

A tooth-borne rapid maxillary expander: a screw in the mid palate pushes two halves apart, each half anchored by rings on a first premolar and a first molar through 1.5 mm arms. The printed version takes screw position from the scan and CBCT and avoids the soldering and band fitting of the conventional hyrax.

Catalog row `georgieva-ddmptbe-printed-cocr-hyrax-expander` in [`../catalog.md`](../catalog.md). Process LPBF (laser sintering per S1), material CoCrMo. **Fidelity D**: S1 states the round 1.5 mm arm diameter, the 0.08 mm offset of rings and abutments, the screw activation and the anchorage teeth (first premolars and first molars), and shows the design only in photographs (fig. 2) with no scale. The ring thickness and height, the screw body and the arm paths are estimated, as is the arch, so D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`georgieva-ddmptbe-printed-cocr-hyrax-expander.step`](georgieva-ddmptbe-printed-cocr-hyrax-expander.step), [`georgieva-ddmptbe-printed-cocr-hyrax-expander.stl`](georgieva-ddmptbe-printed-cocr-hyrax-expander.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Comparison of the Inclination Changes of the Upper First Molars Following Treatment with Two Types of Hyrax Tooth-Borne Expanders: 3D-Printed and Laboratory-Fabricated (Appl Sci 16(21):10980)](https://doi.org/10.3390/app162110980) (Georgieva M, Emiliyanov E, Krasteva A, Krasteva S, 2026-11-05) | CC BY 4.0 (cited only; no figure reproduced) | Methods (full text read): both expanders share round 1.5 mm arms; offset of 0.08 mm for the rings and abutments; screw with a quarter-turn activation of 0.20 mm; anchorage on the first premolars and first molars (primary molars in younger patients); Wirobond C+ on a Truprint 1000; screw position planned in Exocad on the merged scan and CBCT; support elements removed after printing |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean crown sizes (MAX_TEETH, MAND_TEETH in _lib/dental.py) used to place and size the rings |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states round 1.5 mm arms, a 0.08 mm ring and abutment offset, and the anchorage teeth (first premolars and
   molars).
2. Mean crowns (S3) on a 56 x 39 mm arch place four elliptical rings of 0.7 mm wall and 4 mm height.
3. A plain screw block sits in the mid palate; each of its four corners is joined to the nearest ring by a 1.5 mm
   arm that follows the palatal slope.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `arm_dia` | 1.5 mm | S1 Methods (stated): round arms 1.5 mm in diameter | +-0.05 mm |
| `bond_gap` | 0.08 mm | S1 Methods (stated): 0.08 mm offset applied for the rings and abutments | exact |
| `ring_t` | 0.7 mm | est.: printed molar rings in comparable designs are 0.5-0.7 mm (S1 gives no thickness) | +-0.2 mm |
| `ring_h` | 4 mm | est.: typical molar band height (not stated) | +-1.0 mm |
| `ring_z0` | 1.5 mm | est.: ring starts 1.5 mm below the crown tip | +-1.0 mm |
| `arch_w` | 56 mm | est.: mean adult maxillary arch width at the molars (60 mm, S3 sizes) scaled by 0.93 for the mixed adolescent sample (not stated) | +-4 mm |
| `arch_d` | 39 mm | est.: mean arch depth (42 mm) scaled by 0.93 | +-3 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent | +-0.3 |
| `screw_stroke` | 13 mm | S1 Methods (stated): a 9-13 mm Leone screw for the conventional type; the printed type uses a screw of the same family with 0.20 mm per quarter turn | +-2 mm |
| `screw_w` | 12 mm | est.: closed body of a 12-13 mm Leone-type hyrax screw, transverse (bought part) | +-25 % |
| `screw_l` | 8 mm | est.: screw body front to back | +-25 % |
| `screw_t` | 3.6 mm | est.: screw body thickness | +-25 % |
| `screw_y` | 14 mm | est.: screw centered between the premolar and molar rings in the mid palate | +-3 mm |
| `screw_zc` | 12.5 mm | est.: screw center about 2 mm below a palatal vault about 15 mm above the occlusal plane | +-2 mm |

## What the evidence pins down

- round 1.5 mm arms and a 0.08 mm ring offset, four anchorage rings (premolars and molars) and a central screw (S1)

## Still guessed

- ring wall and height
- the screw's size and height in the palate
- arm routes and any extra connecting bars
- the patient's arch (a scaled mean arch is used)
- **Plausible, not from evidence:** rings on both first premolars and both first molars, 0.7 mm thick, 4 mm tall (S1 does not give them)
- **Plausible, not from evidence:** the screw body as a plain 12 x 8 x 3.6 mm block (a bought screw, welded or printed around)
- **Plausible, not from evidence:** one 1.5 mm arm from each screw corner to the palatal face of the nearest ring, bent down the palatal slope

## Model and FT-1

- Bounding box 62.3 × 24.2 × 12.8 mm, volume 0.8 cm³ (6.7 g in CoCrMo by handbook density; 2.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.859x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.859 (up axis z, height 12.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.575 (up axis z, height 12.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.334 (up axis z, height 12.8 mm)
- Fine features: none flagged
- Full-size section that fits: one molar ring with its arm (about 14 x 14 x 8 mm), at full size

## Printing it on FT-1

The frame is wider than FT-1's D40 plate and too tall for T3 at full size; print one molar ring and arm at full size
on the D40 plate, or the frame at about 0.7 scale flat on T3. The 0.7 mm ring wall and 1.5 mm arms are well above
FT-1's limits; the arms are overhangs and need supports. CoCr is the real alloy; 316L or 17-4PH stand in.
