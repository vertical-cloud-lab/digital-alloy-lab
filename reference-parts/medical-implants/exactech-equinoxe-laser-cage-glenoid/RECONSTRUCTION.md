# Exactech Equinoxe Laser Cage Glenoid, printed central cage and three peripheral pegs of a medium glenoid (DMP Ti-6Al-4V, K212356; polyethylene not modeled): reconstruction

The bone-fixation part of a cemented anatomic total-shoulder glenoid: the polyethylene face articulates with the humeral head, the peripheral pegs are cemented, and bone grows into the porous central cage.

Catalog row `exactech-equinoxe-laser-cage-glenoid` in [`../catalog.md`](../catalog.md). Process direct metal printing (DMP, a laser powder bed fusion family; S1), material Ti-6Al-4V. **Fidelity D**: the summaries give the build (one central cage, three peripheral pegs, all printed porous titanium) but no dimensions; every size and position is an estimate

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `exactech-equinoxe-laser-cage-glenoid.step`, `exactech-equinoxe-laser-cage-glenoid.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K212356, Exactech Equinoxe Laser Cage Glenoid](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212356.pdf) (US FDA (510(k) summary), 2022-03-04) | US-gov public record | central cage and peripheral pegs made by direct metal printing (DMP); four sizes and four augment options; porous-structure and peg tests |
| S2 | [Shoulder Surgeons Perform First U.S. Surgeries Using Exactech's Next Generation Cage Glenoid (Business Wire release)](https://www.biospace.com/shoulder-surgeons-perform-first-u-s-surgeries-using-exactech-s-next-generation-cage-glenoid) (Exactech via BioSpace, 2022-05-24) | copyrighted, cited only | one central cage and three peripheral cage pegs, each titanium, porous and 3D printed; polyethylene molded onto them with no separate locking part |
| S3 | [GUDID records for Equinoxe Laser Cage instruments (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"Equinoxe"+AND+device_description:"Laser Cage") (US FDA / NLM GUDID, 2026-12) | US-gov public record | separate trephine drills for the central cage and the peripheral pegs (both are pegs that go into drilled holes) |
| S4 | [Equinoxe Laser Cage Glenoid operative technique (00-0002686 Rev A)](https://www.exac.com/wp-content/uploads/2023/05/00-0002686-RevA-Equinoxe_Laser_Cage_Glenoid_Legacy_Instrument_Operative_Technique_US.pdf) (Exactech, 2023-05) | copyrighted, cited only | not read; listed only |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Four separate solids placed as they sit in a medium glenoid, drawn bone side up: the central cage is a chamfered hollow cylinder with two rows of side windows on a head flange, and each peripheral peg a chamfered cylinder on a head flange (plain CadQuery). The polyethylene body is not modeled; the build checks that the heads keep at least 1.5 mm apart.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `glenoid_si` | 40 mm | est.: superior-inferior height of a medium pear-shaped anatomic glenoid (four sizes, S1); sets the peg pattern only | +-4 |
| `cage_d` | 8 mm | est.: central cage diameter (no dimensions published) | +-2 |
| `cage_len` | 10 mm | est.: central cage length below the polyethylene's back face | +-3 |
| `cage_wall` | 1.2 mm | est.: wall of the hollow cage around its graft chamber | +-0.4 |
| `cage_window_w` | 2.4 mm | est.: width of the cage's side windows (four around, two rows) | +-0.8 |
| `peg_n` | 3 count | S2 (stated: three peripheral cage pegs) | exact |
| `peg_d` | 5 mm | est.: peripheral peg diameter | +-1 |
| `peg_len` | 6 mm | est.: peripheral peg length below the polyethylene | +-2 |
| `head_extra` | 1.5 mm | est.: each piece's head flange is this much wider (radius) than its peg; the polyethylene is molded around it (S2: no separate locking part) | +-0.5 |
| `head_t` | 1.5 mm | est.: head flange thickness, embedded in the polyethylene | +-0.5 |
| `sup_peg_y` | 11 mm | est.: superior peg distance above the central cage | +-3 |
| `inf_peg_x` | 7.5 mm | est.: inferior pegs' half spacing, anterior and posterior | +-2 |
| `inf_peg_y` | -8.5 mm | est.: inferior pegs' distance below the central cage | +-3 |

## What the evidence pins down

- four separate printed titanium pieces: one central cage and three peripheral cage pegs (S2)
- made by direct metal printing (S1)
- polyethylene molded straight onto them (S2)

## Still guessed

- every dimension and peg position
- the porous structure (not published)
- the head shape inside the polyethylene
- augmented versions (posterior wedge, S1) are not modeled
- **Plausible, not from evidence:** a hollow central cage about 8 x 10 mm with two rows of side windows
- **Plausible, not from evidence:** three 5 x 6 mm peripheral pegs, one superior and two inferior, as on Exactech's pegged glenoids
- **Plausible, not from evidence:** a head flange on each piece that the polyethylene is molded around
- **Plausible, not from evidence:** the porous structure is drawn solid

## Model and FT-1

- Bounding box 23.0 × 27.5 × 11.5 mm, volume 0.9 cm³ (4.0 g in Ti-6Al-4V by handbook density; 2.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.957 (up axis z, height 11.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.18 (up axis z, height 11.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.685 (up axis z, height 11.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole part (four pieces) is small enough to print at full size

## Printing it on FT-1

The whole part fits FT-1 at full size on D40 (39.8 mm, 15 mm tall). Print the four pieces head down, as laid out here, so each peg grows straight up; the central cage's windows then print as short bridges.

## Regulatory route

- Regulator: FDA 510(k) K212356 (2022-03-04)
