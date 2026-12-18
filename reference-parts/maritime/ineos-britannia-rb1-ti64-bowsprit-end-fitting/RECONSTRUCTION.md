# Bowsprit end fitting, INEOS Britannia prototype RB1: Ti-6Al-4V ELI by LPBF (typical socket-and-tack-lug fitting, size est.): reconstruction

End fitting of the bowsprit, the spar off the bow where the headsail's tack is attached for more power off the wind (S1).

Catalog row `ineos-britannia-rb1-ti64-bowsprit-end-fitting` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw RenAM 500Q), Ti6Al4V ELI-406, oriented to limit supports to critical areas (S1), material Ti-6Al-4V. **Fidelity D**: S1 names the part, its purpose and its build orientation strategy but gives no dimension or photo; the form is a typical bowsprit end fitting.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ineos-britannia-rb1-ti64-bowsprit-end-fitting.step` and `ineos-britannia-rb1-ti64-bowsprit-end-fitting.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Renishaw brings AM expertise to INEOS Britannia America's Cup team](https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395) (Renishaw, 2024) | copyrighted, cited only | on the prototype RB1 the team found a structural load case on the bowsprit (the spar off the bow where the headsail is attached) and prototyped a bowsprit end detail for more strength; its many overhangs were handled by changing its build orientation and supporting only critical areas; RenAM 500Q, Ti6Al4V ELI-406 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the name and purpose are published. A socket over the spar's tip tapers to a nose carrying a tack lug with a pin hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `socket_od` | 64 mm | est.: socket over the bowsprit's carbon tip | +-16 mm |
| `socket_id` | 54 mm | est. | +-14 mm |
| `socket_l` | 100 mm | est. | +-30 mm |
| `nose_l` | 60 mm | est.: tapered nose | +-20 mm |
| `nose_d` | 36 mm | est.: nose diameter at the lug | +-10 mm |
| `lug_t` | 16 mm | est.: tack lug for the headsail | +-5 mm |
| `lug_l` | 50 mm | est.: beyond the nose | +-15 mm |
| `lug_w` | 44 mm | est. | +-12 mm |
| `pin_d` | 18 mm | est.: tack pin | +-5 mm |

## What the evidence pins down

- a bowsprit end detail prototyped on RB1 to add strength after a structural load case was found, printed in Ti6Al4V ELI (S1)

## Still guessed

- every dimension and the form
- **Plausible, not from evidence:** a 64 mm socket 100 mm long over the spar tip
- **Plausible, not from evidence:** a tapered nose and a 16 mm tack lug with an 18 mm pin hole
- **Plausible, not from evidence:** two fastener holes through the socket

## Model and FT-1

- Bounding box 200.0 × 64.0 × 64.0 mm, volume 234.8 cm³ (1040.0 g in Ti-6Al-4V by handbook density; 626.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.174x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.172 (up axis y, height 63.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.174 (up axis y, height 63.96 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.101 (up axis y, height 63.96 mm)
- Fine features: none flagged
- Full-size section that fits: none cut: a guessed shape (grade D); the tack lug (44 mm wide, 16 mm thick) as an 11 mm slab with the pin hole would fit T3 at full size

## Printing it on FT-1

200 x 64 x 64 mm: the whole part fits FT-1 only at 0.17x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.

## Notes

A prototype part on RB1, the full-size prototype AC75 (S1).
