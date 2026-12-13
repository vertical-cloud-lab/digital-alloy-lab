# MTU PW1100G LPT borescope boss (envelope reconstruction): reconstruction

Boss on the PW1100G low-pressure turbine case that holds a borescope port for in-service inspection of the turbine blades; MTU made the first of its kind by AM for the A320neo (S1).

Catalog row `mtu-pw1100g-lpt-borescope-boss` in [`../catalog.md`](../catalog.md). Process LPBF, material nickel-based alloy (IN718 unverified). **Fidelity D**: the press article names only the part, its alloy family and that it sits on the PW1100G LPT; no dimensions or photos with scale are public. A plausible boss on a curved case patch.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mtu-pw1100g-lpt-borescope-boss.step`](mtu-pw1100g-lpt-borescope-boss.step), [`mtu-pw1100g-lpt-borescope-boss.stl`](mtu-pw1100g-lpt-borescope-boss.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Advances in aerospace applications: MTU produces A320neo borescope bosses with AM](https://www.metal-am.com/articles/mtu-produces-airbus-a320neo-borescope-bosses-with-3d-printing/) (Metal AM, 2016) | copyrighted, cited only | first turbine with AM borescope bosses; nickel-based alloy |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimensions are public. A 70 x 60 mm patch of a 450 mm-radius, 3 mm case carries a 34 mm boss with an 11 mm port, a thread relief and four ribs, all est. for the part type (grade D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `case_radius` | 450 mm | est.: LPT case of a PW1100G-class geared turbofan, about 0.9 m diameter | +-100 mm |
| `case_wall` | 3 mm | est.: plausible for this part type, not published | +-1 mm |
| `patch_arc` | 70 mm | est.: plausible for this part type, not published — the boss sits on a short arc of the case | unknown |
| `patch_len` | 60 mm | est.: plausible for this part type, not published | unknown |
| `boss_dia` | 34 mm | est.: plausible for this part type, not published | +-8 mm |
| `boss_h` | 20 mm | est.: plausible for this part type, not published | +-6 mm |
| `port_dia` | 11 mm | est.: borescope ports are commonly 8-12 mm | +-3 mm |
| `thread_relief` | 14 mm | est.: plausible for this part type, not published | unknown |
| `rib_count` | 4 count | est.: plausible for this part type, not published | unknown |
| `rib_t` | 1.5 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- a boss that carries a borescope port on the LPT case; AM nickel alloy

## Still guessed

- all dimensions
- alloy grade
- how the boss attaches to the case (welded or printed on)
- **Plausible, not from evidence:** boss diameter and height, port size, stiffening ribs, case radius and wall
- **Plausible, not from evidence:** plug-thread relief

## Model and FT-1

- Bounding box 24.7 × 70.5 × 60.5 mm, volume 18.6 cm³ (None g in nickel-based alloy (IN718 unverified) by handbook density; 49.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.452x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.452 (up axis x, height 24.36 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.388 (up axis x, height 24.36 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.25 (up axis z, height 60.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole boss and case patch fits the T3 plate at full size (about 70 x 60 mm, 23 mm tall; lay on its side or scale to 0.45)

## Printing it on FT-1

The patch is 70 x 60 mm but the boss stands about 23 mm above the case, taller than the 11 mm builds, so the whole part needs about 0.45x on T3; a Ni alloy stand-in (IN718 is not an FT-1 alloy yet; use 316L) would print the boss lying on its side at full size if supported.
