# Met One Wrist Fracture System distal radius plate (typical 57 mm volar T-plate, flat, AM Ti-6Al-4V ELI): reconstruction

A plate on the front of the wrist end of the radius, holding a broken or cut distal radius in place with locking screws while it heals.

Catalog row `met-one-wrist-fracture-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (ASTM F3001; process not named), material Ti-6Al-4V ELI. **Fidelity D**: the sources give no plate dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `met-one-wrist-fracture-system.step`, `met-one-wrist-fracture-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wrist Fracture System 510(k) summary (K251732)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251732.pdf) (US FDA (applicant Met One Technologies, LLC), 2026-02-12) | US-gov public record | 510(k) summary: plates offered additively manufactured in Ti-6Al-4V ELI (F3001) and CP Ti; screw and K-wire diameters |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded shaft, flare and head boxes united into a T-plate, then cut with screw holes sized from the stated screw diameters, a slot and K-wire holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 57 mm | est.: overall length of a typical volar distal radius plate (S1 gives various lengths, no values) | +-15 |
| `W_head` | 24 mm | est.: distal head width (S1 gives various widths, no values) | +-4 |
| `L_head` | 17 mm | est.: head length along the plate | +-4 |
| `W_shaft` | 11 mm | est.: shaft width | +-2 |
| `t` | 2.2 mm | est.: plate thickness | +-0.5 |
| `screw_va` | 2.4 mm | S1 (stated): 2.4 mm screws, 30 degree variable-angle locking | 0 |
| `screw_fixed` | 3 mm | S1 (stated): 3.0 mm screws, fixed-angle locking | 0 |
| `kwire` | 1.1 mm | S1 (stated): 1.1 mm K-wires | 0 |
| `hole_clear` | 0.4 mm | est.: hole over the screw or K-wire diameter | +-0.3 |

## What the evidence pins down

- plates offered additively manufactured in Ti-6Al-4V ELI to ASTM F3001 and in grade 1 CP Ti (S1)
- 2.4 mm variable-angle and 3.0 mm fixed-angle locking screws, 1.1 mm K-wires (S1)

## Still guessed

- length, widths and thickness
- hole count and layout
- the volar bend and bone-side contour (drawn flat)
- which sizes are sold printed
- **Plausible, not from evidence:** T-shaped plate with a wider distal head
- **Plausible, not from evidence:** two rows of variable-angle holes in the head, locking holes and a slot in the shaft
- **Plausible, not from evidence:** hole sizes from the stated screw and K-wire diameters

## Model and FT-1

- Bounding box 57.0 × 24.0 × 2.2 mm, volume 1.7 cm³ (7.6 g in Ti-6Al-4V ELI by handbook density; 4.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.89 (up axis z, height 2.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.625 (up axis y, height 24.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.365 (up axis y, height 24.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole plate, flat.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print it flat on T3, bone side down; the 1.5 mm K-wire holes are near the smallest hole FT-1 resolves, so check them.

## Regulatory route

- Regulator: FDA 510(k) K251732 (2026-02)
