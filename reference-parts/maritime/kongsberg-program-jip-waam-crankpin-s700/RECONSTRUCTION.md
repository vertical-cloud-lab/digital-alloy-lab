# Crankpin by WAAM in S700 low-alloy steel (Kongsberg Maritime, ProGRAM JIP case study): reconstruction

Crankpin of a pitch-changing hub (our reading): joins the crank disc to the sliding block of the pitch-change mechanism.

Catalog row `kongsberg-program-jip-waam-crankpin-s700` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), S700 low-alloy steel wire, machined, material HSLA steel. **Fidelity D**: S1 names the part, the process and the S700 wire, with no photo or dimensions; the pin is drawn as a plausible stepped pin with a flanged head.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kongsberg-program-jip-waam-crankpin-s700.step` and `kongsberg-program-jip-waam-crankpin-s700.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Oil and gas industry consortium completes two projects to accelerate adoption of AM](https://3dprintingindustry.com/news/oil-and-gas-industry-consortium-completes-two-projects-to-accelerate-adoption-of-am-169056/) (3D Printing Industry, 2020-03-13) | copyrighted, cited only | one of four WAAM case studies of the ProGRAM JIP: a Kongsberg crankpin in S700 low-alloy steel wire; no photo or dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: a 50 mm pin, 110 mm long, with an 80 mm head flange (16 mm), a 42 mm neck, four M8 holes in the flange and an 8 mm axial lube bore with a cross hole. Illustrative; no source dimension.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pin_d` | 50 mm | est.: pin of a mid-size CPP crank mechanism (S1 gives no size) | +-30 % |
| `pin_len` | 110 mm | est.: working length of the pin in the sliding block | +-30 % |
| `head_d` | 80 mm | est.: head flange diameter | +-25 % |
| `head_t` | 16 mm | est.: head thickness | +-6 mm |
| `neck_d` | 42 mm | est.: relief/thread neck at the free end | +-8 mm |
| `neck_len` | 28 mm | est.: neck length | +-10 mm |
| `lube_d` | 8 mm | est.: axial lube bore with a cross hole | +-3 mm |
| `bolts` | 4 count | est.: bolts through the head flange | +-1 |
| `bolt_d` | 9 mm | est.: M8 clearance | +-1.5 mm |

## What the evidence pins down

- a crankpin made by WAAM from S700 low-alloy steel wire, one of four WAAM case studies in the Kongsberg part of the ProGRAM JIP (S1)

## Still guessed

- all dimensions
- how the pin is mounted
- its function in the hub (our reading)
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** flanged head with four bolt holes, a neck and an axial lube bore with a cross hole
- **Plausible, not from evidence:** HSLA steel (S700) as the density key

## Model and FT-1

- Bounding box 80.0 × 80.0 × 154.0 mm, volume 322.3 cm³ (2529.7 g in HSLA steel by handbook density; 860.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.188x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.138 (up axis x, height 79.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.188 (up axis x, height 79.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.126 (up axis x, height 79.98 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm axial slice of the pin through its lube bore (about 50 x 154 mm; the head and half the pin, 110 x 50 mm) fits T3

## Printing it on FT-1

About 80 x 80 x 154 mm: too tall for FT-1. A full-size 11 mm slice through the lube bore and the head fits T3 (if cut to 110 mm), or the whole pin at about 0.19x on D40.

## Notes

Crankpins are machined parts; the WAAM would make a near-net bar, and the model shows the finished form.
