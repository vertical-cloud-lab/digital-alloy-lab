# Foil flap fairing, INEOS Britannia (AC75): Ti-6Al-4V ELI by LPBF (typical thin curved fairing strip, size est.): reconstruction

Fairing over the gap between a hydrofoil's main wing and its flap, which rotates to change lift; it keeps the flow smooth across the hinge (S1).

Catalog row `ineos-britannia-ac75-ti64-foil-flap-fairing` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw RenAM 500Q), Ti6Al4V ELI-406, on tapered T-shaped supports (0.3 mm at the part) (S1), material Ti-6Al-4V. **Fidelity D**: S1 says what the fairings do and how they were supported but gives no dimension or photo; the form is a typical thin fairing strip wrapping the flap's nose.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ineos-britannia-ac75-ti64-foil-flap-fairing.step` and `ineos-britannia-ac75-ti64-foil-flap-fairing.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Renishaw brings AM expertise to INEOS Britannia America's Cup team](https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395) (Renishaw, 2024) | copyrighted, cited only | flap fairings cover any gap between the hydrofoil wing and flap; they must be strong and meet tight geometrical tolerances; T-shaped supports, tapering to 0.3 mm where they touch the part, stiffened them against distortion and snap off; RenAM 500Q, Ti6Al4V ELI-406; the 7,800 kg yacht flies on hydrofoils whose flaps rotate and extend |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the purpose is published. A thin strip wraps an assumed 25 mm flap nose over 150 degrees, with a flat flange and four holes for fixing it to the wing.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 300 mm | est.: one fairing segment along the flap hinge | +-100 mm |
| `radius` | 25 mm | est.: radius of the flap's nose the fairing wraps | +-10 mm |
| `sweep` | 150 deg | est.: arc the fairing covers | +-30 |
| `t` | 1.5 mm | est.: thin, since the support tips were 0.3 mm and the part needed stiffening against distortion | +-0.5 mm |
| `n_tabs` | 4 count | est.: mounting tabs along one edge | +-2 |
| `tab_hole` | 4.3 mm | est.: M4 clearance | +-0.5 mm |

## What the evidence pins down

- flap fairings that cover the gap between the hydrofoil's wing and flap, strong and to tight tolerances, printed in Ti6Al4V ELI on tapered T-shaped supports (S1)

## Still guessed

- every dimension and the form
- how many fairings there are
- **Plausible, not from evidence:** a 300 mm strip of a 25 mm radius arc over 150 degrees, 1.5 mm thick
- **Plausible, not from evidence:** a flat mounting flange with four holes along one edge

## Model and FT-1

- Bounding box 30.5 × 51.3 × 300.0 mm, volume 41.1 cm³ (182.3 g in Ti-6Al-4V by handbook density; 109.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.36x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.36 (up axis x, height 30.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.119 (up axis y, height 51.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.069 (up axis y, height 51.3 mm)
- Fine features: none flagged
- Full-size section that fits: none cut: a guessed shape (grade D); a short length of the arc (31 x 51 mm) is just wider than T3's 47 mm, so it would fit at 0.9x and test the 1.5 mm skin at about 1.4 mm

## Printing it on FT-1

31 x 51 x 300 mm: the whole part fits FT-1 only at 0.36x on T3. A guessed shape (grade D), so no print piece is cut until better geometry turns up.

## Notes

Hydrofoils carry the whole 7,800 kg yacht at up to 50 knots (S1), so the fairing sees fast seawater flow; S1 does not say how many fairings there are or which boat they sailed on.
