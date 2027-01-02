# TU/e - DIFFER 3D-printed tungsten liquid-metal divertor target (tree-type, lithium-filled in Magnum-PSI): reconstruction

Printed tungsten capillary structure that holds liquid lithium or tin as a self-replenishing divertor surface.

Catalog row `tue-differ-printed-tungsten-liquid-metal-target` in [`../catalog.md`](../catalog.md). Process LPBF (3D-printed tungsten), material W. **Fidelity C**: the radius (12.25 mm), height (17 mm), 2 mm top structure, 4 mm reservoir and 0.1 mm channels are dimensioned in S1 fig. 1 (S3 also gives the 24.5 mm diameter and 17 mm height), and S1 states the round top-hat, closed wall and bottom and 3 mm pressure hole; the void layout is traced from the photo's cut faces and scaled, and wall, floor and brim are estimated from it.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `tue-differ-printed-tungsten-liquid-metal-target.step` and `tue-differ-printed-tungsten-liquid-metal-target.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Using 3D-printed tungsten to optimize liquid metal divertor targets for flow and thermal stresses (Nucl. Fusion 59, 054001; preprint WPEDU-PR(18)21367)](https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPEDUPR18_21367_submitted.pdf) (TU Eindhoven, DIFFER, 2019) | copyrighted, cited only | fig. 1: photo of EDM quarter sections, dimensioned: 12.25 mm radius, 17 mm height, 2 mm structure at the top, 4 mm reservoir, 0.1 +- 0.01 mm channels; sec. 2.2: top-hat shape set by the Magnum-PSI holder, circular wall and closed bottom, a 3 mm pressure hole near the bottom, 4 mm pores at the bottom, 1.6 g of Li stored |
| S3 | [Performance of Li- and Sn-filled CPS targets under the transient plasma loads in QSPA (IAEA FEC 2025 synopsis)](https://conferences.iaea.org/event/392/contributions/36438/attachments/20411/34468/Garkusha_EX-M-FEC2025.pdf) (NSC KIPT Kharkiv, DIFFER, 2025) | copyrighted, cited only | the DIFFER Sn-filled printed CPS target is 'a cylindrical sample with a diameter of 24.5 mm and a height of 17 mm'; QSPA Kh-50 exposures of 0.25 to 3 MJ/m2 in 0.25 ms pulses |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Round body and brim; voids traced in (r, z) from both cut faces of S1 fig. 1 against its 12.25 and 17 mm dimensions (five per side: three short ones between twigs, the long one where the trunk splits, and the 4 mm reservoir, which narrows upward into a second long one), each narrowing to its stated 0.1 mm at the top; cut as slots in x and in y and kept inside the 2 mm wall and above the 3 mm floor, plus the 3 mm pressure hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `radius` | 12.25 mm | S1 fig. 1: 12.25 mm from the axis to the outer wall on the cut face; S3: a cylinder 24.5 mm in diameter | +-0.1 |
| `height` | 17 mm | S1 fig. 1: 17 mm from the bottom of the brim to the plasma-facing surface; S3: 17 mm tall | +-0.3 |
| `wall` | 1.95 mm | S1 fig. 1 photo: the cut wall is about 2 mm thick on both faces (scaled from 12.25 mm) | +-0.5 |
| `floor` | 3 mm | S1 fig. 1 photo: the reservoir floor sits about 3 mm above the bottom (scaled from 17 mm) | +-0.7 |
| `brim_h` | 3 mm | S1 fig. 1 photo: brim about 3 mm thick (scaled from 17 mm) | +-0.5 |
| `brim_out` | 1.5 mm | S1 fig. 1 photo: brim stands out about 1.5 mm beyond the wall (scaled from 12.25 mm) | +-0.5 |
| `slot_top` | 0.1 mm | S1 fig. 1: channel width 0.1 +- 0.01 mm at the plasma-facing surface | +-0.01 |
| `pitch_top` | 2.1 mm | S1 fig. 1: 2 mm between channels at the top; traced channels at r = 2.0, 4.25, 6.5, 8.5, 10.15 mm | +-0.2 |
| `reservoir` | 4.6 mm | S1 fig. 1 and sec. 2.2: 4 mm pores at the bottom; traced 4.0 to 8.6 mm from the axis | +-0.5 |
| `split_z` | 7.4 mm | S1 fig. 1 photo: the trunk splits about 7.4 mm above the bottom (scaled from 17 mm) | +-0.7 |
| `twig_z` | 13.4 mm | S1 fig. 1 photo: the branches split again about 13.4 mm up (scaled from 17 mm) | +-0.7 |
| `vent` | 3 mm | S1 sec. 2.2: a 3 mm hole near the bottom of the wall equalizes the reservoir pressure | +-0 |

## What the evidence pins down

- a round printed W target 24.5 mm across and 17 mm tall (S1 fig. 1, S3), a top-hat shaped by the Magnum-PSI holder (S1)
- a closed circular wall and bottom around the void structure, with a 3 mm pressure hole near the bottom (S1)
- a tree that branches twice, from a 4 mm reservoir at the bottom to 0.1 +- 0.01 mm channels about 2 mm apart at the plasma-facing surface (S1 fig. 1)
- filled with Li (1.6 g) and tested in Magnum-PSI at about 11 MW/m2 (S1)

## Still guessed

- whether the branches are posts on a square grid (as drawn), rings or another arrangement: both cut faces of S1 fig. 1 show voids at the same radii, which fits more than one
- the brim's outline and its fit in the Magnum-PSI holder (S3 gives only the 24.5 mm diameter)
- the printed dot texture on the plasma-facing surface (about 125 um pitch, 100 um tall; not drawn)
- **Plausible, not from evidence:** voids drawn as crossing slots that give the traced profile on both cut planes
- **Plausible, not from evidence:** about 2 mm wall, 3 mm floor and 3 mm brim
- **Plausible, not from evidence:** the hole's height and direction

## Model and FT-1

- Bounding box 27.5 × 27.5 × 17.0 mm, volume 6.0 cm³ (115.3 g in W by handbook density; 15.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.882x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.647 (up axis z, height 17.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.882 (up axis z, height 17.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.756 (up axis z, height 17.0 mm)
- Fine features: smallest wall 0.353 mm at 0.882 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.1 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.0882 mm at 0.882 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slab through the middle, brim and floor included, laid on its cut face on T3

## Printing it on FT-1

27.5 mm across and 17 mm tall. Above the floor the voids split the inside into posts, so a slice of the top would come off the plate as loose posts. Instead print an 11 mm slab through the middle, brim and floor included, laid on its cut face on the T3 plate: every layer then holds the whole void profile, from the 4 mm reservoir to the 0.1 mm gaps, inside the closed wall, so one print shows how narrow a gap FT-1 keeps open. The 0.1 mm gaps themselves are below FT-1's resolution (they need a ~25 um process).
