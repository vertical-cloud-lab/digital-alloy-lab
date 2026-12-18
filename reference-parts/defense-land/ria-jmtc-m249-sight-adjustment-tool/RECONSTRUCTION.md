# M249 front-sight adjustment tool (T-handle), printed stainless steel: the Army's first provisioned AM part: reconstruction

Armorer's hand tool for adjusting the front sight post of the M249 squad automatic weapon (the photo shows it in an M240's front sight). The original was sold only inside a larger kit, so units improvised; TACOM had it printed in stainless steel at Rock Island, qualified by armorers at Fort Benning, and provisioned for ordering: the first Army AM part through the identify, certify, print, qualify and deliver process (S1, July 2020). It is a maintenance tool, not part of the weapon.

Catalog row `ria-jmtc-m249-sight-adjustment-tool` in [`../catalog.md`](../catalog.md). Process Metal AM at RIA-JMTC (process not published; LPBF est.), material 316L. **Fidelity C**: shape and proportions read from the Army's 6000 x 4000 px close-up of the tool in an M240's front sight (S1 photo 2): a rectangular T-handle bar with an oblong slot near each end on a round shaft. The scale comes from the sight's hood ring, taken as 23 mm across (an estimate, +-15 %); the tip that engages the sight post is hidden and is drawn as a plausible slot. Stainless grade not published (316L assumed).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `ria-jmtc-m249-sight-adjustment-tool.step` and `ria-jmtc-m249-sight-adjustment-tool.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Army completes first additive manufacturing provisioned part](https://www.army.mil/article/237746/army_completes_first_additive_manufacturing_provisioned_part) (US Army (army.mil), 2020-07-31) | US-gov public domain (photos not committed) | text: 'manufactured in stainless steel' at RIA-JMTC's AM Center of Excellence; about 50 printed and sent to Fort Benning, qualified by TACOM Fleet Maintenance Expansion armorers; the five-step process (identify, certify, print, qualify, deliver). Photo 2 (close-up, 6000 x 4000 px): the T-handle tool inserted in an M240's front sight, from which the shape and proportions are read |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's close-up shows the tool inserted vertically in the hooded front sight: a rectangular T-handle bar (about
   260 x 70 px) with an oblong through-slot near each end and engraved markings, on a round shaft (about 50 px).
2. The hood ring (about 160 px outside, 105 px inside) is taken as 23 mm across (est.), giving 0.144 mm/px: a 37 x 10
   x 8 mm bar on a 7.2 mm shaft about 34 mm long.
3. The tip inside the hood is not visible; a slot across it that grips the sight post's blade is drawn as plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `handle_l` | 37 mm | S1 photo 2, T-handle bar about 260 px long (0.144 mm/px from the sight ring, est.) | +-20 % |
| `handle_h` | 10 mm | S1 photo 2, bar about 70 px tall | +-20 % |
| `handle_t` | 8 mm | S1 photo 2, bar depth read from its foreshortened top face (about 0.8 of its height) | +-25 % |
| `slot_l` | 6.5 mm | S1 photo 2, an oblong through-slot near each end of the bar (about 45 px long) | +-30 % |
| `slot_w` | 1.8 mm | S1 photo 2, slots about 12 px wide | +-40 % |
| `shaft_d` | 7.2 mm | S1 photo 2, shaft about 50 px across | +-20 % |
| `shaft_l` | 34 mm | S1 photo 2, about 130 px of shaft above the ring plus about 15 mm down through the hood to the sight post (est.) | +-25 % |
| `tip_slot_w` | 1.6 mm | est.: a slot across the tip that grips the front-sight post's blade (the tip itself is hidden in the hood in S1) | +-0.5 mm |
| `tip_slot_d` | 4 mm | est.: slot depth | +-2 mm |

## What the evidence pins down

- a T-handle: a rectangular bar with an oblong slot near each end and engraved markings, on a straight round shaft that reaches down through the front sight's hood ring (S1 photo 2)
- stainless steel, printed at RIA-JMTC; about 50 made for qualification at Fort Benning (S1)

## Still guessed

- absolute size (from the estimated hood ring)
- the tip geometry
- the stainless grade
- **Plausible, not from evidence:** the slotted tip (hidden inside the sight hood in S1)
- **Plausible, not from evidence:** the slots running through the bar

## Model and FT-1

- Bounding box 37.0 × 8.0 × 44.0 mm, volume 4.1 cm³ (32.4 g in 316L by handbook density; 10.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.27 (up axis y, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.695 (up axis y, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.405 (up axis x, height 37.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole tool at full size, lying flat on the T3 plate (about 37 x 42 x 10 mm)

## Printing it on FT-1

At about 37 x 8 x 44 mm the whole tool fits FT-1 at full size lying on its side on the T3 plate (10 mm tall) or
standing on the D40 plate if the handle is turned diagonally (it needs 37 mm of the 35.8 mm circle, so lying flat is
the safe choice). The 1.8 mm handle slots and the 1.6 mm tip slot are well above FT-1's limits. The real tool is
printed stainless steel: FT-1's 316L is the matching alloy, which makes this a strong first steel print.
