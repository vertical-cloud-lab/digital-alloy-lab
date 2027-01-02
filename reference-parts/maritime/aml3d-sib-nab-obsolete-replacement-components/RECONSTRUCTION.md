# Nickel-aluminum-bronze replacement component for an obsolete submarine part (one of five, AML3D WAM): typical NPS 3 flanged tee: reconstruction

Replacement for an obsolete, non-safety-critical component in a submarine's seawater systems (est. from the alloy; S1 names no system).

Catalog row `aml3d-sib-nab-obsolete-replacement-components` in [`../catalog.md`](../catalog.md). Process Wire arc additive manufacturing (AML3D ARCEMY), S1, material NAB (C95800). **Fidelity D**: S1 and S2 give the alloy, process, count and 'non-safety-critical' only; the model is a typical flanged tee in NAB, a stand-in for an unnamed seawater component.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aml3d-sib-nab-obsolete-replacement-components.step` and `aml3d-sib-nab-obsolete-replacement-components.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AML3D lands US Navy contract for obsolete submarine components](https://3dprintingindustry.com/news/aml3d-lands-us-navy-contract-for-obsolete-submarine-components-250387/) (3D Printing Industry, 2026-03-31) | copyrighted, cited only | five non-safety-critical NAB replacement components for active submarines; ARCEMY WAM; hydrostatic testing; no geometry |
| S2 | [AML3D expands US Navy submarine additive manufacturing with nickel-aluminium-bronze prototype order](https://www.metal-am.com/aml3d-expands-us-navy-submarine-additive-manufacturing-with-nickel-aluminium-bronze-prototype-order/) (Metal AM magazine, 2023-09-19) | copyrighted, cited only | an earlier NAB order including an approximately 1-tonne prototype; parts not named |
| S3 | [ASME B16.5 Class 150 flange table and ASME B36.10 pipe OD (standard tables, as coded in _lib/marine_shapes.py)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, n/a) | copyrighted, cited only | NPS 3 flange and pipe dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A flanged tee in NAB stands in for a seawater fitting: Class 150 NPS 3 flanges, 8 mm wall, run on X and branch on Z.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nps` | 3 in | est.: typical seawater branch size; S1 and S2 give none | NPS 2-8 |
| `run_len` | 300 mm | est.: B16.5-style flanged tee run length for NPS 3 | +-60 mm |
| `branch_len` | 150 mm | est. | +-40 mm |
| `wall` | 8 mm | est.: NAB casting-equivalent wall | +-3 mm |

## What the evidence pins down

- five non-safety-critical NAB replacements for obsolete submarine components, WAM on an ARCEMY, Navy-spec NAB, after hydrostatic testing (S1)

## Still guessed

- what the five parts are
- their size, shape and system
- NAB grade
- **Plausible, not from evidence:** a flanged tee as the stand-in shape
- **Plausible, not from evidence:** NPS 3 and Class 150 flanges
- **Plausible, not from evidence:** C95800 NAB (S1: 'nickel-aluminum-bronze')

## Model and FT-1

- Bounding box 300.0 × 190.4 × 245.2 mm, volume 2326.1 cm³ (17771.0 g in NAB (C95800) by handbook density; 6210.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0788x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0578 (up axis y, height 190.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0788 (up axis y, height 190.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0585 (up axis z, height 245.25 mm)
- Fine features: none flagged
- Full-size section that fits: the whole tee (about 300 x 190 x 245 mm) is too big for FT-1; a full-size 100 x 45 mm slice through a flange, the tee junction and the wall, 11 mm thick, fits T3

## Printing it on FT-1

About 300 x 190 x 245 mm: print a full-size slice at the run-to-branch junction (the thick-to-thin transitions) in NAB-like bronze or CuNi, or the whole tee at about 0.1x on D40.

## Notes

A placeholder; the sources describe five different parts, none shown. The earlier 1-tonne NAB prototype (S2) is far bigger.
