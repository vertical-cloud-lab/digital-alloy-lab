# Runner beam end-fitting, INEOS Britannia (AC75): Ti-6Al-4V ELI by LPBF (typical socket-and-tang fitting, size est.): reconstruction

End fitting of the beam that carries the running backstay (runner), which supports the mast and controls its bend and the sails' shape (S1).

Catalog row `ineos-britannia-ac75-ti64-runner-beam-end-fitting` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw RenAM 500Q), Ti6Al4V ELI-406, with 22 mm of stock for finish machining (S1), material Ti-6Al-4V. **Fidelity D**: S1 names the part and two design details (22 mm of machining stock; a stiffening ring inside the cylinder) but no dimension or photo; the form is a typical socket-and-tang end fitting.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ineos-britannia-ac75-ti64-runner-beam-end-fitting.step` and `ineos-britannia-ac75-ti64-runner-beam-end-fitting.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Renishaw brings AM expertise to INEOS Britannia America's Cup team](https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395) (Renishaw, 2024) | copyrighted, cited only | names the runner beam end-fitting; the team machined it after the build, so 22 mm of stock was added for clamping; to keep the cylinder from distorting during the build, a 'right-angle diameter' was added inside it; all parts on the RenAM 500Q in Ti6Al4V ELI-406; the runner is the rigging element from the back of the boat to the top of the rig |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the name and two build details are published. A socket over the beam end, stiffened inside by a ring as S1 describes, is closed by a cap that carries a tang with a pin hole; the 22 mm of machining stock is left off, as in the finished part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `socket_od` | 76 mm | est.: socket over the end of the runner beam | +-20 mm |
| `socket_id` | 60 mm | est. | +-15 mm |
| `socket_l` | 110 mm | est. | +-30 mm |
| `ring_t` | 6 mm | est.: the stiffening ring S1 describes inside the cylinder ('a right-angle diameter') | +-3 mm |
| `ring_hole` | 30 mm | est. | +-10 mm |
| `tang_t` | 20 mm | est.: tang for the runner's pin | +-6 mm |
| `tang_l` | 70 mm | est.: beyond the socket's end | +-20 mm |
| `tang_w` | 60 mm | est. | +-15 mm |
| `pin_d` | 22 mm | est.: runner pin | +-5 mm |
| `stock` | 22 mm | S1: 22 mm of machining stock added for clamping; removed in the finished part modeled here | stated |

## What the evidence pins down

- a runner beam end-fitting with a cylindrical body, printed in Ti6Al4V ELI on a RenAM 500Q and then machined (S1)
- 22 mm of stock was added to clamp it for machining, and a stiffening ring inside the cylinder kept it from distorting (S1)

## Still guessed

- every dimension and the form
- how the runner attaches
- **Plausible, not from evidence:** a 76 mm socket 110 mm long over the beam end, with an internal stiffening ring
- **Plausible, not from evidence:** a 20 mm tang with a 22 mm pin hole for the runner
- **Plausible, not from evidence:** two bolt holes through the socket

## Model and FT-1

- Bounding box 192.0 × 76.0 × 76.0 mm, volume 320.8 cm³ (1421.0 g in Ti-6Al-4V by handbook density; 856.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.179x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.145 (up axis z, height 75.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 75.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis z, height 75.98 mm)
- Fine features: none flagged
- Full-size section that fits: none cut: a guessed shape (grade D); the 60 mm wide tang is wider than T3's 47 mm, so an 11 mm slab of it would fit T3 at about 0.75x

## Printing it on FT-1

192 x 76 x 76 mm: the whole part fits FT-1 only at 0.18x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.

## Notes

The race boat Britannia, the prototype RB1 and the T5 test boat all carried Renishaw-printed parts (S1); S1 does not say which boat this fitting sailed on.
