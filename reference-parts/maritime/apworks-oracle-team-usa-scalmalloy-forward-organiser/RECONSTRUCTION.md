# Forward organizer of the wing sail's control system, ORACLE TEAM USA: Scalmalloy by LPBF (typical multi-sheave organizer, size est.): reconstruction

Organizer: leads several control lines of the wing sail side by side over sheaves to the deck or the hydraulic controls (est. from the name; S1 says it is part of the wing or sail control system).

Catalog row `apworks-oracle-team-usa-scalmalloy-forward-organiser` in [`../catalog.md`](../catalog.md). Process LPBF (APWorks), Scalmalloy (S1), material Scalmalloy. **Fidelity D**: S1 names the part, its system, its alloy and its 57 % weight saving, but gives no dimension; its photo has nothing of known size. The form is a typical multi-sheave organizer.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `apworks-oracle-team-usa-scalmalloy-forward-organiser.step` and `apworks-oracle-team-usa-scalmalloy-forward-organiser.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively manufactured APWorks part goes on display at America's Cup exhibition](https://www.metal-am.com/additively-manufactured-apworks-part-goes-display-americas-cup-exhibition/) (Metal AM, 2017-06-09) | copyrighted, cited only | a metal AM forward organizer made by APWorks for ORACLE TEAM USA, a highly complex part of the system used to control a racing yacht's wing or sail; Scalmalloy; designed for AM, with much shorter production time than machining; 57 % lighter than the conventional alternative; shown in the America's Cup exhibition at the Mariners' Museum, Virginia; a photo with no scale |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the name and system are published. A base carries five cheeks with four sheave slots on a common axle; the cheeks are lightened.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_sheaves` | 4 count | est.: control lines led side by side | +-2 |
| `sheave_d` | 40 mm | est.: sheave diameter | +-12 mm |
| `sheave_w` | 10 mm | est.: sheave slot width | +-3 mm |
| `cheek_t` | 4 mm | est.: cheeks between the sheaves | +-1.5 mm |
| `base_l` | 110 mm | est.: base length along the deck | +-30 mm |
| `base_t` | 8 mm | est. | +-3 mm |
| `height` | 55 mm | est.: cheek height to the axle's top | +-15 mm |
| `axle_d` | 8 mm | est.: common sheave axle | +-2 mm |
| `bolt_d` | 6.6 mm | est.: M6 clearance for the base bolts | +-1 mm |

## What the evidence pins down

- a forward organizer in the system that controls ORACLE TEAM USA's wing sail, printed by APWorks in Scalmalloy, 57 % lighter than the conventional part (S1)

## Still guessed

- every dimension and the form
- the number of sheaves
- **Plausible, not from evidence:** four 10 mm sheave slots between 4 mm cheeks on a 110 mm base
- **Plausible, not from evidence:** a common 8 mm axle and lightening holes

## Model and FT-1

- Bounding box 110.0 × 60.0 × 55.0 mm, volume 103.2 cm³ (275.4 g in Scalmalloy by handbook density; 275.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.273x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.2 (up axis z, height 55.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.273 (up axis z, height 55.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.189 (up axis y, height 60.0 mm)
- Fine features: none flagged
- Full-size section that fits: none cut: a guessed shape (grade D); the base and cheeks' lower part as an 11 mm slab (110 x 36 mm) would fit T3 at full size

## Printing it on FT-1

110 x 60 x 55 mm: the whole part fits FT-1 only at 0.27x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.

## Notes

Shown in the Mariners' Museum's America's Cup exhibition in 2017 (S1); S1 does not say whether it raced. Scalmalloy is an Al-Mg-Sc alloy, so it is close to the lab's aluminum work.
