# One-piece burner cone for arsenal plant equipment, metal printed by RIA-JMTC: reconstruction

Burner cone (a flame-holding can) in Rock Island Arsenal plant equipment (the burner is not named; S1 mentions a boiler and a plating system). The original was a two-piece part that burned through (S3); the arsenal's Advanced Manufacturing Center of Excellence redesigned it as one printed piece, removing the failure points (S1). Plant equipment that keeps the arsenal's production running, not a vehicle part.

Catalog row `ria-jmtc-one-piece-burner-cone` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated; RIA-JMTC runs LPBF machines), material IN625. **Fidelity D**: shape read from the DVIDS photo of the printed cone (S2) and the failed originals (S3); neither has a scale object, so the size is a typical burner-cone size (+-35 %). The alloy is not published: a heat-resistant nickel alloy (IN625) is assumed for a part the flame burned through in its original form; 316L is the other likely choice.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `ria-jmtc-one-piece-burner-cone.step` and `ria-jmtc-one-piece-burner-cone.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [RIA-JMTC's 3D printing revolutionizes military readiness, uniting the best and brightest in the industry](https://www.dvidshub.net/news/492379/ria-jmtcs-3d-printing-revolutionizes-military-readiness-uniting-best-and-brightest-industry) (Rock Island Arsenal-Joint Manufacturing and Technology Center (via DVIDS), 2025-03-06) | US-gov public domain | 'a redesigned burner cone, previously a two-piece component prone to failure, was 3D printed as a single, more robust piece, eliminating the previous failure points' |
| S2 | [RIA-JMTC's 3D printing revolutionizes military readiness (connected image 8905885)](https://www.dvidshub.net/image/8905885) (RIA-JMTC (DVIDS), 2025-03-10) | US-gov public domain | photo of the printed cone standing on a concrete floor, oblique view, no scale object: a wide top flange with ten U-notches round its rim, a cylinder with two staggered rows of round holes and a vertical seam line, a short smaller spigot at the base |
| S3 | [RIA-JMTC's 3D printing revolutionizes military readiness (connected image 8905893)](https://www.dvidshub.net/image/8905893) (RIA-JMTC (DVIDS), 2025-03-10) | US-gov public domain | photo of two burned-through original cones on a steel bench: the same cylinder-and-spigot form, a set screw in the spigot |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2's oblique photo gives the ratios to the flange diameter: cylinder 0.80 across and 1.25 times its own diameter
   tall, flange 0.08 thick with ten U-notches, side holes 0.08 of the cylinder diameter in two staggered rows,
   base spigot 0.45 of the cylinder diameter.
2. With no scale object, the flange is set at 150 mm (a typical burner-cone size).
3. The can is open at the top, with a floor and a bored spigot at the base (S3 shows a set screw in the spigot).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_d` | 150 mm | est.: no scale object in S2; a burner cone of this kind is typically 100-200 mm across — sets the scale; every other length is a ratio read from S2 | +-35 % |
| `can_d` | 120 mm | S2, the cylinder is about 0.80 of the flange diameter across | +-10 % |
| `can_h` | 150 mm | S2, the cylinder is about 1.25 times its diameter tall | +-15 % |
| `flange_t` | 12 mm | S2, the flange is about 0.08 of its diameter thick | +-30 % |
| `notch_w` | 11 mm | S2, ten U-notches, each about 0.07 of the flange diameter wide | +-30 % |
| `notch_l` | 13 mm | S2, the notches reach about 0.6 of the way from the rim to the cylinder | +-30 % |
| `hole_d` | 10 mm | S2, side holes about 0.08 of the cylinder diameter | +-30 % |
| `wall` | 5 mm | est.: wall thickness (the top rim of S2's cone shows a thin wall) | +-2 mm |
| `spigot_d` | 54 mm | S2, the base spigot is about 0.45 of the cylinder diameter | +-15 % |
| `spigot_l` | 22 mm | S2, the spigot is about 0.15 of the cylinder height long | +-30 % |
| `spigot_bore` | 24 mm | est.: a central bore through the spigot for the fuel nozzle | +-40 % |

## What the evidence pins down

- a one-piece printed cylinder with a notched top flange, two staggered rows of side holes and a base spigot (S2)
- it replaced a failure-prone two-piece cone (S1, S3)

## Still guessed

- absolute size
- the alloy and process
- which burner it serves
- **Plausible, not from evidence:** the wall thickness and the floor
- **Plausible, not from evidence:** the spigot bore
- **Plausible, not from evidence:** the hole count per row (S2 shows about half the circumference)
- **Plausible, not from evidence:** the vertical seam line on the side (left out)

## Model and FT-1

- Bounding box 149.6 × 149.8 × 172.0 mm, volume 411.2 cm³ (3470.9 g in IN625 by handbook density; 1098.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.1x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0735 (up axis x, height 149.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.1 (up axis x, height 149.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.1 (up axis x, height 149.6 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm ring of the notched flange, cut to a 110 x 47 mm arc, on T3

## Printing it on FT-1

At about 150 x 150 x 172 mm the cone needs about 0.25x on the D40 plate or 0.07x in height on T3; a full-size 11 mm
arc of the notched flange with the top of the wall fits T3. IN625 and 316L are both LPBF alloys.
