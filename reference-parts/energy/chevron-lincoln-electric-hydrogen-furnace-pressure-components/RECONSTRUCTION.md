# Chevron / Lincoln Electric WAAM nickel-alloy hydrogen-furnace part (one of eight; drawn as a header tee): reconstruction

Pressure part of a refinery hydrogen furnace, printed by WAAM when the forged or cast replacements could not arrive in time for the restart after a maintenance shutdown; the refinery restarted on schedule (S1, S2).

Catalog row `chevron-lincoln-electric-hydrogen-furnace-pressure-components` in [`../catalog.md`](../catalog.md). Process WAAM (gas metal arc AM, nickel alloy wire), material Alloy 617. **Fidelity D**: S1 and S2 give the count, the length (about 0.9 m) and mass (over 226 kg) of each part and the process; S3 (search summaries) gives the alloys and the ASME route. What the parts are is not public: the header tee is our assumption, sized to the stated length and mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`chevron-lincoln-electric-hydrogen-furnace-pressure-components.step`](chevron-lincoln-electric-hydrogen-furnace-pressure-components.step), [`chevron-lincoln-electric-hydrogen-furnace-pressure-components.stl`](chevron-lincoln-electric-hydrogen-furnace-pressure-components.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Chevron avoids refinery shutdown thanks to 3D printed replacement parts](https://3dprint.com/290876/chevron-avoids-refinery-shutdown-thanks-to-3d-printed-replacement-parts/) (3DPrint.com, 2022) | copyrighted, cited only | eight replacement parts printed from nickel alloy wire by WAAM at Lincoln Electric with Stress Engineering Services, together over 4,000 lb, in a month; the refinery restarted on schedule |
| S2 | [Lincoln Electric works with Chevron to accelerate refinery maintenance using Lincoln Electric's 3D metal printing solution (news release)](https://s203.q4cdn.com/573539267/files/doc_news/Lincoln-Electric-Works-With-Chevron-to-Accelerate-Refinery-Maintenance-Using-Lincoln-Electrics-3D-Metal-Printing-Solution-2022.pdf) (Lincoln Electric, 2022-04-26) | copyrighted, cited only | eight nickel alloy parts averaging about 3 ft (0.9 m) long and over 500 lb (226 kg) each, in 30 days |
| S3 | [Search summaries of Lincoln Electric's case study and an ORNL AMMT talk (May 2023)](https://ammt.ornl.gov/wp-content/uploads/2023/05/4_AMMT-Melfi-final-May-2023.pdf) (Lincoln Electric / ORNL, 2023) | copyrighted, cited only | via search summary, not read: hydrogen furnace; Techalloy 617 wire; originals in Alloy 800H with 617 weldments; procedure qualified under ASME Section IX via Code Case 3020 (gas metal arc AM) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give eight nickel-alloy WAAM parts, each about 0.9 m long and over 226 kg; S3 (search summaries, not read) gives the 617 wire, the 800H originals and the ASME Code Case 3020 route. The part type is not public.
2. The model is one plausible part of that size and mass: a 900 mm NPS 12 header tee (35 mm wall) with an NPS 8 branch (28 mm wall), weld bevels and a reinforcement saddle, about 250 kg in Alloy 617 (`model_mass`).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 900 mm | S2 (stated: parts average about 3 ft long) | +-150 |
| `run_od` | 323.9 mm | est.: NPS 12 header (S1-S3 do not name the parts) | +-80 |
| `run_wall` | 35 mm | est.: heavy wall for hot hydrogen service, chosen with the size so the mass is near S2's 226 kg | +-10 |
| `branch_od` | 219.1 mm | est.: NPS 8 outlet | +-60 |
| `branch_wall` | 28 mm | est. | +-8 |
| `branch_h` | 330 mm | est.: run axis to the branch end | +-80 |
| `bevel` | 37.5 deg | est.: standard butt-weld bevel angle (ASME B16.25) | +-2.5 |
| `land` | 1.6 mm | est.: root face | +-0.8 |
| `model_mass` | 254 kg | computed from the model at 8.36 g/cm3 (Alloy 617); S2: over 226 kg each |  |

## What the evidence pins down

- eight nickel-alloy parts for a refinery hydrogen furnace, printed by WAAM at Lincoln Electric with Stress Engineering Services in 30 days (S1-S3)
- each about 0.9 m long and over 226 kg (S2)
- via search summary: Techalloy 617 wire; originals in Alloy 800H; procedure qualified under ASME Section IX via Code Case 3020 (S3)

## Still guessed

- what the parts are
- every dimension apart from the length
- the wall thickness and design pressure
- **Plausible, not from evidence:** the part type: an equal-outlet header tee
- **Plausible, not from evidence:** NPS 12 run with a 35 mm wall, 900 mm long; NPS 8 branch with a 28 mm wall
- **Plausible, not from evidence:** 37.5 degree weld bevels and a WAAM reinforcement saddle at the crotch

## Model and FT-1

- Bounding box 900.0 × 323.7 × 491.9 mm, volume 30429.2 cm³ (254388.2 g in Alloy 617 by handbook density; 81246.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0382x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.034 (up axis y, height 323.7 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0382 (up axis y, height 323.7 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0222 (up axis z, height 491.9 mm)
- Fine features: none flagged
- Full-size section that fits: not an FT-1 part: a 0.04x scale model fits D40; a full-size 11 mm coupon of the 35 mm wall (bead structure) fits T3

## Printing it on FT-1

At 900 mm and about 250 kg, this is a WAAM part far outside FT-1's scale; its role in this catalog is the qualification route
(ASME Section IX via Code Case 3020, per S3's search summary) and the alloy. A full-size coupon through its 35 mm wall printed on
FT-1 in a nickel alloy would only compare microstructures, not the WAAM bead structure.
