# Enovis (DJO) Porous Patella e+, 35 mm: printed Ti-6Al-4V backing with three pegs (polyethylene dome not modeled): reconstruction

Resurfaces the underside of the kneecap in a total knee: the porous titanium backing and its three pegs (the printed part) grow into the cut patella, and the polyethylene dome molded onto it glides in the femoral component's trochlear groove.

Catalog row `enovis-djo-porous-patella-e-plus` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), backing and lattice in one build; UHMWPE overmolded afterwards, material Ti-6Al-4V. **Fidelity B**: the 35 mm diameter is a stated catalog size (S2) and the three pegs are stated (S1); backing thickness and peg size are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `enovis-djo-porous-patella-e-plus.step`, `enovis-djo-porous-patella-e-plus.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K212941, Porous Patella e+](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212941.pdf) (US FDA (510(k) summary), 2022-01-20) | US-gov public record | printed Ti-6Al-4V (F2924) backing with a randomized stochastic lattice, three pegs, five sizes 29-41 mm in diameter and 8-11 mm thick (with the polyethylene) |
| S2 | [GUDID record 110-03-735: PATELLA, AM POROUS METAL BACKED, 35mm, E-PLUS](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22110-03-735%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the 35 mm size of the AM porous metal-backed patella (29, 35 and 38 mm records seen); the record lists no other dimension |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The printed titanium part only: a round backing disc (diameter from S2) with an edge chamfer and three tapered pegs on the bone side. The polyethylene dome molded onto it is left out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 35 mm | S2 (stated: GUDID 110-03-735, 35 mm), inside S1's 29-41 mm range; taken as the backing's diameter (est.: the polyethylene dome is the same diameter or slightly larger) | +-0.5 |
| `t_back` | 3 mm | est.: backing plate including the porous face; the whole patella is 8-11 mm thick with the polyethylene (S1) | +-1 |
| `porous_layer` | 1 mm | est.: lattice depth on the bone side (recorded only; drawn solid) | +-0.4 |
| `n_pegs` | 3 count | S1 (stated: three pegs) | exact |
| `peg_d` | 5 mm | est.: peg root diameter | +-1 |
| `peg_len` | 6 mm | est.: peg length below the backing (typical tri-peg patellae 5-7 mm) | +-2 |
| `peg_r` | 9.5 mm | est.: radius of the peg circle | +-2 |
| `edge_chamfer` | 0.6 mm | est.: edge break on the backing rim | +-0.3 |

## What the evidence pins down

- 35 mm diameter (S2)
- three pegs (S1)
- printed Ti-6Al-4V backing with an integral stochastic lattice (S1)

## Still guessed

- backing thickness and the polyethylene interlock on its front
- peg size and spacing (S1 says they differ from the predicate's)
- lattice pore size and porosity
- **Plausible, not from evidence:** 3 mm backing thickness
- **Plausible, not from evidence:** 5 mm pegs, 6 mm long, on a 9.5 mm radius at 120 deg
- **Plausible, not from evidence:** the porous bone side is drawn solid

## Model and FT-1

- Bounding box 35.0 × 35.0 × 9.0 mm, volume 3.1 cm³ (13.8 g in Ti-6Al-4V by handbook density; 8.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.22 (up axis z, height 8.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.02 (up axis z, height 8.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.594 (up axis z, height 8.99 mm)
- Fine features: none flagged
- Full-size section that fits: none needed: the whole backing fits FT-1 at full size

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Lay it backing down with the pegs up. The polyethylene dome is molded on after printing, so it is not part of the print.

## Regulatory route

- Regulator: FDA 510(k) K212941 (2022-01-20)
