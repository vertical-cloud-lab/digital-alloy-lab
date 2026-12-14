# F135 turbine exhaust case trailing edge box (Pratt & Whitney, AM in place of hydroforming): reconstruction

Part of the F135's turbine exhaust case, the frame behind the low-pressure turbine whose struts carry the rear bearing and turn and direct the exhaust flow toward the augmentor and nozzle. The trailing edge box is taken here to be the hollow aft section of a TEC strut fairing. Pratt & Whitney began work in 2018 to print it instead of hydroforming it from sheet (S1); in-service status is not published.

Catalog row `f135-tec-trailing-edge-box` in [`../catalog.md`](../catalog.md). Process metal AM (process not named; LPBF assumed), material IN625. **Fidelity D**: the only public facts are the part's name, its job (directing exhaust gases), that it replaces a hydroformed sheet part and that work began in 2018 (S1); the hollow wedge-section box, its size, walls, ribs and flanges are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`f135-tec-trailing-edge-box.step`](f135-tec-trailing-edge-box.step), [`f135-tec-trailing-edge-box.stl`](f135-tec-trailing-edge-box.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Pratt plans 3-D printed parts for F-35 engine](https://web.archive.org/web/20251004155819/https://breakingdefense.com/2024/07/pratt-plans-3-d-printed-parts-for-f-35-engine/) (Breaking Defense, 2024-07) | copyrighted, cited only | Pratt began work in 2018 to additively manufacture the turbine exhaust case trailing edge box, which directs exhaust gases; it departs from hydroforming (high-pressure fluid shaping metal plates) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives only the name, the job (directs exhaust gases) and the change from hydroforming to AM.
2. The model is one plausible trailing-edge box: a hollow wedge-section fairing 230 mm in span (an estimate of the
   TEC annulus height), 110 mm chord, 36 mm wide at the strut joint tapering to a 3 mm trailing edge, 1.0 mm walls
   (the hydroformed sheet gauge it replaces), two chordwise ribs and bolted end flanges; every bay is open at the
   forward end, where the box fits over the strut, so no powder is trapped.
3. Every number is an estimate; treat the model as the right kind of part, not this part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 230 mm | est.: TEC flow-path annulus height of a 40,000 lbf-class engine (outer about 1.0 m, hub about 0.55 m in diameter) | +-30 % |
| `chord` | 110 mm | est.: plausible, no published value; aft part of a TEC strut fairing | +-40 % |
| `w_fwd` | 36 mm | est.: plausible, no published value; box width where it joins the strut | +-40 % |
| `w_te` | 3 mm | est.: plausible, no published value; trailing-edge thickness | +-1.5 |
| `wall` | 1 mm | est.: hydroformed sheet gauge (about 0.040 in) that the printed box replaces | +-0.4 |
| `rib_t` | 1.2 mm | est.: plausible, no published value; internal stiffening ribs | +-0.5 |
| `flange_t` | 2 mm | est.: plausible, no published value; inner and outer attachment flanges | +-1 |
| `flange_w` | 14 mm | est.: plausible, no published value | +-50 % |

## What the evidence pins down

- the part's role in the turbine exhaust case (it directs exhaust gases) and that the printed part replaces hydroformed sheet (S1)

## Still guessed

- everything dimensional
- how many boxes per engine (one per TEC strut is assumed)
- process and alloy
- **Plausible, not from evidence:** the whole geometry: a hollow wedge box forming the aft end of one TEC strut fairing, 230 mm span, 110 mm chord, 1.0 mm walls, two chordwise ribs, end flanges
- **Plausible, not from evidence:** IN625: TEC sheet-metal parts are commonly nickel alloys; the alloy is not published

## Model and FT-1

- Bounding box 119.8 × 52.8 × 233.0 mm, volume 98.3 cm³ (829.5 g in IN625 by handbook density; 262.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.208x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.208 (up axis y, height 52.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.137 (up axis y, height 52.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0871 (up axis x, height 119.8 mm)
- Fine features: smallest wall 0.208 mm at 0.208 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 11 mm-tall chordwise slice of the box (110 x 36 mm wedge with 1.0 mm walls) on the T3 plate tests thin-wall wedge printing at full size

## Printing it on FT-1

The box (about 140 x 53 x 234 mm with flanges) is far larger than FT-1's beds. Print a full-size 11 mm chordwise
slice on the T3 plate (the wedge section fits 108 x 47 mm), which tests 1.0 mm walls closing to a 3 mm trailing edge.
