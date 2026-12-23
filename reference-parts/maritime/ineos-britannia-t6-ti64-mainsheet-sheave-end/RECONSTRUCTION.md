# Mainsheet sheave end, INEOS Britannia T6 test boat: Ti-6Al-4V ELI by LPBF (typical sheave end sized to the stated 1.9 kg): reconstruction

End fitting that carries a sheave (pulley) for the mainsheet, the main control line for the mainsail's trim (est. from the name).

Catalog row `ineos-britannia-t6-ti64-mainsheet-sheave-end` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw RenAM 500), Ti6Al4V ELI; finish machining, polishing and heat treatment not costed (S1), material Ti-6Al-4V. **Fidelity D**: S1 gives the part's mass (1.9 kg) and the powder and energy used, but no dimension, drawing or identified photo; the form is a typical sheave end sized so the solid weighs about 1.9 kg.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ineos-britannia-t6-ti64-mainsheet-sheave-end.step` and `ineos-britannia-t6-ti64-mainsheet-sheave-end.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [INEOS Britannia: sailing towards a sustainable future with AM](https://www.renishaw.com/en/ineos-britannia-sailing-towards-a-sustainable-future-with-am--49519) (Renishaw, 2024) | copyrighted, cited only | the mainsheet sheave end for the T6 test boat, worked example table: billet 21.5 kg, final machined part 1.9 kg, waste 19.7 kg, buy-to-fly 11.6; AM: powder 2.5 kg, final printed part 1.9 kg, waste 0.7 kg, buy-to-fly 1.4; processing energy 453 kWh machined vs 57 kWh AM; embodied carbon ratio 7.9; the team used RenAM 500 systems for numerous metal parts on its race and test yachts. A depowdering photo on the page shows a twin-cheek part on a build plate, not identified |
| S2 | [Renishaw brings AM expertise to INEOS Britannia America's Cup team](https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395) (Renishaw, 2024) | copyrighted, cited only | all parts built on the RenAM 500Q in Ti6Al4V ELI-406 powder; test boat T5, prototype RB1 and race boat Britannia |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the mass is published. A socket for a spar (80 mm outside, 70 mm long) is capped by a 12 mm plate carrying two cheeks with an 18 mm sheave axle hole, a line guard pin hole and a lightening hole; the sizes were chosen so the solid is about 435 cm3, 1.93 kg in Ti-6Al-4V, against the stated 1.9 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 1900 g | S1 table: final part 1.9 kg (both routes); the model below is sized to about this mass | +-0.05 kg |
| `socket_od` | 80 mm | est.: socket over the end of a carbon spar or strut | +-20 mm |
| `socket_id` | 68 mm | est. | +-15 mm |
| `socket_l` | 70 mm | est. | +-20 mm |
| `plate_t` | 12 mm | est.: end plate joining the socket and cheeks | +-4 mm |
| `cheek_t` | 10 mm | est. | +-3 mm |
| `cheek_w` | 100 mm | est. | +-25 mm |
| `cheek_h` | 150 mm | est.: to the top of the rounded end | +-40 mm |
| `gap` | 30 mm | est.: room for a sheave about 28 mm wide | +-8 mm |
| `axle_d` | 18 mm | est.: sheave axle | +-4 mm |
| `pin_d` | 10 mm | est.: line guard pin below the sheave | +-3 mm |
| `lighten_d` | 25 mm | est.: lightening hole in each cheek | +-8 mm |

## What the evidence pins down

- a mainsheet sheave end for the T6 test boat, printed in Ti6Al4V ELI on a RenAM 500 (S1, S2)
- 1.9 kg finished, from 2.5 kg of powder (0.7 kg of AM waste), against a 21.5 kg billet for machining (S1)

## Still guessed

- every dimension and the form
- how it attaches to the spar or strut
- **Plausible, not from evidence:** an 80 mm socket, a 12 mm end plate and two 10 mm cheeks 100 x 150 mm, 30 mm apart, with an 18 mm axle hole
- **Plausible, not from evidence:** the line guard pin and lightening holes

## Model and FT-1

- Bounding box 100.0 × 80.0 × 232.0 mm, volume 435.5 cm³ (1929.1 g in Ti-6Al-4V by handbook density; 1162.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.15x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.138 (up axis y, height 80.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.15 (up axis y, height 80.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0871 (up axis y, height 80.0 mm)
- Fine features: none flagged
- Full-size section that fits: none cut: a guessed shape (grade D); the rounded top of one cheek with the axle hole (100 x 47 mm, 10 mm thick) would fit T3 at full size

## Printing it on FT-1

100 x 80 x 232 mm: the whole part fits FT-1 only at 0.15x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.

## Notes

Raced only on the T6 test boat as far as S1 says. Renishaw's comparison: the machined route needs a billet 8.5 times the mass of the AM powder and makes 19.7 kg of swarf (S1).
